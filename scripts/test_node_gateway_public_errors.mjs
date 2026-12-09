import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import test from "node:test";
import { runInNewContext } from "node:vm";
import { webcrypto } from "node:crypto";

const source = readFileSync(
  new URL("../supabase/functions/contributor-node/index.ts", import.meta.url), "utf8"
);
const build = stripTypeScriptTypes(source);
const sentinel = "SYNTHETIC_PRIVATE_DIAGNOSTIC";

function harness(responses = []) {
  let handle;
  const diagnostics = [];
  let rpcCalls = 0;
  runInNewContext(build, {
    Deno: {
      env: { get: (name) => ({
        SUPABASE_URL: "https://gateway.invalid",
        SUPABASE_SERVICE_ROLE_KEY: "synthetic-only",
      })[name] },
      serve: (fn) => { handle = fn; },
    },
    TextEncoder, Request, Response, URL, crypto: webcrypto, btoa,
    console: { error: (...args) => diagnostics.push(args) },
    fetch: async () => {
      const response = responses[rpcCalls++];
      assert.ok(response, "unexpected RPC in offline test");
      return new Response(response.body, { status: response.status });
    },
  });
  return { handle, diagnostics, calls: () => rpcCalls };
}

function post(body, token) {
  return new Request("https://gateway.invalid", {
    method: "POST",
    headers: { "content-type": "application/json", ...(token ? { "x-node-token": token } : {}) },
    body: JSON.stringify(body),
  });
}

test("unexpected RPC failures use fixed public text and bounded logs", async () => {
  const h = harness([{ status: 500, body: JSON.stringify({ message: sentinel }) }]);
  const response = await h.handle(post({ action: "checkin" }, "hl_node_synthetic"));
  assert.equal(response.status, 400);
  const body = await response.json();
  assert.equal(body.error, "request_failed");
  assert.ok(!JSON.stringify(body).includes(sentinel));
  assert.ok(!JSON.stringify(h.diagnostics).includes(sentinel));
  assert.equal(h.calls(), 1);
});

test("explicit input rejection stays actionable and does not touch RPC", async () => {
  const h = harness();
  const response = await h.handle(post({ action: "checkin" }));
  assert.equal(response.status, 401);
  assert.deepEqual(await response.json(), { error: "missing_or_invalid_node_token" });
  assert.equal(h.calls(), 0);
});

test("the explicit registration throttle is unchanged", async () => {
  const h = harness([{ status: 200, body: "false" }]);
  const response = await h.handle(post({ action: "register" }));
  assert.equal(response.status, 429);
  assert.deepEqual(await response.json(), { error: "registration_rate_limited" });
});

test("successful check-in is unchanged", async () => {
  const h = harness([{ status: 200, body: '{"assignment":null}' }]);
  const response = await h.handle(post({ action: "checkin" }, "hl_node_synthetic"));
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { assignment: null });
});

test("public status failures stay redacted", async () => {
  const h = harness([{ status: 500, body: sentinel }]);
  const response = await h.handle(new Request("https://gateway.invalid/?public_status=1"));
  assert.equal(response.status, 503);
  assert.deepEqual(await response.json(), { error: "pilot_status_unavailable" });
  assert.deepEqual(h.diagnostics, []);
});

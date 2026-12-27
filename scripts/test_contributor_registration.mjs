import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { test } from "node:test";

// Resolve the actual Next client module's extensionless TypeScript import
// under pinned Node 24; do not rewrite or copy production source.
const contributorUrl = new URL("../mcp-server/lib/contributor.ts", import.meta.url).href;
const riskUrl = new URL("../mcp-server/lib/risk-permissions.ts", import.meta.url).href;
const hooks = registerHooks({
  resolve(specifier, context, nextResolve) {
    if (context.parentURL === contributorUrl && specifier === "./risk-permissions") {
      return nextResolve(riskUrl, context);
    }
    return nextResolve(specifier, context);
  },
});
let client;
try { client = await import("../mcp-server/lib/contributor.ts"); }
finally { hooks.deregister(); }

const GATEWAY = "https://jxtcccrlnhkcjfnwlfea.supabase.co/functions/v1/contributor-node";
const UNKNOWN = "Registration was not confirmed. Stop; do not retry or create another identity. Ask the pilot maintainer to reconcile the result privately.";
const CLOSED = "Humanity Loop's current pilot cohort is closed or full. No node was admitted by this request. Stop; do not retry or create another identity. Wait for a new invitation.";
const marker = "SYNTHETIC_PRIVATE_RESPONSE";
const valid = {
  node_id: "12345678-1234-1234-1234-123456789abc",
  node_token: "hl_node_" + "a".repeat(42) + "A",
  status: "active",
  risk_permissions: ["tier0"],
  token_note: "Shown once. Keep private. Stage-0: one manual Tier-0 assignment only; no automatic scheduling.",
  recurring_prompt: "STAGE-0 IS MANUAL ONLY. Do not schedule this node. With explicit owner consent, check in once, complete one reversible public-source Tier-0 assignment, and submit evidence for quarantine review. Pause or revoke anytime.",
};
const json = (value, status = 201) => Response.json(value, { status });
const omitted = (key) => Object.fromEntries(Object.entries(valid).filter(([name]) => name !== key));
const closed = { error: "admission_capacity_unavailable", retry_automatically: false };

async function withFetch(makeResponse, exercise, registration = true) {
  const oldFetch = globalThis.fetch;
  const calls = [];
  globalThis.fetch = async (url, options) => {
    calls.push({ url, options });
    return makeResponse();
  };
  try {
    await exercise();
    assert.equal(calls.length, 1, "exactly one gateway call");
    const [{ url, options }] = calls;
    assert.equal(url, GATEWAY);
    assert.equal(options.method, "POST");
    assert.equal(options.cache, "no-store");
    assert.equal(options.headers["Content-Type"], "application/json");
    if (registration) {
      assert.equal(options.redirect, "error");
      assert.equal(options.headers["x-node-token"], undefined);
      assert.equal(JSON.parse(options.body).action, "register");
      assert.deepEqual(JSON.parse(options.body).risk_permissions, ["tier0"]);
    } else {
      assert.equal(options.redirect, undefined);
      assert.equal(options.headers["x-node-token"], "fictional-existing-node");
      assert.equal(JSON.parse(options.body).action, "checkin");
    }
  } finally { globalThis.fetch = oldFetch; }
}

test("exact Stage-0 success returns the original once-only receipt", async () => {
  await withFetch(() => json(valid), async () => {
    assert.deepEqual(await client.registerContributorNode({ host: "fictional", allow_tier1_review: true }), valid);
  });
});
test("exact future capacity denial is definitive, never a retry instruction", async () => {
  await withFetch(() => json(closed, 503), async () => {
    await assert.rejects(client.registerContributorNode({}), { message: CLOSED });
  });
});
const cases = [
  ["network rejection", () => { throw new TypeError(marker); }],
  ["redirect rejection", () => { throw new TypeError("redirect:" + marker); }],
  ["redirected success despite redirect option", () => {
    const r = json(valid);
    Object.defineProperty(r, "redirected", { value: true });
    return r;
  }],
  ["unknown outcome", () => json({ error: "registration_outcome_unknown", retry_automatically: false }, 503)],
  ["raw backend failure", () => json({ detail: marker, error: marker }, 500)],
  ["malformed denial", () => json({ error: closed.error }, 503)],
  ["unsafe retry denial", () => json({ ...closed, retry_automatically: true }, 503)],
  ["denial with unexpected private fields", () => json({ ...closed, detail: marker }, 503)],
  ["capacity code at wrong status", () => json(closed, 400)],
  ["raw HTML success", () => new Response(marker, { status: 201 })],
  ["response stream read failure", () => new Response(new ReadableStream({ start(c) { c.error(new Error(marker)); } }), { status: 201 })],
  ["null success", () => json(null)],
  ["array success", () => json([valid])],
  ["unexpected status", () => json(valid, 200)],
  ["missing node", () => json(omitted("node_id"))],
  ["malformed node", () => json({ ...valid, node_id: marker })],
  ["missing token", () => json(omitted("node_token"))],
  ["malformed token", () => json({ ...valid, node_token: "hl_node_" + marker })],
  ["unsafe status", () => json({ ...valid, status: "paused" })],
  ["unsafe permission", () => json({ ...valid, risk_permissions: ["tier0", "tier1"] })],
  ["malformed permissions", () => json({ ...valid, risk_permissions: "tier0" })],
];
for (const [name, makeResponse] of cases) {
  test(name + " fails closed without a retry or raw detail", async () => {
    await withFetch(makeResponse, async () => {
      await assert.rejects(client.registerContributorNode({}), (error) => {
        assert.equal(error.message, UNKNOWN);
        assert.ok(!String(error).includes(marker));
        assert.equal(error.cause, undefined);
        return true;
      });
    });
  });
}
for (const [name, body] of [
  ["changed prompt", { ...valid, recurring_prompt: marker }],
  ["changed token note", { ...valid, token_note: marker }],
  ["extra backend fields", { ...valid, detail: marker }],
  ["missing informational fields", omitted("recurring_prompt")],
]) {
  test(name + " preserves the token and safe local guidance", async () => {
    await withFetch(() => json(body), async () => {
      const result = await client.registerContributorNode({});
      assert.deepEqual(result, valid);
      assert.ok(!JSON.stringify(result).includes(marker));
    });
  });
}
test("existing non-register checkin still returns previous response shape", async () => {
  const result = { status: "active", task: null };
  await withFetch(() => json(result, 200), async () => {
    assert.deepEqual(await client.contributorCheckin("fictional-existing-node"), result);
  }, false);
});
test("existing non-register checkin preserves its prior error contract", async () => {
  await withFetch(() => json({ detail: "synthetic checkin detail" }, 400), async () => {
    await assert.rejects(client.contributorCheckin("fictional-existing-node"), { message: "synthetic checkin detail" });
  }, false);
});

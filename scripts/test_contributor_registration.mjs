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

async function withFetch(makeResponse, exercise, action = "register") {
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
    if (action === "register") {
      assert.equal(options.redirect, "error");
      assert.equal(options.headers["x-node-token"], undefined);
      assert.equal(JSON.parse(options.body).action, "register");
      assert.deepEqual(JSON.parse(options.body).risk_permissions, ["tier0"]);
    } else {
      assert.equal(options.redirect, "error");
      assert.equal(options.headers["x-node-token"], "fictional-existing-node");
      assert.equal(JSON.parse(options.body).action, action);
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

// Exact minimum success shape from tests/node_revocation_regression.sql and
// the HTTP statuses at the contributor-node handler's actual entrypoint.
const token = "fictional-existing-node";
const uuid = "12345678-1234-1234-1234-123456789abc";
const checkin = { node_id: uuid, status: "active", assignment: null };
const claim = { node_id: uuid, status: "active", assignment: { work_id: uuid, title:"Fictional task", instructions:"Fictional instructions", risk_tier: 0, lease_expires_at: "2026-12-27T07:00:00.123456+00:00" } };
const submit = { submission_id: uuid, status: "quarantined" };
const actions = [
  ["checkin", () => client.contributorCheckin(token), 200, checkin, "Check-in"],
  ["submit", () => client.submitContributorResult(token, {work_id: uuid, result: {fictional: true}}), 202, submit, "Submission"],
  ["pause", () => client.setContributorNodeStatus(token, "pause"), 200, {node_id:uuid,status:"paused"}, "Pause"],
  ["resume", () => client.setContributorNodeStatus(token, "resume"), 200, {node_id:uuid,status:"active"}, "Resume"],
  ["revoke", () => client.setContributorNodeStatus(token, "revoke"), 200, {node_id:uuid,status:"revoked"}, "Revocation"],
];
for (const [action, call, status, result, label] of actions) {
  const unknown = label + " was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately.";
  test(action + " keeps the existing successful receipt", async () => {
    await withFetch(() => json(result, status), async () => {
      assert.deepEqual(await call(), result);
    }, action);
  });
  for (const [name, makeResponse] of [
    ["network rejection", () => { throw new TypeError(marker); }],
    ["redirect rejection", () => { throw new TypeError("redirect:" + marker); }],
    ["redirected success", () => {
      const r = json(result, status);
      Object.defineProperty(r, "redirected", { value: true });
      return r;
    }],
    ["raw backend failure", () => json({detail: marker, error: marker}, 500)],
    ["raw validation failure", () => json({error: marker}, 400)],
    ["HTML success", () => new Response(marker, {status})],
    ["stream failure", () => new Response(new ReadableStream({start(c){ c.error(new Error(marker)); }}), {status})],
    ["null success", () => json(null, status)],
    ["array success", () => json([result], status)],
    ["empty success", () => json({}, status)],
    ["unexpected success status", () => json(result, status === 200 ? 202 : 200)],
    ["error-bearing success", () => json({...result, error: marker}, status)],
    ["detail-bearing success", () => json({...result, detail: marker}, status)],
    ["malformed receipt", () => json(action === "checkin" ? {assignment:{work_id:marker}} : action === "submit" ? {status:"quarantined", submission_id:marker} : {status: marker}, status)],
  ]) {
    test(action + " " + name + " is uncertain, does not expose raw detail or retry", async () => {
      await withFetch(makeResponse, async () => {
        await assert.rejects(call(), (error) => {
          assert.equal(error.message, unknown);
          assert.ok(!String(error).includes(marker));
          assert.equal(error.cause, undefined);
          return true;
        });
      }, action);
    });
  }
}
test("actual assigned check-in is preserved; no lease or eligibility assertion is inferred", async () => {
  await withFetch(() => json(claim, 200), async () => {
    assert.deepEqual(await client.contributorCheckin(token), claim);
  }, "checkin");
});
test("a success receipt cannot silently confirm the opposite requested status", async () => {
  await withFetch(() => json({node_id:uuid,status: "active"}, 200), async () => {
    await assert.rejects(client.setContributorNodeStatus(token, "revoke"), {message:"Revocation was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately."});
  }, "revoke");
});

test("legacy Tier-1 check-in receipt is preserved without authorizing its use", async () => {
  const legacy = {...claim, assignment: {...claim.assignment, risk_tier: 1}};
  await withFetch(() => json(legacy, 200), async () => {
    assert.deepEqual(await client.contributorCheckin(token), legacy);
  }, "checkin");
});
const without = (value, key) => Object.fromEntries(Object.entries(value).filter(([name]) => name !== key));
for (const [name, malformed] of [
  ["missing node_id", without(checkin, "node_id")],
  ["invalid node_id", {...checkin, node_id:marker}],
  ["missing work_id", {...claim, assignment:without(claim.assignment, "work_id")}],
  ["missing title", {...claim, assignment:without(claim.assignment, "title")}],
  ["missing instructions", {...claim, assignment:without(claim.assignment, "instructions")}],
  ["missing risk tier", {...claim, assignment:without(claim.assignment, "risk_tier")}],
  ["unsupported risk tier", {...claim, assignment:{...claim.assignment, risk_tier:2}}],
  ["string risk tier", {...claim, assignment:{...claim.assignment, risk_tier:"0"}}],
  ["missing lease", {...claim, assignment:without(claim.assignment, "lease_expires_at")}],
  ["invalid lease", {...claim, assignment:{...claim.assignment, lease_expires_at:marker}}],
  ["date-only lease", {...claim, assignment:{...claim.assignment, lease_expires_at:"2026-12-27"}}],
  ["zone-less lease", {...claim, assignment:{...claim.assignment, lease_expires_at:"2026-12-27T07:00:00"}}],
  ["number lease", {...claim, assignment:{...claim.assignment, lease_expires_at:1700000000}}],
]) {
  test("check-in rejects " + name + " as uncertain", async () => {
    await withFetch(() => json(malformed, 200), async () => {
      await assert.rejects(client.contributorCheckin(token), {message:"Check-in was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately."});
    }, "checkin");
  });
}
for (const [action, call, status, result, label] of actions.slice(2)) {
  for (const [name, malformed] of [["missing node_id", without(result, "node_id")], ["invalid node_id", {...result,node_id:marker}]]) {
    test(action + " rejects " + name + " as uncertain", async () => {
      await withFetch(() => json(malformed,status), async () => {
        await assert.rejects(call(), {message:label+" was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately."});
      },action);
    });
  }
}


// Only the exact pre-RPC closure receipt proves these three operations were
// not started. It is not a status, lease or invitation read.
const pilotClosed = {error:"connected_pilot_closed", retry_automatically:false};
for (const [action, call, , , label] of actions) {
  const denied = ["checkin", "submit", "resume"].includes(action);
  const expected = denied
    ? "Connected pilot is closed. "+label+" was not started. Stop; do not retry. Wait for newly authorized current scope."
    : label+" was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately.";
  const unknown = label+" was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately.";
  test(action + " exact nonredirected 403 closure receipt is " + (denied?"definitive":"uncertain"), async () => {
    await withFetch(() => json(pilotClosed,403), async () => {
      await assert.rejects(call(), {message:expected});
    }, action);
  });
  for (const [name, makeResponse] of [
    ["wrong status", () => json(pilotClosed,503)],
    ["redirected denial", () => {
      const r=json(pilotClosed,403);
      Object.defineProperty(r,"redirected",{value:true});
      return r;
    }],
    ["extra private field", () => json({...pilotClosed,detail:marker},403)],
    ["missing retry field", () => json({error:pilotClosed.error},403)],
    ["different error field", () => json({error:marker,retry_automatically:false},403)],
    ["retry allowed", () => json({...pilotClosed,retry_automatically:true},403)],
    ["retry string", () => json({...pilotClosed,retry_automatically:"false"},403)],
  ]) {
    test(action + " " + name + " stays uncertain", async () => {
      await withFetch(makeResponse, async () => {
        await assert.rejects(call(), error => {
          assert.equal(error.message,unknown);
          assert.ok(!String(error).includes(marker));
          return true;
        });
      },action);
    });
  }
}
test("registration does not confuse the connected closure 403 with the existing exact admission refusal", async () => {
  await withFetch(() => json(pilotClosed,403), async () => {
    await assert.rejects(client.registerContributorNode({}), {message:UNKNOWN});
  });
});

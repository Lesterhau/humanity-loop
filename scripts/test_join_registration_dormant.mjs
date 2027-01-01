import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { test } from "node:test";

// Dormant source-only harness. If supplied, --source-stdin accepts an exact
// checkout bundle for offline review without writing a checkout. No network,
// actual browser, registration, pilot opening, or release is involved.
const supplied = process.argv.includes("--source-stdin")
  ? JSON.parse(readFileSync(0, "utf8"))
  : null;
const page = supplied?.page ?? readFileSync(new URL("../mcp-server/app/join/page.tsx", import.meta.url), "utf8");
const adapter = supplied?.adapter ?? readFileSync(new URL("../mcp-server/lib/contributor.ts", import.meta.url), "utf8");
const risk = supplied?.risk ?? readFileSync(new URL("../mcp-server/lib/risk-permissions.ts", import.meta.url), "utf8");
const dataUrl = (value) => "data:text/javascript;base64," + Buffer.from(value).toString("base64");
const riskUrl = dataUrl(stripTypeScriptTypes(risk));
const adapterBody = stripTypeScriptTypes(adapter);
assert.equal(adapterBody.split('"./risk-permissions"').length, 2);
const { registerContributorNode } = await import(dataUrl(adapterBody.replace('"./risk-permissions"', JSON.stringify(riskUrl))));
const expectedWrapper = "// Reopening the connected pilot requires a separately approved release.\nconst CONNECTED_PILOT_OPEN = false;\n\nexport default function JoinPage() {\n  return CONNECTED_PILOT_OPEN ? <ConnectedJoinPage /> : (\n    <main className={styles.page} id=\"main\">\n      <div className={styles.hero}><div className={styles.heroInner}>\n        <p className={styles.eyebrow}>Humanity Loop</p>\n        <h1>The connected AI pilot has ended</h1>\n        <p className={styles.lede}>You can still try a public-page check. You don’t need a connector or a Humanity Loop account.</p>\n        <p><Link href=\"/try\">Try the practice task</Link></p>\n        <p><Link href=\"/start\">Other ways to help</Link></p>\n      </div></div>\n    </main>\n  );\n}\n\n";
const wrapperStart = page.indexOf("// Reopening the connected pilot");
const connectedStart = page.indexOf("function ConnectedJoinPage()", wrapperStart);
const registerStart = page.indexOf("  async function register() {", connectedStart);
const registerEnd = page.indexOf("\n  return (\n    <main", registerStart);
assert.ok(wrapperStart >= 0 && connectedStart > wrapperStart && registerStart > connectedStart && registerEnd > registerStart);
const extract = page.slice(registerStart, registerEnd);
const GATEWAY = "https://jxtcccrlnhkcjfnwlfea.supabase.co/functions/v1/contributor-node";
const STOP = "Registration was not confirmed. Stop; do not retry or create another identity, including after a refresh. Ask the pilot maintainer to reconcile the result privately.";
const privateMarker = "SYNTHETIC_PRIVATE_RESPONSE";
const receipt = {
  node_id: "12345678-1234-1234-1234-123456789abc",
  node_token: "hl_node_" + "a".repeat(42) + "A",
  status: "active",
  risk_permissions: ["tier0"],
};
// Execute the actual page handler body with mount-local stand-ins for React
// state/ref. Model deferred state updates by leaving phase/busy in the
// captured closure unchanged across calls.
function mount({ phase = "register", host = "Claude", busy = false } = {}) {
  const observed = { registrationAttempted: false, busy: false, error: "", result: null, phase };
  const registrationStarted = { current: false };
  const set = (key) => (value) => { observed[key] = value; };
  const register = new Function(
    "phase", "host", "busy", "registrationStarted", "setRegistrationAttempted",
    "setBusy", "setError", "registerContributorNode", "setResult", "setPhase",
    extract + "\nreturn register;"
  )(phase, host, busy, registrationStarted, set("registrationAttempted"),
    set("busy"), set("error"), registerContributorNode, set("result"), set("phase"));
  return { register, registrationStarted, observed };
}
async function mockNetwork(makeResponse, exercise) {
  const original = globalThis.fetch;
  const calls = [];
  globalThis.fetch = async (url, options) => {
    calls.push({ url, options });
    assert.equal(url, GATEWAY);
    return makeResponse();
  };
  try { await exercise(calls); }
  finally { globalThis.fetch = original; }
}
function assertRequest(calls) {
  assert.equal(calls.length, 1);
  const { options } = calls[0];
  assert.equal(options.method, "POST");
  assert.equal(options.redirect, "error");
  assert.equal(options.headers["x-node-token"], undefined);
  assert.deepEqual(JSON.parse(options.body), {
    host: "Claude", user_agent_label: "Claude one-time friend beta",
    capabilities: ["web"], languages: ["en"], risk_permissions: ["tier0"],
    setup_email_consent: false, action: "register",
  });
}
test("closed default wrapper is byte-exact and contains no active join component", () => {
  assert.equal(page.slice(wrapperStart, connectedStart), expectedWrapper);
  assert.match(expectedWrapper, /const CONNECTED_PILOT_OPEN = false;/);
});
test("the dormant page has no visit telemetry or optional measurement fields", () => {
  assert.doesNotMatch(page, /sessionStorage|localStorage|session_id|sessionId|crypto\.randomUUID|URLSearchParams|action:\s*"visit"|useEffect|fetch\s*\(/);
  assert.match(page, /The join page does not send optional visit measurements\./);
  assert.match(page, /import \{ registerContributorNode \} from "\.\.\/\.\.\/lib\/contributor"/);
  assert.match(page, /registrationStarted = useRef\(false\)/);
  assert.match(page, /disabled=\{busy \|\| registrationAttempted\}/);
  assert.match(page, /disabled=\{registrationAttempted\}>Go back<\/button>/);
  assert.doesNotMatch(page, /No task has been started|send the error text to the inviter/);
});
test("two synchronous clicks and later click use one actual adapter request", async () => {
  let deliver;
  const pending = new Promise((resolve) => { deliver = resolve; });
  await mockNetwork(() => pending, async (calls) => {
    const { register, registrationStarted, observed } = mount();
    const first = register();
    assert.equal(registrationStarted.current, true);
    assert.equal(observed.registrationAttempted, true);
    assert.equal(observed.busy, true);
    await register();
    assertRequest(calls);
    deliver(Response.json({ ...receipt, detail: privateMarker }, { status: 201 }));
    await first;
    await register();
    assertRequest(calls);
    assert.equal(observed.phase, "complete");
    assert.equal(observed.result.node_token, receipt.node_token);
    assert.equal(observed.result.status, "active");
    assert.deepEqual(observed.result.risk_permissions, ["tier0"]);
    assert.doesNotMatch(JSON.stringify(observed.result), new RegExp(privateMarker));
    assert.equal(observed.busy, false);
  });
});
for (const [name, makeResponse] of [
  ["transport rejection", () => { throw new Error(privateMarker); }],
  ["raw HTML 201", () => new Response(privateMarker, { status: 201 })],
  ["malformed permission", () => Response.json({ ...receipt, risk_permissions: [] }, { status: 201 })],
  ["unexpected 200", () => Response.json(receipt, { status: 200 })],
  ["typed capacity denial", () => Response.json({ error: "admission_capacity_unavailable", retry_automatically: false }, { status: 503 })],
  ["raw backend failure", () => Response.json({ detail: privateMarker }, { status: 500 })],
]) {
  test(name + " leaves no result and latches fixed private reconciliation", async () => {
    await mockNetwork(makeResponse, async (calls) => {
      const { register, registrationStarted, observed } = mount();
      await register();
      await register();
      assertRequest(calls);
      assert.equal(registrationStarted.current, true);
      assert.equal(observed.registrationAttempted, true);
      assert.equal(observed.phase, "register");
      assert.equal(observed.result, null);
      assert.equal(observed.error, STOP);
      assert.equal(observed.busy, false);
    });
  });
}
test("invalid phase, missing host or pre-existing busy state never admits a request", async () => {
  await mockNetwork(() => { throw new Error("unexpected request"); }, async (calls) => {
    for (const invalid of [{ phase: "choose" }, { host: "" }, { busy: true }]) {
      const mounted = mount(invalid);
      await mounted.register();
      assert.equal(mounted.registrationStarted.current, false);
      assert.equal(mounted.observed.registrationAttempted, false);
    }
    assert.equal(calls.length, 0);
  });
});

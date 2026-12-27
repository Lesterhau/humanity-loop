import assert from "node:assert/strict";
import { test as nodeTest } from "node:test";
const nativeDeno = globalThis.Deno;
const test = nativeDeno ? (...args) => nativeDeno.test(...args) : nodeTest;

// Load the actual entry point, without a listening socket, real environment or network.
const origin = "https://synthetic-gateway.invalid";
const rpcOrigin = "https://synthetic-rpc.invalid";
const calls = [];
const logs = [];
let handler;
let reply;
const oldFetch = globalThis.fetch;
const oldConsole = { error: console.error, warn: console.warn };
const oldDeno = globalThis.Deno;
const oldServe = nativeDeno && Object.getOwnPropertyDescriptor(nativeDeno, "serve");
const oldEnvGet = nativeDeno && Object.getOwnPropertyDescriptor(nativeDeno.env, "get");
const syntheticMarker = "SYNTHETIC_PRIVATE_RPC_FAILURE";
const stubDeno = {
  env: { get: (key) => ({ SUPABASE_URL: rpcOrigin, SUPABASE_SERVICE_ROLE_KEY: "fictional-fixture-only" })[key] },
  serve: (entry) => { handler = entry; },
};
if (nativeDeno) {
  Object.defineProperty(nativeDeno, "serve", {configurable:true,writable:true,value:stubDeno.serve});
  Object.defineProperty(nativeDeno.env, "get", {configurable:true,writable:true,value:stubDeno.env.get});
} else globalThis.Deno = stubDeno;
globalThis.fetch = async (url, opts) => {
  assert.ok(url.startsWith(rpcOrigin + "/rest/v1/rpc/"));
  const name = url.split("/").at(-1);
  calls.push(name);
  return reply(name, opts);
};
console.warn = (...args) => logs.push(args);
console.error = (...args) => logs.push(args);
await import("../supabase/functions/contributor-node/index.ts");
assert.equal(typeof handler, "function");

function mock(implementation = () => { throw Error("Unexpected fixture RPC"); }) {
  calls.length = 0;
  logs.length = 0;
  reply = implementation;
}
function json(value, status = 200) { return Response.json(value, { status }); }
function req(body, headers = {}) {
  return new Request(origin, { method: "POST", body, headers, duplex: "half" });
}
function post(body, headers) { return req(JSON.stringify(body), headers); }
function chunked(chunks) {
  return new ReadableStream({ start(controller) {
    for (const chunk of chunks) controller.enqueue(chunk);
    controller.close();
  }});
}
const encode = (s) => new TextEncoder().encode(s);
async function response(req, status, expected) {
  const res = await handler(req);
  assert.equal(res.status, status);
  assert.equal(res.headers.get("cache-control"), "no-store");
  if (expected) assert.deepEqual(await res.json(), expected);
  return res;
}
const pad = (n) => {
  const base = '{"action":"x","padding":""}';
  return base.replace('""}', '"' + "a".repeat(n - base.length) + '"}');
};
const registration = { action: "register", risk_permissions:["tier0"], session_id:"fictional-session-12345" };
const nodeId = "12345678-1234-1234-1234-123456789abc";
const unknown = { error: "registration_outcome_unknown", retry_automatically: false };
const tokenHeaders = { "x-node-token":"hl_node_fictional" };

test("declared excess rejected without RPC", async () => {
  mock(); await response(req("{}", {"content-length":"65537"}),413,{error:"payload_too_large"}); assert.deepEqual(calls,[]);
});
test("missing and understated lengths cannot bypass actual body bound", async () => {
  mock();
  for (const headers of [{}, {"content-length":"30"}, {"content-length":"invalid"}]) {
    await response(req(chunked([encode(pad(32768)),new Uint8Array(32769)]),headers),413,{error:"payload_too_large"});
  }
  assert.deepEqual(calls,[]);
});
test("exact 65536 byte JSON is parsed", async () => {
  mock(); await response(req(pad(65536),tokenHeaders),400,{error:"unknown_action"}); assert.deepEqual(calls,[]);
});
test("malformed, invalid UTF8, missing body retain invalid_json", async () => {
  mock();
  for (const r of [req("{"), req(Uint8Array.of(0xff)),new Request(origin,{method:"POST"})]) await response(r,400,{error:"invalid_json"});
  assert.deepEqual(calls,[]);
});
test("early explicit method, action, auth and work-id responses preserved", async () => {
  mock();
  await response(new Request(origin,{method:"PUT"}),405,{error:"method_not_allowed"});
  await response(post({}),400,{error:"missing_action"});
  await response(post({action:"checkin"}),401,{error:"missing_or_invalid_node_token"});
  await response(post({action:"submit"},tokenHeaders),400,{error:"missing_work_id"});
  assert.deepEqual(calls,[]);
});
test("cached and opted-in visit requests never call measurement RPC", async () => {
  mock();
  for (const body of [
    {action:"visit"},
    {action:"visit",session_id:"short"},
    {action:"visit",session_id:"fictional-session-12345",source:"legacy",measurement_consent:true},
    {action:"visit",session_id:"fictional-session-12345",source:"new",measurement_consent:false},
    {action:"visit",session_id:[],source:{private:"fictional"}},
  ]) {
    await response(post(body,{"user-agent":"fictional-browser"}),200,{tracked:false});
  }
  // Disabled measurement does not bypass the body bound.
  await response(post({action:"visit",session_id:"a".repeat(65536)}),413,{error:"payload_too_large"});
  assert.deepEqual(calls,[]);
  assert.deepEqual(logs,[]);
});
test("normal checkin, submit and status action routes preserved", async () => {
  mock(()=>json({ok:true}));
  await response(post({action:"checkin"},tokenHeaders),200,{ok:true});
  await response(post({action:"submit",work_id:"fixture"},tokenHeaders),202,{ok:true});
  for (const action of ["pause","resume","revoke"]) await response(post({action},tokenHeaders),200,{ok:true});
  assert.deepEqual(calls,["hl_node_checkin","hl_node_submit","hl_node_set_status","hl_node_set_status","hl_node_set_status"]);
});
test("non-registration upstream HTTP failure sanitized in response and logs", async () => {
  mock(()=>new Response(syntheticMarker,{ status:500 }));
  await response(post({action:"checkin"},tokenHeaders),500,{error:"request_failed"});
  assert.equal(JSON.stringify(logs).includes(syntheticMarker),false);
  assert.deepEqual(logs,[["node-gateway internal failure"]]);
});
test("non-registration thrown exception sanitized", async () => {
  mock(()=>{throw Error(syntheticMarker)});
  await response(post({action:"checkin"},tokenHeaders),500,{error:"request_failed"});
  assert.deepEqual(logs,[["node-gateway internal failure"]]);
});
test("registration gate rejection and validation status preserved", async () => {
  mock(()=>json(false));
  await response(post(registration),429,{error:"registration_rate_limited"});
  assert.deepEqual(calls,["hl_node_registration_gate"]);
  mock(()=>json(true));
  await response(post({...registration,email:"x@example.invalid"}),400,{error:"setup_email_requires_explicit_consent"});
  await response(post({...registration,email:"invalid",setup_email_consent:true}),400,{error:"invalid_email"});
  await response(post({...registration,risk_permissions:["tier1"]}),403,{error:"stage0_tier0_only"});
  assert.deepEqual(calls,Array(3).fill("hl_node_registration_gate"));
});
test("potentially committed register failures never mint token or retry", async () => {
  for(const fail of [()=>new Response(syntheticMarker,{status:500}),()=>{throw Error(syntheticMarker)},()=>new Response("not-json"),()=>json({node_id:"bad"}),()=>json(null)]) {
    mock(name=>name==="hl_node_registration_gate"?json(true):fail());
    await response(post(registration),503,unknown);
    assert.deepEqual(calls,["hl_node_registration_gate","hl_node_register"]);
    assert.equal(JSON.stringify(logs).includes(syntheticMarker),false);
  }
});
test("once-only registration token retained without optional session linkage", async () => {
  const rpcBodies = [];
  mock((name, opts)=>{
    rpcBodies.push(JSON.parse(opts.body));
    if (name==="hl_node_registration_gate") return json(true);
    if (name==="hl_node_register") return json({node_id:nodeId,status:"active",risk_permissions:["tier0"]});
    throw Error("Unexpected measurement RPC");
  });
  const res=await response(post({...registration,source:"legacy",measurement_consent:true}),201);
  const data=await res.json();
  assert.equal(data.node_id,nodeId); assert.match(data.node_token,/^hl_node_[A-Za-z0-9_-]{43}$/);
  assert.equal(data.status,"active");
  assert.deepEqual(data.risk_permissions,["tier0"]);
  const tokenHash=[...new Uint8Array(await crypto.subtle.digest("SHA-256",encode(data.node_token)))].map(b=>b.toString(16).padStart(2,"0")).join("");
  assert.equal(rpcBodies[1].p_token_hash,tokenHash);
  assert.deepEqual(calls,["hl_node_registration_gate","hl_node_register"]);
  assert.deepEqual(Object.keys(rpcBodies[1]).sort(),[
    "p_token_hash","p_capabilities","p_languages","p_host","p_user_agent_label","p_email","p_setup_email_consent","p_risk_permissions",
  ].sort());
  assert.equal(JSON.stringify(rpcBodies).includes("fictional-session-12345"),false);
  assert.equal(JSON.stringify(rpcBodies).includes("legacy"),false);
  assert.deepEqual(logs,[]);
});
test("GET aggregate contract and sanitized failure preserved", async () => {
  mock(()=>json({registered_nodes:0,submissions:1,awaiting_review:1,accepted:0,available_tasks:0,checked_at:"2026-01-01T00:00:00Z",private_fixture:true}));
  const ok = await response(new Request(origin+"?public_status=1"),200);
  const data = await ok.json(); assert.equal(data.submissions,1); assert.equal("private_fixture" in data,false);
  mock(()=>new Response(syntheticMarker,{status:500}));
  await response(new Request(origin+"?public_status=1"),503,{error:"pilot_status_unavailable"});
  assert.deepEqual(logs,[]);
});
test("CORS OPTIONS preserved and metadata identifies disabled measurement", async () => {
  mock(); await response(new Request(origin,{method:"OPTIONS"}),204);
  const res = await response(new Request(origin),200);
  const metadata = await res.json();
  assert.equal(metadata.automatic_after_opt_in,false);
  assert.match(metadata.telemetry,/^Optional visit measurement is disabled\./);
  assert.deepEqual(calls,[]);
});
test("restore fixture globals", () => {
  globalThis.fetch=oldFetch;
  if (nativeDeno) {
    Object.defineProperty(nativeDeno, "serve", oldServe);
    Object.defineProperty(nativeDeno.env, "get", oldEnvGet);
  } else if (oldDeno === undefined) delete globalThis.Deno; else globalThis.Deno=oldDeno;
  console.error=oldConsole.error; console.warn=oldConsole.warn;
});

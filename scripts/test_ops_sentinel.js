"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const s = require("./ops_sentinel");
const NOW = Date.parse("2026-10-12T15:00:00Z");
const fresh = new Date(NOW - 3600000).toISOString();
function fixture(overrides = {}) {
  const records = {};
  for (const [name, path] of s.CHECKS) {
    records[path] = path.includes("cap-daily") ?
      {runAt:fresh, findingsCount:0, findings:[]} :
      path.includes("evidence-integrity-backup") ?
        {runAt:fresh, candidateFindingsCount:0, candidateFindings:[], failuresCount:0, failures:[], coverageGapsCount:0, coverageGaps:[], status:"ok"} :
        {runAt:fresh, changesDetected:0, changes:[], failuresCount:0};
  }
  records[s.WORKER] = {schemaVersion:1,runAt:fresh,status:"worked",lastVerifiedAt:fresh};
  return (p) => {
    if (Object.prototype.hasOwnProperty.call(overrides,p)) {
      if (overrides[p] === null) throw Error("missing file");
      return overrides[p];
    }
    if (!(p in records)) throw Error("missing");
    return records[p];
  };
}
test("all fresh checks healthy",() => assert.equal(s.evaluate(NOW,fixture()).status,"healthy"));
test("missing critical receipt alarms",() => assert.equal(s.evaluate(NOW,fixture({[s.CHECKS[2][1]]:null})).status,"critical"));
test("stale CAP alarms",() => assert.equal(s.evaluate(NOW,fixture({[s.CHECKS[0][1]]:{runAt:new Date(NOW - 42*3600000).toISOString(),findingsCount:0,findings:[]}})).status,"critical"));
test("federal source failure is warning",() => assert.equal(s.evaluate(NOW,fixture({[s.CHECKS[1][1]]:{runAt:fresh,changesDetected:0,changes:[],failuresCount:1}})).status,"warning"));
test("incoherent CAP counts are critical",() => assert.equal(s.evaluate(NOW,fixture({[s.CHECKS[0][1]]:{runAt:fresh,findingsCount:2,findings:[]}})).status,"critical"));
test("future receipt is critical",() => assert.equal(s.evaluate(NOW,fixture({[s.CHECKS[0][1]]:{runAt:new Date(NOW+3600000).toISOString(),findingsCount:0,findings:[]}})).status,"critical"));
test("worker not present warns after grace",() => assert.equal(s.evaluate(NOW,fixture({[s.WORKER]:null})).status,"warning"));
test("worker not present is informational before grace",() => {
  const before = Date.parse("2026-10-10T15:00:00Z");
  assert.equal(s.heartbeatCheck(before,fixture({[s.WORKER]:null})).status,"info");
});
test("late worker heartbeat warns",() => assert.equal(s.evaluate(NOW,fixture({[s.WORKER]:{schemaVersion:1,runAt:new Date(NOW-8*3600000).toISOString(),status:"worked"}})).status,"warning"));
test("late verified action warns despite fresh heartbeat",() => assert.equal(s.evaluate(NOW,fixture({[s.WORKER]:{schemaVersion:1,runAt:fresh,status:"worked",lastVerifiedAt:new Date(NOW-31*3600000).toISOString()}})).status,"warning"));
test("alert instructions are plain language, never auto-escalation",() => {
  const r=s.evaluate(NOW,fixture({[s.CHECKS[0][1]]:null}));
  const text=s.alertBody(r);
  assert.match(text,/Do \*\*not\*\* automatically disable jobs/i);
  assert.match(text,/CAP Daily Audit/);
  assert.match(text,/sentinel:/);
});
test("stable alert fingerprint across elapsed hours",()=>{
  const a=s.evaluate(NOW,fixture({[s.WORKER]:null}));
  const b=s.evaluate(NOW+3600000,fixture({[s.WORKER]:null}));
  assert.equal(a.fingerprint,b.fingerprint);
});

test("blocked worker with fresh activity and evidence must still warn",() => {
  const blocked = {schemaVersion:1,runAt:fresh,status:"blocked",lastVerifiedAt:fresh};
  const result=s.evaluate(NOW,fixture({[s.WORKER]:blocked}));
  assert.equal(result.status,"warning");
  assert.match(result.checks.at(-1).detail,/blocked activity/i);
});
test("future-dated worker success is not valid evidence",() => {
  const falseProof={schemaVersion:1,runAt:fresh,status:"worked",lastVerifiedAt:new Date(NOW+3600000).toISOString()};
  const result=s.evaluate(NOW,fixture({[s.WORKER]:falseProof}));
  assert.equal(result.status,"warning");
  assert.match(result.checks.at(-1).detail,/Invalid hourly-worker heartbeat/i);
});
test("contradictory Federal finding counts are critical even on source failure",() => {
  const bad={runAt:fresh,changesDetected:2,changes:[],failuresCount:1};
  const result=s.evaluate(NOW,fixture({[s.CHECKS[1][1]]:bad}));
  assert.equal(result.status,"critical");
});
test("malformed CAP findings cannot hide behind a source failure",() => {
  const bad={runAt:fresh,findingsCount:0,findings:null,failuresCount:1};
  const result=s.evaluate(NOW,fixture({[s.CHECKS[0][1]]:bad}));
  assert.equal(result.status,"critical");
});

test("stale Evidence Integrity backup receipt is critical",() => {
  const p=s.CHECKS.find(x=>x[0]==="Evidence Integrity Backup")[1];
  const old={runAt:new Date(NOW-43*3600000).toISOString(),status:"ok",
    candidateFindingsCount:0,candidateFindings:[],failuresCount:0,failures:[],coverageGapsCount:0,coverageGaps:[]};
  const result=s.evaluate(NOW,fixture({[p]:old}));
  assert.equal(result.status,"critical");
});
test("Evidence Integrity partial coverage is warned, not mistaken for completed coverage",() => {
  const p=s.CHECKS.find(x=>x[0]==="Evidence Integrity Backup")[1];
  const partial={runAt:fresh,status:"partial",candidateFindingsCount:0,candidateFindings:[],
    failuresCount:1,failures:[{stage:"network"}],coverageGapsCount:0,coverageGaps:[]};
  const result=s.evaluate(NOW,fixture({[p]:partial}));
  assert.equal(result.status,"warning");
});
test("Evidence Integrity mismatched finding counts cannot pass as healthy",() => {
  const p=s.CHECKS.find(x=>x[0]==="Evidence Integrity Backup")[1];
  const malformed={runAt:fresh,status:"ok",candidateFindingsCount:7,candidateFindings:[],
    failuresCount:0,failures:[],coverageGapsCount:0,coverageGaps:[]};
  assert.equal(s.evaluate(NOW,fixture({[p]:malformed})).status,"critical");
});

test("known Europe PMC coverage gaps remain visible without a false outage",() => {
  const p=s.CHECKS.find(x=>x[0]==="Evidence Integrity Backup")[1];
  const limited={runAt:fresh,status:"limited",candidateFindingsCount:0,candidateFindings:[],
    failuresCount:0,failures:[],coverageGapsCount:2,
    coverageGaps:[{stage:"not_indexed"},{stage:"not_indexed"}]};
  const result=s.evaluate(NOW,fixture({[p]:limited}));
  assert.equal(result.status,"healthy");
  assert.match(result.checks.find(x=>x.name==="Evidence Integrity Backup").detail,/2 known index coverage gap/);
});

test("a worker warning that changes cause refreshes the open issue", () => {
  const old = new Date(NOW-7*3600000).toISOString();
  const worker = [
    null,
    {schemaVersion:1,runAt:old,status:"worked",lastVerifiedAt:old},
    {schemaVersion:1,runAt:fresh,status:"blocked"},
    {schemaVersion:1,runAt:fresh,status:"worked"},
    {schemaVersion:1,runAt:fresh,status:"worked",lastVerifiedAt:new Date(NOW-34*3600000).toISOString()},
    {schemaVersion:1,runAt:"invalid",status:"worked"}
  ];
  const snapshots = worker.map(w => s.evaluate(NOW,fixture({[s.WORKER]:w})));
  const reasons=snapshots.map(r=>r.checks.at(-1).reason);
  assert.deepEqual(reasons,["heartbeat_missing","heartbeat_stale","worker_reported_blocked","success_evidence_missing","success_evidence_stale","heartbeat_invalid"]);
  assert.ok(snapshots.every(r=>r.status==="warning"));
  assert.equal(new Set(snapshots.map(r=>r.fingerprint)).size,snapshots.length);
});

test("the same stale heartbeat does not churn the alert by aging", () => {
  const old = new Date(NOW-7*3600000).toISOString();
  const read = fixture({[s.WORKER]:{schemaVersion:1,runAt:old,status:"worked",lastVerifiedAt:old}});
  const previous=s.evaluate(NOW,read);
  const later=s.evaluate(NOW+60000,read);
  assert.equal(previous.fingerprint,later.fingerprint);
});

test("an open legacy Evidence Integrity warning refreshes once without repeat notices", () => {
  const crypto = require("node:crypto");
  const path = s.CHECKS.find(x => x[0] === "Evidence Integrity Backup")[1];
  const partial = {runAt:fresh,status:"partial",candidateFindingsCount:0,candidateFindings:[],
    failuresCount:2,failures:Array.from({length:2},()=>({stage:"network"})),
    coverageGapsCount:9,coverageGaps:Array.from({length:9},()=>({stage:"not_indexed"}))};
  const read = fixture({[path]:partial});
  const first = s.evaluate(NOW,read);
  const legacySignature = first.checks.map(x => x.reason && x.path !== path ? [x.name,x.status,x.reason] : [x.name,x.status]);
  const legacyFingerprint = crypto.createHash("sha256").update(JSON.stringify(legacySignature)).digest("hex").slice(0,12);
  const marker = fingerprint => "<!-- sentinel:" + fingerprint + " -->";
  const oldIssue = {state:"open",body:"Old wording\n" + marker(legacyFingerprint)};
  const needsRefresh = (issue, report) => report.status !== "healthy" && issue.state === "open" && !issue.body.includes(marker(report.fingerprint));
  assert.equal(first.status,"warning");
  assert.match(s.alertBody(first),/2 source failure\(s\) and 9 known index coverage gap\(s\)/);
  assert.equal(needsRefresh(oldIssue,first),true);
  oldIssue.body=s.alertBody(first);
  assert.equal(needsRefresh(oldIssue,s.evaluate(NOW+60000,read)),false);
  const differentCounts = {...partial,failuresCount:1,failures:partial.failures.slice(0,1)};
  assert.equal(needsRefresh(oldIssue,s.evaluate(NOW+60000,fixture({[path]:differentCounts}))),false);
});

test("CAP partial response and omitted findings warn without claiming source failure", () => {
  const p=s.CHECKS[0][1];
  const full={runAt:fresh,findings:[],findingsCount:0,alertsChecked:250,coverageStatus:"response_complete",
    sourceRecordsReturned:250,recordsNotInspected:0,recordsBeyondLimit:0,invalidSourceRecords:0,hasNextPage:false,
    findingsGenerated:0,findingsNotReported:0};
  const complete=s.evaluate(NOW,fixture({[p]:full}));
  assert.equal(complete.checks[0].status,"ok");
  const partial={...full,coverageStatus:"partial",sourceRecordsReturned:251,recordsNotInspected:1,recordsBeyondLimit:1};
  const first=s.evaluate(NOW,fixture({[p]:partial}));
  assert.equal(first.checks[0].status,"warning");
  assert.equal(first.checks[0].reason,"cap_partial_coverage_v1");
  assert.match(first.checks[0].detail,/1 returned record/);
  const next=s.evaluate(NOW+60000,fixture({[p]:{...partial,sourceRecordsReturned:252,recordsNotInspected:2,recordsBeyondLimit:2}}));
  assert.equal(first.fingerprint,next.fingerprint);
  const findings=s.evaluate(NOW,fixture({[p]:{...full,findingsGenerated:7,findingsNotReported:7}}));
  assert.equal(findings.checks[0].status,"warning");
  const paginated=s.evaluate(NOW,fixture({[p]:{...full,coverageStatus:"partial",hasNextPage:true}}));
  assert.equal(paginated.checks[0].status,"warning");
});
test("invalid CAP coverage and stale partial receipt fail closed", () => {
  const p=s.CHECKS[0][1];
  const r={runAt:fresh,findings:[],findingsCount:0,alertsChecked:250,coverageStatus:"partial",
    sourceRecordsReturned:251,recordsNotInspected:1,recordsBeyondLimit:1,invalidSourceRecords:0,hasNextPage:false,
    findingsGenerated:0,findingsNotReported:0};
  for(const invalid of [{sourceRecordsReturned:250},{coverageStatus:"response_complete"},{findingsNotReported:1},{hasNextPage:"yes"}])
    assert.equal(s.evaluate(NOW,fixture({[p]:{...r,...invalid}})).checks[0].status,"critical");
  assert.equal(s.evaluate(NOW,fixture({[p]:{...r,runAt:new Date(NOW-42*3600000).toISOString()}})).checks[0].status,"critical");
  assert.match(s.evaluate(NOW,fixture()).checks[0].detail,/coverage not recorded/);
});

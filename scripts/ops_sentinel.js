"use strict";
// Humanity Loop independent Ops Sentinel. No AI/provider credentials required.
const fs = require("node:fs");
const crypto = require("node:crypto");
const CHECKS = [
  ["CAP Daily Audit", "runtime/cap-daily-audit/latest.json", 40],
  ["Federal Policy Delta", "runtime/federal-policy-delta/latest-run.json", 40],
  ["Critical Guidance Delta", "runtime/critical-guidance-delta/latest-run.json", 12],
  ["Evidence Integrity Backup", "runtime/evidence-integrity-backup/latest.json", 42],
];
const WORKER = "runtime/ops/hourly-worker.json";
const GRACE_END = Date.parse("2026-10-11T09:00:00Z");
const ALERT_TITLE = "[Ops Sentinel] Humanity Loop needs maintenance attention";
const ROOT = "https://github.com/Lesterhau/humanity-loop";
function parseDate(v) {
  if (typeof v !== "string" || !(/Z$|[+-]\d\d:\d\d$/.test(v))) throw Error("missing timezone");
  const ms = Date.parse(v);
  if (!Number.isFinite(ms)) throw Error("invalid timestamp");
  return ms;
}
function readJSON(path) {
  return JSON.parse(fs.readFileSync(path, "utf8"));
}
function receiptCheck(name, path, limitHours, nowMs, read = readJSON) {
  const out = { name, path, status: "ok", detail: "" };
  try {
    const r = read(path);
    const age = (nowMs - parseDate(r.runAt)) / 3600000;
    if (age < -5 / 60) throw Error("future timestamp");
    // Contradictory totals are never downgraded by a simultaneous source failure.
    if (path.includes("cap-daily")) {
      if (!Array.isArray(r.findings) || !Number.isInteger(r.findingsCount) || r.findingsCount !== r.findings.length)
        throw Error("CAP totals disagree");
    } else if (path.includes("evidence-integrity-backup")) {
      if (!Array.isArray(r.candidateFindings) || !Number.isInteger(r.candidateFindingsCount) || r.candidateFindingsCount !== r.candidateFindings.length ||
          !Array.isArray(r.failures) || !Number.isInteger(r.failuresCount) || r.failuresCount !== r.failures.length ||
          !Array.isArray(r.coverageGaps) || !Number.isInteger(r.coverageGapsCount) || r.coverageGapsCount !== r.coverageGaps.length)
        throw Error("Evidence backup totals disagree");
    } else {
      if (!Array.isArray(r.changes) || !Number.isInteger(r.changesDetected) || r.changesDetected !== r.changes.length)
        throw Error("Change totals disagree");
      if (!Array.isArray(r.failures) || !Number.isSafeInteger(r.failuresCount) || r.failuresCount < 0 || r.failuresCount !== r.failures.length)
        throw Error("Source failure totals disagree");
    }
    if (age > limitHours) {
      out.status = "critical";
      out.detail = "No fresh receipt for " + age.toFixed(1) + " hours (limit " + limitHours + ")";
    } else if ((r.failuresCount || 0) > 0 || r.status === "failed") {
      out.status = "warning";
      if (path.includes("evidence-integrity-backup")) {
        // A stable reason refreshes legacy warning wording once, without count-based notification churn.
        out.reason = "evidence_source_failure_and_index_coverage_v1";
        out.detail = "Latest run recorded " + r.failuresCount + " source failure(s) and " + r.coverageGapsCount + " known index coverage gap(s)";
      } else {
        out.detail = "Latest run recorded " + (r.failuresCount || 0) + " source or coverage gap(s)";
      }
    } else {
      out.detail = "Receipt " + r.runAt + " (" + age.toFixed(1) + "h old)" +
        (path.includes("evidence-integrity-backup") && r.coverageGapsCount > 0 ?
          "; " + r.coverageGapsCount + " known index coverage gap(s), not API failure" : "");
    }
  } catch (e) {
    out.status = "critical";
    out.detail = "Missing/invalid saved result (" + (e.code || e.message || "unknown") + ")";
  }
  return out;
}
function heartbeatCheck(nowMs, read = readJSON) {
  const out = { name: "ChatGPT hourly worker", path: WORKER, status: "ok", reason: "fresh_self_report", detail: "" };
  let r;
  try { r = read(WORKER); } catch (_) {
    out.status = nowMs < GRACE_END ? "info" : "warning";
    out.reason = "heartbeat_missing";
    out.detail = "No verifiable heartbeat. This does not prove that the worker stopped.";
    return out;
  }
  try {
    if (r.schemaVersion !== 1 || !["worked", "no-op", "blocked"].includes(r.status)) throw Error("schema");
    const age = (nowMs - parseDate(r.runAt)) / 3600000;
    if (age < -5 / 60) throw Error("future time");
    if (age > 6) {
      out.status = "warning";
      out.reason = "heartbeat_stale";
      out.detail = "Last reported activity " + age.toFixed(1) + "h ago; cannot verify current worker health.";
    } else {
      out.detail = "Heartbeat " + age.toFixed(1) + "h ago; does not independently prove productivity.";
    }
    if (r.lastVerifiedAt) {
      const verifiedAge = nowMs - parseDate(r.lastVerifiedAt);
      if (verifiedAge < -5 * 60000) throw Error("future success time");
      if (verifiedAge > 30 * 3600000 && out.status === "ok") {
        out.status = "warning";
        out.reason = "success_evidence_stale";
        out.detail = "No independently confirmed action reported by worker in over 30h.";
      }
    }
    if (!r.lastVerifiedAt && nowMs > GRACE_END + 86400000 && out.status === "ok") {
      out.status = "warning";
      out.reason = "success_evidence_missing";
      out.detail = "Worker reports activity but has supplied no independent success evidence.";
    }
    if (r.status === "blocked" && age <= 6) {
      out.status = "warning";
      out.reason = "worker_reported_blocked";
      out.detail = "Worker explicitly reported blocked activity; inspect underlying failure.";
    }
  } catch (e) {
    out.status = "warning"; out.reason = "heartbeat_invalid"; out.detail = "Invalid hourly-worker heartbeat; activity not verified.";
  }
  return out;
}
function evaluate(nowMs = Date.now(), read = readJSON) {
  const checks = CHECKS.map(v => receiptCheck(v[0], v[1], v[2], nowMs, read));
  checks.push(heartbeatCheck(nowMs, read));
  const status = checks.some(x => x.status === "critical") ? "critical" :
    checks.some(x => x.status === "warning") ? "warning" : "healthy";
  // An actionable worker-state change should refresh the alert even at the same severity.
  // Do not include elapsed hours or timestamps; an unchanged state must not churn.
  const signature = checks.map(x => x.reason ? [x.name, x.status, x.reason] : [x.name, x.status]);
  const fingerprint = crypto.createHash("sha256").update(JSON.stringify(signature)).digest("hex").slice(0, 12);
  return {
    schemaVersion: 1, runAt: new Date(nowMs).toISOString(), status, fingerprint, checks,
    limitation: "Checks saved GitHub detector results and a worker self-report. Does NOT verify AppDeploy Foundry model execution.",
  };
}
// The caller must supply a fresh workspace materialized from independently
// pinned and verified receipt heads. This function does not attest those heads.
// Preserve the separate canonical worker self-report; never fall back to
// canonical copies of any migrated detector receipt.
function evaluateVerified(nowMs, canonicalRoot, verifiedRoot) {
  const path = require("node:path");
  const roots = [canonicalRoot, verifiedRoot].map(p => fs.realpathSync(p));
  if (roots[0] === roots[1]) throw Error("separate_verified_workspace_required");
  const migrated = new Set(CHECKS.map(v => v[1]));
  return evaluate(nowMs, name => {
    if (name !== WORKER && !migrated.has(name)) throw Error("unexpected_receipt_path");
    const root = name === WORKER ? roots[0] : roots[1];
    const file = path.join(root, name);
    const real = fs.realpathSync(file);
    if (real !== file || !fs.statSync(real).isFile()) throw Error("unsafe_receipt_path");
    return readJSON(real);
  });
}
function alertBody(r, receiptUrl = ROOT + "/blob/main/runtime/ops-sentinel/latest.json") {
  const broken = r.checks.filter(c => ["critical", "warning"].includes(c.status));
  const lines = [
    "## Something needs attention", "",
    "The independent checker found a late, missing, or inconsistent record. This does NOT prove the entire system stopped.", "",
    "## Specifically", "",
    ...broken.map(c => "- **" + c.name + "**: " + c.detail + " (" + c.path + ")"),
    "", "## What to do (no coding required)", "",
    "1. Open [GitHub Actions](" + ROOT + "/actions) and look for any red X beside the CAP, Federal, Critical, or Ops Sentinel runs.",
    "2. Open [the latest saved watchdog report](" + receiptUrl + ").",
    "3. If a worker heartbeat is missing, check the ChatGPT hourly worker's recent task runs. Do not assume it is dead from this warning alone.",
    "4. Ask a maintainer to examine the named failure and verify any repair before closing this issue.",
    "5. Do **not** automatically disable jobs, send emails, spend money, restart Foundry, or create a second worker.", "",
    "**Checked:** " + r.runAt, "",
    "**Coverage limit:** " + r.limitation, "",
    "<!-- sentinel:" + r.fingerprint + " -->",
  ];
  return lines.join("\n");
}
function persistReport(r, path = "runtime/ops-sentinel/latest.json", {force = false} = {}) {
  let old;
  try { old = readJSON(path); } catch (_) { /* first run */ }
  // An unreadable or incomplete old receipt is not evidence of a completed check.
  // Never let a malformed prior file block the other steps of this watchdog job.
  const oldTime = typeof old?.runAt === "string" ? Date.parse(old.runAt) : NaN;
  if (!force && old?.schemaVersion === 1 && Number.isFinite(oldTime) &&
      old.runAt === new Date(oldTime).toISOString() && oldTime <= Date.parse(r.runAt) &&
      old.runAt.slice(0, 10) === r.runAt.slice(0, 10) &&
      old.fingerprint === r.fingerprint && old.status === r.status &&
      Array.isArray(old.checks) && old.checks.length === r.checks.length &&
      old.checks.every((c, i) => c?.name === r.checks[i].name &&
        c?.status === r.checks[i].status && c?.path === r.checks[i].path &&
        c?.reason === r.checks[i].reason && typeof c?.detail === "string")) return false;
  fs.mkdirSync(require("node:path").dirname(path), {recursive:true});
  fs.writeFileSync(path, JSON.stringify(r, null, 2) + "\n");
  return true;
}
module.exports = {CHECKS, WORKER, GRACE_END, ALERT_TITLE, receiptCheck, heartbeatCheck, evaluate, evaluateVerified, alertBody, persistReport};

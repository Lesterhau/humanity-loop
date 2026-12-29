// Offline receipt structure only. Source evidence and approval require separate review.
const pin = /^[a-f0-9]{64}$/;
const utc = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/;
const fields = [
  'launchedAt','approvedAt','manualAt','appClosedAt','runStartedAt','scheduledToolAt','runCompletedAt','appReopenedAt','cleanedAt',
  'expectedDigest','manualDigest','scheduledDigest','nativeToolEvent',
  'remoteRun','noOtherTools','scheduledOccurrences','scheduleMode','secondDueAt','extraChargeCents',
  'scheduleRemoved','connectorRemoved','workerAbsent','grantRevoked'
];
const timestamp = value => typeof value === 'string' && utc.test(value)
  && Number.isFinite(Date.parse(value)) && new Date(value).toISOString() === value ? Date.parse(value) : NaN;
// artifactExpiresAt must come from the pinned staged artifact, not a participant receipt.
export function validate(r, artifactExpiresAt) {
  if (!r || typeof r !== 'object' || Array.isArray(r) || Object.keys(r).length !== fields.length ||
      fields.some(k => !Object.hasOwn(r,k))) return 'invalid_receipt_shape';
  if (r.nativeToolEvent !== 'get_protocol' || r.remoteRun !== true || r.noOtherTools !== true ||
      r.scheduledOccurrences !== 1) return 'native_tool_event_missing_or_not_one_shot';
  if (typeof r.expectedDigest !== 'string' || !pin.test(r.expectedDigest) ||
      r.manualDigest !== r.expectedDigest || r.scheduledDigest !== r.expectedDigest) return 'public_result_mismatch';
  const [launch, approved, manual, closed, start, scheduled, complete, clean] =
    [r.launchedAt,r.approvedAt,r.manualAt,r.appClosedAt,r.runStartedAt,r.scheduledToolAt,r.runCompletedAt,r.cleanedAt].map(timestamp);
  const cutoff = timestamp(artifactExpiresAt);
  if (!Number.isFinite(cutoff)) return 'artifact_expiry_unverified';
  if (![launch,approved,manual,closed,start,scheduled,complete,clean].every(Number.isFinite) ||
      !(launch <= manual && manual <= closed && approved < start && closed < start &&
        start <= scheduled && scheduled <= complete && complete < clean &&
        clean < Math.min(cutoff, launch + 10800000))) return 'invalid_time_order_or_cutoff';
  const reopened = timestamp(r.appReopenedAt);
  if (r.appReopenedAt !== null && (!Number.isFinite(reopened) || reopened <= complete))
    return 'app_closed_window_unverified';
  const second = timestamp(r.secondDueAt);
  if (r.scheduleMode === 'once' ? r.secondDueAt !== null :
      r.scheduleMode !== 'recurring' || !Number.isFinite(second) || clean >= second)
    return 'one_run_limit_unverified';
  if (r.extraChargeCents !== 0) return 'extra_cost_unverified_or_nonzero';
  if (![r.scheduleRemoved,r.connectorRemoved,r.workerAbsent,r.grantRevoked].every(x => x === true))
    return 'cleanup_unverified';
  return 'structure_valid_review_source_evidence';
}

// Raw input must not contain contradictory duplicate member names: JSON.parse
// silently keeps the last value, hiding earlier observations from review.
export function parseNativeReceiptJson(text) {
  const parsed = JSON.parse(text);
  const tokens = [...text.matchAll(/"(?:\\.|[^"\\])*"|[{}\[\]:,]/gs)].map(m => m[0]);
  const stack = [];
  for (let i = 0; i < tokens.length; i++) {
    const token = tokens[i];
    if (token === "{") stack.push(new Set());
    else if (token === "[") stack.push(null);
    else if (token === "}" || token === "]") stack.pop();
    else if (token.startsWith('"') && tokens[i + 1] === ":") {
      const keys = stack[stack.length - 1];
      const key = JSON.parse(token);
      if (!keys || keys.has(key)) throw Error('duplicate_json_property');
      keys.add(key);
    }
  }
  return parsed;
}

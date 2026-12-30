import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { parseNativeReceiptJson } from './native_connector_receipt.mjs';

const HOUR = 3600000;
const MIN = 60000;
function time(value, name) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(value)) {
    throw new Error(name + ' must be an explicit UTC time (YYYY-MM-DDTHH:mm:ssZ)');
  }
  const t = Date.parse(value);
  if (!Number.isFinite(t) || new Date(t).toISOString().replace('.000Z','Z') !== value) {
    throw new Error(name + ' is not a valid time');
  }
  return t;
}
// The pin file must be independently sourced from the staged artifact, not the proposal.
function pinnedExpiry(pins) {
  if (!pins || typeof pins !== 'object' || Array.isArray(pins) ||
      Object.keys(pins).length !== 2 || typeof pins.expectedDigest !== 'string' ||
      !/^[a-f0-9]{64}$/.test(pins.expectedDigest) || typeof pins.artifactExpiresAt !== 'string' ||
      !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(pins.artifactExpiresAt)) {
    throw new Error('Missing or invalid independent artifact pins');
  }
  const expiry = Date.parse(pins.artifactExpiresAt);
  if (!Number.isFinite(expiry) || new Date(expiry).toISOString() !== pins.artifactExpiresAt) {
    throw new Error('Invalid pinned artifact expiry');
  }
  return expiry;
}
// Confirm the observed policy for the temporary get_protocol tool only.
// Unknown or interactive approval is a hold; this does not change any tool permission.
export function checkWindow(p, pins, now = Date.now()) {
  const artifactExpiry = pinnedExpiry(pins);
  if (!p || typeof p !== 'object' || Array.isArray(p)) throw new Error('Missing operator observations');
  for (const name of ['includedCapacityConfirmed','usageCreditsOff','remoteConnectorOnly','isolatedToolNoInteractiveApprovalConfirmed','deleteControlSeen','operatorAvailableThroughCleanup']) {
    if (p[name] !== true) throw new Error('Not confirmed: ' + name);
  }
  const usage = time(p.usageCheckedAt, 'usageCheckedAt');
  const provision = time(p.earliestProvisionAt, 'earliestProvisionAt');
  const due = time(p.proposedFirstDueAt, 'proposedFirstDueAt');
  const cleanup = time(p.plannedCleanupCompleteBy, 'plannedCleanupCompleteBy');
  if (usage > now || now - usage > 15*MIN) throw new Error('Usage observation must be current (within 15 minutes)');
  if (provision < now || provision - usage > 15*MIN) throw new Error('Recheck usage before the proposed provisioning time');
  const expiry = provision + 3*HOUR;
  if (due < provision + 10*MIN) throw new Error('Leave at least 10 minutes for setup and app closure');
  if (cleanup < due + 15*MIN) throw new Error('Leave at least 15 minutes for run completion and removal');
  const second = p.nextMode === 'recurring' ? time(p.proposedSecondDueAt, 'proposedSecondDueAt') : null;
  if (second === null && (p.nextMode !== 'native_once' || p.nativeOnceSeen !== true || p.proposedSecondDueAt !== null)) {
    throw new Error('Need a verified native once option or the explicit second due time');
  }
  const deadline = Math.min(second ?? Infinity, expiry, artifactExpiry);
  if (cleanup > deadline - 5*MIN) throw new Error('Cleanup must finish at least five minutes before the earlier cutoff');
  const iso = x => new Date(x).toISOString();
  return {
    decision: 'proposed_times_only', firstDueUtc: iso(due), cleanupByUtc: iso(cleanup),
    hardStopUtc: iso(deadline), firstDueCentral: new Intl.DateTimeFormat('en-US', {
      timeZone: 'America/Chicago', dateStyle: 'medium', timeStyle: 'long'
    }).format(due),
    next: 'Verify the exact saved trigger times, close the app before the first run, and remove the task, connector and endpoint before the hard stop. This check does not create or authorize anything.'
  };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 4) throw Error('Use: node cowork-window.mjs observed-proposal.json independent-artifact-pins.json');
    console.log(JSON.stringify(checkWindow(parseNativeReceiptJson(readFileSync(process.argv[2], 'utf8')), parseNativeReceiptJson(readFileSync(process.argv[3], 'utf8'))),null,2));
  } catch (e) {
    console.error('HOLD: '+e.message);
    process.exitCode=2;
  }
}

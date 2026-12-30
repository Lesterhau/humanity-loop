import test from 'node:test';
import assert from 'node:assert/strict';
import {checkWindow as fixed} from './cowork-window.mjs';
const now=Date.parse('2026-12-13T15:50:00Z');
const p={includedCapacityConfirmed:true,usageCreditsOff:true,remoteConnectorOnly:true,isolatedToolNoInteractiveApprovalConfirmed:true,deleteControlSeen:true,operatorAvailableThroughCleanup:true,usageCheckedAt:'2026-12-13T15:49:00Z',earliestProvisionAt:'2026-12-13T15:55:00Z',proposedFirstDueAt:'2026-12-13T16:15:00Z',plannedCleanupCompleteBy:'2026-12-13T16:40:00Z',nextMode:'native_once',nativeOnceSeen:true,proposedSecondDueAt:null};
const pin = artifactExpiresAt=>({expectedDigest:'a'.repeat(64),artifactExpiresAt});
const call=(proposal=p,expiry='2026-12-13T18:00:00.000Z')=>fixed(proposal,pin(expiry),now);
test('fixed denies delayed provisioning beyond pinned expiry',()=>assert.throws(()=>call(p,'2026-12-13T16:30:00.000Z'),/five minutes/));
test('exact five minute margin accepted',()=>assert.equal(call(p,'2026-12-13T16:45:00.000Z').hardStopUtc,'2026-12-13T16:45:00.000Z'));
test('one millisecond short of margin denied',()=>assert.throws(()=>call(p,'2026-12-13T16:44:59.999Z'),/five minutes/));
test('later pin cannot extend operational window',()=>assert.equal(call(p,'2026-12-13T20:00:00.000Z').hardStopUtc,'2026-12-13T18:55:00.000Z'));
test('second occurrence is earliest hard stop',()=>assert.equal(call({...p,nextMode:'recurring',proposedSecondDueAt:'2026-12-13T16:50:00Z'}).hardStopUtc,'2026-12-13T16:50:00.000Z'));
test('second occurrence too early denied',()=>assert.throws(()=>call({...p,nextMode:'recurring',proposedSecondDueAt:'2026-12-13T16:44:00Z'}),/five minutes/));
test('no separate pin cannot pass',()=>assert.throws(()=>fixed({...p,artifactExpiresAt:'2026-12-13T18:00:00.000Z'},undefined,now),/independent artifact pins/));
test('noncanonical and impossible cutoff denied',()=>{for(const t of ['2026-12-13T18:00:00Z','2026-02-30T18:00:00.000Z',null])assert.throws(()=>call(p,t),/artifact/)});
test('stale usage remains blocked',()=>assert.throws(()=>call({...p,usageCheckedAt:'2026-12-13T15:00:00Z'}),/current/));
test('missing cleanup control remains blocked',()=>assert.throws(()=>call({...p,deleteControlSeen:false}),/Not confirmed/));
test('unknown recurrence remains blocked',()=>assert.throws(()=>call({...p,nextMode:'unknown'}),/verified native once/));

test('interactive, unknown and truthy connector approval do not pass preflight',()=>{
  const missing={...p}; delete missing.isolatedToolNoInteractiveApprovalConfirmed;
  for(const proposal of [missing,{...p,isolatedToolNoInteractiveApprovalConfirmed:false},{...p,isolatedToolNoInteractiveApprovalConfirmed:'true'}]) {
    assert.throws(()=>call(proposal),/Not confirmed: isolatedToolNoInteractiveApprovalConfirmed/);
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {validate as validatePinned, parseNativeReceiptJson} from './native_connector_receipt.mjs';
const validate = receipt => validatePinned(receipt, '2026-12-11T05:00:00.000Z');
const at = minute => `2026-12-11T02:${String(minute).padStart(2,'0')}:00.000Z`;
const d = 'a'.repeat(64);
const sample = {launchedAt:at(0),approvedAt:at(2),manualAt:at(5),appClosedAt:at(8),
  runStartedAt:at(12),scheduledToolAt:at(14),runCompletedAt:at(15),appReopenedAt:null,cleanedAt:at(18),expectedDigest:d,manualDigest:d,scheduledDigest:d,
  nativeToolEvent:'get_protocol',remoteRun:true,noOtherTools:true,scheduledOccurrences:1,
  scheduleMode:'once',secondDueAt:null,extraChargeCents:0,scheduleRemoved:true,connectorRemoved:true,workerAbsent:true,grantRevoked:true};
test('structurally complete synthetic sample still requires evidence review',()=>assert.equal(validate(sample),'structure_valid_review_source_evidence'));
for (const [label, patch, outcome] of [
  ['delivery timestamp alone',{nativeToolEvent:null},'native_tool_event_missing_or_not_one_shot'],
  ['local task',{remoteRun:false},'native_tool_event_missing_or_not_one_shot'],
  ['repeated run',{scheduledOccurrences:2},'native_tool_event_missing_or_not_one_shot'],
  ['fallback tool',{noOtherTools:false},'native_tool_event_missing_or_not_one_shot'],
  ['wrong result',{scheduledDigest:'b'.repeat(64)},'public_result_mismatch'],
  ['task started before app closed, even if tool called later',{runStartedAt:at(7)},'invalid_time_order_or_cutoff'],
  ['tool timestamp predates run',{scheduledToolAt:at(11)},'invalid_time_order_or_cutoff'],
  ['approval comes after run starts but before tool',{approvedAt:at(13)},'invalid_time_order_or_cutoff'],
  ['app reopened during run',{appReopenedAt:at(13)},'app_closed_window_unverified'],
  ['app reopened at completion boundary',{appReopenedAt:at(15)},'app_closed_window_unverified'],
  ['run completes after cleanup',{runCompletedAt:at(19)},'invalid_time_order_or_cutoff'],
  ['approval after invocation',{approvedAt:at(15)},'invalid_time_order_or_cutoff'],
  ['impossible date',{approvedAt:'2026-02-30T02:02:00.000Z'},'invalid_time_order_or_cutoff'],
  ['late cleanup',{cleanedAt:'2026-12-11T05:00:01.000Z'},'invalid_time_order_or_cutoff'],
  ['unknown next run',{scheduleMode:'recurring'},'one_run_limit_unverified'],
  ['cleanup coincides with second run',{scheduleMode:'recurring',secondDueAt:at(18)},'one_run_limit_unverified'],
  ['unknown schedule mode',{scheduleMode:null},'one_run_limit_unverified'],
  ['unknown cost',{extraChargeCents:null},'extra_cost_unverified_or_nonzero'],
  ['charge',{extraChargeCents:1},'extra_cost_unverified_or_nonzero'],
  ['remaining Worker',{workerAbsent:false},'cleanup_unverified'],
  ['unallowed free-form field',{privateNote:'synthetic'},'invalid_receipt_shape']
]) test(label,()=>assert.equal(validate({...sample,...patch}),outcome));

test('recurring test is structurally complete only before the next due time',()=>assert.equal(validate({...sample,scheduleMode:'recurring',secondDueAt:at(20)}),'structure_valid_review_source_evidence'));

test('can reopen after actual completion',()=>assert.equal(validate({...sample,appReopenedAt:at(16)}),'structure_valid_review_source_evidence'));

test('missing or malformed pinned Worker expiry cannot pass',()=>{
  for (const expiry of [undefined, null, '2026-02-30T02:17:00.000Z'])
    assert.equal(validatePinned(sample,expiry),'artifact_expiry_unverified');
});
test('delayed launch cannot extend the Worker deadline',()=>{
  assert.equal(validatePinned(sample,at(17)),'invalid_time_order_or_cutoff');
});
test('cleanup on the pinned cutoff is too late',()=>{
  assert.equal(validatePinned(sample,at(18)),'invalid_time_order_or_cutoff');
});
test('strictly earlier cleanup passes with an earlier pinned cutoff',()=>{
  assert.equal(validatePinned(sample,at(19)),'structure_valid_review_source_evidence');
});
test('a later artifact expiry cannot extend the launch-relative limit',()=>{
  const clean='2026-12-11T05:00:00.000Z';
  assert.equal(validatePinned({...sample,cleanedAt:clean},'2026-12-11T05:05:00.000Z'),'invalid_time_order_or_cutoff');
});

test('raw contradictory cleanup, approval and artifact pin properties cannot disappear',()=>{
  const text=JSON.stringify(sample);
  for(const raw of [
    text.replace('"workerAbsent":true','"workerAbsent":false,"workerAbsent":true'),
    text.replace('"extraChargeCents":0','"extraChargeCents":999,"extraChargeCents":0'),
    text.replace('"scheduleRemoved":true','"scheduleRemov\\u0065d":false,"scheduleRemoved":true'),
    '{"expectedDigest":"'+d+'","expectedDigest":"'+d+'","artifactExpiresAt":"2026-12-11T05:00:00.000Z"}',
    '{"usageCreditsOff":false,"usageCreditsOff":true}'
  ]) assert.throws(()=>parseNativeReceiptJson(raw),/duplicate_json_property/);
  assert.equal(validate(parseNativeReceiptJson(text)),'structure_valid_review_source_evidence');
});

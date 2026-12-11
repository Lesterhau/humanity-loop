import test from 'node:test';
import assert from 'node:assert/strict';
import {validate} from './native_connector_receipt.mjs';
const at = minute => `2026-12-11T02:${String(minute).padStart(2,'0')}:00.000Z`;
const d = 'a'.repeat(64);
const sample = {launchedAt:at(0),approvedAt:at(2),manualAt:at(5),appClosedAt:at(8),
  scheduledToolAt:at(14),cleanedAt:at(18),expectedDigest:d,manualDigest:d,scheduledDigest:d,
  nativeToolEvent:'get_protocol',remoteRun:true,noOtherTools:true,scheduledOccurrences:1,
  scheduleMode:'once',secondDueAt:null,extraChargeCents:0,scheduleRemoved:true,connectorRemoved:true,workerAbsent:true,grantRevoked:true};
test('structurally complete synthetic sample still requires evidence review',()=>assert.equal(validate(sample),'structure_valid_review_source_evidence'));
for (const [label, patch, outcome] of [
  ['delivery timestamp alone',{nativeToolEvent:null},'native_tool_event_missing_or_not_one_shot'],
  ['local task',{remoteRun:false},'native_tool_event_missing_or_not_one_shot'],
  ['repeated run',{scheduledOccurrences:2},'native_tool_event_missing_or_not_one_shot'],
  ['fallback tool',{noOtherTools:false},'native_tool_event_missing_or_not_one_shot'],
  ['wrong result',{scheduledDigest:'b'.repeat(64)},'public_result_mismatch'],
  ['task started before app closed',{scheduledToolAt:at(7)},'invalid_time_order_or_cutoff'],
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

import assert from 'node:assert/strict';
import {closureDisposition as c} from './privacy_closure_review.mjs';
const inventory={independentlyReviewed:true, requestAt:'2026-12-11T00:00:00.000Z',scopes:[
 {id:'sandbox-primary',category:'primary'},{id:'sandbox-inbox',category:'inbox'},
 {id:'sandbox-backup-a',category:'backup'},{id:'sandbox-backup-b',category:'backup'},
 {id:'sandbox-provider',category:'service_provider'}
]};
const evidence=inventory.scopes.map(s=>({scopeId:s.id, observedAt:'2026-12-11T01:00:00.000Z', state:'erased',
 proofDigest:'a'.repeat(64),evidenceReviewed:true}));
const valid={authorityReviewed:true,evidence};
const run=(i,r)=>c(i,r,'2026-12-11T03:00:00.000Z');
const changed=(i,patch)=>evidence.map((x,j)=>i===j?{...x,...patch}:x);
assert.equal(run(inventory, valid),'structurally_complete_for_human_review');
assert.equal(run(inventory,{...valid,evidence:changed(1,{state:'verified_noncollection'})}),'structurally_complete_for_human_review');
for(const r of [
 {...valid,authorityReviewed:false},
 {...valid,evidence:evidence.filter(x=>x.scopeId!=='sandbox-backup-b')},
 {...valid,evidence:changed(3,{state:'retained'})},
 {...valid,evidence:changed(0,{state:'revoked'})},
 {...valid,evidence:changed(3,{scopeId:'sandbox-backup-a'})},
 {...valid,evidence:changed(0,{observedAt:inventory.requestAt})},
 {...valid,evidence:changed(0,{observedAt:'2026-12-11T03:01:00.000Z'})},
 {...valid,evidence:changed(0,{evidenceReviewed:false})},
 {...valid,evidence:changed(0,{privateNote:'fictional'})},
]) assert.equal(run(inventory,r),'deletion_unverified');
assert.equal(run({...inventory,independentlyReviewed:false},valid),'deletion_unverified');
console.log('12 fictional closure cases passed, including a second retained backup.');

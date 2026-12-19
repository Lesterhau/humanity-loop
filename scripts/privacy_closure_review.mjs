// Offline structural review only. Never reads evidence contents or deletes records.
const cats = new Set(['primary','inbox','backup','service_provider']);
const fieldset = (o,names) => o && typeof o==='object' && !Array.isArray(o)
 && Object.keys(o).length===names.length && names.every(k=>Object.hasOwn(o,k));
const time = s => typeof s==='string' && Number.isFinite(Date.parse(s))
 && new Date(s).toISOString()===s ? Date.parse(s) : NaN;
const id = /^[a-z][a-z0-9_-]{0,47}$/;
const digest = /^[a-f0-9]{64}$/;
const stop='deletion_unverified';

export function closureDisposition(inventory, receipt, now=new Date().toISOString()){
 if(!fieldset(inventory,['independentlyReviewed','requestAt','scopes']) || inventory.independentlyReviewed!==true ||
    !fieldset(receipt,['authorityReviewed','evidence']) || receipt.authorityReviewed!==true ||
    !Array.isArray(inventory.scopes) || inventory.scopes.length>80 || !Array.isArray(receipt.evidence) ||
    receipt.evidence.length!==inventory.scopes.length) return stop;
 const requested=time(inventory.requestAt), cutoff=time(now);
 if(!(requested<cutoff))return stop;
 const scopes=new Map(), groups=new Set();
 for(const scope of inventory.scopes){
   if(!fieldset(scope,['id','category'])||typeof scope.id!=='string'||!id.test(scope.id)||
      scopes.has(scope.id)||!cats.has(scope.category))return stop;
   scopes.set(scope.id,scope.category);groups.add(scope.category);
 }
 if(groups.size!==cats.size)return stop;
 const seen=new Set();
 for(const row of receipt.evidence){
   if(!fieldset(row,['scopeId','observedAt','state','proofDigest','evidenceReviewed']) ||
      !scopes.has(row.scopeId)||seen.has(row.scopeId)||row.evidenceReviewed!==true||
      typeof row.proofDigest!=='string'||!digest.test(row.proofDigest)||
      !['erased','verified_noncollection'].includes(row.state))return stop;
   const observed=time(row.observedAt);
   if(!(requested < observed && observed <= cutoff))return stop;
   seen.add(row.scopeId);
 }
 return 'structurally_complete_for_human_review';
}

'use strict';
// Future protected Sentinel producer bridge. No direct CLI or network default.
// Only invoke with independently verified/hydrated workspace and explicit
// authorized adapters. No issue mutation, remote promotion, or schedule.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const sentinel=require('./ops_sentinel'),reciprocal=require('./reciprocal_audit'),intake=require('./intake_snapshot');
const OUTPUTS=['runtime/ops-sentinel/latest.json','runtime/reciprocal-audit/latest.json','runtime/intake/latest.json'];
const START='.hl-sentinel-started',COMPLETE='.hl-sentinel-completed.json';
function file(root,name,optional=false){
  let p=root;
  for(const part of name.split('/')){
    p=path.join(p,part);
    if(!fs.existsSync(p)){
      // A dangling symlink must not become an optional absent input.
      try{if(fs.lstatSync(p).isSymbolicLink())throw Error('unsafe_workspace_path');}
      catch(e){if(e.code!=='ENOENT')throw e;}
      if(optional) return null;
      throw Error('missing_workspace_file');
    }
    if(fs.lstatSync(p).isSymbolicLink())throw Error('unsafe_workspace_path');
  }
  if(!fs.statSync(p).isFile())throw Error('unsafe_workspace_file');
  return p;
}
async function prepareOutputs({workspace,now,verifySource,fetchImpl,token='',trigger='local',runUrl=null,persistFreshWatchdog=false}={}){
  // The future caller supplies one instant and both adapters. Tests must
  // never fall through to live defaults of the underlying producers. token
  // is an optional read-only intake credential, never a promotion credential.
  if(!Number.isSafeInteger(now)||now<0||typeof verifySource!=='function'||typeof fetchImpl!=='function'||
     !['schedule','workflow_dispatch','local'].includes(trigger)||typeof token!=='string'||typeof persistFreshWatchdog!=='boolean'||
     !(runUrl===null||(typeof runUrl==='string'&&/^https:\/\/github\.com\/Lesterhau\/humanity-loop\/actions\/runs\/\d+$/.test(runUrl))))
    throw Error('explicit_sentinel_producer_inputs_required');
  const base=path.resolve(workspace);
  if(fs.realpathSync(base)!==base||!fs.statSync(base).isDirectory())throw Error('unsafe_workspace_root');
  const manifestRaw=fs.readFileSync(file(base,'.hl-sentinel-reader.json'));
  const manifest=JSON.parse(manifestRaw);
  const lanes=['cap','critical','federal','evidence','sentinel'];
  if(manifest.schemaVersion!==2||manifest.detector_files!==4||Object.keys(manifest.lanes||{}).length!==5||
     !lanes.every(w=>/^[a-f0-9]{40}$/.test(manifest.lanes[w]?.anchor)&&/^[a-f0-9]{40}$/.test(manifest.lanes[w]?.head))||
     !/^[a-f0-9]{40}$/.test(manifest.canonical))throw Error('invalid_verified_reader_manifest');
  const roots=['canonical','verified','sentinel'].map(n=>{
    const p=path.join(base,n);
    if(fs.realpathSync(p)!==p||!fs.statSync(p).isDirectory())throw Error('unsafe_workspace_root');
    return p;
  });
  const [canonical,verified,writer]=roots;
  if(fs.existsSync(path.join(writer,START)))throw Object.assign(Error('EEXIST sentinel_producers_already_attempted'),{code:'EEXIST'});
  const expectedNames={
    canonical:['runtime/ops/hourly-worker.json','AUTOMATION-PROMPT.md','PROJECT-STATE.md','GOVERNANCE.md','.github/workflows/ops-sentinel.yml','SCOUT-MESH.md'],
    verified:['runtime/cap-daily-audit/latest.json','runtime/critical-guidance-delta/latest-run.json','runtime/federal-policy-delta/latest-run.json','runtime/evidence-integrity-backup/latest.json'],
    sentinel:OUTPUTS
  };
  const groups=['canonical','verified','sentinel'];
  if(!manifest.input_sha256||Object.keys(manifest.input_sha256).length!==groups.length)
    throw Error('invalid_input_manifest');
  for(const [i,group] of groups.entries()){
    const pins=manifest.input_sha256[group];
    if(!pins||Object.keys(pins).length!==expectedNames[group].length||
       !expectedNames[group].every(n=>Object.hasOwn(pins,n)))throw Error('invalid_input_manifest');
    for(const [name,digest] of Object.entries(pins)){
      const optional=(group==='canonical'&&name===expectedNames.canonical[0])||(group==='sentinel'&&name===OUTPUTS[2]);
      const p=file(roots[i],name,optional);
      if(digest===null&&optional&&p===null)continue;
      if(typeof digest!=='string'||!p||!/^[a-f0-9]{64}$/.test(digest)||
         crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')!==digest)
        throw Error('sentinel_input_changed');
    }
  }
  const watchdogFile=file(writer,OUTPUTS[0]);
  file(writer,OUTPUTS[1]);
  const oldIntake=file(writer,OUTPUTS[2],true);
  // Check whether the optional intake directory is present even when the
  // file is absent. Never write beneath a symlink.
  const intakeDir=path.join(writer,'runtime','intake');
  if(fs.existsSync(intakeDir)&&(!fs.lstatSync(intakeDir).isDirectory()||fs.lstatSync(intakeDir).isSymbolicLink()))
    throw Error('unsafe_workspace_path');
  // Exclusive attempt marker is intentionally retained on failure. No
  // second producer pass in this workspace after ambiguous execution.
  fs.closeSync(fs.openSync(path.join(writer,START),'wx',0o600));
  const reciprocalResult=await reciprocal.main(new Date(now),canonical,verifySource,writer);
  const report=sentinel.evaluateVerified(now,canonical,verified);
  const watchdogChanged=sentinel.persistReport(report,watchdogFile,{force:persistFreshWatchdog});
  const receipt=await intake.snapshot({fetchImpl,now,token,previous:oldIntake?intake.readPrevious(oldIntake):null,
                                      trigger,runUrl});
  intake.writeReceipt(receipt,path.join(writer,OUTPUTS[2]));
  const outputs=Object.fromEntries(OUTPUTS.map(name=>[name,crypto.createHash('sha256').update(fs.readFileSync(file(writer,name))).digest('hex')]));
  fs.writeFileSync(path.join(writer,COMPLETE),JSON.stringify({schemaVersion:1,outputs,intake_complete:receipt.complete,run_at:receipt.checked_at,reader_manifest_sha256:crypto.createHash('sha256').update(manifestRaw).digest('hex')},null,2)+'\n',{flag:'wx',mode:0o600});
  return {watchdogChanged,reciprocalRan:reciprocalResult.ran,intakeComplete:receipt.complete,outputs,remotePromoted:false};
}
module.exports={prepareOutputs,OUTPUTS,START,COMPLETE};

"""Offline receipt source-pin transition review. Never approves or updates pins."""
import argparse
import json
import re
import subprocess
from pathlib import Path

SHA=re.compile(r'[0-9a-f]{40}\Z')
LANES=('cap','critical','federal','evidence','sentinel')
W=frozenset(LANES)
SHARED={'.github/workflows/issue68-cap-receipt-rehearsal.yml','.github/workflows/validate-ledger.yml',
        'scripts/receipt_promotion.py','scripts/receipt_state_store.py','scripts/cap_receipt_pilot.py',
        'scripts/critical_guidance_delta.py','scripts/federal_policy_delta.py',
        'scripts/test_receipt_state_store.py','scripts/test_receipt_permission_preflight.py',
        'scripts/review_receipt_source_pin.py','scripts/test_review_receipt_source_pin.py',
        'scripts/test_remaining_receipt_cutover.py','scripts/test_critical_guidance_cutover.py','scripts/test_federal_policy_cutover.py',
        'scripts/check_receipt_state_seed.py','scripts/verify_receipt_checkpoint.py','scripts/test_verify_receipt_checkpoint.py',
        'scripts/test_future_receipt_workflows.py','scripts/test_receipt_repository_workflow_wiring.py',
        'scripts/monitor_cadence_gate.py','scripts/test_monitor_cadence_gate.py'}
FOUR={'scripts/receipt_writer_execution.py','scripts/test_receipt_writer_execution.py',
      'scripts/test_receipt_schedule_gate.py'}
DIRECT={
 'cap':{'.github/workflows/cap-daily-audit.yml','scripts/cap_daily_audit.py','scripts/test_cap_daily_audit.py','scripts/test_cap_receipt_pilot.py','scripts/cap_receipt_consumer.py','scripts/test_cap_receipt_consumer.py','scripts/check_cap_receipt_seed.py'},
 'critical':{'.github/workflows/critical-guidance-delta.yml','scripts/test_critical_guidance_delta.py','scripts/test_critical_guidance_cutover.py'},
 'federal':{'.github/workflows/federal-policy-delta.yml','scripts/test_federal_policy_delta.py','scripts/test_federal_policy_cutover.py'},
 'evidence':{'.github/workflows/evidence-integrity-backup.yml','scripts/evidence_integrity_backup.py','scripts/test_evidence_integrity_backup.py','scripts/test_remaining_receipt_cutover.py'},
 'sentinel':{'.github/workflows/ops-sentinel.yml','scripts/ops_sentinel.js','scripts/reciprocal_audit.js','scripts/public_methods_source.js','scripts/intake_snapshot.js','scripts/contributor_intake_sla.js','scripts/waystation_reply_watch.js','scripts/sentinel_receipt_reader.py','scripts/sentinel_receipt_outputs.js','scripts/sentinel_alert_actions.js','scripts/test_ops_sentinel.js','scripts/test_reciprocal_audit.js','scripts/test_public_methods_source.js','scripts/test_intake_snapshot.js','scripts/test_contributor_intake_sla.js','scripts/test_waystation_reply_watch.js','scripts/test_sentinel_alert_actions.js','scripts/test_future_sentinel_workflow.py',
             'scripts/cap_receipt_consumer.py','scripts/cap_daily_audit.py','scripts/evidence_integrity_backup.py','scripts/test_evidence_integrity_backup.py'},
}
CANONICAL_INPUTS={'AUTOMATION-PROMPT.md','PROJECT-STATE.md','GOVERNANCE.md','SCOUT-MESH.md','runtime/ops/hourly-worker.json'}
# Only known machine receipt paths may be described as non-executable legacy data.
SNAPSHOTS={'runtime/critical-guidance-delta/snapshots/'+k+'.json' for k in ('who-medical-alerts','fda-drug-safety','ema-prac')} | {'runtime/federal-policy-delta/snapshots/'+k+'.json' for k in ('white-house','congress','fda','dod','state','dhs','usda','commerce','education','energy','hhs','hud','interior','transportation','treasury','doj','va')}
DATA=re.compile(r'runtime/(?:cap-daily-audit/(?:latest|runs/\d{4}-\d{2}-\d{2})|(?:critical-guidance-delta|federal-policy-delta)/(?:latest-run|events/\d{8}T\d{6}(?:\.\d{1,6})?Z)|evidence-integrity-backup/(?:latest|state|review-queue)|(?:ops-sentinel|reciprocal-audit|intake)/latest)\.json\Z')

class Hold(ValueError):pass

def git(repo,*args):
    # Local objects only; no inherited credentials, replacement objects or lazy fetch.
    env={'PATH':'/usr/bin:/bin','LANG':'C','GIT_CONFIG_NOSYSTEM':'1',
         'GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0',
         'GIT_NO_REPLACE_OBJECTS':'1','GIT_NO_LAZY_FETCH':'1','GIT_ALLOW_PROTOCOL':''}
    try:
        out=subprocess.run(['git','-C',str(repo),'-c','protocol.allow=never',
                            '-c','core.hooksPath=/dev/null',*args],env=env,
                           stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                           timeout=30,check=True).stdout
    except (OSError,subprocess.SubprocessError):raise Hold('local_git_objects_or_ancestry_unverified') from None
    if len(out)>4*1024*1024:raise Hold('diff_size_limit')
    return out

def dependency_lanes(path):
    if path in SHARED:return W
    if path in FOUR:return W-{'sentinel'}
    return frozenset(w for w,paths in DIRECT.items() if path in paths)

def changed_paths(repo,old,new):
    for pin in (old,new):
        if type(pin) is not str or not SHA.fullmatch(pin):raise Hold('immutable_commit_sha_required')
        if git(repo,'cat-file','-t',pin)!=b'commit\n':raise Hold('immutable_commit_required')
    # Legacy grafts can change perceived ancestry even without replacement refs.
    grafts=Path(git(repo,'rev-parse','--path-format=absolute','--git-path','info/grafts').decode('utf-8').strip())
    if grafts.exists() or grafts.is_symlink():raise Hold('local_git_grafts_not_allowed')
    git(repo,'merge-base','--is-ancestor',old,new)
    raw=git(repo,'diff','--raw','-z','--no-abbrev','--no-relative','--no-renames','--no-ext-diff','--no-textconv',
            '--ignore-submodules=none',old,new,'--')
    if not raw:return []
    parts=raw.split(b'\0')
    if parts[-1]!=b'' or (len(parts)-1)%2 or len(parts)>20001:raise Hold('diff_record_shape')
    result=[];seen=set()
    for header,path in zip(parts[0:-1:2],parts[1:-1:2]):
        try:
            fields=header.decode('ascii').split();name=path.decode('utf-8')
        except UnicodeError:raise Hold('diff_path_encoding') from None
        if len(fields)!=5 or not re.fullmatch(r':[0-7]{6}',fields[0]) or not re.fullmatch(r'[0-7]{6}',fields[1]) or not all(SHA.fullmatch(x) for x in fields[2:4]) or fields[4] not in ('A','D','M','T') or not name or name in seen:
            raise Hold('diff_record_shape')
        seen.add(name)
        result.append({'path':name,'status':fields[4],'old_mode':fields[0][1:],'new_mode':fields[1],
                       'old_blob':fields[2],'new_blob':fields[3]})
    return result

def review(repo,old,new):
    root=Path(repo)
    if not root.is_dir():raise Hold('local_repository_required')
    changes=changed_paths(root,old,new)
    for item in changes:
        name=item['path'];lanes=dependency_lanes(name)
        if lanes:
            category='known_executable_dependency';affected=lanes
        elif name in CANONICAL_INPUTS:
            category='canonical_runtime_input';affected={'sentinel'}
        elif (DATA.fullmatch(name) or name in SNAPSHOTS) and {item['old_mode'],item['new_mode']}<={'000000','100644'}:
            category='known_legacy_receipt_data';affected=set()
        elif name.startswith(('.github/','scripts/')):
            category='unclassified_executable_or_workflow';affected=W
        else:
            category='unclassified_path_review_required';affected=W
        item['category']=category;item['affected_lanes']=sorted(affected)
    source_review=any(x['category']!='known_legacy_receipt_data' for x in changes)
    return {'old_pin':old,'new_pin':new,'same_commit':old==new,'ancestor_verified':True,
            'classification':'runtime_or_unknown_change_review_required' if source_review else 'no_executable_change_observed',
            'runtime_review_required':source_review,'pin_review_required':old!=new,
            'changes':changes,'authorization_granted':False,'pin_changed':False,
            'limitations':'Conservative local tree comparison, not execution, safety proof, or owner approval. All changed unknown paths require review. Runtime data is not validated.'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',required=True,type=Path);p.add_argument('--old',required=True);p.add_argument('--new',required=True)
    a=p.parse_args()
    try:result=review(a.repo,a.old,a.new)
    except (Hold,OSError,UnicodeError) as e:
        result={'old_pin':a.old,'new_pin':a.new,'classification':'hold','reason':str(e),
                'pin_review_required':True,'authorization_granted':False,'pin_changed':False}
        print(json.dumps(result,sort_keys=True));raise SystemExit(2)
    print(json.dumps(result,sort_keys=True));raise SystemExit(0)

if __name__=='__main__':main()

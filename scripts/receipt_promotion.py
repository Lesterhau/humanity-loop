"""Draft receipt promotion transport. No token creation or live activation.

The caller must independently establish branch restrictions, trusted anchors,
credential custody, approved cutover and rollback before live use.
"""
import base64
import os
import subprocess
from pathlib import Path
from cap_receipt_pilot import git,require,Hold,SHA
from receipt_state_store import verified_lane

WRITERS=('cap','critical','federal','evidence','sentinel')
# Owner-approved private registrations observed in authenticated settings.
# Identity pins are not proof of installation, permissions, or authorization.
WRITER_APP_IDS={'cap':5945626,'critical':6473910,'federal':6473916,
                'evidence':6473922,'sentinel':6473925}
WRITER_APP_SLUGS={w:'humanity-loop-'+w+'-writer' for w in WRITERS}
LIVE_URL='https://github.com/Lesterhau/humanity-loop.git'

def _command(repo,remote,args,token=None):
    # Explicit URL, no credential helper, no inherited Git config or tracing.
    env={'PATH':'/usr/bin:/bin','LANG':'C','GIT_CONFIG_NOSYSTEM':'1',
         'GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0',
         'GIT_NO_REPLACE_OBJECTS':'1'}
    if token is not None:
        require(remote==LIVE_URL,'credential_destination_mismatch')
        require(isinstance(token,str) and 20<=len(token)<=4096 and
                token.isascii() and not any(c.isspace() for c in token),'token_shape')
        auth=base64.b64encode(('x-access-token:'+token).encode()).decode()
        env.update(GIT_CONFIG_COUNT='1',GIT_CONFIG_KEY_0='http.'+LIVE_URL+'.extraheader',
                   GIT_CONFIG_VALUE_0='AUTHORIZATION: basic '+auth)
    try:
        return subprocess.run(['git','-C',str(repo),'-c','credential.helper=',
             '-c','core.hooksPath=/dev/null','-c','http.followRedirects=false',
             *args],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
             stderr=subprocess.PIPE,check=True,timeout=90).stdout
    except (subprocess.SubprocessError,OSError):
        # Never expose transport stderr or credentials to workflow logs.
        raise Hold('receipt_transport_failed_inspect_remote_before_retry') from None

def _head(repo,remote,ref,token):
    raw=_command(repo,remote,['ls-remote','--exit-code','--refs',remote,ref],token)
    fields=raw.decode('ascii').split()
    require(len(fields)==2 and fields[1]==ref and SHA.fullmatch(fields[0]),'remote_ref_unverified')
    return fields[0]

def _promote(repo,writer,anchor,prior,candidate,remote,token=None):
    require(writer in WRITERS,'unknown_writer')
    require(all(isinstance(x,str) and SHA.fullmatch(x) for x in (anchor,prior,candidate)),
            'immutable_commit_required')
    ref='refs/heads/receipts/'+writer
    require(git(repo,'rev-parse','--is-bare-repository')==b'true\n','isolated_bare_repo_required')
    verified_lane(repo,writer,anchor,prior)
    verified_lane(repo,writer,anchor,candidate)
    if candidate!=prior:
        require(git(repo,'show','-s','--format=%P',candidate).decode().split()==[prior],
                'candidate_not_direct_fast_forward')
    require(_head(repo,remote,ref,token)==prior,'remote_stale_prior')
    if candidate!=prior:
        # Explicit CAS lease plus verified single parent. Never permits a
        # non-fast-forward relative to the exact expected remote tip.
        _command(repo,remote,['push','--porcelain','--no-follow-tags',
                 '--force-with-lease='+ref+':'+prior,remote,candidate+':'+ref],token)
    require(_head(repo,remote,ref,token)==candidate,'remote_readback_mismatch')
    return {'writer':writer,'ref':ref,'prior':prior,'head':candidate,
            'changed':candidate!=prior,'remote_readback':True}

def promote_disposable(repo,writer,anchor,prior,candidate,remote):
    """Offline test transport; local bare repository only, no credentials."""
    remote=Path(remote).resolve(strict=True)
    require(remote.is_dir() and remote!=Path(repo).resolve(),'separate_disposable_remote_required')
    require(git(remote,'rev-parse','--is-bare-repository')==b'true\n','disposable_bare_remote_required')
    return _promote(repo,writer,anchor,prior,candidate,str(remote))

def promote_live(repo,writer,anchor,prior,candidate,token):
    """Draft authenticated transport; intentionally not wired to any workflow.

    A caller must supply an independently verified lane-specific App token.
    This function cannot establish the identity or scope of a supplied token.
    """
    require(os.environ.get('HL_RECEIPT_PROMOTION_AUTHORIZED')=='yes',
            'live_promotion_not_authorized')
    require(bool(token),'lane_token_required')
    return _promote(repo,writer,anchor,prior,candidate,LIVE_URL,token)

# Structural validation of an authenticated ruleset export. This deliberately
# has no network, credentials, remote mutation or live authorization path.
# GitHub omits bypass_actors unless the exporter has rule write access; a
# missing field is not an empty bypass list. Never give CI an admin token just
# to make this check pass.
def assess_ruleset_readback(snapshot):
    repository='Lesterhau/humanity-loop'
    blockers=[]
    def need(condition,code):
        if not condition: blockers.append(code)
    if type(snapshot) is not dict:
        return {'structural_pass':False,'blockers':['invalid_snapshot'],
                'remote_permission_verified':False,'promotion_authorized':False}
    need(snapshot.get('repository')==repository,'repository_mismatch')
    need(snapshot.get('default_branch')=='main','default_branch_mismatch')
    identities=snapshot.get('writer_app_ids')
    if type(identities) is not dict:
        identities={}
    need(set(identities)==set(WRITERS),'five_owner_pinned_app_ids_required')
    valid_ids=[identities.get(w) for w in WRITERS]
    need(all(type(i) is int and i>0 for i in valid_ids),'invalid_or_missing_writer_app_id')
    need(all(type(i) is int for i in valid_ids) and len(set(valid_ids))==5,
         'writer_apps_must_be_distinct')
    need(identities.get('cap')==WRITER_APP_IDS['cap'],'cap_actor_mismatch')
    need(identities==WRITER_APP_IDS,'writer_actor_mismatch')
    rows=snapshot.get('rulesets')
    if type(rows) is not list or any(type(r) is not dict for r in rows):
        rows=[]
        blockers.append('invalid_ruleset_export')
    names=[r.get('name') for r in rows]
    need(all(isinstance(n,str) and n for n in names),'invalid_ruleset_name')
    ids=[r.get('id') for r in rows]
    need(all(type(i) is int and i>0 for i in ids),'invalid_ruleset_id')
    need(all(isinstance(n,str) for n in names) and len(set(names))==len(rows),'ambiguous_ruleset_name')
    need(all(type(i) is int for i in ids) and len(set(ids))==len(rows),'ambiguous_ruleset_id')
    def rule(name,allowed_conditions,bypass):
        found=[r for r in rows if r.get('name')==name]
        if len(found)!=1:
            blockers.append(name+':missing_or_ambiguous')
            return {}
        row=found[0]
        need(row.get('target')=='branch' and row.get('source_type')=='Repository'
             and row.get('source')==repository,name+':scope_mismatch')
        need(row.get('enforcement')=='active',name+':inactive')
        need(row.get('conditions') in allowed_conditions,name+':ref_conditions_mismatch')
        need('bypass_actors' in row and type(row['bypass_actors']) is list
             and all(type(a) is dict and type(a.get('actor_id')) is int for a in row['bypass_actors'])
             and row['bypass_actors']==bypass,name+':bypass_unverified_or_wrong')
        actual=row.get('rules')
        if type(actual) is not list or any(type(x) is not dict or
                not isinstance(x.get('type'),str) for x in actual):
            blockers.append(name+':rules_unverified')
            return {}
        by_type={x['type']:x for x in actual}
        need(len(by_type)==len(actual),name+':duplicate_rules')
        return by_type
    def condition(ref):
        return {'ref_name':{'include':[ref],'exclude':[]}}
    name='HL-Main-Protection'
    main=rule(name,[condition('~DEFAULT_BRANCH'),condition('refs/heads/main')],[])
    need({'deletion','non_fast_forward','pull_request','required_status_checks'}<=set(main),
         name+':required_rules_missing')
    pr=main.get('pull_request',{}).get('parameters')
    pr=pr if type(pr) is dict else {}
    count=pr.get('required_approving_review_count')
    need(type(count) is int and count>=1 and all(pr.get(k) is True for k in
         ('dismiss_stale_reviews_on_push','require_code_owner_review',
          'require_last_push_approval','required_review_thread_resolution')),
         name+':review_requirements_missing')
    checks=main.get('required_status_checks',{}).get('parameters')
    checks=checks if type(checks) is dict else {}
    contexts=checks.get('required_status_checks')
    need(type(contexts) is list and
         any(type(x) is dict and x.get('context')=='validate-ledger' and
             type(x.get('integration_id')) is int and x['integration_id']==15368 for x in contexts)
         and checks.get('do_not_enforce_on_create') is False,
         name+':ledger_check_unverified')
    name='HL-Receipt-History-Protection'
    history=rule(name,[condition('refs/heads/receipts/*')],[])
    need({'deletion','non_fast_forward','required_linear_history'}<=set(history),name+':required_rules_missing')
    for writer in WRITERS:
        name='HL-'+writer.upper()+'-Writer-Access'
        actor=identities.get(writer)
        own=[{'actor_id':actor,'actor_type':'Integration','bypass_mode':'always'}]
        lane=rule(name,[condition('refs/heads/receipts/'+writer)],own)
        need(set(lane)=={'creation','update'},name+':required_exact_rules_missing')
    return {'structural_pass':not blockers,'blockers':blockers,
            'remote_permission_verified':False,'promotion_authorized':False}


def compare_ruleset_listing(snapshot,listing):
    """Public list readback can detect changed metadata, not prove bypass access.
    The full authenticated export must come from the independent custodian.
    Never treat a matching list as verified authorization.
    """
    keys=('id','name','target','source_type','source','enforcement','updated_at')
    def project(rows):
        if type(rows) is not list or not rows or len(rows)>=100:
            return None
        result={}
        for row in rows:
            if type(row) is not dict or type(row.get('id')) is not int or row['id']<=0:
                return None
            if any(not isinstance(row.get(k),str) or not row[k] for k in keys[1:]):
                return None
            if row['id'] in result:
                return None
            result[row['id']]=tuple(row[k] for k in keys)
        return result
    export=project(snapshot.get('rulesets')) if type(snapshot) is dict else None
    observed=project(listing)
    return export is not None and observed is not None and export==observed


def require_current_policy_snapshot(snapshot,get):
    """Protected manual workflow's necessary, non-authorizing preflight.
    The injected GET callback must be public read-only; tests use fixtures.
    """
    assessment=assess_ruleset_readback(snapshot)
    if not assessment['structural_pass']:
        import json
        print(json.dumps(assessment,sort_keys=True))
        raise Hold('five_lane_structural_policy_not_established')
    require(compare_ruleset_listing(snapshot,get('/rulesets?includes_parents=true&per_page=100')),
            'ruleset_listing_changed_or_incomplete')
    lanes=[('main',{'pull_request','required_status_checks','deletion','non_fast_forward'})]
    lanes += [('receipts%2F'+writer,{'creation','update','deletion','required_linear_history','non_fast_forward'})
              for writer in WRITERS]
    for branch,needed in lanes:
        rules=get('/rules/branches/'+branch)
        require(type(rules) is list and needed <= {r.get('type') for r in rules if isinstance(r,dict)},
                'required_effective_branch_rules_not_observed')
    return assessment

def require_pinned_writer_identity(snapshot, writer, app_id, installation_id, app_slug):
    """Bind a future job's configured App to the owner-custodied lane map.

    Installation identity and slug are independent owner pins checked again
    against action outputs before use. No supplied value grants authorization.
    """
    import re
    require(writer in WRITERS, 'unknown_writer')
    require(assess_ruleset_readback(snapshot)['structural_pass'], 'five_lane_structural_policy_not_established')
    require(type(app_id) is str and re.fullmatch(r'[1-9][0-9]{0,19}', app_id) is not None
            and str(snapshot['writer_app_ids'][writer]) == app_id, 'writer_app_id_mismatch')
    require(type(installation_id) is str and re.fullmatch(r'[1-9][0-9]{0,19}', installation_id) is not None
            and type(app_slug) is str and app_slug==WRITER_APP_SLUGS[writer],
            'writer_installation_identity_unpinned')
    return {'app_id': app_id, 'installation_id': installation_id, 'app_slug': app_slug}


def require_current_policy_from_env(*, writer=None, app_id=None, installation_id=None, app_slug=None):
    """Only for the separate, protected and explicitly authorized manual job.
    No admin credential, no auth headers, no proxy or redirect. The custodian
    must supply a fresh full authenticated metadata export independently.
    """
    import json,urllib.request
    raw=os.environ.get('HL_RECEIPT_RULESET_EXPORT_JSON','')
    require(0<len(raw)<=48000,'owner_ruleset_export_required')
    try:
        export=json.loads(raw)
    except ValueError:
        raise Hold('malformed_custodian_ruleset_export') from None
    if writer is not None:
        require_pinned_writer_identity(export, writer, app_id, installation_id, app_slug)
    else:
        require(all(v is None for v in (app_id, installation_id, app_slug)), 'writer_identity_without_lane')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    opener=None
    def get(path):
        nonlocal opener
        # Lazy: malformed or structurally held inputs never open a connection.
        if opener is None:
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
        root='https://api.github.com/repos/Lesterhau/humanity-loop'
        req=urllib.request.Request(root+path,headers={'Accept':'application/vnd.github+json','User-Agent':'HL-CAP-cutover'})
        with opener.open(req,timeout=15) as response:
            data=response.read(1000001)
            require(len(data)<=1000000 and 'rel="next"' not in response.headers.get('Link',''),
                    'ruleset_readback_incomplete')
        return json.loads(data)
    result=require_current_policy_snapshot(export,get)
    print('Structural readback matched. Independent actor tests and coordinated cutover authorization still required.')
    return result

if __name__=='__main__':
    # Accept a custodian-supplied authenticated metadata export, NOT tokens or
    # credentials. Exit 2 for HOLD; structural success is never permission GO.
    import argparse,json
    parser=argparse.ArgumentParser(description='Offline receipt ruleset structural check only')
    parser.add_argument('--check-rules',required=True,type=Path)
    args=parser.parse_args()
    try:
        with args.check_rules.open(encoding='utf-8') as source:
            raw=source.read(1000001)
        require(len(raw)<=1000000,'ruleset_export_too_large')
        result=assess_ruleset_readback(json.loads(raw))
    except (OSError,ValueError,Hold):
        result={'structural_pass':False,'blockers':['readback_unavailable_or_invalid'],
                'remote_permission_verified':False,'promotion_authorized':False}
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(0 if result['structural_pass'] else 2)

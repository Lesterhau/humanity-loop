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
CODE_REPO='Lesterhau/humanity-loop'
CODE_REPO_ID=1392281143
RECEIPT_REPO='Lesterhau/humanity-loop-receipts'
# Owner-authorized empty public repository created 2026-12-31 UTC.
# A name match or mutable environment pin alone is not sufficient.
RECEIPT_REPO_ID=1518891179
LIVE_URL='https://github.com/'+RECEIPT_REPO+'.git'
DATA_ONLY={'actions_enabled':False,'pages_enabled':False,'release_consumed':False}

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

def owner_repo_id(value):
    import re
    require(type(value) is str and re.fullmatch(r'[1-9][0-9]{0,19}',value) is not None,
            'receipt_owner_repo_id_required')
    ident=int(value)
    require(ident!=CODE_REPO_ID,'receipt_repo_must_not_be_code_repo')
    require(ident==RECEIPT_REPO_ID,'receipt_repository_id_mismatch')
    return ident


def _public_get(repository,path):
    require(repository in (CODE_REPO,RECEIPT_REPO),'policy_repository_forbidden')
    return _read_json('https://api.github.com/repos/'+repository+path)


def _read_json(url,token=None):
    import json,urllib.request
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    headers={'Accept':'application/vnd.github+json','User-Agent':'HL-receipt-custody'}
    if token is not None:
        require(url=='https://api.github.com/installation/repositories?per_page=100',
                'credential_destination_mismatch')
        require(type(token) is str and 20<=len(token)<=4096 and token.isascii() and
                not any(c.isspace() for c in token),'token_shape')
        headers['Authorization']='Bearer '+token
    elif not any(url==('https://api.github.com/repos/'+r) or
                 url.startswith('https://api.github.com/repos/'+r+'/')
                 for r in (CODE_REPO,RECEIPT_REPO)):
        raise Hold('policy_repository_forbidden')
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(url,headers=headers,method='GET')
    try:
        with opener.open(req,timeout=15) as response:
            data=response.read(1000001)
            require(len(data)<=1000000 and 'rel="next"' not in response.headers.get('Link',''),
                    'repository_readback_incomplete')
        return json.loads(data)
    except (OSError, ValueError):
        raise Hold('repository_readback_unavailable') from None


def require_receipt_repo_identity(metadata,owner_id):
    ident=owner_repo_id(owner_id)
    require(type(metadata) is dict and type(metadata.get('id')) is int and metadata['id']==ident
            and metadata.get('full_name')==RECEIPT_REPO and metadata.get('default_branch')=='main'
            and metadata.get('private') is False and metadata.get('fork') is False
            and metadata.get('archived') is False and metadata.get('has_pages') is False,
            'receipt_repository_identity_mismatch')
    return ident


def require_receipt_repo_identity_from_env():
    owner_id=os.environ.get('HL_RECEIPT_CUSTODIAN_REPO_ID','')
    owner_repo_id(owner_id)
    return require_receipt_repo_identity(_public_get(RECEIPT_REPO,''),owner_id)


def verify_receipt_token_scope(token,owner_id,*,get=None):
    ident=owner_repo_id(owner_id)
    require(type(token) is str and 20<=len(token)<=4096 and token.isascii() and
            not any(c.isspace() for c in token),'token_shape')
    scope=(get or (lambda: _read_json('https://api.github.com/installation/repositories?per_page=100',token)))()
    require(type(scope) is dict and type(scope.get('total_count')) is int and scope['total_count']==1,
            'receipt_token_scope_mismatch')
    rows=scope.get('repositories')
    require(type(rows) is list and len(rows)==1 and type(rows[0]) is dict and
            type(rows[0].get('id')) is int and rows[0]['id']==ident and
            rows[0].get('full_name')==RECEIPT_REPO,'receipt_token_scope_mismatch')
    return True


def promote_live(repo,writer,anchor,prior,candidate,token):
    """Draft scoped transport. Never grants authority or verifies actor isolation."""
    require(os.environ.get('HL_RECEIPT_PROMOTION_AUTHORIZED')=='yes','live_promotion_not_authorized')
    require(writer in WRITERS,'unknown_writer')
    require(all(type(x) is str and SHA.fullmatch(x) for x in (anchor,prior,candidate)),
            'immutable_commit_required')
    owner_id=os.environ.get('HL_RECEIPT_CUSTODIAN_REPO_ID','')
    owner_repo_id(owner_id)
    verify_receipt_token_scope(token,owner_id)
    return _promote(repo,writer,anchor,prior,candidate,LIVE_URL,token)

# Structural validation of an authenticated ruleset export. This deliberately
# has no network, credentials, remote mutation or live authorization path.
# GitHub omits bypass_actors unless the exporter has rule write access; a
# missing field is not an empty bypass list. Never give CI an admin token just
# to make this check pass.
def assess_ruleset_readback(snapshot,code_snapshot=None,owner_id=''):
    blockers=[]
    def need(condition,code):
        if not condition: blockers.append(code)
    try: ident=owner_repo_id(owner_id)
    except Hold: ident=None;blockers.append('receipt_owner_repo_id_required')
    if type(snapshot) is not dict: snapshot={}
    if type(code_snapshot) is not dict: code_snapshot={}
    need(snapshot.get('repository')==RECEIPT_REPO and ident is not None and
         type(snapshot.get('repository_id')) is int and snapshot['repository_id']==ident,'receipt_repository_mismatch')
    need(snapshot.get('default_branch')=='main','receipt_default_branch_mismatch')
    data=snapshot.get('data_only')
    need(type(data) is dict and set(data)==set(DATA_ONLY) and
         all(data[k] is False for k in DATA_ONLY),'data_only_custody_unverified')
    need(code_snapshot.get('repository')==CODE_REPO and type(code_snapshot.get('repository_id')) is int and
         code_snapshot['repository_id']==CODE_REPO_ID,'canonical_repository_mismatch')
    need(code_snapshot.get('default_branch')=='main','canonical_default_branch_mismatch')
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
    # A downscoped token alone cannot prove its App/key is unable to mint
    # credentials for another repository. Require an authenticated owner
    # export of all installations, not just the selected token response.
    installs=snapshot.get('writer_installations')
    need(type(installs) is dict and set(installs)==set(WRITERS),'writer_installations_unverified')
    if type(installs) is not dict: installs={}
    install_ids=[]
    for writer in WRITERS:
        i=installs.get(writer)
        good=type(i) is dict and set(i)=={'app_id','installation_id','app_slug','repository_selection',
             'repositories','other_installations','permissions','account','suspended_at'} and type(i['app_id']) is int and i['app_id']==WRITER_APP_IDS[writer] and \
             type(i['installation_id']) is int and i['installation_id']>0 and i['app_slug']==WRITER_APP_SLUGS[writer] and \
             i['account']=='Lesterhau' and i['suspended_at'] is None and i['repository_selection']=='selected' and type(i['repositories']) is list and len(i['repositories'])==1 and \
             type(i['repositories'][0]) is dict and type(i['repositories'][0].get('id')) is int and \
             i['repositories'][0]['id']==ident and i['repositories'][0].get('full_name')==RECEIPT_REPO and \
             i['other_installations']==[] and i['permissions']=={'metadata':'read','contents':'write'}
        need(good,writer+':installation_scope_unverified')
        if good:install_ids.append(i['installation_id'])
    need(len(install_ids)==len(WRITERS) and len(set(install_ids))==len(WRITERS),'writer_installations_must_be_distinct')
    def rows_for(source):
        rows=source.get('rulesets')
        if type(rows) is not list or any(type(r) is not dict for r in rows):
            blockers.append('invalid_ruleset_export');return []
        names=[r.get('name') for r in rows];ids=[r.get('id') for r in rows]
        need(all(type(n) is str and n for n in names),'invalid_ruleset_name')
        need(all(type(i) is int and i>0 for i in ids),'invalid_ruleset_id')
        need(all(type(n) is str for n in names) and len(set(names))==len(rows),'ambiguous_ruleset_name')
        need(all(type(i) is int for i in ids) and len(set(ids))==len(rows),'ambiguous_ruleset_id')
        return rows
    rows=rows_for(snapshot);code_rows=rows_for(code_snapshot)
    for row in code_rows:
        bypass=row.get('bypass_actors')
        need(type(bypass) is list and all(type(a) is dict and not
             (a.get('actor_type')=='Integration' and a.get('actor_id') in WRITER_APP_IDS.values())
             for a in bypass),'canonical_writer_bypass_forbidden')
    def rule(name,allowed_conditions,bypass,*,target='branch',canonical=False):
        source_rows=code_rows if canonical else rows
        repository=CODE_REPO if canonical else RECEIPT_REPO
        found=[r for r in source_rows if r.get('name')==name]
        if len(found)!=1:
            blockers.append(name+':missing_or_ambiguous');return {}
        row=found[0]
        need(row.get('target')==target and row.get('source_type')=='Repository'
             and row.get('source')==repository,name+':scope_mismatch')
        need(row.get('enforcement')=='active',name+':inactive')
        def normalize(value):
            if type(value) is not dict or set(value)!={'ref_name'}:return None
            ref=value['ref_name']
            if type(ref) is not dict or set(ref)!={'include','exclude'}:return None
            out=[]
            for k in ('include','exclude'):
                vals=ref[k]
                if type(vals) is not list or any(type(v) is not str for v in vals) or len(set(vals))!=len(vals):return None
                out.append(frozenset(vals))
            return tuple(out)
        actual_conditions=normalize(row.get('conditions'))
        need(actual_conditions is not None and actual_conditions in [normalize(c) for c in allowed_conditions],name+':ref_conditions_mismatch')
        need('bypass_actors' in row and type(row['bypass_actors']) is list
             and all(type(a) is dict and type(a.get('actor_id')) is int for a in row['bypass_actors'])
             and row['bypass_actors']==bypass,name+':bypass_unverified_or_wrong')
        actual=row.get('rules')
        if type(actual) is not list or any(type(x) is not dict or not isinstance(x.get('type'),str) for x in actual):
            blockers.append(name+':rules_unverified');return {}
        by_type={x['type']:x for x in actual}
        need(len(by_type)==len(actual),name+':duplicate_rules')
        return by_type
    def condition(ref,exclude=()):
        return {'ref_name':{'include':[ref],'exclude':list(exclude)}}
    name='HL-Main-Protection'
    main=rule(name,[condition('~DEFAULT_BRANCH'),condition('refs/heads/main')],[],canonical=True)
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
    lane_refs=['refs/heads/receipts/'+w for w in WRITERS]
    name='HL-Receipt-Nonlane-Protection'
    outside=rule(name,[condition('~ALL',lane_refs)],[])
    need({'creation','update','deletion','non_fast_forward'}<=set(outside),name+':required_rules_missing')
    name='HL-Receipt-Tag-Protection'
    tags=rule(name,[condition('~ALL')],[],target='tag')
    need({'creation','update','deletion'}<=set(tags),name+':required_rules_missing')
    expected={'HL-Receipt-Nonlane-Protection','HL-Receipt-Tag-Protection','HL-Receipt-History-Protection'}|{'HL-'+w.upper()+'-Writer-Access' for w in WRITERS}
    need(all(type(r.get('name')) is str for r in rows) and {r['name'] for r in rows}==expected,'unexpected_receipt_rulesets')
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


def require_current_policy_snapshot(snapshot,get,*,code_snapshot=None,owner_id=''):
    """Independent authenticated snapshots plus matching public GET metadata; no authority."""
    assessment=assess_ruleset_readback(snapshot,code_snapshot,owner_id)
    if not assessment['structural_pass']:
        import json
        print(json.dumps(assessment,sort_keys=True))
        raise Hold('five_lane_structural_policy_not_established')
    require_receipt_repo_identity(get(RECEIPT_REPO,''),owner_id)
    code=get(CODE_REPO,'')
    require(type(code) is dict and type(code.get('id')) is int and code['id']==CODE_REPO_ID and
            code.get('full_name')==CODE_REPO and code.get('default_branch')=='main',
            'canonical_repository_identity_mismatch')
    for repository,export in ((RECEIPT_REPO,snapshot),(CODE_REPO,code_snapshot)):
        require(compare_ruleset_listing(export,get(repository,'/rulesets?includes_parents=true&per_page=100')),
                'ruleset_listing_changed_or_incomplete')
    for suffix in ('/tags?per_page=1','/releases?per_page=1'):
        require(get(RECEIPT_REPO,suffix)==[],'receipt_store_contains_tag_or_release')
    branch_rules=[(CODE_REPO,'main',{'pull_request','required_status_checks','deletion','non_fast_forward'}),
        (RECEIPT_REPO,'main',{'creation','update','deletion','non_fast_forward'}),
        (RECEIPT_REPO,'unexpected%2Fnested%2Fbranch',{'creation','update','deletion','non_fast_forward'})]
    branch_rules += [(RECEIPT_REPO,'receipts%2F'+w,{'creation','update','deletion','required_linear_history','non_fast_forward'}) for w in WRITERS]
    for repository,branch,needed in branch_rules:
        rules=get(repository,'/rules/branches/'+branch+'?per_page=100')
        require(type(rules) is list and len(rules)<100 and
                needed <= {r.get('type') for r in rules if isinstance(r,dict)},
                'required_effective_branch_rules_not_observed')
    return assessment


def require_pinned_writer_identity(snapshot,writer,app_id,installation_id,app_slug,*,code_snapshot=None,owner_id=''):
    """App registration pins are not installation/permission proofs."""
    import re
    require(writer in WRITERS,'unknown_writer')
    require(assess_ruleset_readback(snapshot,code_snapshot,owner_id)['structural_pass'],
            'five_lane_structural_policy_not_established')
    require(type(app_id) is str and re.fullmatch(r'[1-9][0-9]{0,19}',app_id) is not None and
            str(WRITER_APP_IDS[writer])==app_id,'writer_app_id_mismatch')
    require(type(installation_id) is str and re.fullmatch(r'[1-9][0-9]{0,19}',installation_id) is not None and
            str(snapshot['writer_installations'][writer]['installation_id'])==installation_id and
            type(app_slug) is str and app_slug==WRITER_APP_SLUGS[writer],
            'writer_installation_identity_unpinned')
    return {'app_id':app_id,'installation_id':installation_id,'app_slug':app_slug}


def require_current_policy_from_env(*,writer=None,app_id=None,installation_id=None,app_slug=None):
    import json
    owner_id=os.environ.get('HL_RECEIPT_CUSTODIAN_REPO_ID','')
    owner_repo_id(owner_id)
    def export(name):
        raw=os.environ.get(name,'')
        require(0<len(raw)<=48000,'owner_ruleset_export_required')
        try:return json.loads(raw)
        except ValueError:raise Hold('malformed_custodian_ruleset_export') from None
    receipt=export('HL_RECEIPT_RULESET_EXPORT_JSON')
    code=export('HL_CODE_RULESET_EXPORT_JSON')
    if writer is not None:
        require_pinned_writer_identity(receipt,writer,app_id,installation_id,app_slug,
                                       code_snapshot=code,owner_id=owner_id)
    else:
        require(all(v is None for v in (app_id,installation_id,app_slug)), 'writer_identity_without_lane')
    result=require_current_policy_snapshot(receipt,_public_get,code_snapshot=code,owner_id=owner_id)
    print('Separate repository structural readback matched; independent actual actor tests and coordinated authorization remain required.')
    return result


if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser(description='Offline dual repository ruleset structural check only')
    p.add_argument('--check-rules',required=True,type=Path)
    p.add_argument('--check-code-rules',required=True,type=Path)
    p.add_argument('--owner-repo-id',required=True)
    a=p.parse_args()
    try:
        def load(path):
            with path.open(encoding='utf-8') as f:raw=f.read(1000001)
            require(len(raw)<=1000000,'ruleset_export_too_large')
            return json.loads(raw)
        result=assess_ruleset_readback(load(a.check_rules),load(a.check_code_rules),a.owner_repo_id)
    except (OSError,ValueError,Hold):
        result={'structural_pass':False,'blockers':['readback_unavailable_or_invalid'],
                'remote_permission_verified':False,'promotion_authorized':False}
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(0 if result['structural_pass'] else 2)

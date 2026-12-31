"""Offline dual repository structural checks; no live API calls or credentials."""
import copy,json,unittest
from unittest.mock import Mock,patch
import receipt_promotion as p
from cap_receipt_pilot import Hold

# Exact public repository identity; all installation/rule metadata and tokens below are fictional.
ID='1518891179'
TOKEN='fictional-test-token-not-a-secret'
A,B,C='a'*40,'b'*40,'c'*40

def condition(ref,exclude=()):return {'ref_name':{'include':[ref],'exclude':list(exclude)}}
def fixtures():
    code={'repository':p.CODE_REPO,'repository_id':p.CODE_REPO_ID,'default_branch':'main','rulesets':[]}
    data={'repository':p.RECEIPT_REPO,'repository_id':int(ID),'default_branch':'main','writer_app_ids':dict(p.WRITER_APP_IDS),'data_only':dict(p.DATA_ONLY),'rulesets':[]}
    data['writer_installations']={w:{'app_id':p.WRITER_APP_IDS[w],'installation_id':101+i,
        'app_slug':p.WRITER_APP_SLUGS[w],'repository_selection':'selected','account':'Lesterhau','suspended_at':None,
        'repositories':[{'id':int(ID),'full_name':p.RECEIPT_REPO}],'other_installations':[],
        'permissions':{'metadata':'read','contents':'write'}} for i,w in enumerate(p.WRITERS)}
    def rule(s,name,ref,bypass,rules,target='branch',exclude=()):
        s['rulesets'].append({'name':name,'id':len(s['rulesets'])+101,'target':target,'source_type':'Repository','source':s['repository'],'enforcement':'active','updated_at':'2026-12-30T00:00:00Z','conditions':condition(ref,exclude),'bypass_actors':bypass,'rules':[{'type':r} if type(r) is str else r for r in rules]})
    rule(code,'HL-Main-Protection','~DEFAULT_BRANCH',[],['deletion','non_fast_forward',
         {'type':'pull_request','parameters':{'required_approving_review_count':1,'dismiss_stale_reviews_on_push':True,'require_code_owner_review':True,'require_last_push_approval':True,'required_review_thread_resolution':True}},
         {'type':'required_status_checks','parameters':{'do_not_enforce_on_create':False,'required_status_checks':[{'context':'validate-ledger','integration_id':15368}]}}])
    rule(data,'HL-Receipt-History-Protection','refs/heads/receipts/*',[],['deletion','non_fast_forward','required_linear_history'])
    for w in p.WRITERS:
        rule(data,'HL-'+w.upper()+'-Writer-Access','refs/heads/receipts/'+w,[{'actor_id':p.WRITER_APP_IDS[w],'actor_type':'Integration','bypass_mode':'always'}],['creation','update'])
    rule(data,'HL-Receipt-Nonlane-Protection','~ALL',[],['creation','update','deletion','non_fast_forward'],exclude=['refs/heads/receipts/'+w for w in p.WRITERS])
    rule(data,'HL-Receipt-Tag-Protection','~ALL',[],['creation','update','deletion'],target='tag')
    return data,code

def metadata():return {'id':int(ID),'full_name':p.RECEIPT_REPO,'default_branch':'main','private':False,'fork':False,'archived':False,'has_pages':False}
def listing(s):return [{k:r[k] for k in ('id','name','target','source_type','source','enforcement','updated_at')} for r in s['rulesets']]
def row(s,name):return next(r for r in s['rulesets'] if r['name']==name)
def effective(*kinds):return [{'type':k} for k in kinds]

class PermissionReadbackTests(unittest.TestCase):
    def assess(self,d,c,ident=ID):return p.assess_ruleset_readback(d,c,ident)
    def assert_hold(self,d,c,reason,ident=ID):
        result=self.assess(d,c,ident);self.assertFalse(result['structural_pass']);self.assertIn(reason,result['blockers']);self.assertFalse(result['remote_permission_verified']);self.assertFalse(result['promotion_authorized'])
    def test_structure_is_not_authority(self):
        self.assertEqual(self.assess(*fixtures()),{'structural_pass':True,'blockers':[],'remote_permission_verified':False,'promotion_authorized':False})
    def test_missing_owner_id_or_reused_code_rejected(self):
        d,c=fixtures();self.assert_hold(d,c,'receipt_owner_repo_id_required','')
        self.assert_hold(d,c,'receipt_owner_repo_id_required',str(p.CODE_REPO_ID))
        self.assert_hold(d,c,'receipt_repository_mismatch','123')
        d['repository']=p.CODE_REPO;self.assert_hold(d,c,'receipt_repository_mismatch')
    def test_recreated_name_or_reconfigured_id_rejected_before_network(self):
        self.assertEqual(p.RECEIPT_REPO_ID,1518891179)
        self.assertEqual(p.owner_repo_id(ID),1518891179)
        with patch.dict('os.environ',{'HL_RECEIPT_CUSTODIAN_REPO_ID':'1518891180'},clear=True),patch.object(p,'_read_json',side_effect=AssertionError('network')) as read:
            with self.assertRaisesRegex(Hold,'receipt_repository_id_mismatch'):p.require_receipt_repo_identity_from_env()
            with self.assertRaisesRegex(Hold,'receipt_repository_id_mismatch'):p.require_receipt_repo_identity(dict(metadata(),id=1518891180),'1518891180')
            read.assert_not_called()
    def test_inactive_missing_and_wrong_scope(self):
        d,c=fixtures();d['writer_app_ids']={'cap':p.WRITER_APP_IDS['cap']};d['rulesets']=d['rulesets'][:2]
        c['rulesets'][0]['enforcement']='disabled'
        for expected in ('five_owner_pinned_app_ids_required','HL-Main-Protection:inactive','HL-SENTINEL-Writer-Access:missing_or_ambiguous'):
            self.assert_hold(d,c,expected)
        d,c=fixtures();row(d,'HL-CAP-Writer-Access')['source']=p.CODE_REPO
        self.assert_hold(d,c,'HL-CAP-Writer-Access:scope_mismatch')
    def test_wrong_lane_conditions_and_bypass(self):
        for field,value,reason in (
            ('bypass_actors',[{'actor_id':p.WRITER_APP_IDS['federal'],'actor_type':'Integration','bypass_mode':'always'}],'bypass_unverified_or_wrong'),
            ('conditions',condition('refs/heads/receipts/*'),'ref_conditions_mismatch'),
            ('conditions',condition('refs/heads/receipts/critical',['refs/heads/receipts/critical']),'ref_conditions_mismatch'),
            ('rules',['creation','update'],'rules_unverified')):
            d,c=fixtures();row(d,'HL-CRITICAL-Writer-Access')[field]=value
            self.assert_hold(d,c,'HL-CRITICAL-Writer-Access:'+reason)
        d,c=fixtures();del row(d,'HL-CAP-Writer-Access')['bypass_actors'];self.assert_hold(d,c,'HL-CAP-Writer-Access:bypass_unverified_or_wrong')
    def test_fixed_registered_id_and_bool_shape(self):
        d,c=fixtures();d['writer_app_ids']['critical']=999;row(d,'HL-CRITICAL-Writer-Access')['bypass_actors'][0]['actor_id']=999
        self.assert_hold(d,c,'writer_actor_mismatch')
        d,c=fixtures();d['writer_app_ids']['federal']=p.WRITER_APP_IDS['cap'];self.assert_hold(d,c,'writer_apps_must_be_distinct')
        d,c=fixtures();d['writer_app_ids']['critical']=True;self.assert_hold(d,c,'invalid_or_missing_writer_app_id')
    def test_nonlane_tags_history_and_code_no_writer_bypass(self):
        for source,name in (('data','HL-Receipt-Nonlane-Protection'),('data','HL-Receipt-Tag-Protection'),('data','HL-Receipt-History-Protection'),('code','HL-Main-Protection')):
            d,c=fixtures();row(d if source=='data' else c,name)['bypass_actors']=[{'actor_id':p.WRITER_APP_IDS['cap'],'actor_type':'Integration','bypass_mode':'always'}]
            self.assert_hold(d,c,name+':bypass_unverified_or_wrong')
        d,c=fixtures();row(d,'HL-Receipt-Nonlane-Protection')['conditions']['ref_name']['exclude'].append('refs/heads/evil')
        self.assert_hold(d,c,'HL-Receipt-Nonlane-Protection:ref_conditions_mismatch')
        d,c=fixtures();row(d,'HL-Receipt-Tag-Protection')['target']='branch';self.assert_hold(d,c,'HL-Receipt-Tag-Protection:scope_mismatch')
        d,c=fixtures();c['rulesets'].append(dict(row(c,'HL-Main-Protection'),id=400,name='old-writer',enforcement='disabled',bypass_actors=[{'actor_id':p.WRITER_APP_IDS['cap'],'actor_type':'Integration','bypass_mode':'always'}])); self.assert_hold(d,c,'canonical_writer_bypass_forbidden')
    def test_code_review_status_and_data_only(self):
        d,c=fixtures();row(c,'HL-Main-Protection')['rules'][2]['parameters']['require_last_push_approval']=False
        self.assert_hold(d,c,'HL-Main-Protection:review_requirements_missing')
        d,c=fixtures();row(c,'HL-Main-Protection')['rules'][3]['parameters']['required_status_checks'][0]['integration_id']=123
        self.assert_hold(d,c,'HL-Main-Protection:ledger_check_unverified')
        for key in p.DATA_ONLY:
            d,c=fixtures();d['data_only'][key]=True;self.assert_hold(d,c,'data_only_custody_unverified')
        d,c=fixtures();d['rulesets'].append(copy.deepcopy(d['rulesets'][1]));self.assert_hold(d,c,'ambiguous_ruleset_name')
    def test_installation_scope_requires_full_owner_export_not_just_downscoped_token(self):
        d,c=fixtures();d.pop('writer_installations')
        self.assert_hold(d,c,'writer_installations_unverified')
        changes=[{'repository_selection':'all'}, {'other_installations':[999]}, {'account':'Other'}, {'suspended_at':'2026-12-30T00:00:00Z'},
                 {'repositories':[{'id':int(ID),'full_name':p.RECEIPT_REPO},{'id':p.CODE_REPO_ID,'full_name':p.CODE_REPO}]},
                 {'permissions':{'metadata':'read','contents':'write','issues':'write'}}]
        for change in changes:
            d,c=fixtures();d['writer_installations']['cap'].update(change)
            self.assert_hold(d,c,'cap:installation_scope_unverified')
        d,c=fixtures();d['writer_installations']['critical']['installation_id']=d['writer_installations']['cap']['installation_id']
        self.assert_hold(d,c,'writer_installations_must_be_distinct')
        d,c=fixtures()
        x=d['writer_installations']['critical']
        self.assertEqual(p.require_pinned_writer_identity(d,'critical',str(x['app_id']),str(x['installation_id']),x['app_slug'],code_snapshot=c,owner_id=ID)['installation_id'],str(x['installation_id']))
        with self.assertRaisesRegex(Hold,'writer_installation_identity_unpinned'):
            p.require_pinned_writer_identity(d,'critical',str(x['app_id']),'9999',x['app_slug'],code_snapshot=c,owner_id=ID)

    def test_listing_match_is_not_authority(self):
        for d in fixtures():
            l=listing(d);self.assertTrue(p.compare_ruleset_listing(d,l))
            x=copy.deepcopy(l);x[0]['updated_at']='2026-12-30T00:01:00Z';self.assertFalse(p.compare_ruleset_listing(d,x))
            self.assertFalse(p.compare_ruleset_listing(d,l[:-1]));self.assertFalse(p.compare_ruleset_listing(d,l+[l[0]]))
    def public(self,d,c):
        main=effective('pull_request','required_status_checks','deletion','non_fast_forward')
        outside=effective('creation','update','deletion','non_fast_forward')
        lane=effective('creation','update','deletion','required_linear_history','non_fast_forward')
        return {(p.RECEIPT_REPO,''):metadata(),(p.CODE_REPO,''):{'id':p.CODE_REPO_ID,'full_name':p.CODE_REPO,'default_branch':'main'},
                 **{(r,'/rulesets?includes_parents=true&per_page=100'):listing(s) for r,s in ((p.RECEIPT_REPO,d),(p.CODE_REPO,c))},
                 (p.RECEIPT_REPO,'/tags?per_page=1'):[],(p.RECEIPT_REPO,'/releases?per_page=1'):[],
                 (p.CODE_REPO,'/rules/branches/main?per_page=100'):main,
                 (p.RECEIPT_REPO,'/rules/branches/main?per_page=100'):outside,
                 (p.RECEIPT_REPO,'/rules/branches/unexpected%2Fnested%2Fbranch?per_page=100'):outside,
                 **{(p.RECEIPT_REPO,'/rules/branches/receipts%2F'+w+'?per_page=100'):lane for w in p.WRITERS}}
    def test_exact_both_repo_metadata_and_all_lanes(self):
        d,c=fixtures();data=self.public(d,c);get=Mock(side_effect=lambda r,s:data[r,s])
        self.assertTrue(p.require_current_policy_snapshot(d,get,code_snapshot=c,owner_id=ID)['structural_pass']);self.assertEqual(get.call_count,14)
        for key,value,reason in (
            ((p.RECEIPT_REPO,''),dict(metadata(),id=123),'receipt_repository_identity_mismatch'),
            ((p.RECEIPT_REPO,'/releases?per_page=1'),[{}],'receipt_store_contains_tag_or_release'),
            ((p.RECEIPT_REPO,'/tags?per_page=1'),[{}],'receipt_store_contains_tag_or_release'),
            ((p.RECEIPT_REPO,'/rules/branches/receipts%2Fsentinel?per_page=100'),[],'required_effective_branch'),
            ((p.CODE_REPO,'/rulesets?includes_parents=true&per_page=100'),[],'ruleset_listing_changed')):
            broken=dict(data);broken[key]=value;get=Mock(side_effect=lambda r,s:broken[r,s])
            with self.assertRaisesRegex(Hold,reason):p.require_current_policy_snapshot(d,get,code_snapshot=c,owner_id=ID)
        d['rulesets'][0]['enforcement']='disabled';get=Mock()
        with self.assertRaisesRegex(Hold,'five_lane_structural_policy'):p.require_current_policy_snapshot(d,get,code_snapshot=c,owner_id=ID)
        get.assert_not_called()
    def test_env_and_identity_hold_without_network(self):
        d,c=fixtures();env={'HL_RECEIPT_CUSTODIAN_REPO_ID':ID,'HL_RECEIPT_RULESET_EXPORT_JSON':json.dumps(d),'HL_CODE_RULESET_EXPORT_JSON':json.dumps(c)}
        with patch.dict('os.environ',{},clear=True),patch.object(p,'_read_json',side_effect=AssertionError('network')):
            with self.assertRaisesRegex(Hold,'receipt_owner_repo_id_required'):p.require_current_policy_from_env()
            with self.assertRaisesRegex(Hold,'receipt_owner_repo_id_required'):p.require_receipt_repo_identity_from_env()
        with patch.dict('os.environ',env,clear=True),patch.object(p,'_read_json',side_effect=AssertionError('network')):
            with self.assertRaisesRegex(Hold,'writer_app_id_mismatch'):p.require_current_policy_from_env(writer='critical',app_id=str(p.WRITER_APP_IDS['cap']),installation_id='123',app_slug=p.WRITER_APP_SLUGS['critical'])
            with self.assertRaisesRegex(Hold,'writer_identity_without_lane'):p.require_current_policy_from_env(app_id='101')
            with self.assertRaisesRegex(Hold,'writer_installation_identity_unpinned'):p.require_pinned_writer_identity(d,'critical',str(p.WRITER_APP_IDS['critical']),'123',p.WRITER_APP_SLUGS['federal'],code_snapshot=c,owner_id=ID)
    def test_token_only_receipt_repo_and_no_code_destination(self):
        good={'total_count':1,'repositories':[{'id':int(ID),'full_name':p.RECEIPT_REPO}]}
        self.assertTrue(p.verify_receipt_token_scope(TOKEN,ID,get=lambda:good))
        for bad in ({'total_count':1,'repositories':[{'id':p.CODE_REPO_ID,'full_name':p.CODE_REPO}]},
                    {'total_count':1,'repositories':[{'id':123,'full_name':p.RECEIPT_REPO}]},
                    {'total_count':2,'repositories':good['repositories']+[{'id':p.CODE_REPO_ID,'full_name':p.CODE_REPO}]}):
            with self.assertRaisesRegex(Hold,'receipt_token_scope_mismatch'):p.verify_receipt_token_scope(TOKEN,ID,get=lambda:bad)
        with patch.object(p.subprocess,'run') as run:
            with self.assertRaisesRegex(Hold,'credential_destination_mismatch'):p._command('.', 'https://github.com/'+p.CODE_REPO+'.git',[],TOKEN)
            run.assert_not_called()
        with patch.dict('os.environ',{'HL_RECEIPT_PROMOTION_AUTHORIZED':'yes','HL_RECEIPT_CUSTODIAN_REPO_ID':ID},clear=True),patch.object(p,'verify_receipt_token_scope',return_value=True) as scope,patch.object(p,'_promote',return_value={'ok':True}) as promote:
            self.assertEqual(p.promote_live('.','cap',A,B,C,TOKEN),{'ok':True})
            scope.assert_called_once_with(TOKEN,ID)
            promote.assert_called_once_with('.','cap',A,B,C,'https://github.com/'+p.RECEIPT_REPO+'.git',TOKEN)
            scope.side_effect=Hold('receipt_token_scope_mismatch');promote.reset_mock()
            with self.assertRaises(Hold):p.promote_live('.','cap',A,B,C,TOKEN)
            promote.assert_not_called()

if __name__=='__main__':unittest.main()

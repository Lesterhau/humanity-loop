"""Offline structural checks only; no credentials, API requests or live promotion."""
import copy
import unittest
from unittest.mock import Mock,patch
from receipt_promotion import assess_ruleset_readback, compare_ruleset_listing, require_current_policy_snapshot, require_current_policy_from_env, require_pinned_writer_identity, WRITERS, WRITER_APP_IDS, WRITER_APP_SLUGS
from cap_receipt_pilot import Hold

def condition(ref):
    return {'ref_name':{'include':[ref],'exclude':[]}}

def fixture():
    # Fictional active rulesets; App IDs are the observed registration pins.
    ids=dict(WRITER_APP_IDS)
    rows=[]
    def rule(name,ref,bypass,rules):
        rows.append({'name':name,'id':len(rows)+101,'target':'branch',
                     'source_type':'Repository','source':'Lesterhau/humanity-loop',
                     'enforcement':'active','updated_at':'2026-12-30T00:00:00Z','conditions':condition(ref),
                     'bypass_actors':bypass,'rules':rules})
    rule('HL-Main-Protection','~DEFAULT_BRANCH',[],[
        {'type':'deletion'},{'type':'non_fast_forward'},
        {'type':'pull_request','parameters':{
            'required_approving_review_count':1,'dismiss_stale_reviews_on_push':True,
            'require_code_owner_review':True,'require_last_push_approval':True,
            'required_review_thread_resolution':True}},
        {'type':'required_status_checks','parameters':{'do_not_enforce_on_create':False,
            'required_status_checks':[{'context':'validate-ledger','integration_id':15368}]}}])
    rule('HL-Receipt-History-Protection','refs/heads/receipts/*',[],[
        {'type':'deletion'},{'type':'non_fast_forward'},{'type':'required_linear_history'}])
    for w in WRITERS:
        rule('HL-'+w.upper()+'-Writer-Access','refs/heads/receipts/'+w,
             [{'actor_id':ids[w],'actor_type':'Integration','bypass_mode':'always'}],
             [{'type':'creation'},{'type':'update'}])
    return {'repository':'Lesterhau/humanity-loop','default_branch':'main',
            'writer_app_ids':ids,'rulesets':rows}

class PermissionReadbackTests(unittest.TestCase):
    def assert_hold(self,snapshot,code):
        result=assess_ruleset_readback(snapshot)
        self.assertFalse(result['structural_pass'])
        self.assertIn(code,result['blockers'])
        self.assertFalse(result['remote_permission_verified'])
        self.assertFalse(result['promotion_authorized'])
    def test_structure_is_not_authority(self):
        self.assertEqual(assess_ruleset_readback(fixture()),
             {'structural_pass':True,'blockers':[],'remote_permission_verified':False,
              'promotion_authorized':False})
    def test_missing_other_lanes_and_inactive_current_shape(self):
        data=fixture();data['writer_app_ids']={'cap':5945626};data['rulesets']=data['rulesets'][:3]
        for r in data['rulesets']:r['enforcement']='disabled'
        self.assert_hold(data,'five_owner_pinned_app_ids_required')
        self.assert_hold(data,'HL-Main-Protection:inactive')
        self.assert_hold(data,'HL-SENTINEL-Writer-Access:missing_or_ambiguous')
    def test_missing_bypass_not_empty(self):
        d=fixture();del d['rulesets'][0]['bypass_actors']
        self.assert_hold(d,'HL-Main-Protection:bypass_unverified_or_wrong')
    def test_integration_scope_and_cross_lane_bypass(self):
        d=fixture();d['rulesets'][3]['bypass_actors'][0]['actor_id']=5945626
        self.assert_hold(d,'HL-CRITICAL-Writer-Access:bypass_unverified_or_wrong')
        d=fixture();d['rulesets'][2]['conditions']=condition('refs/heads/receipts/*')
        self.assert_hold(d,'HL-CAP-Writer-Access:ref_conditions_mismatch')
        d=fixture();d['rulesets'][3]['conditions']['ref_name']['exclude']=['refs/heads/receipts/critical']
        self.assert_hold(d,'HL-CRITICAL-Writer-Access:ref_conditions_mismatch')
    def test_distinct_apps_and_pinned_cap(self):
        d=fixture();d['writer_app_ids']['federal']=5945626
        self.assert_hold(d,'writer_apps_must_be_distinct')
        d=fixture();d['writer_app_ids']['cap']=102
        self.assert_hold(d,'cap_actor_mismatch')
        d=fixture();d['writer_app_ids']['critical']=999
        d['rulesets'][3]['bypass_actors'][0]['actor_id']=999
        self.assert_hold(d,'writer_actor_mismatch')
        d=fixture();d['writer_app_ids']['evidence']=True
        self.assert_hold(d,'invalid_or_missing_writer_app_id')
    def test_history_and_main_never_bypass(self):
        for i,code in [(0,'HL-Main-Protection'),(1,'HL-Receipt-History-Protection')]:
            d=fixture();d['rulesets'][i]['bypass_actors']=[{'actor_id':5945626,'actor_type':'Integration','bypass_mode':'always'}]
            self.assert_hold(d,code+':bypass_unverified_or_wrong')
    def test_main_review_and_check_source(self):
        d=fixture();d['rulesets'][0]['rules'][2]['parameters']['require_last_push_approval']=False
        self.assert_hold(d,'HL-Main-Protection:review_requirements_missing')
        d=fixture();d['rulesets'][0]['rules'][3]['parameters']['required_status_checks'][0]['integration_id']=123
        self.assert_hold(d,'HL-Main-Protection:ledger_check_unverified')
    def test_ambiguous_rule_and_wrong_repo(self):
        d=fixture();d['rulesets'].append(copy.deepcopy(d['rulesets'][2]))
        self.assert_hold(d,'ambiguous_ruleset_name')
        d=fixture();d['rulesets'][2]['source']='Other/repo'
        self.assert_hold(d,'HL-CAP-Writer-Access:scope_mismatch')
    def test_malformed_metadata_hold(self):
        self.assert_hold([], 'invalid_snapshot')
        d=fixture();d['rulesets'][2]['rules']=['creation','update']
        self.assert_hold(d,'HL-CAP-Writer-Access:rules_unverified')
        d=fixture();d['rulesets'][2]['bypass_actors']=[{'actor_id':True,'actor_type':'Integration','bypass_mode':'always'}]
        self.assert_hold(d,'HL-CAP-Writer-Access:bypass_unverified_or_wrong')

    def test_listing_match_is_not_authority(self):
        d=fixture()
        listing=[{k:r[k] for k in ('id','name','target','source_type','source','enforcement','updated_at')} for r in d['rulesets']]
        self.assertTrue(compare_ruleset_listing(d,listing))
        self.assertFalse(assess_ruleset_readback(d)['promotion_authorized'])
        changed=copy.deepcopy(listing);changed[2]['updated_at']='2026-12-30T00:01:00Z'
        self.assertFalse(compare_ruleset_listing(d,changed))
        changed=copy.deepcopy(listing);del changed[2]['updated_at']
        self.assertFalse(compare_ruleset_listing(d,changed))
        self.assertFalse(compare_ruleset_listing(d,listing[:-1]))
        self.assertFalse(compare_ruleset_listing(d,listing+[listing[-1]]))
        self.assertFalse(compare_ruleset_listing(d,[]))

    def test_pretoken_gate_uses_all_lanes_and_holds_before_get(self):
        data=fixture()
        listing=[{k:r[k] for k in ('id','name','target','source_type','source','enforcement','updated_at')} for r in data['rulesets']]
        missing=copy.deepcopy(data);missing['rulesets'][0]['enforcement']='disabled'
        get=Mock(side_effect=AssertionError('no public get on structural HOLD'))
        with self.assertRaisesRegex(Hold,'five_lane_structural_policy'):require_current_policy_snapshot(missing,get)
        get.assert_not_called()
        main=[{'type':k} for k in ('pull_request','required_status_checks','deletion','non_fast_forward')]
        lane=[{'type':k} for k in ('creation','update','deletion','required_linear_history','non_fast_forward')]
        get=Mock(side_effect=[listing,main]+[lane]*5)
        self.assertTrue(require_current_policy_snapshot(data,get)['structural_pass'])
        self.assertEqual(get.call_count,7)
        self.assertEqual(get.call_args_list[-1].args[0],'/rules/branches/receipts%2Fsentinel')
        get=Mock(side_effect=[listing,main]+[lane]*4+[lane[:-1]])
        with self.assertRaisesRegex(Hold,'required_effective_branch'):require_current_policy_snapshot(data,get)
        changed=copy.deepcopy(listing);changed[0]['updated_at']='2026-12-30T00:01:00Z'
        get=Mock(return_value=changed)
        with self.assertRaisesRegex(Hold,'ruleset_listing_changed'):require_current_policy_snapshot(data,get)
        self.assertEqual(get.call_count,1)
    def test_env_missing_never_opens_network(self):
        with patch.dict('os.environ',{},clear=True),patch('urllib.request.build_opener',side_effect=AssertionError('network')):
            with self.assertRaisesRegex(Hold,'owner_ruleset_export_required'):require_current_policy_from_env()

    def test_writer_app_pin_must_match_own_lane(self):
        data=fixture()
        actual=require_pinned_writer_identity(data,'critical',str(WRITER_APP_IDS['critical']),'123',WRITER_APP_SLUGS['critical'])
        self.assertEqual(actual,{'app_id':str(WRITER_APP_IDS['critical']),'installation_id':'123','app_slug':WRITER_APP_SLUGS['critical']})
        for wrong in ('5945626',str(WRITER_APP_IDS['federal']),'', '0'+str(WRITER_APP_IDS['critical']), str(WRITER_APP_IDS['critical'])+'\n'):
            with self.subTest(wrong=wrong),self.assertRaisesRegex(Hold,'writer_app_id_mismatch'):
                require_pinned_writer_identity(data,'critical',wrong,'123',WRITER_APP_SLUGS['critical'])
        for installation,slug in (('', WRITER_APP_SLUGS['critical']),('0',WRITER_APP_SLUGS['critical']),('123',''),('123','bad/slug'),('123',WRITER_APP_SLUGS['federal'])):
            with self.subTest(installation=installation,slug=slug),self.assertRaisesRegex(Hold,'writer_installation_identity_unpinned'):
                require_pinned_writer_identity(data,'critical',str(WRITER_APP_IDS['critical']),installation,slug)

    def test_writer_mismatch_holds_before_any_network(self):
        import json
        env={'HL_RECEIPT_RULESET_EXPORT_JSON':json.dumps(fixture())}
        with patch.dict('os.environ',env,clear=True),patch('urllib.request.build_opener',side_effect=AssertionError('network')):
            with self.assertRaisesRegex(Hold,'writer_app_id_mismatch'):
                require_current_policy_from_env(writer='critical',app_id='5945626',installation_id='123',app_slug=WRITER_APP_SLUGS['critical'])
            with self.assertRaisesRegex(Hold,'writer_identity_without_lane'):
                require_current_policy_from_env(app_id='101')

if __name__=='__main__':
    unittest.main()

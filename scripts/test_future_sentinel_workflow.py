"""Offline checks for source-only, hard-disabled Sentinel protected route."""
from pathlib import Path
import re, subprocess, unittest

ROOT=Path(__file__).resolve().parents[1]

class FutureSentinelWorkflow(unittest.TestCase):
    def setUp(self):
        content=(ROOT/'.github/workflows/ops-sentinel.yml').read_text()
        self.legacy,tail=content.split('  receipt-only:\n',1)
        self.future,self.alerts=tail.split('  receipt-alert-continuity:\n',1)
        self.shells=[]
        for block in re.findall(r'^        run: \|\n((?:^          .*\n|^\n)+)',self.future+'\n'+self.alerts,re.M):
            self.shells.append('\n'.join(line[10:] for line in block.splitlines())+'\n')

    def test_hard_disabled_and_legacy_alert_continuity_hold(self):
        selector=re.search(r'^    if: (.+)$',self.future,re.M)[1]
        self.assertTrue(selector.startswith('false && '))
        self.assertIn("github.event_name == 'schedule'",selector)
        self.assertIn("github.event_name == 'workflow_dispatch'",selector)
        self.assertNotIn('APPROVED_SHA',selector)
        self.assertNotIn('CUTOVER_MODE',selector)
        self.assertNotIn("github.event_name == 'push'",selector)
        old_selector=re.search(r'^    if: (.+)$',self.legacy.split('  watchdog:\n',1)[1],re.M)[1].strip('"')
        self.assertEqual(old_selector,'!('+selector+')')
        self.assertEqual(re.findall(r"^    - cron: '([^']+)'",self.legacy,re.M),['41 * * * *'])
        self.assertIn('permissions:\n      contents: read\n      issues: read',self.future)
        self.assertIn('environment: hl-sentinel-protected-promotion',self.future)
        hold=self.future.split('      - name: HOLD before remote promotion',1)[1].split('      - name:',1)[0]
        self.assertIn('exit 1',hold)
        self.assertNotIn('continue-on-error',hold)
        self.assertLess(self.future.index('HOLD before remote promotion'),self.future.index('id: app_token'))
        self.assertNotIn('github-script',self.future)
        for source in ['legacy watchdog','contributor SLA','Waystation alert']:
            self.assertIn(source,hold)

    def test_pin_and_credential_separation(self):
        reader=self.future.split('id: reader',1)[1].split('      - name:',1)[0]
        producer=self.future.split('id: producers',1)[1].split('      - name:',1)[0]
        candidate=self.future.split('id: candidate',1)[1].split('      - name:',1)[0]
        self.assertIn('for lane in cap critical federal evidence sentinel',reader)
        self.assertIn('hydrate_reader(',reader)
        self.assertIn('prepare_writer(repo,pins[',candidate)
        self.assertIn('steps.reader.outputs.pins',candidate)
        self.assertIn('READ_ONLY_INTAKE_TOKEN: ${{ secrets.GITHUB_TOKEN }}',producer)
        self.assertNotIn('APP_',producer)
        self.assertNotIn('SENTINEL_TOKEN',producer)
        self.assertNotIn('secrets.',reader)
        self.assertIn('private-key: ${{ secrets.HL_SENTINEL_APP_PRIVATE_KEY }}',self.future)
        self.assertIn('skip-token-revoke: false',self.future)
        self.assertLess(self.future.index('id: producers'),self.future.index('id: app_token'))
        self.assertIn('persist-credentials: false',self.future)
        self.assertEqual(self.future.count('prepareOutputs({'),1)
        self.assertEqual(self.future.count('prepare_writer(repo,pins['),1)
        self.assertEqual(self.future.count('result=promote_live('),1)
        self.assertIn('sentinel_candidate_readback_missing',self.future)
        self.assertNotIn('git push',self.future)

    def test_embedded_scripts_compile(self):
        self.assertGreaterEqual(len(self.shells),6)
        for shell in self.shells:
            result=subprocess.run(['bash','-n'],input=shell,text=True,capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr)
            for code in re.findall(r"<<'PYCODE'\n(.*?)\nPYCODE",shell,re.S):
                compile(code,'<offline-workflow-heredoc>','exec')
            for code in re.findall(r"<<'JSCODE'\n(.*?)\nJSCODE",shell,re.S):
                result=subprocess.run(['node','--check','-'],input=code,text=True,capture_output=True)
                self.assertEqual(result.returncode,0,result.stderr)

    def test_exact_producer_adapter_offline_mock(self):
        code=next(re.search(r"<<'JSCODE'\n(.*?)\nJSCODE",shell,re.S)[1] for shell in self.shells if "<<'JSCODE'" in shell)
        harness="""
const vm=require('node:vm'),assert=require('node:assert/strict');
let fetches=0,methods=0,attempts=0;
const count='https://jxtcccrlnhkcjfnwlfea.supabase.co/functions/v1/contributor-node?public_status=1';
const gh='https://api.github.com/repos/Lesterhau/humanity-loop/issues/29/comments?per_page=100&page=20';
const valid={method:'GET',redirect:'error',headers:{}};
const fakeProcess={env:{SHADOW:'/tmp/fictional',READ_ONLY_INTAKE_TOKEN:'fictional-read-only',EVENT_NAME:process.argv[2],RUN_URL:'https://example.invalid'},exitCode:0};
const result=vm.runInNewContext(process.argv[1],{
  require(name){
    if(name==='node:path')return require(name);
    if(name==='./scripts/public_methods_source')return {verifyPublishedMethods:async()=>{methods++;return {status:'verified'}}};
    if(name==='./scripts/sentinel_receipt_outputs')return {
      prepareOutputs:async(opts)=>{
        attempts++; assert.equal(opts.token,'fictional-read-only');
        assert.equal(opts.workspace,'/tmp/fictional/workspace');
        assert.equal(opts.persistFreshWatchdog,true);
        assert.equal(opts.trigger,process.argv[2]);
        await opts.verifySource();
        await opts.fetchImpl(gh,valid);
        await opts.fetchImpl(count,valid);
        assert.throws(()=>opts.fetchImpl(count,{...valid,headers:{Authorization:'Bearer fake'}}));
        assert.throws(()=>opts.fetchImpl(gh,{...valid,method:'POST'}));
        assert.throws(()=>opts.fetchImpl(gh,{...valid,redirect:'follow'}));
        assert.throws(()=>opts.fetchImpl(gh.replace('page=20','page=21'),valid));
        assert.throws(()=>opts.fetchImpl('https://example.org',valid));
        return {intakeComplete:false,outputs:{}};
      }};
    throw Error('unexpected module');
  },
  process:fakeProcess,
  fetch:async()=>{fetches++;return {};},console
});
Promise.resolve(result).then(()=>{
 if(process.argv[2]==='local'){assert.equal(attempts,0);assert.equal(methods,0);assert.equal(fetches,0);assert.equal(fakeProcess.exitCode,1);}
 else{assert.equal(attempts,1);assert.equal(methods,1);assert.equal(fetches,2);assert.equal(fakeProcess.exitCode,0);}
})
.catch(e=>{console.error(e);process.exitCode=1});
"""
        for event in ('workflow_dispatch','schedule','local'):
            with self.subTest(event=event):
                result=subprocess.run(['node','-e',harness,code,event],text=True,capture_output=True)
                self.assertEqual(result.returncode,0,result.stderr)

    def test_future_alert_job_hard_disabled_with_distinct_minimum_permission(self):
        self.assertIn("!cancelled() && false &&",self.alerts)
        self.assertIn("needs.receipt-only.outputs.remote_persisted == 'true'",self.alerts)
        self.assertIn("permissions:\n      contents: read\n      issues: write",self.alerts)
        for forbidden in ('APP_PRIVATE_KEY','SENTINEL_TOKEN','promote_live','prepareOutputs','evaluate','upload-artifact','download-artifact'):
            self.assertNotIn(forbidden,self.alerts)
        self.assertEqual(self.alerts.count('await maintainWatchdogAlert('),1)
        self.assertEqual(self.alerts.count('await maintainContributorSlaAlert('),1)
        self.assertEqual(self.alerts.count('await maintainWaystationAlert('),1)
        self.assertEqual(self.alerts.count('continue-on-error: true'),2)
        self.assertLess(self.future.index("'sentinel_candidate_readback_missing'"),self.future.index("out.write('remote_persisted=true"))
        self.assertLess(self.future.index("out.write('remote_persisted=true"),self.future.index('Preserve visible incomplete-intake status'))
        self.assertIn('== "$CANDIDATE"',self.alerts)
        self.assertIn('verified_alert_report(',self.alerts)

    def test_exact_precheckout_gate_never_falls_back_on_stale_approval(self):
        # Execute only the small, self-contained preflight shell from each
        # protected job. No external commands, credentials, source or checkout.
        for name,sections,cron,push in (
            ('ops-sentinel.yml',('receipt-only:', 'receipt-alert-continuity:'),'41 * * * *',False),
            ('evidence-integrity-backup.yml',('receipt-only:',),'23 3 * * *',True)):
            source=(ROOT/'.github/workflows'/name).read_text()
            for section in sections:
                block=source.split('  '+section+'\n',1)[1]
                selector=re.search(r'^    if: (.+)$',block,re.M)[1]
                self.assertNotIn('APPROVED_SHA',selector)
                self.assertNotIn('CUTOVER_MODE',selector)
                first=block.split('    steps:\n',1)[1].split('      - name:',2)[1]
                self.assertIn('Require exact reviewed SHA before checkout',first)
                self.assertNotIn('uses:',first)
                shell=first.split('        run: |\n',1)[1]
                shell='\n'.join(line[10:] for line in shell.splitlines())+'\n'
                pin='a'*40
                for event,slot,approved,mode,ok in (
                    ('workflow_dispatch','',pin,'receipt-only',True),('schedule',cron,pin,'receipt-only',True),
                    ('schedule','bad',pin,'receipt-only',False),('schedule',cron,'b'*40,'receipt-only',False),
                    ('workflow_dispatch','', '','receipt-only',False),('push','',pin,'receipt-only',push),
                    ('pull_request','',pin,'receipt-only',False),('schedule',cron,pin,'',False),
                    ('schedule',cron,pin,'legacy',False)):
                    with self.subTest(name=name,section=section,event=event,slot=slot,approved=approved):
                        result=subprocess.run(['bash','-s'],input=shell,text=True,capture_output=True,
                            env={'CANONICAL':pin,'APPROVED_SHA':approved,'MODE':mode,'EVENT_NAME':event,'EVENT_SCHEDULE':slot})
                        self.assertEqual(result.returncode==0,ok,result.stdout+result.stderr)

    def test_exact_current_alert_report_requires_valid_lineage_and_freshness(self):
        import json
        from datetime import datetime,timezone,timedelta
        from unittest.mock import patch
        import sentinel_receipt_reader as reader
        from cap_receipt_pilot import Hold
        A,P,C='a'*40,'b'*40,'c'*40
        t='2026-12-30T08:00:00.000Z'
        url='https://github.com/Lesterhau/humanity-loop/actions/runs/123'
        now=datetime(2026,12,30,8,1,tzinfo=timezone.utc)
        report={'schemaVersion':1,'runAt':t,'fingerprint':'abcdef012345','limitation':'test'}
        intake={'schemaVersion':1,'trigger':'workflow_dispatch','run_url':url,'checked_at':t}
        def state(r,i):
            return {reader.store.latest_path('sentinel'):json.dumps(r).encode(),reader.store.INTAKE:json.dumps(i).encode()}
        with patch.object(reader,'git',return_value=P.encode()+b'\n'),patch.object(reader.store,'verified_lane',return_value=state(report,intake)):
            self.assertEqual(reader.verified_alert_report('.',A,P,C,url,trigger='workflow_dispatch',now=now),state(report,intake)[reader.store.latest_path('sentinel')])
            with self.assertRaisesRegex(Hold,'alert_report_stale'):
                reader.verified_alert_report('.',A,P,C,url,trigger='workflow_dispatch',now=now+timedelta(minutes=31))
        # Actual schedule also passes, only when independently supplied event
        # exactly matches the stored current-run trigger.
        scheduled=dict(intake,trigger='schedule')
        with patch.object(reader,'git',return_value=P.encode()+b'\n'),patch.object(reader.store,'verified_lane',return_value=state(report,scheduled)):
            self.assertEqual(reader.verified_alert_report('.',A,P,C,url,trigger='schedule',now=now),state(report,scheduled)[reader.store.latest_path('sentinel')])
            with self.assertRaisesRegex(Hold,'alert_report_not_current_run'):
                reader.verified_alert_report('.',A,P,C,url,trigger='workflow_dispatch',now=now)
        with patch.object(reader,'git') as git,patch.object(reader.store,'verified_lane') as history:
            for event in ('local','push','',None):
                with self.subTest(event=event), self.assertRaisesRegex(Hold,'alert_trigger_unsupported'):
                    reader.verified_alert_report('.',A,P,C,url,trigger=event,now=now)
            git.assert_not_called();history.assert_not_called()
        for r,i,reason in (
            (dict(report,runAt='2026-12-30T07:00:00.000Z'),intake,'alert_report_not_current_run'),
            (report,dict(intake,run_url=url+'4'),'alert_report_not_current_run'),
            (report,dict(intake,trigger='schedule'),'alert_report_not_current_run'),
            (dict(report,fingerprint='wrong'),intake,'alert_report_invalid')):
            with patch.object(reader,'git',return_value=P.encode()+b'\n'),patch.object(reader.store,'verified_lane',return_value=state(r,i)):
                with self.assertRaisesRegex(Hold,reason):
                    reader.verified_alert_report('.',A,P,C,url,trigger='workflow_dispatch',now=now)
        with patch.object(reader,'git',return_value=A.encode()+b'\n'),patch.object(reader.store,'verified_lane') as history:
            with self.assertRaisesRegex(Hold,'alert_candidate_parent_mismatch'):
                reader.verified_alert_report('.',A,P,C,url,trigger='workflow_dispatch',now=now)
            history.assert_not_called()

if __name__=='__main__': unittest.main()

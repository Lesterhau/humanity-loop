"""Offline checks for source-only, hard-disabled Sentinel protected route."""
from pathlib import Path
import re, subprocess, unittest

ROOT=Path(__file__).resolve().parents[1]

class FutureSentinelWorkflow(unittest.TestCase):
    def setUp(self):
        content=(ROOT/'.github/workflows/ops-sentinel.yml').read_text()
        self.legacy,self.future=content.split('  receipt-only:\n',1)
        self.shells=[]
        for block in re.findall(r'^        run: \|\n((?:^          .*\n|^\n)+)',self.future,re.M):
            self.shells.append('\n'.join(line[10:] for line in block.splitlines())+'\n')

    def test_hard_disabled_and_legacy_alert_continuity_hold(self):
        selector=re.search(r'^    if: (.+)$',self.future,re.M)[1]
        self.assertTrue(selector.startswith('false && '))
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
const fakeProcess={env:{SHADOW:'/tmp/fictional',READ_ONLY_INTAKE_TOKEN:'fictional-read-only',RUN_URL:'https://example.invalid'},exitCode:0};
const result=vm.runInNewContext(process.argv[1],{
  require(name){
    if(name==='node:path')return require(name);
    if(name==='./scripts/public_methods_source')return {verifyPublishedMethods:async()=>{methods++;return {status:'verified'}}};
    if(name==='./scripts/sentinel_receipt_outputs')return {
      prepareOutputs:async(opts)=>{
        attempts++; assert.equal(opts.token,'fictional-read-only');
        assert.equal(opts.workspace,'/tmp/fictional/workspace');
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
Promise.resolve(result).then(()=>{assert.equal(attempts,1);assert.equal(methods,1);assert.equal(fetches,2);assert.equal(fakeProcess.exitCode,0)})
.catch(e=>{console.error(e);process.exitCode=1});
"""
        result=subprocess.run(['node','-e',harness,code],text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__': unittest.main()

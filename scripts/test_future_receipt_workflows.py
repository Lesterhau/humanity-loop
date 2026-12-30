"""Offline static checks; never invoke workflow steps or producers."""
from pathlib import Path
import re
import os
import subprocess
import unittest
ROOT=Path(__file__).resolve().parents[1]
LANES={
    'cap':('cap-daily-audit.yml','audit',['30 14 * * *','30 15 * * *']),
    'critical':('critical-guidance-delta.yml','detect',['23 */3 * * *']),
    'federal':('federal-policy-delta.yml','detect',['15 15 * * *','15 16 * * *']),
    'evidence':('evidence-integrity-backup.yml','metadata-triage',['23 3 * * *']),
}


class FutureReceipts(unittest.TestCase):
    def load(self,lane):
        name,legacy,cron=LANES[lane]
        text=(ROOT/'.github/workflows'/name).read_text()
        before,future=text.split('  receipt-only:\n',1)
        return before,future,legacy,cron

    def test_hard_disabled_complement_and_unchanged_cadence(self):
        for lane in LANES:
            with self.subTest(lane=lane):
                before,future,legacy,cron=self.load(lane)
                selector=re.search(r'^    if: (.+)$',future,re.M)[1]
                selector=selector.removeprefix('${{ ').removesuffix(' }}')
                self.assertTrue(selector.startswith('false && '))
                gate=before.split('  '+legacy+':\n',1)[1]
                legacy_selector=re.search(r'^    if: (.+)$',gate,re.M)[1].strip('"')
                legacy_selector=legacy_selector.removeprefix('${{ ').removesuffix(' }}')
                self.assertEqual(legacy_selector,'!('+selector+')')
                self.assertIn("github.event_name == 'workflow_dispatch'",selector)
                self.assertIn("github.ref == 'refs/heads/main'",selector)
                self.assertIn("github.repository == 'Lesterhau/humanity-loop'",selector)
                self.assertIn("github.event_name == 'schedule'",selector)
                self.assertIn("github.event_name == 'push'",selector)
                self.assertNotIn("github.event_name == 'pull_request'",selector)
                self.assertNotIn('CUTOVER_MODE',selector)
                self.assertNotIn('APPROVED_SHA',selector)
                self.assertNotIn('github.sha',selector)
                self.assertEqual(re.findall(r"^    - cron: '([^']+)'",before,re.M),cron)
                self.assertNotIn('schedule:',future)
                self.assertIn('    permissions:\n      contents: read',future)
                self.assertIn('environment: hl-'+lane+'-protected-promotion',future)
                self.assertIn('cancel-in-progress: false',before)

    def test_single_producer_scoped_token_and_promotion(self):
        for lane in LANES:
            with self.subTest(lane=lane):
                _,future,_,_=self.load(lane)
                self.assertEqual(future.count('receipt_writer_execution.py'),1)
                self.assertEqual(future.count('result=promote_live('),1)
                self.assertEqual(future.count('require_current_policy_from_env(writer='+repr(lane)),3)
                self.assertIn('--writer '+lane,future)
                self.assertIn('--event-name "$EVENT_NAME" --event-schedule "$EVENT_SCHEDULE"',future)
                self.assertEqual(future.count("if: steps.candidate.outputs.should_run == 'true'"),3)
                if lane=='evidence':
                    self.assertGreaterEqual(future.count('"$MODE" == receipt-only'),4)
                    self.assertGreaterEqual(future.count('"$APPROVED_SHA" == "$CANONICAL"'),4)
                else:
                    self.assertEqual(future.count("os.environ['CUTOVER_MODE']=='receipt-only'"),2)
                    self.assertEqual(future.count("os.environ['APPROVED_SHA']"),2)
                self.assertIn('refs/heads/receipts/'+lane,future)
                self.assertNotIn('git push',future)
                self.assertIn("result.get('remote_readback') is True",future)
                self.assertIn("app-id: '5945626'" if lane=='cap' else 'app-id: ${{ steps.candidate.outputs.app_id }}',future)
                self.assertIn('private-key: ${{ secrets.HL_'+lane.upper()+'_APP_PRIVATE_KEY }}',future)
                self.assertIn('skip-token-revoke: false',future)
                self.assertIn('repositories: humanity-loop',future)
                self.assertIn('persist-credentials: false',future)
                self.assertLess(future.index('receipt_writer_execution.py'),future.index('id: app_token'))
                self.assertNotIn('secrets.',future.split('id: app_token')[0])
                self.assertIn('PINNED_ANCHOR',future)
                self.assertIn('class NoRedirect',future)
                self.assertIn('token_scope_',future)
                if lane=='critical':
                    self.assertLess(future.index("out.write('remote_persisted=true"),future.index('if: steps.promote.outputs.remote_persisted'))

    def test_precheckout_pin_and_mode_fail_closed_in_pure_shell(self):
        sha='a'*40
        for lane in LANES:
            _,future,_,cron=self.load(lane)
            first=future.split('    steps:\n',1)[1].split('      - name:',2)[1]
            self.assertIn('APPROVED_SHA: ${{ vars.HL_'+lane.upper()+'_CUTOVER_APPROVED_SHA }}',first)
            self.assertIn('vars.HL_'+lane.upper()+'_CUTOVER_MODE',first)
            self.assertNotIn('uses:',first)
            shell=re.search(r'^        run: \|\n((?:^          .*\n|^\n)+)',first,re.M)[1]
            shell='\n'.join(line[10:] for line in shell.splitlines())+'\n'
            for event,slot,mode,pin,ok in (
                ('workflow_dispatch','','receipt-only',sha,True),
                ('push','','receipt-only',sha,True),
                ('schedule',cron[0],'receipt-only',sha,True),
                ('schedule','* * * * *','receipt-only',sha,False),
                ('pull_request','','receipt-only',sha,False),
                ('schedule',cron[0],'',sha,False),
                ('schedule',cron[0],'legacy',sha,False),
                ('schedule',cron[0],'receipt-only','b'*40,False),
                ('schedule',cron[0],'receipt-only','',False)):
                env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'CANONICAL':sha,'APPROVED_SHA':pin,
                     'MODE':mode,'CUTOVER_MODE':mode,'EVENT_NAME':event,'EVENT_SCHEDULE':slot}
                r=subprocess.run(['bash','-c',shell],env=env,text=True,capture_output=True)
                self.assertEqual(r.returncode==0,ok,(lane,event,slot,mode,pin,r.stderr))

    def test_embedded_scripts_compile_without_execution(self):
        for lane in LANES:
            _,future,_,_=self.load(lane)
            for shell in re.findall(r'^        run: \|\n((?:^          .*\n|^\n)+)',future,re.M):
                shell='\n'.join(line[10:] for line in shell.splitlines())+'\n'
                with self.subTest(lane=lane):
                    result=subprocess.run(['bash','-n'],input=shell,text=True,capture_output=True)
                    self.assertEqual(result.returncode,0,result.stderr)
                    for code in re.findall(r"<<'(PY(?:CODE)?)'\n(.*?)\n\1",shell,re.S):
                        compile(code[1],'<offline-workflow-heredoc>','exec')


if __name__=='__main__':
    unittest.main()

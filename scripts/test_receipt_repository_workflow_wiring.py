"""Offline source proof of the proposed receipt-custody split. No commands
from workflow producers, metadata adapters, Git network or token APIs run."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
LANES={'cap':'cap-daily-audit.yml','critical':'critical-guidance-delta.yml',
       'federal':'federal-policy-delta.yml','evidence':'evidence-integrity-backup.yml',
       'sentinel':'ops-sentinel.yml'}
RECEIPTS='https://github.com/Lesterhau/humanity-loop-receipts.git'
CODE='https://github.com/Lesterhau/humanity-loop.git'

class ReceiptRepositoryWiring(unittest.TestCase):
    def source(self,lane):
        return (ROOT/'.github/workflows'/LANES[lane]).read_text()

    def test_fixed_data_destination_and_no_code_repository_token(self):
        for lane in LANES:
            with self.subTest(lane=lane):
                text=self.source(lane)
                before,future=text.split('  receipt-only:\n',1)
                self.assertIn('false && ',future.splitlines()[0])
                self.assertIn("github.repository == 'Lesterhau/humanity-loop'",future)
                self.assertIn('ref: ${{ github.sha }}',future)
                self.assertNotIn('1392281143',future)
                self.assertNotIn('github.repository_id',future)
                self.assertNotIn('186378327',future)
                self.assertEqual(re.findall(r'^          repositories: (.*)$',future,re.M),['humanity-loop-receipts'])
                self.assertIn('skip-token-revoke: false',future)
                self.assertIn('rows[0].get(\'full_name\')==\'Lesterhau/humanity-loop-receipts\'',future)
                self.assertIn('str(rows[0][\'id\'])==os.environ[\'HL_RECEIPT_CUSTODIAN_REPO_ID\']',future)
                lines=[l for l in text.splitlines() if 'fetch --no-tags' in l and '/receipts/' in l]
                self.assertTrue(lines)
                self.assertTrue(all(RECEIPTS in l and CODE not in l and 'http.followRedirects=false' in l for l in lines))
                self.assertIn('git push origin HEAD:main',before)
                self.assertNotIn('git push',future)
                self.assertIn('HL_CODE_RULESET_EXPORT_JSON: ${{ vars.HL_CODE_RULESET_EXPORT_JSON }}',future)
                self.assertEqual(future.count('HL_CODE_RULESET_EXPORT_JSON: ${{ vars.HL_CODE_RULESET_EXPORT_JSON }}'),3)
                self.assertEqual(future.count("'receipt_repository_pin_changed'"),2)
                self.assertIn('receipt_repo_id=%s',future)
                if lane=='cap':
                    self.assertIn('OWNER_INSTALLATION_ID: ${{ vars.HL_CAP_INSTALLATION_ID }}',future)
                    self.assertIn("os.environ['APP_INSTALLATION']==os.environ['PINNED_INSTALLATION_ID']",future)

    def test_shadow_target_identity_precedes_explicit_read(self):
        for lane in LANES:
            before=self.source(lane).split('  receipt-only:\n',1)[0]
            for block in before.split('      - name:'):
                if RECEIPTS not in block:continue
                with self.subTest(lane=lane,name=block.splitlines()[0]):
                    self.assertIn("github.event_name == 'workflow_dispatch'",block)
                    self.assertIn("SHADOW_MODE == 'verify-only'",block)
                    self.assertIn('HL_RECEIPT_CUSTODIAN_REPO_ID: ${{ vars.HL_RECEIPT_CUSTODIAN_REPO_ID }}',block)
                    self.assertLess(block.index('require_receipt_repo_identity_from_env()'),block.index(RECEIPTS))
                    self.assertNotIn('APP_PRIVATE_KEY',block)

    def test_exact_scope_expression_accepts_only_pinned_data_repo(self):
        # Evaluate only the literal local validation expression, no imports,
        # transport, credentials or workflow commands from the live script.
        def require(ok,reason):
            if not ok:raise ValueError(reason)
        pin='700001'
        good={'id':int(pin),'full_name':'Lesterhau/humanity-loop-receipts'}
        cases=[({'total_count':1,'repositories':[good]},True),
               ({'total_count':1,'repositories':[dict(good,full_name='Lesterhau/humanity-loop')]},False),
               ({'total_count':1,'repositories':[dict(good,id=700002)]},False),
               ({'total_count':1,'repositories':[dict(good,id=True)]},False),
               ({'total_count':True,'repositories':[good]},False),
               ({'total_count':2,'repositories':[good,dict(good,id=700002)]},False),
               ({'total_count':1,'repositories':[]},False)]
        import os
        from types import SimpleNamespace
        for lane in LANES:
            text=self.source(lane)
            block=re.search(r"^          rows=scope.get\('repositories'\)\n((?:^          .*\n)+?)^          result=promote_live",text,re.M)[0]
            block=block.rsplit('          result=promote_live',1)[0]
            code='\n'.join(line[10:] for line in block.splitlines())
            for scope,ok in cases:
                with self.subTest(lane=lane,scope=scope):
                    try:
                        exec(compile(code,'<offline-scope-expression>','exec'),{'scope':scope,'require':require,'os':SimpleNamespace(environ={'HL_RECEIPT_CUSTODIAN_REPO_ID':pin})})
                        observed=True
                    except ValueError: observed=False
                    self.assertEqual(observed,ok)

    def test_sentinel_keeps_canonical_alert_and_intake_credentials(self):
        text=self.source('sentinel')
        future,alerts=text.split('  receipt-alert-continuity:\n',1)
        self.assertIn('READ_ONLY_INTAKE_TOKEN: ${{ secrets.GITHUB_TOKEN }}',future)
        self.assertIn('api\\.github\\.com\\/repos\\/Lesterhau\\/humanity-loop\\/issues',future)
        self.assertIn('HOLD before remote promotion',future)
        self.assertIn('issues: write',alerts)
        self.assertNotIn('APP_PRIVATE_KEY',alerts)
        self.assertNotIn('SENTINEL_TOKEN',alerts)
        self.assertIn('github-token: ${{ secrets.GITHUB_TOKEN }}',alerts)
        self.assertIn('receipt_repo_id: ${{ steps.reader.outputs.receipt_repo_id }}',future)
        self.assertIn('PINNED_RECEIPT_REPO_ID: ${{ needs.receipt-only.outputs.receipt_repo_id }}',alerts)
        self.assertIn('https://github.com/Lesterhau/humanity-loop-receipts/blob/receipts/sentinel/runtime/ops-sentinel/latest.json',alerts)
        self.assertLess(alerts.index('require_receipt_repo_identity_from_env()'),alerts.index(RECEIPTS))

    def test_embedded_shell_and_python_compile_without_execution(self):
        for lane in LANES:
            text=self.source(lane)
            for raw in re.findall(r'^        run: \|\n((?:^          .*\n|^\n)+)',text,re.M):
                shell='\n'.join(line[10:] for line in raw.splitlines())+'\n'
                result=subprocess.run(['bash','-n'],input=shell,text=True,capture_output=True)
                self.assertEqual(result.returncode,0,result.stderr)
                for code in re.findall(r"<<'(PY(?:CODE)?)'\n(.*?)\n\1",shell,re.S):
                    compile(code[1],'<offline-workflow-heredoc>','exec')

if __name__=='__main__':unittest.main()

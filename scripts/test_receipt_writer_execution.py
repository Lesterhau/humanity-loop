"""Single producer invocation; fixtures only, no network or remote writes."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from cap_receipt_pilot import Hold, git
from cap_daily_audit import build_report, write_report
import receipt_writer_execution as writer
import test_cap_receipt_pilot as cap_fixture

A, P, C = 'a' * 40, 'b' * 40, 'c' * 40
NOW = '2026-12-30T00:00:00Z'


def receipt(lane):
    common = {'schemaVersion': 1, 'runAt': NOW}
    if lane == 'cap':
        return build_report([], NOW)
    if lane in ('critical', 'federal'):
        n = 3 if lane == 'critical' else 17
        return dict(common, sourcesConfigured=n, sourcesChecked=n,
                    changesDetected=0, changes=[], failuresCount=0, failures=[])
    return dict(common, status='ok', clinicalConclusions=None, nativeAppDeployStateSynced=False,
                candidateFindingsCount=0, candidateFindings=[], failuresCount=0, failures=[],
                coverageGapsCount=0, coverageGaps=[])


class WriterExecutionTests(unittest.TestCase):
    def exercise(self, lane, *, data=None, rc=0, archive=True, changed=True, verify=True,
                 extra=None, expect_hold=None):
        script, directory, latest, flags = writer.LANES[lane]
        name = 'runtime/' + directory + '/' + latest
        data = receipt(lane) if data is None else data
        raw = json.dumps(data).encode()
        old = b'prior receipt' if changed else raw
        with tempfile.TemporaryDirectory() as d:
            workspace = Path(d) / 'new'

            def hydrate(repo, w, a, p, root):
                self.assertEqual((w, a, p), (lane, A, P))
                (root / name).parent.mkdir(parents=True)
                (root / name).write_bytes(old)
                return {name: old}

            def run(argv):
                self.assertEqual(argv, [writer.sys.executable, str(writer.ROOT/'scripts'/script),
                                        '--output-dir', str(workspace/'runtime'/directory), *flags])
                self.assertEqual((workspace/name).read_bytes(), old)
                (workspace/name).write_bytes(raw)
                if lane == 'cap' and archive:
                    path = workspace/'runtime'/directory/'runs'/'2026-12-30.json'
                    path.parent.mkdir()
                    path.write_bytes(raw)
                if extra:
                    extra(workspace)
                return rc

            producer = Mock(side_effect=run)
            with patch.object(writer, 'hydrate_lane', side_effect=hydrate) as hydrated, \
                 patch.object(writer, 'prepare_lane', return_value=C) as prepared, \
                 patch.object(writer, 'verified_lane', return_value={name:raw if verify else b'wrong'}) as verified:
                if expect_hold:
                    with self.assertRaisesRegex(Hold, expect_hold):
                        writer.prepare_writer(Path(d), lane, A, P, workspace, producer=producer)
                    if verify:
                        prepared.assert_not_called()
                    else:
                        verified.assert_called_once()
                    result = None
                else:
                    result = writer.prepare_writer(Path(d), lane, A, P, workspace, producer=producer)
                    self.assertEqual(result['candidate'], C)
                    prepared.assert_called_once_with(Path(d), lane, A, P, workspace)
                    verified.assert_called_once_with(Path(d), lane, A, C)
                producer.assert_called_once()
                hydrated.assert_called_once()
                return result

    def test_four_fixed_producers_once(self):
        for lane in writer.LANES:
            with self.subTest(lane=lane):
                self.assertFalse(self.exercise(lane)['fail_after_promotion'])

    def test_critical_partial_and_all_failed_persist_then_fail(self):
        for n, rc in ((1,0), (3,2)):
            data = receipt('critical')
            data.update(sourcesChecked=3-n, failuresCount=n, failures=[{}]*n)
            self.assertTrue(self.exercise('critical', data=data, rc=rc)['fail_after_promotion'])
        self.exercise('critical', rc=2, expect_hold='critical_exit_receipt_mismatch')
        self.exercise('critical', data=data, rc=0, expect_hold='critical_exit_receipt_mismatch')

    def test_federal_all_failed_holds_before_candidate(self):
        data = receipt('federal')
        data.update(failuresCount=17, failures=[{}]*17)
        self.exercise('federal', data=data, rc=2, expect_hold='producer_exit_hold')

    def test_evidence_partial_does_not_claim_coverage(self):
        data = receipt('evidence')
        data.update(status='partial', failuresCount=1, failures=[{}])
        self.assertEqual(set(self.exercise('evidence', data=data)), {'candidate','fail_after_promotion'})

    def test_cap_archive_missing_and_stale_receipt(self):
        self.exercise('cap', archive=False, expect_hold='workspace_file_required')
        self.exercise('cap', changed=False, expect_hold='producer_did_not_refresh_receipt')
        def mismatch(workspace):
            (workspace/'runtime/cap-daily-audit/runs/2026-12-30.json').write_bytes(b'other')
        self.exercise('cap', extra=mismatch, expect_hold='cap_producer_archive_mismatch')

    def test_claims_and_schema_checked(self):
        for lane, field, value, error in (
            ('critical','changes',[{'severity':'critical'}],'critical_producer_claim'),
            ('federal','changes',[{'reviewStatus':'verified','legalConclusion':'yes'}],'federal_producer_claim'),
            ('evidence','clinicalConclusions','made up','evidence_producer_claim'),
            ('evidence','schemaVersion',True,'receipt_shape')):
            data = receipt(lane)
            data[field] = value
            if field == 'changes':
                data['changesDetected'] = len(value)
            self.exercise(lane, data=data, expect_hold=error)

    def test_candidate_readback_and_unsupported_writer(self):
        self.exercise('cap', verify=False, expect_hold='producer_candidate_readback_mismatch')
        p = Mock()
        with self.assertRaisesRegex(Hold,'unsupported_writer'):
            writer.prepare_writer('.', 'sentinel', A, P, 'unused', producer=p)
        p.assert_not_called()

    def test_off_scope_and_symlink(self):
        self.exercise('cap', extra=lambda w: (w/'outside.txt').write_text('no'),
                      expect_hold='unexpected_receipt_path')
        self.exercise('evidence', extra=lambda w: (w/'outside').symlink_to('/tmp'),
                      expect_hold='unsafe_workspace_path')

    def test_producer_environment_has_no_workflow_credentials(self):
        with patch.object(writer.subprocess, 'run', return_value=Mock(returncode=0)) as run, \
             patch.dict(writer.os.environ, {'GITHUB_TOKEN':'fictional-secret','GITHUB_OUTPUT':'fictional-output'}):
            self.assertEqual(writer.run_producer(['fixture']), 0)
            self.assertNotIn('GITHUB_TOKEN',run.call_args.kwargs['env'])
            self.assertNotIn('GITHUB_OUTPUT',run.call_args.kwargs['env'])

    def test_actual_cap_producer_entry_and_storage_no_ref_changes(self):
        case = cap_fixture.PilotTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        refs = git(case.repo,'for-each-ref','--format=%(objectname) %(refname)')
        ws = case.root/'new'
        def fake(argv):
            self.assertEqual(Path(argv[1]).name,'cap_daily_audit.py')
            write_report(build_report([], case.day+'T13:00:00Z'), Path(argv[3]))
            return 0
        p = Mock(side_effect=fake)
        result = writer.prepare_writer(case.repo,'cap',case.prior,case.prior,ws,producer=p)
        p.assert_called_once()
        state = writer.verified_lane(case.repo,'cap',case.prior,result['candidate'])
        self.assertEqual(state['runtime/cap-daily-audit/runs/'+case.day+'.json'], case.raw)
        self.assertEqual(state['runtime/cap-daily-audit/latest.json'], (ws/'runtime/cap-daily-audit/latest.json').read_bytes())
        self.assertEqual(git(case.repo,'for-each-ref','--format=%(objectname) %(refname)'),refs)


if __name__ == '__main__':
    unittest.main()

"""Offline future scheduling, no live sources or receipt promotion."""
from datetime import datetime, timezone, timedelta
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import receipt_writer_execution as writer
from cap_receipt_pilot import Hold, git
import test_critical_guidance_cutover as guidance

A,P='a'*40,'b'*40
NAME='runtime/critical-guidance-delta/latest-run.json'
NOW=datetime(2026,12,30,12,tzinfo=timezone.utc)
def receipt(age,complete=True):
    return {'runAt':(NOW-timedelta(hours=age)).isoformat().replace('+00:00','Z'),
            'sourcesConfigured':3,'sourcesChecked':3 if complete else 2,
            'failuresCount':0 if complete else 1,'failures':[] if complete else [{}]}


class FutureCadence(unittest.TestCase):
    def test_daily_exact_dst_slots(self):
        cases=[(datetime(2026,1,15,15,tzinfo=timezone.utc),1),
               (datetime(2026,7,15,14,tzinfo=timezone.utc),0),
               (datetime(2026,3,8,6,59,tzinfo=timezone.utc),1),
               (datetime(2026,3,8,7,tzinfo=timezone.utc),0),
               (datetime(2026,11,1,5,59,tzinfo=timezone.utc),0),
               (datetime(2026,11,1,6,tzinfo=timezone.utc),1)]
        for lane,slots in writer.DAILY_SLOTS.items():
            for now,correct in cases:
                for i,slot in enumerate(slots):
                    self.assertEqual(writer.scheduled_due(lane,'schedule',slot,now=now),i==correct)
                self.assertFalse(writer.scheduled_due(lane,'schedule','wrong',now=now))
            with self.assertRaises(Hold):
                writer.scheduled_due(lane,'schedule',slots[0],now=datetime(2026,7,1))

    def test_existing_manual_push_and_evidence_schedule_only(self):
        for lane in writer.LANES:
            self.assertTrue(writer.scheduled_due(lane,'workflow_dispatch'))
            self.assertTrue(writer.scheduled_due(lane,'push'))
            self.assertFalse(writer.scheduled_due(lane,'pull_request'))
            self.assertFalse(writer.scheduled_due(lane,'unknown'))
        self.assertTrue(writer.scheduled_due('evidence','schedule','23 3 * * *'))
        self.assertFalse(writer.scheduled_due('evidence','schedule','24 3 * * *'))

    def test_critical_exact_anchored_receipt_and_partial_threshold(self):
        for age,complete,due in ((4.99,True,False),(5,True,True),(2.99,False,False),(3,False,True)):
            data=receipt(age,complete)
            raw=json.dumps(data).encode()
            with patch.object(writer,'_workspace_file',return_value=raw) as checked, patch.object(Path,'read_text',return_value=raw.decode()) as read:
                self.assertEqual(writer.scheduled_due('critical','schedule',writer.CRITICAL_SLOT,now=NOW,
                    workspace=Path('/fake/verified'),prior_state={NAME:raw}),due)
                checked.assert_called_once_with(Path('/fake/verified'),NAME)
                read.assert_called_once_with(encoding='utf-8')
            self.assertFalse(writer.scheduled_due('critical','schedule','wrong',now=NOW))
        with patch.object(writer,'_workspace_file',return_value=b'mismatch'),patch.object(Path,'read_text') as read:
            with self.assertRaisesRegex(Hold,'critical_cadence_receipt_mismatch'):
                writer.scheduled_due('critical','schedule',writer.CRITICAL_SLOT,now=NOW,
                    workspace=Path('/fake/verified'),prior_state={NAME:b'exact'})
            read.assert_not_called()

    def test_skipped_daily_never_hydrates_or_invokes_producer(self):
        for lane,event,slot in [('cap','schedule','30 14 * * *'),('federal','schedule','15 15 * * *'),
                               ('critical','pull_request',''),('critical','schedule','wrong'),
                               ('evidence','schedule','24 3 * * *')]:
            producer=Mock()
            with patch.object(writer,'hydrate_lane') as hydrate,patch.object(writer,'prepare_lane') as prepare:
                result=writer.prepare_writer('.',lane,A,P,'unused',producer=producer,event_name=event,
                                             event_schedule=slot,now=NOW)
                self.assertIsNone(result['candidate'])
                self.assertFalse(result['fail_after_promotion'])
                hydrate.assert_not_called();producer.assert_not_called();prepare.assert_not_called()

    def test_not_due_critical_hydrates_exact_once_no_scan_or_candidate(self):
        raw=json.dumps(receipt(1)).encode()
        producer=Mock()
        with patch.object(writer,'hydrate_lane',return_value={NAME:raw}) as hydrate, \
             patch.object(writer,'_workspace_file',return_value=raw),patch.object(Path,'read_text',return_value=raw.decode()), \
             patch.object(writer,'prepare_lane') as prepare:
            result=writer.prepare_writer('.', 'critical', A,P,'unused',producer=producer,event_name='schedule',
                                         event_schedule=writer.CRITICAL_SLOT,now=NOW)
            self.assertIsNone(result['candidate']);self.assertFalse(result['fail_after_promotion'])
            hydrate.assert_called_once();producer.assert_not_called();prepare.assert_not_called()

    def test_due_critical_runs_one_existing_producer_path(self):
        raw=json.dumps(receipt(5)).encode();producer=Mock(return_value=1)
        with patch.object(writer,'hydrate_lane',return_value={NAME:raw}) as hydrate, \
             patch.object(writer,'_workspace_file',return_value=raw),patch.object(Path,'read_text',return_value=raw.decode()), \
             patch.object(writer,'prepare_lane') as prepare:
            with self.assertRaisesRegex(Hold,'producer_exit_hold'):
                writer.prepare_writer('.', 'critical', A,P,'unused',producer=producer,event_name='schedule',
                                     event_schedule=writer.CRITICAL_SLOT,now=NOW)
            hydrate.assert_called_once();producer.assert_called_once();prepare.assert_not_called()

    def test_cli_skip_emits_explicit_false_and_no_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'output'
            script=Path(writer.__file__)
            args=[sys.executable,str(script),'--repo',str(Path(d)/'missing'),'--writer','cap',
                  '--anchor',A,'--prior',P,'--workspace',str(Path(d)/'workspace')]
            env={**os.environ,'GITHUB_OUTPUT':str(out)}
            missing=subprocess.run(args,env=env,capture_output=True,text=True)
            self.assertNotEqual(missing.returncode,0)
            self.assertFalse(out.exists())
            skip=subprocess.run(args+['--event-name','schedule','--event-schedule','bogus'],
                                env=env,capture_output=True,text=True)
            self.assertEqual(skip.returncode,0,skip.stderr)
            self.assertEqual(out.read_text(),'should_run=false\ncandidate=\nfail_after_promotion=false\n')
            self.assertFalse((Path(d)/'workspace').exists())

    def test_real_anchored_critical_schedule_skip_then_due_without_ref_change(self):
        case=guidance.GuidanceCutover()
        case.setUp();self.addCleanup(case.doCleanups)
        refs=git(case.repo,'for-each-ref','--format=%(objectname) %(refname)')
        when=case.start+timedelta(hours=5)
        def produce(argv):
            self.assertEqual(Path(argv[1]).name,'critical_guidance_delta.py')
            case.produce(Path(argv[3]),when,lambda url:'Synthetic scheduled update '+url)
            return 0
        producer=Mock(side_effect=produce)
        base=Path(case.tmp.name)
        skipped=writer.prepare_writer(case.repo,'critical',case.seed,case.seed,base/'not-due',
            producer=producer,event_name='schedule',event_schedule=writer.CRITICAL_SLOT,
            now=when-timedelta(seconds=1))
        self.assertIsNone(skipped['candidate'])
        producer.assert_not_called()
        result=writer.prepare_writer(case.repo,'critical',case.seed,case.seed,base/'due',
            producer=producer,event_name='schedule',event_schedule=writer.CRITICAL_SLOT,now=when)
        producer.assert_called_once()
        self.assertFalse(result['fail_after_promotion'])
        final=writer.verified_lane(case.repo,'critical',case.seed,result['candidate'])
        self.assertEqual(json.loads(final[NAME])['runAt'],when.isoformat().replace('+00:00','Z'))
        self.assertEqual(git(case.repo,'for-each-ref','--format=%(objectname) %(refname)'),refs)


if __name__=='__main__':
    unittest.main()

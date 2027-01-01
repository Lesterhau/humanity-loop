"""Real CAP producer, synthetic public alert fixtures and disposable local Git."""
import json
import subprocess
import tempfile
import unittest
from datetime import datetime,timezone
from unittest.mock import patch
from pathlib import Path
from cap_daily_audit import build_report,write_report
from cap_receipt_pilot import git,seed,propose,load,read_latest,Hold,LATEST,PREFIX

class PilotTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.repo=self.root/'repo';self.repo.mkdir()
        self.g('init','-q','-b','main')
        clock=patch('cap_receipt_pilot.trusted_now',return_value=datetime(2026,11,25,16,tzinfo=timezone.utc))
        clock.start();self.addCleanup(clock.stop)
        self.day='2026-11-25'
        self.stamp=self.day+'T12:00:00Z'
        self.raw=self.produce(self.stamp)
        self.put(LATEST,self.raw)
        self.put(PREFIX+'runs/'+self.day+'.json',self.raw)
        self.put(PREFIX+'reviews/human.json',b'{"review":"preserve"}\n')
        self.put('AGENTS.md',b'canonical code\n')
        self.g('add','-A');self.g('commit','-qm','synthetic main')
        self.main=self.g('rev-parse','HEAD')
        self.prior=seed(self.repo,self.main)
    def g(self,*args):
        return git(self.repo,*args).decode().strip()
    def put(self,path,raw):
        p=self.repo/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    def produce(self,stamp,features=None):
        latest,_=write_report(build_report(features or [],stamp),self.root/'producer')
        return latest.read_bytes()
    def later(self):
        return self.produce(self.day+'T13:00:00.123456Z',[{'properties':{'event':'Synthetic fixture'}}])
    def test_seed_only_machine_receipts(self):
        self.assertEqual(set(load(self.repo,self.prior,only=True)),
            {LATEST,PREFIX+'runs/'+self.day+'.json'})
        self.assertEqual(self.g('rev-parse','main'),self.main)
    def test_actual_producer_two_runs_same_day_preserve_history(self):
        first=self.later();next_head=propose(self.repo,self.prior,first)
        second=self.produce(self.day+'T14:00:00Z')
        final=propose(self.repo,next_head,second)
        old=load(self.repo,self.prior,only=True);new=load(self.repo,final,only=True)
        self.assertEqual(new[PREFIX+'runs/'+self.day+'.json'],old[PREFIX+'runs/'+self.day+'.json'])
        self.assertEqual(len(new),4)
        self.assertEqual(read_latest(self.repo,final),second)
        self.assertEqual(self.g('rev-parse',final+'^'),next_head)
        self.assertEqual(self.g('rev-parse','main'),self.main)
    def test_single_report_shadow_parity_same_day(self):
        import hashlib
        from receipt_state_store import prepare_cap_shadow
        before=git(self.repo,'for-each-ref','--format=%(objectname) %(refname)')
        workspace=self.root/'shadow'
        report=build_report([{'properties':{'event':'Synthetic first'}}],self.day+'T13:00:00Z')
        latest,archive=write_report(report,workspace/PREFIX)
        raw=latest.read_bytes()
        result=prepare_cap_shadow(self.repo,self.main,self.prior,self.prior,workspace)
        self.assertEqual(result['receipt_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertTrue(result['canonical_parity'])
        self.assertFalse(result['remote_promoted'])
        self.assertEqual(result['historical_archives'],2)
        self.assertEqual(read_latest(self.repo,result['candidate']),raw)
        self.assertEqual(git(self.repo,'for-each-ref','--format=%(objectname) %(refname)'),before)
        # Emulate the existing legacy same-day canonical archive overwrite.
        self.put(LATEST,raw);self.put(PREFIX+'runs/'+self.day+'.json',raw)
        self.g('add','-A');self.g('commit','-qm','synthetic legacy second receipt')
        canonical=self.g('rev-parse','HEAD')
        second=build_report([],self.day+'T14:00:00Z')
        latest,archive=write_report(second,workspace/PREFIX)
        second_raw=latest.read_bytes()
        again=prepare_cap_shadow(self.repo,canonical,self.prior,result['candidate'],workspace)
        self.assertEqual(again['historical_archives'],3)
        self.assertEqual(read_latest(self.repo,again['candidate']),second_raw)
        self.assertEqual(load(self.repo,again['candidate'],only=True)[PREFIX+'runs/'+self.day+'.json'][1],self.raw)
        self.assertEqual(self.g('rev-parse','main'),canonical)
        # The producer may not hand the candidate builder divergent bytes.
        archive.write_bytes(raw)
        with self.assertRaisesRegex(Hold,'cap_shadow_producer_archive_mismatch'):
            prepare_cap_shadow(self.repo,canonical,self.prior,result['candidate'],workspace)
        with self.assertRaisesRegex(Hold,'cap_shadow_latest_mismatch'):
            prepare_cap_shadow(self.repo,canonical,self.prior,self.prior,workspace)
        print('CAP_SINGLE_REPORT_SHADOW_PARITY_PASSED archives=3 same_day=true remote=false')

    def test_disposable_promotion_exact_parent(self):
        from receipt_promotion import promote_disposable,promote_live
        candidate=propose(self.repo,self.prior,self.later())
        source=self.root/'bare-source';remote=self.root/'bare-remote'
        self.g('clone','--bare','--no-local',str(self.repo),str(source))
        git(source,'fetch','--no-tags',str(self.repo),candidate)
        remote.mkdir();git(remote,'init','--bare','-q')
        target='refs/heads/receipts/cap'
        git(source,'push',str(remote),self.prior+':'+target)
        with patch.dict('os.environ',{'HL_RECEIPT_PROMOTION_AUTHORIZED':'no'}):
            with self.assertRaisesRegex(Hold,'live_promotion_not_authorized'):
                promote_live(source,'cap',self.prior,self.prior,candidate,None)
        r=promote_disposable(source,'cap',self.prior,self.prior,candidate,remote)
        self.assertTrue(r['remote_readback'])
        with self.assertRaisesRegex(Hold,'remote_stale_prior'):
            promote_disposable(source,'cap',self.prior,self.prior,candidate,remote)
        with self.assertRaisesRegex(Hold,'candidate_not_direct_fast_forward'):
            promote_disposable(source,'cap',self.prior,candidate,self.prior,remote)
        self.assertEqual(git(remote,'rev-parse',target).decode().strip(),candidate)
        print('CAP_DISPOSABLE_PROMOTION_PASSED remote=local exact_parent=true')

    def test_exact_replay_idempotent(self):
        raw=self.later();head=propose(self.repo,self.prior,raw)
        self.assertEqual(propose(self.repo,head,raw),head)
    def test_clock_regression(self):
        with self.assertRaisesRegex(Hold,'receipt_time_regression'):
            propose(self.repo,self.prior,self.produce(self.day+'T11:00:00Z'))
    def test_future_report_rejected_and_valid_report_still_accepted(self):
        self.g('update-ref','refs/heads/receipt-test',self.prior,'0'*40)
        with self.assertRaisesRegex(Hold,'future_receipt'):
            propose(self.repo,self.prior,self.produce('2099-01-01T00:00:00Z'))
        self.assertEqual(self.g('rev-parse','receipt-test'),self.prior)
        valid=self.later()
        self.assertEqual(read_latest(self.repo,propose(self.repo,self.prior,valid)),valid)
    def test_future_seed_rejected(self):
        raw=self.produce('2099-01-01T00:00:00Z')
        self.put(LATEST,raw);self.put(PREFIX+'runs/2099-01-01.json',raw)
        self.g('add','-A');self.g('commit','-qm','future seed')
        with self.assertRaisesRegex(Hold,'future_seed_receipt'):
            seed(self.repo,self.g('rev-parse','HEAD'))
    def test_preexisting_future_prior_holds(self):
        raw=self.produce('2099-01-01T00:00:00Z')
        with patch('cap_receipt_pilot.trusted_now',return_value=datetime(2099,1,1,tzinfo=timezone.utc)):
            poisoned=propose(self.repo,self.prior,raw)
        with self.assertRaisesRegex(Hold,'future_prior_receipt_hold'):
            propose(self.repo,poisoned,self.later())
    def test_same_timestamp_conflict(self):
        with self.assertRaisesRegex(Hold,'conflicting_same_timestamp'):
            propose(self.repo,self.prior,self.produce(self.stamp,[{'properties':{'event':'Synthetic'}}]))
    def test_wrong_source(self):
        x=json.loads(self.later());x['source']='https://example.invalid'
        with self.assertRaisesRegex(Hold,'receipt_source'):
            propose(self.repo,self.prior,json.dumps(x).encode())
    def test_count_mismatch(self):
        x=json.loads(self.later());x['bySeverity']['error']+=1
        with self.assertRaisesRegex(Hold,'severity_counts'):
            propose(self.repo,self.prior,json.dumps(x).encode())
    def test_duplicate_json(self):
        with self.assertRaisesRegex(Hold,'duplicate_key'):
            propose(self.repo,self.prior,b'{"schemaVersion":1,"schemaVersion":2}')
    def test_code_tree_not_receipt_branch(self):
        with self.assertRaisesRegex(Hold,'unexpected_receipt_path'):
            propose(self.repo,self.main,self.later())
    def test_stale_compare_and_swap(self):
        self.g('update-ref','refs/heads/receipt-test',self.prior,'0'*40)
        a=propose(self.repo,self.prior,self.later())
        b=propose(self.repo,self.prior,self.produce(self.day+'T15:00:00Z'))
        self.g('update-ref','refs/heads/receipt-test',a,self.prior)
        with self.assertRaises(subprocess.CalledProcessError):
            self.g('update-ref','refs/heads/receipt-test',b,self.prior)
        self.assertEqual(self.g('rev-parse','receipt-test'),a)
    def test_manual_review_untouched(self):
        propose(self.repo,self.prior,self.later())
        self.assertEqual((self.repo/PREFIX/'reviews/human.json').read_bytes(),b'{"review":"preserve"}\n')
    def test_ref_name_not_commit(self):
        with self.assertRaisesRegex(Hold,'immutable_commit_required'):
            propose(self.repo,'main',self.later())

    def test_wrong_dated_archive_rejected(self):
        self.put(PREFIX+'runs/2026-11-23.json',self.raw)
        self.g('add','-A');self.g('commit','-qm','incorrect archive date')
        with self.assertRaisesRegex(Hold,'archive_date_mismatch'):
            seed(self.repo,self.g('rev-parse','HEAD'))
    def test_wrong_versioned_archive_rejected(self):
        self.put(PREFIX+'runs/20261125T120000000000Z-'+'a'*64+'.json',self.raw)
        self.g('add','-A');self.g('commit','-qm','incorrect archive digest')
        with self.assertRaisesRegex(Hold,'archive_digest_or_time_mismatch'):
            seed(self.repo,self.g('rev-parse','HEAD'))
    def test_latest_not_archived_rejected(self):
        self.put(LATEST,self.later())
        self.g('add','-A');self.g('commit','-qm','latest missing archive')
        with self.assertRaisesRegex(Hold,'latest_not_archived'):
            seed(self.repo,self.g('rev-parse','HEAD'))
    def test_unknown_machine_path_rejected(self):
        self.put(PREFIX+'unclassified.json',self.raw)
        self.g('add','-A');self.g('commit','-qm','unclassified receipt')
        with self.assertRaisesRegex(Hold,'unexpected_seed_path'):
            seed(self.repo,self.g('rev-parse','HEAD'))

    def test_historical_rehearsal_detached_checkout_without_refs(self):
        self.g('checkout','--detach',self.main)
        self.g('update-ref','-d','refs/heads/main',self.main)
        self.assertEqual(git(self.repo,'for-each-ref','--format=%(objectname) %(refname)'),b'')
        self.assertEqual(load(self.repo,seed(self.repo,self.main),only=True),
                         load(self.repo,self.main,only=False))
        self.assertEqual(git(self.repo,'for-each-ref','--format=%(objectname) %(refname)'),b'')
        self.assertEqual(self.g('rev-parse','HEAD'),self.main)
        self.assertEqual(self.g('status','--porcelain'),'')
        
if __name__=='__main__':unittest.main()


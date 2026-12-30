"""Exercise actual offline CLI with disposable local immutable commits."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI=Path(__file__).with_name('review_receipt_source_pin.py').resolve()
DATA='runtime/cap-daily-audit/latest.json'
PRODUCER='scripts/cap_daily_audit.py'
SHARED='scripts/receipt_promotion.py'
SENTINEL_INPUT='AUTOMATION-PROMPT.md'

class SourcePinReview(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.repo=Path(self.tmp.name)/'repo';self.repo.mkdir()
        self.env={'PATH':'/usr/bin:/bin','LANG':'C','GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0',
                  'GIT_AUTHOR_NAME':'Offline fixture','GIT_AUTHOR_EMAIL':'fixture@example.invalid',
                  'GIT_COMMITTER_NAME':'Offline fixture','GIT_COMMITTER_EMAIL':'fixture@example.invalid'}
        self.git('init','-q','--initial-branch=main')
        for name,raw in ((DATA,'{}'),(PRODUCER,'# fictional'),(SHARED,'# shared'),(SENTINEL_INPUT,'policy')):self.write(name,raw)
        self.old=self.commit('baseline')
    def git(self,*args):
        return subprocess.run(['git','-C',str(self.repo),'-c','protocol.allow=never',*args],env=self.env,check=True,capture_output=True,text=True,timeout=10).stdout.strip()
    def write(self,name,raw):
        path=self.repo/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(raw);return path
    def commit(self,message):
        self.git('add','-A');self.git('commit','-qm',message);return self.git('rev-parse','HEAD')
    def review(self,old,new,code=0,repo=None):
        refs=self.git('show-ref');status=self.git('status','--porcelain=v1');head=self.git('rev-parse','HEAD')
        result=subprocess.run([sys.executable,'-B',str(CLI),'--repo',str(repo or self.repo),'--old',old,'--new',new],env=self.env,capture_output=True,text=True,timeout=30)
        self.assertEqual(result.returncode,code,result.stderr+result.stdout)
        self.assertEqual(self.git('show-ref'),refs);self.assertEqual(self.git('status','--porcelain=v1'),status);self.assertEqual(self.git('rev-parse','HEAD'),head)
        data=json.loads(result.stdout);self.assertFalse(data['authorization_granted']);self.assertFalse(data['pin_changed']);return data
    def test_same_sha_and_untracked_do_not_change_exact_pin(self):
        self.write('scripts/untracked.py','untracked')
        data=self.review(self.old,self.old);self.assertTrue(data['same_commit']);self.assertFalse(data['runtime_review_required']);self.assertFalse(data['pin_review_required']);self.assertEqual(data['changes'],[])
    def test_receipt_only_reports_same_observed_source_but_requires_new_pin_review(self):
        self.write(DATA,'{"fictional":true}');new=self.commit('receipt change')
        data=self.review(self.old,new);self.assertEqual(data['classification'],'no_executable_change_observed');self.assertTrue(data['pin_review_required']);self.assertFalse(data['runtime_review_required']);self.assertEqual(data['changes'][0]['category'],'known_legacy_receipt_data')
    def test_exact_known_producer_and_transitive_shared_dependency(self):
        self.write(PRODUCER,'# changed');self.write(SHARED,'# changed shared');new=self.commit('source change')
        data=self.review(self.old,new);self.assertTrue(data['runtime_review_required']);self.assertEqual((data['old_pin'],data['new_pin']),(self.old,new))
        changes={r['path']:r for r in data['changes']}
        self.assertEqual(changes[PRODUCER]['affected_lanes'],['cap','sentinel']);self.assertEqual(len(changes[SHARED]['affected_lanes']),5)
        self.assertTrue(all(x['old_blob']!=x['new_blob'] for x in changes.values()))
    def test_input_and_unknown_paths_do_not_get_safe_classification(self):
        self.write(SENTINEL_INPUT,'new policy');self.write('unknown.md','unreviewed');self.write('scripts/new.py','unknown executable');new=self.commit('unknowns')
        data=self.review(self.old,new);changes={r['path']:r for r in data['changes']}
        self.assertEqual(changes[SENTINEL_INPUT]['category'],'canonical_runtime_input');self.assertEqual(changes[SENTINEL_INPUT]['affected_lanes'],['sentinel'])
        self.assertEqual(changes['unknown.md']['category'],'unclassified_path_review_required');self.assertEqual(changes['scripts/new.py']['category'],'unclassified_executable_or_workflow')
    def test_mode_and_rename_fail_conservatively(self):
        os.chmod(self.repo/DATA,0o755);self.git('mv',PRODUCER,'renamed.py');new=self.commit('mode and rename')
        data=self.review(self.old,new);changes={r['path']:r for r in data['changes']}
        self.assertTrue(data['runtime_review_required']);self.assertEqual(changes[DATA]['new_mode'],'100755');self.assertNotEqual(changes[DATA]['category'],'known_legacy_receipt_data')
        self.assertEqual(changes[PRODUCER]['status'],'D');self.assertEqual(changes['renamed.py']['status'],'A')
    def test_symlink_and_nonforward_or_missing_sha_hold(self):
        (self.repo/DATA).unlink();(self.repo/DATA).symlink_to('../../not-real');first=self.commit('symlink')
        data=self.review(self.old,first);self.assertTrue(data['runtime_review_required']);self.assertEqual(data['changes'][0]['new_mode'],'120000')
        self.git('checkout','--detach',self.old);self.write('other','branch');other=self.commit('divergent')
        self.assertEqual(self.review(first,other,2)['classification'],'hold')
        for pin in ('main','f'*40):self.assertEqual(self.review(self.old,pin,2)['classification'],'hold')

    def test_local_replacement_refs_and_external_diff_ignored(self):
        self.write(DATA,'{"fictional":true}');new=self.commit('receipt')
        self.git('replace',self.old,new)
        self.git('config','diff.external','/no/such/tool')
        data=self.review(self.old,new)
        self.assertFalse(data['runtime_review_required'])
        self.assertEqual([x['path'] for x in data['changes']],[DATA])
        self.assertEqual(data['changes'][0]['status'],'M')
    def test_sentinel_affected_by_integrated_rehearsal_dependencies(self):
        for name in ('scripts/cap_receipt_consumer.py','scripts/evidence_integrity_backup.py','scripts/test_evidence_integrity_backup.py','scripts/monitor_cadence_gate.py'):
            self.write(name,'# fictional shared source')
        data=self.review(self.old,self.commit('integrated dependency change'))
        self.assertTrue(all('sentinel' in x['affected_lanes'] for x in data['changes']))
    def test_subdirectory_relative_config_cannot_omit_changed_paths(self):
        self.write(DATA,'{"changed":true}');self.write(PRODUCER,'# new code');new=self.commit('two changes')
        self.git('config','diff.relative','true')
        data=self.review(self.old,new,repo=self.repo/'runtime')
        self.assertTrue(data['runtime_review_required'])
        self.assertEqual({x['path'] for x in data['changes']},{DATA,PRODUCER})
    def test_local_graft_metadata_holds(self):
        (self.repo/'.git/info/grafts').write_text(self.old+'\n')
        self.assertEqual(self.review(self.old,self.old,2)['reason'],'local_git_grafts_not_allowed')
    def test_unrecognized_snapshot_path_is_not_safe(self):
        self.write('runtime/critical-guidance-delta/snapshots/unknown.json','{}');new=self.commit('unknown snapshot')
        self.assertTrue(self.review(self.old,new)['runtime_review_required'])

if __name__=='__main__':unittest.main()

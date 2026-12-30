"""Exercise the shared storage adapter with the existing real-producer fixtures."""
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime,timedelta,timezone
from cap_receipt_pilot import git,Hold
import receipt_state_store as store
import test_critical_guidance_cutover as guidance
import test_federal_policy_cutover as federal
import test_remaining_receipt_cutover as remaining
from test_evidence_integrity_backup import lookup

class StorageTests(unittest.TestCase):
    def exercise(self,writer,case,initial,updated):
        # Seed exact synthetic canonical commit, then only local data-only refs.
        # The real-producer fixture may already have written the updated event
        # into its working tree. Restore the exact initial state before seeding.
        for path in store.PREFIX.values():
            # Only the selected writer's local fixture namespace is cleared.
            if path==store.PREFIX[writer]:
                import shutil
                shutil.rmtree(case.repo/path,ignore_errors=True)
        if writer=='sentinel':
            import shutil
            shutil.rmtree(case.repo/store.R,ignore_errors=True)
        for path,raw in initial.items():
            p=case.repo/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        git(case.repo,'add','-A');git(case.repo,'commit','--allow-empty','-qm','seed canonical state')
        main=git(case.repo,'rev-parse','HEAD').decode().strip()
        anchor=store.seed(case.repo,writer,main)
        ref='refs/heads/receipt-test-'+writer
        git(case.repo,'update-ref',ref,anchor,'0'*40)
        self.assertEqual(store.verified_state(case.repo,writer,anchor,anchor),initial)
        self.assertEqual(store.advance_local(case.repo,writer,ref,anchor,initial),anchor)
        # The production workflow adapter consumes the same producer output,
        # with no second scan or mutation of any ref during preparation.
        import tempfile
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            workspace=Path(td)
            for name,raw in updated.items():
                dest=workspace/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
            if writer in ('critical','evidence','sentinel'):
                manual=workspace/(store.R+'resolutions/owner.json' if writer=='sentinel' else store.PREFIX[writer]+'reviews/owner.json')
                manual.parent.mkdir(parents=True,exist_ok=True);manual.write_text('{}')
            refs=git(case.repo,'for-each-ref','--format=%(objectname) %(refname)')
            shadow=store.prepare_shadow(case.repo,writer,main,anchor,anchor,workspace)
            self.assertTrue(shadow['canonical_parity'])
            self.assertFalse(shadow['remote_promoted'])
            self.assertEqual(shadow['receipt_sha256'],hashlib.sha256(updated[store.latest_path(writer)]).hexdigest())
            self.assertEqual(store.verified_lane(case.repo,writer,anchor,shadow['candidate']),updated)
            self.assertEqual(git(case.repo,'for-each-ref','--format=%(objectname) %(refname)'),refs)
            # Exercise the actual promotion transport over two disposable
            # bare Git repositories; no GitHub token or network is involved.
            from receipt_promotion import promote_disposable
            with tempfile.TemporaryDirectory() as bare:
                source=Path(bare)/'source';remote=Path(bare)/'remote'
                git(case.repo,'clone','--bare','--no-local',str(case.repo),str(source))
                git(source,'fetch','--no-tags',str(case.repo),shadow['candidate'])
                remote.mkdir();git(remote,'init','--bare','-q')
                target='refs/heads/receipts/'+writer
                git(source,'push',str(remote),anchor+':'+target)
                result=promote_disposable(source,writer,anchor,anchor,shadow['candidate'],remote)
                self.assertTrue(result['remote_readback'])
                self.assertTrue(result['changed'])
                self.assertEqual(git(remote,'rev-parse',target).decode().strip(),shadow['candidate'])
                with self.assertRaisesRegex(Hold,'remote_stale_prior'):
                    promote_disposable(source,writer,anchor,anchor,shadow['candidate'],remote)
                result=promote_disposable(source,writer,anchor,shadow['candidate'],shadow['candidate'],remote)
                self.assertFalse(result['changed'])
                with self.assertRaisesRegex(Hold,'candidate_not_direct_fast_forward'):
                    promote_disposable(source,writer,anchor,shadow['candidate'],anchor,remote)
                self.assertEqual(git(remote,'rev-parse',target).decode().strip(),shadow['candidate'])
            with self.assertRaisesRegex(Hold,'shadow_canonical_baseline_mismatch'):
                store.prepare_shadow(case.repo,writer,main,anchor,shadow['candidate'],workspace)
        head=store.advance_local(case.repo,writer,ref,anchor,updated)
        self.assertNotEqual(head,anchor)
        self.assertEqual(store.verified_state(case.repo,writer,anchor,head),updated)
        self.assertEqual(git(case.repo,'rev-parse','main').decode().strip(),main)
        with self.assertRaises(subprocess.CalledProcessError):store.advance_local(case.repo,writer,ref,anchor,updated)
        with self.assertRaises(Hold):store.propose(case.repo,writer,head,{**updated,'AGENTS.md':b'{}'})
        with self.assertRaises(Hold):store.advance_local(case.repo,writer,'refs/heads/main',head,updated)
        with self.assertRaises(Hold):store.verified_state(case.repo,writer,anchor,main)
        self.assertEqual(git(case.repo,'rev-parse',ref).decode().strip(),head)
        return anchor,head

    def test_four_actual_producer_state_paths(self):
        # Fixed future-in-fixture timestamps are compared to a simulated host clock,
        # not trusted from the report. No source network calls.
        class Fixed(datetime):
            @classmethod
            def now(cls,tz=None):return datetime(2026,12,3,tzinfo=timezone.utc)
        with patch.object(store,'datetime',Fixed):
            for writer,cls in [('critical',guidance.GuidanceCutover),('federal',federal.FederalCutover)]:
                case=cls();case.setUp();self.addCleanup(case.doCleanups)
                initial=case.prior
                case.produce(case.root,case.start+timedelta(days=1),lambda url:'Synthetic revision '+url)
                updated=case.read_state(case.root)
                anchor,head=self.exercise(writer,case,initial,updated)
                events=[k for k in updated if '/events/' in k]
                self.assertTrue(events)
                with self.assertRaises(Hold):store.propose(case.repo,writer,head,{k:v for k,v in updated.items() if k!=events[0]})
                poisoned=dict(updated);p=store.latest_path(writer);r=json.loads(poisoned[p]);r['runAt']='2099-01-01T00:00:00Z';poisoned[p]=json.dumps(r).encode()
                with self.assertRaisesRegex(Hold,'future_receipt'):store.propose(case.repo,writer,head,poisoned)
            case=remaining.RemainingCutover();case.setUp();self.addCleanup(case.doCleanups)
            names={n for n in remaining.FILES if n.startswith(remaining.EVIDENCE)}
            case.produce(case.a,lookup(),'2026-11-25T03:23:00Z')
            initial=case.read(case.a,names)
            case.produce(case.a,lookup(),'2026-11-26T03:23:00Z')
            updated=case.read(case.a,names)
            _,head=self.exercise('evidence',case,initial,updated)
            q=store.E+'review-queue.json';bad=dict(updated);obj=json.loads(bad[q]);obj['items'][0]['status']='accepted';bad[q]=json.dumps(obj).encode()
            with self.assertRaisesRegex(Hold,'review_queue_changed_or_removed'):store.propose(case.repo,'evidence',head,bad)
            case=remaining.RemainingCutover();case.setUp();self.addCleanup(case.doCleanups)
            names={remaining.SENTINEL,remaining.RECIPROCAL}
            case.sentinel(case.a,'2026-11-25T04:41:00Z',False);case.reciprocal(case.a,'2026-11-25T04:41:00Z')
            initial=case.read(case.a,names)
            case.sentinel(case.a,'2026-11-25T05:41:00Z',True)
            updated=case.read(case.a,names)
            self.exercise('sentinel',case,initial,updated)
        print('SHARED_RECEIPT_STORAGE_CANDIDATE_PASSED four_writers=4 local_cas=true no_main_write=true')


class IntegratedCutoverTests(unittest.TestCase):
    """One repository, five scoped writers, actual combined watchdog consumer.

    Offline synthetic input only. No remote, production ref, credentials, or
    live workflow modification. The anchors are synthetic, not independent
    attestation or authorization for the real migration.
    """
    def test_integrated_five_writer_shadow_cutover(self):
        import tempfile
        import shutil
        import cap_receipt_pilot as cap
        from cap_receipt_consumer import verified_latest
        from cap_daily_audit import build_report,write_report
        from monitor_cadence_gate import scan_due

        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        root=Path(tmp.name);repo=root/'repository';repo.mkdir()
        git(repo,'init','-q','-b','main')
        (repo/'AGENTS.md').write_text('synthetic immutable code\n')
        now=datetime(2026,11,26,13,tzinfo=timezone.utc)
        first=datetime(2026,11,25,12,tzinfo=timezone.utc)
        class Fixed(datetime):
            @classmethod
            def now(cls,tz=None):return now
        node=shutil.which('node')
        self.assertIsNotNone(node)
        script=Path(__file__).with_name('ops_sentinel.js').resolve()
        def materialize(state,target):
            for path,raw in state.items():
                f=target/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
        canonical=root/'canonical-heartbeat';canonical.mkdir()
        worker='runtime/ops/hourly-worker.json'
        def heartbeat(when):
            stamp=when.isoformat().replace('+00:00','Z')
            materialize({worker:json.dumps({'schemaVersion':1,'status':'worked',
                'runAt':stamp,'lastVerifiedAt':stamp}).encode()},canonical)
        heartbeat(first)
        def watchdog(receipts,when):
            # Separate on-disk synthetic heartbeat and verified detector paths.
            # A missing detector cannot fall back to a canonical old receipt.
            target=Path(tempfile.mkdtemp(dir=root))
            materialize(receipts,target)
            cmd="""const s=require(process.argv[1]),now=Number(process.argv[2]);
process.stdout.write(JSON.stringify(s.evaluateVerified(now,process.argv[3],process.argv[4])));"""
            return json.loads(subprocess.run([node,'-e',cmd,str(script),str(int(when.timestamp()*1000)),
                str(canonical),str(target)],capture_output=True,check=True,timeout=15,
                env={'PATH':'/usr/bin:/bin','LANG':'C'}).stdout)
        def cap_report(when):
            stamp=when.isoformat().replace('+00:00','Z')
            latest,_=write_report(build_report([],stamp),root/'cap-producer')
            return latest.read_bytes()

        g=guidance.GuidanceCutover();g.setUp();self.addCleanup(g.doCleanups)
        f=federal.FederalCutover();f.setUp();self.addCleanup(f.doCleanups)
        e=remaining.RemainingCutover();e.setUp();self.addCleanup(e.doCleanups)
        names={n for n in remaining.FILES if n.startswith(remaining.EVIDENCE)}
        e.produce(e.a,lookup(),'2026-11-25T12:00:00Z')
        initial={'critical':g.prior,'federal':f.prior,'evidence':e.read(e.a,names)}
        cap_initial=cap_report(first)
        materialize({cap.LATEST:cap_initial,cap.PREFIX+'runs/2026-11-25.json':cap_initial},repo)
        for state in initial.values():materialize(state,repo)
        e.reciprocal(repo,'2026-11-18T12:00:00Z')
        baseline=watchdog({cap.LATEST:cap_initial,**{store.latest_path(k):v[store.latest_path(k)] for k,v in initial.items()}},first)
        self.assertEqual(baseline['status'],'healthy')
        initial['sentinel']={remaining.SENTINEL:(json.dumps(baseline,indent=2)+'\n').encode(),
                            remaining.RECIPROCAL:(repo/remaining.RECIPROCAL).read_bytes()}
        materialize(initial['sentinel'],repo)
        # Canonical worker self-report is not part of any receipt lane.
        heartbeat(now)
        materialize({worker:(canonical/worker).read_bytes()},repo)
        git(repo,'add','-A');git(repo,'commit','-qm','synthetic canonical seed')
        main=git(repo,'rev-parse','main').decode().strip()
        refs={w:'refs/heads/receipt-test-'+w for w in ('cap',*initial)}
        import contextlib,io,sys
        def cli(operation,writer,*args):
            output=io.StringIO()
            argv=['receipt_state_store.py',operation,'--repo',str(repo),'--writer',writer,*map(str,args)]
            with patch.object(sys,'argv',argv),contextlib.redirect_stdout(output):
                store.main()
            return output.getvalue().strip()
        def pinned(w):
            return ['--anchor',anchors[w],'--head',anchors[w]]
        with patch.object(store,'datetime',Fixed),patch.object(cap,'trusted_now',return_value=now):
            before_refs=git(repo,'for-each-ref','--format=%(objectname) %(refname)')
            seeds={w:json.loads(cli('seed',w,'--canonical',main)) for w in refs}
            self.assertTrue(all(s['canonical']==main and s['remote_promoted'] is False and s['writer']==w for w,s in seeds.items()))
            self.assertEqual(git(repo,'for-each-ref','--format=%(objectname) %(refname)'),before_refs)
            anchors={w:s['candidate_anchor'] for w,s in seeds.items()}
            for w,a in anchors.items():git(repo,'update-ref',refs[w],a,'0'*40)
            # Generate real producer updates from the seeded state, without
            # any live network requests or production data.
            workspaces={w:root/('workspace-'+w) for w in anchors}
            for w,a in anchors.items():
                hydrated=json.loads(cli('hydrate',w,*pinned(w),'--workspace',workspaces[w]))
                self.assertEqual(hydrated['head'],a)
                self.assertEqual(hydrated['files'],seeds[w]['files'])
            with self.assertRaisesRegex(Hold,'workspace_must_be_new'):
                store.hydrate_lane(repo,'cap',anchors['cap'],anchors['cap'],workspaces['cap'])
            next_time=datetime(2026,11,26,12,tzinfo=timezone.utc)
            gdir=workspaces['critical']/store.G
            fdir=workspaces['federal']/store.F
            g.produce(gdir,next_time,lambda url:'Synthetic revised '+url)
            f.produce(fdir,next_time,lambda url:'Synthetic revised '+url)
            e.produce(workspaces['evidence'],lookup(),'2026-11-26T12:00:00Z',append_only=True)
            updated={'critical':g.read_state(gdir),'federal':f.read_state(fdir),'evidence':e.read(workspaces['evidence'],names)}
            cap_latest,_=write_report(build_report([],next_time.isoformat().replace('+00:00','Z')),workspaces['cap']/cap.PREFIX)
            cap_next=cap_latest.read_bytes()
            heads={}
            for w in ('cap','critical','federal','evidence'):
                candidate=cli('candidate',w,*pinned(w),'--workspace',workspaces[w])
                check=json.loads(cli('verify',w,'--anchor',anchors[w],'--head',candidate))
                self.assertEqual(check['head'],candidate)
                self.assertEqual(git(repo,'rev-parse',refs[w]).decode().strip(),anchors[w])
                git(repo,'update-ref',refs[w],candidate,anchors[w])
                heads[w]=candidate
            verified={cap.LATEST:store.verified_lane(repo,'cap',anchors['cap'],heads['cap'])[cap.LATEST]}
            for w,state in updated.items():
                readback=store.verified_lane(repo,w,anchors[w],heads[w])
                self.assertEqual(readback,state)
                verified[store.latest_path(w)]=readback[store.latest_path(w)]
                materialize(readback,root/'verified-consumer')
                with self.assertRaises(subprocess.CalledProcessError):
                    store.advance_local(repo,w,refs[w],anchors[w],state)
            self.assertEqual(verified[cap.LATEST],cap_next)
            self.assertFalse(scan_due(root/'verified-consumer'/store.latest_path('critical'),'schedule',next_time+timedelta(hours=4)))
            heartbeat(now)
            # Even a plausible worker report in the migrated workspace cannot
            # substitute for the separate canonical self-report.
            worker_bytes=(canonical/worker).read_bytes()
            (canonical/worker).unlink()
            self.assertEqual(watchdog({**verified,worker:worker_bytes},now)['checks'][4]['status'],'warning')
            heartbeat(now)
            healthy=watchdog(verified,now)
            self.assertEqual(healthy['status'],'healthy')
            self.assertEqual([x['status'] for x in healthy['checks']],['ok']*5)
            # Future reusable reader/writer path, no active workflow or remote.
            from sentinel_receipt_reader import hydrate_reader,prepare_writer,verified_alert_report
            future=root/'future-verified'
            allheads={**heads,'sentinel':anchors['sentinel']}
            before=git(repo,'for-each-ref','--format=%(objectname) %(refname)')
            with self.assertRaises(Hold):
                hydrate_reader(repo,main,anchors,{**allheads,'critical':heads['federal']},root/'bad-future')
            self.assertFalse((root/'bad-future').exists())
            meta=hydrate_reader(repo,main,anchors,allheads,future)
            self.assertEqual(meta['detector_files'],4)
            self.assertEqual(meta['sentinel_files'],2)
            self.assertTrue(meta['worker_present'])
            self.assertEqual((future/'canonical'/worker).read_bytes(),(repo/worker).read_bytes())
            self.assertFalse((future/'verified'/worker).exists())
            for p,raw in verified.items():self.assertEqual((future/'verified'/p).read_bytes(),raw)
            js=Path(__file__).with_name('sentinel_receipt_outputs.js').resolve()
            cmd="""const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),s=require(process.argv[1]),now=Number(process.argv[3]);
let reads=0,methods=0;
const opts={workspace:process.argv[2],now,trigger:'workflow_dispatch',runUrl:'https://github.com/Lesterhau/humanity-loop/actions/runs/123',persistFreshWatchdog:true,verifySource:async()=>{methods++;throw Error('offline fixture')},
fetchImpl:async(url)=>{reads++;let value;
if(url.includes('public_status'))value={checked_at:new Date(now).toISOString(),registered_nodes:0,submissions:0,awaiting_review:0,accepted:0,available_tasks:0};
else if(url.includes('/comments?'))value=[];
else {const number=Number(url.split('/').pop());value={number,state:'open',comments:0};}
return new Response(JSON.stringify(value),{status:200});}};
(async()=>{for(const name of ['canonical/runtime/ops/hourly-worker.json','sentinel/runtime/ops-sentinel/latest.json']){
const p=path.join(opts.workspace,name),raw=fs.readFileSync(p);
fs.appendFileSync(p,' ');await assert.rejects(()=>s.prepareOutputs(opts),/sentinel_input_changed/);
assert.equal(reads,0);assert.equal(methods,0);fs.writeFileSync(p,raw);
}
const r=await s.prepareOutputs(opts);assert.equal(r.intakeComplete,true);
assert.equal(r.reciprocalRan,true);assert.equal(reads,7);assert.equal(methods,1);
await assert.rejects(()=>s.prepareOutputs(opts),/EEXIST/);assert.equal(reads,7);assert.equal(methods,1);
console.log(JSON.stringify(r));})().catch(e=>{console.error(e);process.exitCode=1});"""
            result=subprocess.run([node,'-e',cmd,str(js),str(future),str(int(now.timestamp()*1000))],
                                  capture_output=True,check=True,timeout=15,env={'PATH':'/usr/bin:/bin','LANG':'C'})
            produced=json.loads(result.stdout.splitlines()[-1])
            self.assertTrue(produced['watchdogChanged']);self.assertFalse(produced['remotePromoted'])
            # A self-consistent altered input manifest and completion marker
            # cannot substitute different canonical/detector bytes.
            import hashlib
            manifest_path=future/'.hl-sentinel-reader.json'
            marker_path=future/'sentinel'/'.hl-sentinel-completed.json'
            original_manifest=manifest_path.read_bytes(); original_marker=marker_path.read_bytes()
            tampered=future/'verified'/store.latest_path('critical')
            original_input=tampered.read_bytes()
            tampered.write_bytes(original_input+b' ')
            altered=json.loads(original_manifest)
            altered['input_sha256']['verified'][store.latest_path('critical')]=hashlib.sha256(tampered.read_bytes()).hexdigest()
            manifest_path.write_text(json.dumps(altered,sort_keys=True)+"\n")
            marker=json.loads(original_marker)
            marker['reader_manifest_sha256']=hashlib.sha256(manifest_path.read_bytes()).hexdigest()
            marker_path.write_text(json.dumps(marker)+"\n")
            with self.assertRaisesRegex(Hold,'sentinel_hydrated_pin_mismatch'):
                prepare_writer(repo,main,anchors,allheads,future)
            manifest_path.write_bytes(original_manifest);marker_path.write_bytes(original_marker)
            with self.assertRaisesRegex(Hold,'sentinel_input_changed'):
                prepare_writer(repo,main,anchors,allheads,future)
            tampered.write_bytes(original_input)
            candidate=prepare_writer(repo,main,anchors,allheads,future)
            with self.assertRaisesRegex(Hold,'sentinel_candidate_already_attempted'):
                prepare_writer(repo,main,anchors,allheads,future)
            verified_writer=store.verified_lane(repo,'sentinel',anchors['sentinel'],candidate)
            self.assertEqual(set(verified_writer),{remaining.SENTINEL,remaining.RECIPROCAL,store.INTAKE})
            self.assertTrue(json.loads(verified_writer[store.INTAKE])['complete'])
            report=verified_alert_report(repo,anchors['sentinel'],anchors['sentinel'],candidate,
                'https://github.com/Lesterhau/humanity-loop/actions/runs/123',trigger='workflow_dispatch',now=now)
            self.assertEqual(report,verified_writer[remaining.SENTINEL])
            self.assertEqual(json.loads(report)['runAt'],json.loads(verified_writer[store.INTAKE])['checked_at'])
            with self.assertRaisesRegex(Hold,'alert_report_stale'):
                verified_alert_report(repo,anchors['sentinel'],anchors['sentinel'],candidate,
                    'https://github.com/Lesterhau/humanity-loop/actions/runs/123',trigger='workflow_dispatch',now=now+timedelta(minutes=31))
            for p,raw in verified_writer.items():self.assertEqual((future/'sentinel'/p).read_bytes(),raw)
            self.assertEqual(git(repo,'for-each-ref','--format=%(objectname) %(refname)'),before)
            # Reject a wrong ancestry and prove that the combined watchdog
            # exposes the missing lane, even though main has an older receipt.
            with self.assertRaises(Hold):
                store.verified_state(repo,'critical',anchors['critical'],heads['federal'])
            unavailable=dict(verified);unavailable.pop(store.latest_path('critical'))
            materialize({store.latest_path('critical'):verified[store.latest_path('critical')]},canonical)
            failure=watchdog(unavailable,now)
            self.assertEqual(failure['status'],'critical')
            self.assertEqual(failure['checks'][2]['status'],'critical')
            self.assertEqual(watchdog(verified,now+timedelta(hours=13))['checks'][2]['status'],'critical')
            # Execute the real weekly producer using canonical documents and
            # the hydrated receipt workspace; no external source fetch.
            reciprocal=Path(__file__).with_name('reciprocal_audit.js').resolve()
            cmd="""const r=require(process.argv[1]);r.main(new Date(process.argv[4]),process.argv[2],async()=>{throw Error('synthetic unavailable')},process.argv[3]).then(x=>process.stdout.write(JSON.stringify({ran:x.ran,status:x.receipt.publicMethods.status}))).catch(e=>{console.error(e);process.exitCode=1})"""
            def run_reciprocal():
                out=subprocess.run([node,'-e',cmd,str(reciprocal),str(repo),str(workspaces['sentinel']),now.isoformat()],capture_output=True,check=True,timeout=15,env={'PATH':'/usr/bin:/bin','LANG':'C'}).stdout
                return json.loads(out.splitlines()[-1])
            self.assertEqual(run_reciprocal(),{'ran':True,'status':'unverified'})
            self.assertEqual(run_reciprocal(),{'ran':False,'status':'unverified'})
            self.assertEqual((repo/remaining.RECIPROCAL).read_bytes(),initial['sentinel'][remaining.RECIPROCAL])
            sentinel={remaining.SENTINEL:(json.dumps(healthy,indent=2)+'\n').encode(),
                      remaining.RECIPROCAL:(workspaces['sentinel']/remaining.RECIPROCAL).read_bytes()}
            self.assertNotEqual(sentinel[remaining.RECIPROCAL],initial['sentinel'][remaining.RECIPROCAL])
            materialize(sentinel,workspaces['sentinel'])
            heads['sentinel']=cli('candidate','sentinel',*pinned('sentinel'),'--workspace',workspaces['sentinel'])
            self.assertEqual(json.loads(cli('verify','sentinel','--anchor',anchors['sentinel'],'--head',heads['sentinel']))['head'],heads['sentinel'])
            self.assertEqual(git(repo,'rev-parse',refs['sentinel']).decode().strip(),anchors['sentinel'])
            git(repo,'update-ref',refs['sentinel'],heads['sentinel'],anchors['sentinel'])
            self.assertEqual(store.verified_lane(repo,'sentinel',anchors['sentinel'],heads['sentinel']),sentinel)
            # A symlink cannot substitute producer data in the candidate path.
            bad=workspaces['sentinel']/remaining.SENTINEL
            bad.unlink()
            bad.symlink_to(repo/'AGENTS.md')
            with self.assertRaisesRegex(Hold,'unsafe_workspace_path'):
                store.prepare_lane(repo,'sentinel',anchors['sentinel'],heads['sentinel'],workspaces['sentinel'])
            # Known good seed is still readable; no destructive rollback.
            for w,state in initial.items():
                self.assertEqual(store.verified_state(repo,w,anchors[w],anchors[w]),state)
            self.assertEqual(cap.read_latest(repo,anchors['cap']),cap_initial)
            self.assertEqual(git(repo,'rev-parse','main').decode().strip(),main)
            self.assertEqual(git(repo,'status','--porcelain'),b'')
            self.assertEqual(git(repo,'remote'),b'')
            for w,h in heads.items():self.assertEqual(git(repo,'rev-parse',refs[w]).decode().strip(),h)
        print('INTEGRATED_FIVE_WRITER_SHADOW_REHEARSAL_PASSED writers=5 watchdog=healthy missing_lane=critical stale_lane=critical main_unchanged=true remote=false heartbeat_canonical=true reciprocal_real_producer=true workflow_cli=true seed_refs_unchanged=true')

class HistoryScalingTests(unittest.TestCase):
    def test_fifty_transitions_read_only_changed_blobs(self):
        import tempfile
        import cap_receipt_pilot as cap
        from cap_daily_audit import build_report
        from cap_receipt_consumer import verified_latest
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        repo=Path(tmp.name)
        git(repo,'init','-q','-b','main')
        first=datetime(2026,11,25,12,tzinfo=timezone.utc)
        now=first+timedelta(days=1)
        def raw(when):
            return (json.dumps(build_report([],when.isoformat().replace('+00:00','Z')),sort_keys=True)+'\n').encode()
        initial=raw(first)
        for path in (cap.LATEST,cap.PREFIX+'runs/2026-11-25.json'):
            file=repo/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(initial)
        git(repo,'add','-A');git(repo,'commit','-qm','synthetic seed')
        main=git(repo,'rev-parse','main').decode().strip()
        with patch.object(cap,'trusted_now',return_value=now):
            anchor=cap.seed(repo,main);head=anchor
            for i in range(1,51):
                head=cap.propose(repo,head,raw(first+timedelta(minutes=i)))
            with patch.object(cap,'git',wraps=git) as measured,patch.object(cap,'parse',wraps=cap.parse) as parses:
                state=cap.verified_history(repo,anchor,head)
                reads=sum(c.args[1:3]==('cat-file','blob') for c in measured.call_args_list)
                sizes=sum(c.args[1:3]==('cat-file','-s') for c in measured.call_args_list)
                self.assertEqual(reads,51)
                self.assertEqual(sizes,0)
                self.assertEqual(parses.call_count,51)
            self.assertEqual(len(state),52)
            self.assertEqual(verified_latest(repo,anchor,head),raw(first+timedelta(minutes=50)))
            # A later apparently healthy endpoint cannot conceal an invalid intermediate tree.
            bad=dict(state);bad.pop(cap.PREFIX+'runs/2026-11-25.json')
            broken=cap.commit(repo,bad,head)
            restored=cap.commit(repo,state,broken)
            with self.assertRaisesRegex(Hold,'historical_archive_changed'):
                verified_latest(repo,anchor,restored)
        self.assertEqual(git(repo,'rev-parse','main').decode().strip(),main)
        self.assertEqual(git(repo,'remote'),b'')

        # A shared-lane history with one unchanged and one changed object per run.
        case=remaining.RemainingCutover();case.setUp();self.addCleanup(case.doCleanups)
        case.sentinel(case.a,'2026-11-25T12:00:00Z',False)
        case.reciprocal(case.a,'2026-11-25T12:00:00Z')
        state=case.read(case.a,{remaining.SENTINEL,remaining.RECIPROCAL})
        anchor=store.write(case.repo,state);head=anchor
        class Fixed(datetime):
            @classmethod
            def now(cls,tz=None):return now
        with patch.object(store,'datetime',Fixed):
            for i in range(1,51):
                updated=dict(state);report=json.loads(state[remaining.SENTINEL])
                report['runAt']=(first+timedelta(minutes=i)).isoformat().replace('+00:00','Z')
                updated[remaining.SENTINEL]=json.dumps(report).encode()
                head=store.propose(case.repo,'sentinel',head,updated);state=updated
            with patch.object(store,'git',wraps=git) as measured,patch.object(store,'parse',wraps=store.parse) as parses:
                self.assertEqual(store.verified_state(case.repo,'sentinel',anchor,head),state)
                reads=sum(c.args[1:3]==('cat-file','blob') for c in measured.call_args_list)
                sizes=sum(c.args[1:3]==('cat-file','-s') for c in measured.call_args_list)
                self.assertEqual(reads,52)
                self.assertEqual(sizes,0)
                self.assertEqual(parses.call_count,52)
        print('RECEIPT_HISTORY_SCALING_PASSED transitions_per_lane=50 cap_blob_reads=51 shared_blob_reads=52 per_blob_size_calls=0 intermediate_tamper_rejected=true')


class IntakeLaneTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,31,tzinfo=timezone.utc)
        self.t1='2026-12-30T01:00:00.000Z'
        self.t2='2026-12-30T02:00:00.000Z'
        self.base={store.O+'latest.json':self.raw({'runAt':self.t1,'status':'healthy','checks':[]}),
                   store.R+'latest.json':self.raw({'runAt':self.t1,'status':'checks-passed','findings':[]})}
    def raw(self,obj):
        return json.dumps(obj,sort_keys=True).encode()
    def receipt(self,at=None):
        at=at or self.t1
        return {'schemaVersion':1,'checked_at':at,'trigger':'schedule','run_url':None,'complete':True,
                'verified_sources':4,'expected_sources':4,
                'sources':{**{'github_issue_'+str(n):{'status':'verified','state':'open','comment_count':0,
                       'latest_comment':None,'outside_comment_count':0,'latest_outside_comment':None,
                       'last_verified_at':at} for n in (29,33,34)},
                   'pilot_counts':{'status':'verified',**dict.fromkeys(store.INTAKE_COUNTS,0),'last_verified_at':at},
                   'agentmail':{'status':'not_covered','reason':'needs_authorised_connector'}},
                'note':'Public metadata only. "unknown" is never zero. Not a Worker run, a registration, an acceptance or a review.'}
    def state(self,receipt):
        return {**self.base,store.INTAKE:self.raw(receipt)}
    def unknown(self,at,last):
        obj=self.receipt(at)
        obj['sources']['pilot_counts']={'status':'unknown','reason':'timeout','last_verified_at':last}
        obj['complete']=False;obj['verified_sources']=3
        return obj
    def test_optional_first_and_immutable(self):
        store.validate('sentinel',self.base,self.now)
        self.assertTrue(store.scoped('sentinel',store.INTAKE))
        self.assertFalse(store.scoped('critical',store.INTAKE))
        self.assertTrue(store.in_scope('sentinel',store.I+'extra.json'))
        store.transition('sentinel',self.base,self.state(self.receipt()),self.now)
        store.transition('sentinel',self.base,self.state(self.unknown(self.t1,None)),self.now)
        with self.assertRaisesRegex(Hold,'receipt_history_removed'):
            store.transition('sentinel',self.state(self.receipt()),self.base,self.now)
    def test_timestamp_monotonic_and_same_bytes(self):
        first=self.state(self.receipt())
        second=self.state(self.receipt(self.t2))
        store.transition('sentinel',first,second,self.now)
        store.transition('sentinel',first,first,self.now)
        with self.assertRaisesRegex(Hold,'intake_time_regression'):store.transition('sentinel',second,first,self.now)
        mutated=dict(first);mutated[store.INTAKE]+=b' '
        with self.assertRaisesRegex(Hold,'intake_same_time_conflict'):store.transition('sentinel',first,mutated,self.now)
        with self.assertRaisesRegex(Hold,'future_intake_receipt'):store.validate('sentinel',self.state(self.receipt('2027-01-01T00:00:00.000Z')),self.now)
    def test_unknown_requires_prior_last_verified(self):
        first=self.state(self.receipt())
        second=self.state(self.unknown(self.t2,self.t1))
        store.transition('sentinel',first,second,self.now)
        with self.assertRaisesRegex(Hold,'intake_unknown_history'):store.transition('sentinel',first,self.state(self.unknown(self.t2,None)),self.now)
        with self.assertRaisesRegex(Hold,'intake_unknown_history'):store.transition('sentinel',self.base,second,self.now)
        recovery=self.state(self.receipt('2026-12-30T03:00:00.000Z'))
        store.transition('sentinel',second,recovery,self.now)
    def test_fail_closed_shape(self):
        obj=self.unknown(self.t2,self.t1);obj['sources']['pilot_counts']['submissions']=0
        with self.assertRaisesRegex(Hold,'intake_unknown_shape'):store.validate('sentinel',self.state(obj),self.now)
        obj=self.receipt();obj['verified_sources']=3
        with self.assertRaisesRegex(Hold,'intake_totals'):store.validate('sentinel',self.state(obj),self.now)
        obj=self.receipt();obj['sources']['agentmail']={'status':'verified'}
        with self.assertRaisesRegex(Hold,'intake_agentmail'):store.validate('sentinel',self.state(obj),self.now)
        obj=self.unknown(self.t2,self.t1);obj['sources']['pilot_counts']['reason']='raw sensitive text'
        with self.assertRaisesRegex(Hold,'intake_unknown_reason'):store.validate('sentinel',self.state(obj),self.now)
        with self.assertRaisesRegex(Hold,'unexpected_receipt_path'):store.validate('sentinel',{**self.base,store.I+'extra.json':b'{}'},self.now)


    def test_shadow_current_intake_is_third_receipt(self):
        import tempfile,shutil
        node=shutil.which('node')
        self.assertIsNotNone(node)
        script=Path(__file__).with_name('intake_snapshot.js').resolve()
        previous=self.receipt()
        initial=self.state(previous)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);repo=root/'repo';repo.mkdir()
            git(repo,'init','--bare','-q')
            canonical=store.write(repo,initial)
            anchor=store.seed(repo,'sentinel',canonical)
            workspace=root/'producer'
            store.hydrate_lane(repo,'sentinel',anchor,anchor,workspace)
            # The actual intake producer uses only a fictional failing fetch.
            # No live GitHub, database, model or second producer invocation.
            js="""const s=require(process.argv[1]);const prev=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
s.snapshot({now:Date.parse(process.argv[2]),previous:prev,trigger:'local',fetchImpl:async()=>new Response('{}',{status:503})}).then(r=>process.stdout.write(JSON.stringify(r))).catch(e=>{console.error(e);process.exitCode=1});"""
            out=subprocess.run([node,'-e',js,str(script),self.t2],input=json.dumps(previous).encode(),
                               capture_output=True,check=True,timeout=15)
            actual=json.loads(out.stdout)
            self.assertFalse(actual['complete'])
            for name in store.INTAKE_SOURCES:
                self.assertEqual(actual['sources'][name]['status'],'unknown')
                self.assertEqual(actual['sources'][name]['last_verified_at'],self.t1)
            (workspace/store.INTAKE).write_bytes(self.raw(actual))
            expected={**self.base,store.INTAKE:self.raw(actual)}
            refs=git(repo,'for-each-ref','--format=%(objectname) %(refname)')
            result=store.prepare_shadow(repo,'sentinel',canonical,anchor,anchor,workspace)
            self.assertEqual(result['files'],3)
            self.assertFalse(result['remote_promoted'])
            self.assertEqual(store.verified_lane(repo,'sentinel',anchor,result['candidate']),expected)
            self.assertEqual(git(repo,'for-each-ref','--format=%(objectname) %(refname)'),refs)
            (workspace/store.INTAKE).unlink()
            with self.assertRaisesRegex(Hold,'receipt_history_removed'):
                store.prepare_shadow(repo,'sentinel',canonical,anchor,anchor,workspace)
    def test_shadow_workflow_captures_intake_without_second_producer(self):
        workflow=Path(__file__).resolve().parents[1]/'.github/workflows/ops-sentinel.yml'
        source=workflow.read_text()
        self.assertEqual(source.count('node scripts/intake_snapshot.js'),1)
        self.assertEqual(source.count('receipt_state_store.py shadow --repo'),1)
        self.assertLess(source.index('node scripts/intake_snapshot.js'),
                        source.index('receipt_state_store.py shadow --repo'))
        self.assertIn('legacy_persisted=true',source)
        self.assertIn('INTAKE_READY',source)
        self.assertIn('INTAKE_DIGEST',source)
        self.assertIn('WATCHDOG_PERSISTED',source)
        self.assertIn('git show HEAD:runtime/intake/latest.json',source)
        self.assertIn('captured watchdog or reciprocal bytes differ from legacy commit',source)
        self.assertIn('sentinel prior changed during shadow',source)


    def test_exact_shadow_intake_shell_persists_unknown_and_holds_on_watchdog_failure(self):
        import tempfile,shutil,textwrap,hashlib,os
        source_root=Path(__file__).resolve().parents[1]
        workflow=(source_root/'.github/workflows/ops-sentinel.yml').read_text()
        def shell(marker):
            section=workflow.split(marker,1)[1].split('\n      - name:',1)[0]
            return textwrap.dedent(section.split('        run: |\n',1)[1])
        intake=shell('      - name: Deterministic intake receipt')
        final=shell('      - name: Verify complete SENTINEL shadow')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);remote=root/'origin';work=root/'work'
            runner=root/'runner';home=root/'home'
            for p in (remote,work,runner,home):p.mkdir()
            inputs=runner/'hl-sentinel-inputs.synthetic';inputs.mkdir()
            out=root/'outputs';out.touch()
            git(remote,'init','--bare','-q','--initial-branch=main')
            git(work,'init','-q','-b','main')
            git(work,'remote','add','origin',str(remote))
            (work/'scripts').mkdir()
            for name in ('intake_snapshot.js','contributor_intake_sla.js'):
                shutil.copyfile(source_root/'scripts'/name,work/'scripts'/name)
            receipt=work/store.INTAKE;receipt.parent.mkdir(parents=True)
            receipt.write_text(json.dumps({'sources':{k:{'last_verified_at':'2026-11-25T12:00:00.000Z'}
                for k in store.INTAKE_SOURCES}})+'\n')
            git(work,'add','-A');git(work,'commit','-qm','synthetic legacy seed')
            git(work,'push','-q','origin','main')
            # Public source failure is simulated inside the actual one producer;
            # no real network or real credentials, remote is a disposable local repo.
            hook=root/'fake.mjs'
            hook.write_text("globalThis.fetch=async()=>new Response('{}',{status:503});\n")
            env={'PATH':os.environ['PATH'],'LANG':'C','HOME':str(home),
                 'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0',
                 'GITHUB_TOKEN':'','GITHUB_EVENT_NAME':'workflow_dispatch',
                 'RUNNER_TEMP':str(runner),'SHADOW_INPUTS':str(inputs),'GITHUB_OUTPUT':str(out),
                 'NODE_OPTIONS':'--import='+str(hook)}
            result=subprocess.run(['bash','-e','-c',intake],cwd=work,env=env,capture_output=True,text=True,timeout=45)
            self.assertEqual(result.returncode,1,result.stderr)
            vals=dict(line.split('=',1) for line in out.read_text().splitlines())
            self.assertEqual(vals.get('shadow_ready'),'true')
            self.assertEqual(vals.get('legacy_persisted'),'true')
            captured=(inputs/store.INTAKE).read_bytes()
            self.assertEqual(hashlib.sha256(captured).hexdigest(),vals['shadow_digest'])
            self.assertEqual(git(remote,'show','main:'+store.INTAKE),captured)
            actual=json.loads(captured)
            self.assertFalse(actual['complete'])
            self.assertTrue(all(actual['sources'][name]['last_verified_at']=='2026-11-25T12:00:00.000Z'
                                for name in store.INTAKE_SOURCES))
            env.update(PREPARE_OUTCOME='success',WATCHDOG_PERSISTED='failure',INTAKE_READY='true',
                       INTAKE_DIGEST=vals['shadow_digest'],LEGACY_PERSISTED='true')
            result=subprocess.run(['bash','-c',final],cwd=work,env=env,capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,1)
            self.assertIn('actual legacy persistence',result.stdout)
            self.assertFalse(inputs.exists())


if __name__=='__main__':unittest.main()

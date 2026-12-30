"""Future protected Sentinel workspace. Local immutable Git objects only.

No fetch, ref change, token, workflow activation or remote promotion.
Caller must supply all five owner-pinned anchors and observed exact heads.
"""
from pathlib import Path
import hashlib
import json
from cap_receipt_pilot import git, require, SHA, MAX_FILE
import receipt_state_store as store

LANES=('cap','critical','federal','evidence','sentinel')
WORKER='runtime/ops/hourly-worker.json'
MANIFEST='.hl-sentinel-reader.json'
CANONICAL_FILES=(WORKER,'AUTOMATION-PROMPT.md','PROJECT-STATE.md','GOVERNANCE.md',
                 '.github/workflows/ops-sentinel.yml','SCOUT-MESH.md')


def canonical_blob(repo,head,name):
    require(type(head) is str and SHA.fullmatch(head) and
            git(repo,'cat-file','-t',head)==b'commit\n','immutable_canonical_required')
    rows=[row for row in git(repo,'ls-tree','-r','-l','-z',head,'--',name).split(b'\0') if row]
    if not rows and name==WORKER:return None
    require(len(rows)==1,'canonical_file_missing')
    metadata,path=rows[0].split(b'\t',1)
    mode,kind,oid,size=metadata.decode('ascii').split()
    require(path.decode('utf-8')==name and mode=='100644' and kind=='blob','unsafe_canonical_file')
    require(0<int(size)<=MAX_FILE,'canonical_file_size')
    raw=git(repo,'cat-file','blob',oid)
    require(len(raw)==int(size),'canonical_blob_size')
    return raw


def write_new(root,files):
    root.mkdir(mode=0o700)
    for name,raw in files.items():
        if raw is None:continue
        p=root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(raw)


def expected_inputs(repo,canonical,anchors,heads):
    """Derive exact input bytes and manifest from independent Git pins."""
    require(type(anchors) is dict and type(heads) is dict and
            set(anchors)==set(heads)==set(LANES),'five_exact_lane_pins_required')
    require(all(type(pins[w]) is str and SHA.fullmatch(pins[w])
                for pins in (anchors,heads) for w in LANES),'immutable_lane_pins_required')
    canonical_files={name:canonical_blob(repo,canonical,name) for name in CANONICAL_FILES}
    states={name:store.verified_lane(repo,name,anchors[name],heads[name]) for name in LANES}
    # Retain only exact verified detector latest bytes in the consumer root.
    import cap_receipt_pilot as cap
    detector={cap.LATEST:states['cap'][cap.LATEST]}
    for name in ('critical','federal','evidence'):
        latest=store.latest_path(name)
        detector[latest]=states[name][latest]
    inputs={'canonical':canonical_files,'verified':detector,'sentinel':states['sentinel']}
    # Absence is an input fact too; never substitute a new intake receipt.
    inputs['sentinel'].setdefault(store.INTAKE,None)
    manifest={'schemaVersion':2,'canonical':canonical,
              'lanes':{w:{'anchor':anchors[w],'head':heads[w]} for w in LANES},
              'detector_files':len(detector),'sentinel_files':sum(raw is not None for raw in states['sentinel'].values()),
              'worker_present':canonical_files[WORKER] is not None,
              'input_sha256':{group:{name:None if raw is None else hashlib.sha256(raw).hexdigest()
                                      for name,raw in files.items()} for group,files in inputs.items()}}
    return manifest,inputs


def hydrate_reader(repo,canonical,anchors,heads,workspace):
    """Verify all lanes before creating any workspace bytes; no fallback."""
    root=Path(workspace)
    require(not root.exists() and not root.is_symlink() and
            root.parent.is_dir() and root.parent.resolve()==root.parent.absolute(),'workspace_must_be_new')
    manifest,inputs=expected_inputs(repo,canonical,anchors,heads)
    root.mkdir(mode=0o700)
    for group,files in inputs.items():
        write_new(root/group,files)
    with (root/MANIFEST).open('xb') as f:
        f.write((json.dumps(manifest,sort_keys=True)+'\n').encode('utf-8'))
    return {**manifest,'workspace':str(root),'remote_promoted':False}


def prepare_writer(repo,canonical,anchors,heads,workspace):
    """Once-only local candidate from already-produced exact Sentinel bytes.

    A producer completion marker is merely a local attempt receipt; never
    independent proof of execution or authority to promote.
    """
    base=Path(workspace);root=base/'sentinel'
    require(base.resolve()==base.absolute(),'unsafe_workspace_root')
    manifest_raw=store._workspace_file(base,MANIFEST)
    expected_manifest,inputs=expected_inputs(repo,canonical,anchors,heads)
    expected_raw=(json.dumps(expected_manifest,sort_keys=True)+'\n').encode('utf-8')
    require(manifest_raw==expected_raw,'sentinel_hydrated_pin_mismatch')
    for group in ('canonical','verified'):
        for name,raw in inputs[group].items():
            p=base/group/name
            if raw is None:
                require((base/group).is_dir() and not (base/group).is_symlink() and
                        not p.exists() and not p.is_symlink() and not any(x.is_symlink() for x in p.parents if x!=base),
                        'sentinel_input_changed')
            else:
                require(store._workspace_file(base/group,name)==raw,'sentinel_input_changed')
    anchor,head=anchors['sentinel'],heads['sentinel']
    store._workspace_file(root,'.hl-sentinel-started')
    marker=store._workspace_file(root,'.hl-sentinel-completed.json')
    data=store.parse(marker)
    expected={store.O+'latest.json',store.R+'latest.json',store.INTAKE}
    require(set(data)=={'schemaVersion','outputs','intake_complete','reader_manifest_sha256','run_at'} and
            type(data['intake_complete']) is bool and type(data['outputs']) is dict and
            set(data['outputs'])==expected and
            data['reader_manifest_sha256']==hashlib.sha256(manifest_raw).hexdigest(),
            'sentinel_output_marker_invalid')
    for name in expected:
        require(hashlib.sha256(store._workspace_file(root,name)).hexdigest()==data['outputs'][name],
                'sentinel_output_changed')
    intake=store.parse(store._workspace_file(root,store.INTAKE))
    require(intake['complete'] is data['intake_complete'] and intake['checked_at']==data['run_at'],
            'sentinel_intake_marker_mismatch')
    # The marker does not permit re-running producers. A stale or invalid
    # candidate remains an unreferenced local object only.
    try:
        with (root/'.hl-sentinel-candidate-started').open('xb'):pass
    except FileExistsError:
        raise store.Hold('sentinel_candidate_already_attempted') from None
    return store.prepare_lane(repo,'sentinel',anchor,head,root)


def verified_alert_report(repo,anchor,prior,candidate,run_url,*,trigger,now=None):
    """Read the exact promoted current-run watchdog report, not a new scan.
    The caller pins the observed receipt head to candidate before invoking.
    """
    require(type(trigger) is str and trigger in ('schedule','workflow_dispatch'),'alert_trigger_unsupported')
    require(all(type(pin) is str and SHA.fullmatch(pin) for pin in (anchor,prior,candidate))
            and prior!=candidate,'immutable_alert_pins_required')
    require(git(repo,'show','-s','--format=%P',candidate).decode().split()==[prior],
            'alert_candidate_parent_mismatch')
    state=store.verified_lane(repo,'sentinel',anchor,candidate)
    raw=state[store.latest_path('sentinel')]
    report=store.parse(raw)
    intake=store.parse(state[store.INTAKE])
    require(intake['trigger']==trigger and intake['run_url']==run_url and
            isinstance(run_url,str) and report['runAt']==intake['checked_at'],
            'alert_report_not_current_run')
    # A delayed/retried alert job must never close an issue from an old run.
    from datetime import datetime,timedelta,timezone
    now=now or datetime.now(timezone.utc)
    require(timedelta(0)<=now-store.stamp(report['runAt'])<=timedelta(minutes=30),
            'alert_report_stale')
    require(report.get('schemaVersion')==1 and isinstance(report.get('fingerprint'),str) and
            len(report['fingerprint'])==12 and all(c in '0123456789abcdef' for c in report['fingerprint']) and
            isinstance(report.get('limitation'),str),'alert_report_invalid')
    return raw

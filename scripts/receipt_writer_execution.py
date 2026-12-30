"""Single producer execution for a hydrated, independently verified receipt lane.

No promotion logic here; execute only in an authorized protected job. Tests
inject an offline producer instead of contacting public sources.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from cap_receipt_pilot import SHA, Hold, require, parse as parse_cap, ARCHIVE
from monitor_cadence_gate import receipt_coverage_complete, scan_due
from receipt_state_store import hydrate_lane, prepare_lane, verified_lane, parse, _workspace_file, scoped, check_counts, SOURCE_KEYS

ROOT = Path(__file__).resolve().parent.parent
LANES = {
    'cap': ('cap_daily_audit.py', 'cap-daily-audit', 'latest.json', ()),
    'critical': ('critical_guidance_delta.py', 'critical-guidance-delta', 'latest-run.json', ()),
    'federal': ('federal_policy_delta.py', 'federal-policy-delta', 'latest-run.json', ()),
    'evidence': ('evidence_integrity_backup.py', 'evidence-integrity-backup', 'latest.json', ('--append-only-queue',)),
}


# Existing schedule slots only. The offset calculation matches the two legacy
# daily gates, including DST; never infer a run from an arbitrary cron.
DAILY_SLOTS={
    'cap': ('30 14 * * *','30 15 * * *'),
    'federal': ('15 15 * * *','15 16 * * *'),
}
CRITICAL_SLOT='23 */3 * * *'
EVIDENCE_SLOT='23 3 * * *'


def scheduled_due(writer,event_name,event_schedule='',*,now=None,workspace=None,prior_state=None):
    require(writer in LANES,'unsupported_writer')
    if event_name in ('workflow_dispatch','push'):
        return True
    if event_name!='schedule':
        return False
    if writer in DAILY_SLOTS:
        now=now or datetime.now(timezone.utc)
        require(now.tzinfo is not None,'timezone_aware_cadence_required')
        offset=now.astimezone(ZoneInfo('America/New_York')).utcoffset()
        summer,winter=DAILY_SLOTS[writer]
        expected=summer if offset and offset.total_seconds()==-4*3600 else winter
        return event_schedule==expected
    if writer=='evidence':
        return event_schedule==EVIDENCE_SLOT
    if writer!='critical' or event_schedule!=CRITICAL_SLOT:
        return False
    require(workspace is not None and type(prior_state) is dict,'verified_critical_receipt_required')
    name='runtime/critical-guidance-delta/latest-run.json'
    require(name in prior_state and _workspace_file(workspace,name)==prior_state[name],
            'critical_cadence_receipt_mismatch')
    # The only cadence input is the exact hydrated/verified lane receipt.
    # The legacy helper is used unchanged, including partial coverage retry.
    return scan_due(Path(workspace)/name,event_name,now=now)


def skipped_result():
    return {'candidate':None,'fail_after_promotion':False}


def validate_latest(writer, workspace):
    _, directory, latest, _ = LANES[writer]
    prefix = 'runtime/' + directory + '/'
    raw = _workspace_file(workspace, prefix + latest)
    data = parse(raw)
    require(type(data.get('schemaVersion')) is int and data['schemaVersion'] == 1, 'producer_receipt_schema')
    if writer == 'cap':
        when = parse_cap(raw)
        require(_workspace_file(workspace, prefix + 'runs/' + when.date().isoformat() + '.json') == raw,
                'cap_producer_archive_mismatch')
    elif writer in SOURCE_KEYS:
        require(type(data.get('sourcesConfigured')) is int and data['sourcesConfigured'] == len(SOURCE_KEYS[writer]),
                'producer_source_inventory')
        check_counts(data, (('changesDetected', 'changes'), ('failuresCount', 'failures')))
        for c in data['changes']:
            require(type(c) is dict, 'producer_change_shape')
            if writer == 'critical':
                require(c.get('materiality') == c.get('severity') == 'unreviewed'
                        and 'medicalAdvice' in c and c['medicalAdvice'] is None,
                        'critical_producer_claim')
            else:
                require(c.get('reviewStatus') == 'needs-neutral-human-or-agent-review'
                        and 'legalConclusion' in c and c['legalConclusion'] is None,
                        'federal_producer_claim')
    else:
        check_counts(data, (('candidateFindingsCount', 'candidateFindings'),
                            ('failuresCount', 'failures'), ('coverageGapsCount', 'coverageGaps')))
        require(data.get('status') in ('ok', 'limited', 'partial', 'failed')
                and 'clinicalConclusions' in data and data['clinicalConclusions'] is None
                and data.get('nativeAppDeployStateSynced') is False
                and all(type(c) is dict and c.get('status') == 'unreviewed' for c in data['candidateFindings']),
                'evidence_producer_claim')
    # Storage separately verifies timestamps, immutable history and queue parity.
    return prefix + latest, raw, data


def run_producer(argv):
    # Do not pass GitHub credentials, workflow command files or arbitrary
    # inherited settings to the source producer.
    env = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'PYTHONUTF8': '1',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
           'GIT_TERMINAL_PROMPT': '0', 'GIT_NO_REPLACE_OBJECTS': '1'}
    try:
        return subprocess.run(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                              timeout=900, check=False).returncode
    except (OSError, subprocess.SubprocessError):
        raise Hold('producer_execution_failed') from None


def prepare_writer(repo, writer, anchor, prior, workspace, *, producer=run_producer,event_name='workflow_dispatch',event_schedule='',now=None):
    require(writer in LANES, 'unsupported_writer')
    require(all(type(x) is str and SHA.fullmatch(x) for x in (anchor, prior)),
            'immutable_commit_required')
    # Daily wrong-slot and unsupported events need no lane hydration or scan.
    critical_schedule=writer=='critical' and event_name=='schedule' and event_schedule==CRITICAL_SLOT
    if not critical_schedule and not scheduled_due(writer,event_name,event_schedule,now=now):
        return skipped_result()
    workspace = Path(workspace).absolute()
    old = hydrate_lane(repo, writer, anchor, prior, workspace)
    if critical_schedule and not scheduled_due(writer,event_name,event_schedule,now=now,
                                                workspace=workspace,prior_state=old):
        return skipped_result()
    script, directory, latest, flags = LANES[writer]
    argv = [sys.executable, str(ROOT / 'scripts' / script), '--output-dir',
            str(workspace / 'runtime' / directory), *flags]
    result = producer(argv)
    require(type(result) is int and (result == 0 or writer == 'critical' and result == 2),
            'producer_exit_hold')
    name, raw, data = validate_latest(writer, workspace)
    require(old.get(name) != raw, 'producer_did_not_refresh_receipt')
    for path in workspace.rglob('*'):
        require(not path.is_symlink(), 'unsafe_workspace_path')
        if path.is_dir():
            continue
        relative = path.relative_to(workspace).as_posix()
        if writer == 'cap':
            require(relative == name or ARCHIVE.fullmatch(relative), 'unexpected_receipt_path')
        else:
            require(scoped(writer, relative), 'unexpected_receipt_path')
    # RC2 is an explicit durable all-source failure only for Critical. Federal
    # legacy exits before persistence on RC2; preserve that behavior.
    if writer == 'critical':
        require((result == 2) == (data.get('failuresCount') == data.get('sourcesConfigured')),
                'critical_exit_receipt_mismatch')
    candidate = prepare_lane(repo, writer, anchor, prior, workspace)
    require(type(candidate) is str and SHA.fullmatch(candidate) and candidate != prior,
            'producer_candidate_required')
    require(verified_lane(repo, writer, anchor, candidate).get(name) == raw,
            'producer_candidate_readback_mismatch')
    return {'candidate': candidate,
            'fail_after_promotion': writer == 'critical' and not receipt_coverage_complete(data)}


def main():
    p = argparse.ArgumentParser(description='Prepare one local receipt writer candidate; no promotion')
    p.add_argument('--repo', required=True, type=Path)
    p.add_argument('--writer', required=True, choices=tuple(LANES))
    p.add_argument('--anchor', required=True)
    p.add_argument('--prior', required=True)
    p.add_argument('--workspace', required=True, type=Path)
    p.add_argument('--event-name',required=True,choices=('workflow_dispatch','push','schedule'))
    p.add_argument('--event-schedule',default='')
    a = p.parse_args()
    require(bool(os.environ.get('GITHUB_OUTPUT')), 'workflow_output_required')
    result = prepare_writer(a.repo, a.writer, a.anchor, a.prior, a.workspace,
                            event_name=a.event_name,event_schedule=a.event_schedule)
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
        output.write('should_run=' + str(result['candidate'] is not None).lower() + '\n')
        output.write('candidate=' + (result['candidate'] or '') + '\n')
        output.write('fail_after_promotion=' + str(result['fail_after_promotion']).lower() + '\n')


if __name__ == '__main__':
    main()

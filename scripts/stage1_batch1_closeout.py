"""Generate small final batch evidence without source-row scans."""

import hashlib
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import psutil

from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import ROOT, WORK, BatchLedger, reconcile_cleanup_journal
from src.v2.data.april_pilot import disk_census
from src.v2.data import collections as logical


def load(path, expected=None):
    path = Path(path).resolve()
    raw = path.read_bytes()
    if expected is not None:
        actual = dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if (not {'path', 'sha256'} <= expected.keys() <= actual.keys()
                or any(actual[key] != value for key, value in expected.items())):
            raise ValueError('pinned receipt differs')
    return json.loads(raw)


def pin(path):
    path = Path(path).resolve()
    return dict(path=str(path), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def cached_archive_count(entries):
    return sum(bool(e.get('local_archive_path')) and Path(e['local_archive_path']).is_file()
               for e in entries)


def report_date(epoch):
    return datetime.fromtimestamp(epoch, ZoneInfo('Asia/Calcutta')).date().isoformat()


def reporting_targets(prefix):
    targets = {
        'batch1': ('BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY',
                   'batch2_202503_202506_proposal.md', 'PROPOSED_BATCH2_202503_202506'),
        'batch2': ('BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY', 'batch3_proposal.md', 'PROPOSED_BATCH3'),
        'batch3': ('BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY',
                   'docs/HANDOFF.md', 'STAGE1_REMAINING_ADMISSION_GATES'),
    }
    try:
        return targets[prefix]
    except KeyError:
        raise ValueError('unsupported batch reporting prefix') from None


def validate_identity_result(value, expected_scope, occurrence_rows):
    result = value['result']
    count = result['identity_rows']
    # Multiple occurrences can share one decision, while missing ride IDs have no ID decision.
    if (value['scope'] != expected_scope or result['status'] != 'PASS'
            or result['source_csv_rows_parsed'] != 0 or type(count) is not int
            or not 0 <= count <= occurrence_rows):
        raise ValueError('identity verification result or scope differs')


def recovery_resource_history(ledger):
    """Keep failed and successful guards distinct; missing measurements are not zero."""
    failure_path = ledger.work/'failures.jsonl'
    failures = [json.loads(line) for line in failure_path.read_text().splitlines()] if failure_path.exists() else []
    histories = []
    for month, (recovery, authority, active) in ledger.month_recoveries.items():
        original = load(recovery['original_budget']['path'], recovery['original_budget'])
        handoff_path = Path(recovery['replacement_work'])/'month_handoff.json'
        handoff_pin = pin(handoff_path)
        handoff = load(handoff_path, handoff_pin)
        linked = []
        for number, event in enumerate(failures, 1):
            reference = next((event[k] for k in ('recovery','finalization_authorization','closeout_authorization')
                              if k in event), None)
            if reference is None or load(reference['path'], reference).get('source_month') != month:
                continue
            linked.append(dict(line=number, epoch=event['epoch'], error=event.get('error'),
                               authorization=reference, resources=event.get('resources')))
        measurements = [original.get('resources'), handoff.get('resources')]+[e['resources'] for e in linked]
        known = [m for m in measurements if m is not None]
        phases = {}
        for role, directory in (('original', recovery['original_work']), ('replacement', recovery['replacement_work'])):
            path = Path(directory)/'operation_timings.json'
            if path.exists():
                descriptor = pin(path)
                phases[role] = dict(evidence=descriptor, operations=load(path, descriptor)['operations'])
        histories.append(dict(source_month=month, recovery_authorization=authority,
            original_failed_budget=dict(evidence=recovery['original_budget'], resources=original.get('resources')),
            closed_handoff=dict(evidence=handoff_pin, resources=handoff.get('resources')),
            linked_failures=linked, failure_log=pin(failure_path) if failure_path.exists() else None,
            phase_history=phases,
            known_sampled_peak_rss_bytes=max((m.get('peak_rss_bytes', 0) for m in known), default=0),
            missing_failure_resource_measurements=sum(e['resources'] is None for e in linked),
            all_attempt_peak_verified=False,
            limitation='Persisted sampled guards only; unrecorded recovery work is not assigned inherited telemetry or a zero cost.'))
    return histories


def run(authorization=None):
    ours = {os.getpid(), *[p.pid for p in psutil.Process().parents()]}
    for process in psutil.process_iter(['pid', 'cmdline']):
        if process.pid not in ours and any('scripts.stage1_batch1' in s for s in (process.info['cmdline'] or [])):
            raise ValueError('batch worker remains active; final closeout must wait')
    work_root = WORK
    if authorization is not None:
        proposed = load(authorization)
        work_root = (ROOT/proposed['work_relative_path']).resolve()
        if not work_root.is_relative_to((ROOT/'data/v2/stage1').resolve()):
            raise ValueError('closeout workspace outside Stage 1')
    result = load(work_root/'result.json')
    assert result['status'] == ('MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF' if authorization else 'FOUR_MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF')
    grant = load(work_root/'authorization.json')
    if authorization is not None and grant != proposed:
        raise ValueError('closeout authorization differs from durable grant')
    prefix = grant.get('artifact_prefix', 'batch1')
    final_status, next_proposal, continuation_scope = reporting_targets(prefix)
    scope = prefix.upper()+'_'+grant['months'][0].replace('-', '')+'_'+grant['months'][-1].replace('-', '')
    ledger = BatchLedger(work_root, grant)
    public = ROOT/'artifacts/v2/ingest'
    inventory = load(ROOT/grant['baseline_inventory']) if authorization else load(public/'batch1_inventory.json')
    expected_count = len({e['source_month'] for e in inventory['entries'] if e.get('cache_status') == 'ACCEPTED_SOURCE_SNAPSHOT_ONLY'} | set(grant['months']))
    assert len(inventory['entries']) == len({e['source_month'] for e in inventory['entries']}) == 24
    old_pins = {
        'source_once_april_pilot_2': '1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06',
        'source_once_may_v2': 'eb59fd468b669b09d96a67f0946f319c43f39d694268fb96f9c98b6c70598502',
        'source_once_june_v2': 'a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4',
        'october_202410_1': '2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d',
    }
    for directory, expected in old_pins.items():
        assert pin(work_root.parent/directory/'accepted/manifest.json')['sha256'] == expected
    if authorization:
        for entry in inventory['entries']:
            if entry.get('cache_status') == 'ACCEPTED_SOURCE_SNAPSHOT_ONLY':
                ref = entry['accepted_source']['manifest']
                load(ref['path'], ref)
    months = []
    previous = dict(path=str(ROOT/grant['parent_manifest']), sha256=grant['parent_sha256']) if authorization else next(e['accepted_source']['manifest'] for e in inventory['entries'] if e['source_month'] == '2024-10')
    for month in grant['months']:
        work = ledger.month_path(month)
        budget = load(work/'budget.json')
        accepted = pin(work/'accepted/manifest.json')
        manifest = load(accepted['path'])
        ordered = load(manifest['source_proof']['path'], manifest['source_proof'])
        source = load(work/'source_proof.json', ordered['original_source_proof'])
        rec = load(work/'reconciliation.json', budget['reconciliation'])
        metadata = load(work/'official-metadata.json', budget['metadata_pin'])
        assert budget['status'] == 'COMPLETE' and budget['finalized'] and budget['public_cache_verified']
        assert budget['cache_reuse_verified'] and budget.get('month_closed_epoch') is not None
        assert budget['archive_requests'] <= ledger.archive_attempt_limit(month)
        if budget['archive_requests'] > grant['archive_http_attempts']:
            extension = budget['archive_request_extension']
            assert extension == ledger.request_extensions[month][1]
            load(extension['path'], extension)
        assert accepted['sha256'] == budget['accepted_manifest_sha256'] == rec['manifest']['sha256']
        assert manifest['parent']['sha256'] == previous['sha256']
        assert pin(manifest['source_proof']['path']) == manifest['source_proof']
        assert pin(work/'output_descriptor.json')['sha256'] == accepted['sha256']
        inner = load(work/'accounting.json')
        assert inner['status'] == 'COMPLETE' and inner['accepted_manifest_sha256'] == accepted['sha256']
        verification = load(inner['verification_checkpoint']['path'], inner['verification_checkpoint'])
        assert pin(inner['verification_checkpoint']['path'])['sha256'] == inner['verification_checkpoint']['sha256']
        validate_identity_result(verification, dict(output_descriptor_sha256=accepted['sha256'],
            verifier_sha256=pin(Path(logical.__file__))['sha256'],
            engine_wrapper_sha256=logical._engine_wrapper_hash(lambda: None)), rec['monthly_rows'])
        assert len(list(work.glob('iv-*.json'))) == 32
        assert rec['status'] == 'PASS' and rec['monthly_endpoint_rows'] == 2*rec['monthly_rows']
        assert sum(rec['monthly_outcomes'].values()) == rec['monthly_rows']
        assert rec['production_eligible_counts'] == 'NULL'
        assert all(m['eof'] and m['crc_status'] == 'PASS' for m in source['members'])
        assert sum(m['parsed_rows'] for m in source['members']) == rec['monthly_rows']
        cleanup = load(work/'cleanup_result.json', budget['cleanup'])
        assert cleanup['accepted'] == accepted and cleanup['cache_verified_zero_source_reparse']
        assert reconcile_cleanup_journal(work/'cleanup_events.jsonl') == {
            k: cleanup[k] for k in ('deleted_files','deleted_bytes')}
        metrics = load(work/'result.json')['resources']
        summary = dict(month=month, status='PASS_SOURCE_SNAPSHOT_ONLY', accepted=accepted,
            source_url=metadata['requests'][0]['url'],
            zip_sha256=source['archive_sha256'], zip_bytes=Path(source['archive_path']).stat().st_size,
            members=[{k:m[k] for k in ('member','parsed_rows','sha256','eof','crc_status')} for m in source['members']],
            rows=rec['monthly_rows'], reserved_rows=budget['reserved_rows'],
            outcomes=rec['monthly_outcomes'], endpoint_rows=rec['monthly_endpoint_rows'],
            affected_parent_decisions=rec['affected_parent_decision_count'],
            cumulative_rows=rec['cumulative_rows'], cumulative_outcomes=rec['cumulative_outcomes'],
            identity_verification=verification['result'], cache_verified_zero_source_reparse=True,
            operations=load(work/'operation_timings.json')['operations'], resources=metrics,
            resources_scope='Source-publication guard receipt; historical recovery/closeout guards are reported separately',
            elapsed_month_seconds=budget['month_closed_epoch']-budget['month_start_epoch'],
            cleanup={k:cleanup[k] for k in ('status','deleted_files','deleted_bytes')},
            downloaded_payload_reserved_bytes=budget['downloaded_payload_reserved_bytes'],
            downloaded_payload_observed_bytes=budget['downloaded_payload_observed_bytes'],
            archive_requests=budget['archive_requests'], metadata_requests=budget['metadata_requests'])
        months.append(summary)
        entry = next(e for e in inventory['entries'] if e['source_month'] == month)
        entry.update(cache_status='ACCEPTED_SOURCE_SNAPSHOT_ONLY', accepted_source=dict(
            manifest=accepted, monthly_rows=summary['rows'], member_count=len(source['members']), zip_sha256=source['archive_sha256']),
            local_archive_path=source['archive_path'], local_archive_bytes=summary['zip_bytes'],
            metadata_refreshed_this_goal=True)
        previous = accepted
    assert previous == result['final_manifest']
    assert ledger.totals() == {k:result[k] for k in ledger.totals()}
    cleanup = load(work_root/'cleanup_result.json')
    assert cleanup == result['cleanup']
    assert cleanup['accepted'] == previous and cleanup['cache_verified_zero_source_reparse']
    assert reconcile_cleanup_journal(work_root/'cleanup_events.jsonl') == {k:cleanup[k] for k in ('deleted_files','deleted_bytes')}
    accepted_count = sum(e.get('cache_status') == 'ACCEPTED_SOURCE_SNAPSHOT_ONLY' for e in inventory['entries'])
    assert accepted_count == expected_count
    for entry in inventory['entries']:
        entry['metadata_refreshed_this_goal'] = entry['source_month'] in grant['months']
    inventory.update(status=final_status, observed_epoch=time.time(),
        active_collection=previous, cached_and_accepted_months=accepted_count, remaining_unaccepted_months=24-accepted_count,
        remaining_full_archives=24-accepted_count, raw_full_archive_files_present=cached_archive_count(inventory['entries']), remaining_full_archive_files_to_acquire=24-accepted_count,
        remaining_size_metadata=f'Historical official observations; only {prefix} months were refreshed in this goal')
    owned = [work_root]+[ledger.month_path(m) for m in grant['months']]
    for recovery, _, _ in ledger.month_recoveries.values():
        owned.extend(Path(recovery[k]) for k in ('original_work', 'replacement_work'))
    owned = list(dict.fromkeys(owned))
    retained, owned_bytes, temporary, sizes = disk_census(work_root.parent, owned)
    raw_bytes = sum((ROOT/f'data/raw/{m.replace("-", "")}-citibike-tripdata.zip').stat().st_size for m in grant['months'])
    companions = ['scripts/stage1_batch1.py','scripts/stage1_batch1_recovery.py','scripts/stage1_batch1_closeout.py',
        'tests/v2/test_batch1.py','tests/v2/test_batch1_recovery.py','tests/v2/test_batch1_reporting.py',
        'artifacts/v2/ingest/batch1_authorization_v1.json',
        'artifacts/v2/ingest/batch1_recovery_authorization_v1.json',
        'artifacts/v2/ingest/batch1_execution_report.md','artifacts/v2/ingest/batch1_validation.json',
        'artifacts/v2/ingest/batch1_inventory.json','artifacts/v2/ingest/batch2_202503_202506_proposal.md',
        'artifacts/v2/ingest/stage1_verdict.json',
        'artifacts/v2/ingest/batch1_final_review.md',
        'artifacts/v2/ingest/batch1_completion_checklist.md',
        'docs/superpowers/plans/2026-10-25-stage1-batch1-kickoff.md',
        'docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md','docs/PROJECT_STATUS.md','docs/HANDOFF.md',
        'docs/VERIFICATION_LOG.md','docs/adr/0010-source-once-logical-collections.md']
    if authorization:
        companions = grant['owned_companions']
        for extension, _ in ledger.request_extensions.values():
            companions = companions+extension.get('additional_owned_companions', [])
        for recovery, _, _ in ledger.month_recoveries.values():
            companions = companions+recovery.get('additional_owned_companions', [])
    companion_bytes = sum((ROOT/name).stat().st_size for name in companions if (ROOT/name).exists())
    assert retained < min(grant['stage1_total_bytes'],grant['stage1_additional_bytes']+grant['stage1_original_baseline_bytes'])
    assert owned_bytes+raw_bytes+companion_bytes+16*1024**2 < grant['new_owned_bytes_all_paths']
    assert time.time()-grant['task_start_epoch'] < grant['execution_seconds']
    allowed = {'docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md','docs/PROJECT_STATUS.md','docs/HANDOFF.md',
               'docs/VERIFICATION_LOG.md','docs/adr/0010-source-once-logical-collections.md',
               'docs/superpowers/plans/2026-10-25-stage1-batch1-kickoff.md',
               'artifacts/v2/ingest/stage1_verdict.json'}
    if authorization:
        allowed.update(grant['owned_companions'])
        for extension, _ in ledger.request_extensions.values():
            allowed.update(extension.get('additional_owned_companions', []))
        for recovery, _, _ in ledger.month_recoveries.values():
            allowed.update(recovery.get('additional_owned_companions', []))
    baseline = load(work_root/'prechange.json')['files']
    changed, missing = [], []
    for name, info in baseline.items():
        path = ROOT/name
        if not path.exists(): missing.append(name)
        elif pin(path)['sha256'] != info['sha256']: changed.append(name)
    assert not missing and not (set(changed)-allowed), (missing,changed)
    v2_receipt = 'final-v2-portable-regression-v3.json' if authorization else 'final-v2-portable-regression.json'
    regressions = [load(work_root/v2_receipt), load(work_root/'final-1-regression.json')]
    assert all(r['returncode'] == 0 for r in regressions)
    post_cleanup_name = 'post_regression_cleanup_dry_run_v3.json' if authorization else 'post_regression_cleanup_dry_run_v2.json'
    post_cleanup = load(work_root/post_cleanup_name)
    assert post_cleanup['eligible_files'] == 0 and not post_cleanup['files']
    final_auth_name = 'final_authentication_v2.json' if authorization else 'final_authentication_v1.json'
    final_authentication = load(work_root/final_auth_name)
    assert (final_authentication['status'] == 'PASS' and final_authentication['manifest'] == previous
            and final_authentication['authenticated_generations'] == accepted_count
            and final_authentication['source_csv_rows_parsed'] == 0
            and final_authentication['before'] == final_authentication['after'] == ledger.totals())
    historical_stop = load(ledger.month_path('2025-02')/'resource_stop_before_recovery_v1.json') if not authorization else None
    validation = dict(status=final_status, observed_epoch=time.time(), months=months,
        recovery_resource_history=recovery_resource_history(ledger),
        totals=ledger.totals(), accepted_unique_months=accepted_count, remaining_unique_months=24-accepted_count, final_manifest=previous,
        cumulative_rows=months[-1]['cumulative_rows'], cumulative_outcomes=months[-1]['cumulative_outcomes'],
        elapsed_batch_seconds=time.time()-grant['task_start_epoch'],
        historical_failed_runtime=dict(status='PRESERVED_IN_MONTHLY_AND_PREDECESSOR_RECEIPTS') if authorization else dict(source_month='2025-02', status='FAILED_ATTEMPT_PRESERVED',
            original_slice_seconds=14400, original_monthly_maximum_seconds=21600,
            observed_guard_runtime_seconds=historical_stop['runtime_seconds'],
            reason=historical_stop['reason'], strict_original_runtime_compliance=False,
            explanation='Standby prevented timely enforcement; recovery is separate, not retroactive compliance.'),
        storage=dict(retained_stage1_logical_bytes=retained,
            additional_stage1_logical_bytes=max(0,retained-grant['stage1_original_baseline_bytes']),
            batch_inside_stage1_bytes=owned_bytes, batch_external_raw_bytes=raw_bytes,
            batch_logical_bytes_excluding_public_companions=owned_bytes+raw_bytes,
            conservative_full_companion_file_bytes=companion_bytes,
            batch_all_path_logical_bytes_including_companions=owned_bytes+raw_bytes+companion_bytes,
            companion_scope=companions,
            remaining_owned_temporary_bytes=temporary, current_free_bytes=__import__('shutil').disk_usage(work_root).free),
        cleanup={k:cleanup[k] for k in ('status','deleted_files','deleted_bytes')},
        post_regression_cleanup=dict(eligible_files=0, **final_authentication.get('cleanup', dict(deleted_files=0, deleted_bytes=0)),
            evidence=pin(work_root/post_cleanup_name)),
        post_test_authentication=dict(proof=pin(work_root/final_auth_name),
            authenticated_generations=accepted_count, source_csv_rows_parsed=0,
            scope=final_authentication['scope']),
        final_regressions=[dict(command=r['command'], passed=int(re.search(r'(\d+) passed',r['stdout'])[1]),
            seconds=r['seconds'], resources=r['resources'], stdout=r['stdout'], returncode=0) for r in regressions],
        final_review=load(work_root/'final_review.json') if authorization else dict(report='batch1_final_review.md', critical=0, important=1,
            important_resolved=True, minor=0, declined_to_judge=[],
            resolution='Budget/manifest-pinned small receipt authentication; reporting only, no source reparse'),
        preservation=dict(baseline_files=len(baseline), unchanged=len(baseline)-len(changed), intentionally_changed=changed,
            missing=missing, original_four_manifest_pins='PASS'),
        validation_scope='Current small receipts/pins, exact-proof reconciliation and preserved cleanup/cache evidence; not another full-history row scan',
        telemetry_limitations='Logical file lengths and sampled RSS/disk; not exact NTFS allocated bytes or a continuous physical-resource guarantee',
        stage0='CONDITIONAL_PASS', stage1='IN_PROGRESS', stage2_started=False,
        historical_station_validity='NOT_VERIFIED', calendar_window_complete='NOT_VERIFIED',
        production_eligible_counts='NULL', provider_timezone_verified=False,
        next_proposal=next_proposal, next_batch_authorized=False)
    save_json(public/(prefix+'_inventory.json'), inventory)
    save_json(public/(prefix+'_validation.json'), validation)
    verdict_path = public/'stage1_verdict.json'
    verdict = load(verdict_path)
    if verdict['current_execution'].get('scope') != scope:
        historical = work_root/f'stage1_verdict_before_{prefix}.json'
        assert not historical.exists(), 'unexpected competing verdict update'
        save_json(historical, verdict)
        verdict.setdefault('previous_execution_checkpoints', []).append(dict(
            scope=f'PRE_{prefix.upper()}_CURRENT_FIELDS', current_execution=verdict['current_execution'],
            current_cleanup=verdict.get('current_cleanup'), current_continuation=verdict.get('current_continuation')))
    verdict.update(date=report_date(time.time()), current_execution=dict(scope=scope,
        status=final_status, accepted_manifest_sha256=previous['sha256'],
        batch_rows=sum(m['rows'] for m in months), cumulative_rows=validation['cumulative_rows'],
        cumulative_row_reservations=ledger.totals()['cumulative_reserved_rows'],
        cached_accepted_months=accepted_count, target_unique_source_months=24, remaining_months=24-accepted_count,
        source_workers_active=False, report=prefix+'_execution_report.md',
        validation=prefix+'_validation.json', inventory=prefix+'_inventory.json'),
        current_cleanup=dict(scope=prefix.upper()+'_REGISTERED_SCRATCH_ONLY',
            status=validation['cleanup']['status'],
            deleted_files=validation['cleanup']['deleted_files']+validation['post_regression_cleanup']['deleted_files'],
            deleted_bytes=validation['cleanup']['deleted_bytes']+validation['post_regression_cleanup']['deleted_bytes'],
            post_regression_evidence=validation['post_regression_cleanup']['evidence']),
        current_continuation=dict(scope=continuation_scope, authorized=False, proposal=next_proposal),
        stage0='CONDITIONAL_PASS', stage1='IN_PROGRESS', full_stage1_pass=False, stage2_started=False,
        cached_full_source_months=accepted_count, unique_target_months=24, full_archives_still_required=24-accepted_count,
        scope_note=f'Current execution/cleanup/continuation describe {prefix}. Retained previous checkpoints and detailed legacy fields are historical, not current admission claims.')
    save_json(verdict_path, verdict)
    print(json.dumps(dict(status=validation['status'], months=accepted_count, remaining=24-accepted_count, totals=validation['totals'], storage=validation['storage'])), flush=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--authorization', type=Path)
    run(parser.parse_args().authorization)

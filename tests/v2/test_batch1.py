"""The queue must not borrow closed grants or lose resource debt on recovery."""

import io
import json
import time
import zipfile
from pathlib import Path

import pytest

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json


def ledger(tmp_path):
    from scripts.stage1_batch1 import BatchLedger
    grant = json.loads(Path('artifacts/v2/ingest/batch1_authorization_v1.json').read_text())
    grant.update(task_start_epoch=time.time(), monthly_row_reservations=10,
                 additional_row_reservations=15, cumulative_row_ceiling=27672015)
    path = tmp_path/'stage1/batch'
    path.mkdir(parents=True)
    save_json(path/'authorization.json', grant)
    return BatchLedger(path, grant)


def test_row_debt_is_separate_cumulative_and_survives_reopen(tmp_path):
    b = ledger(tmp_path)
    a = b.open_month('2024-11')
    b.charge(a, 'rows', 9)
    with pytest.raises(LimitExceeded):
        b.charge(a, 'rows', 2)
    d = b.open_month('2024-12')
    b.charge(d, 'rows', 6)
    with pytest.raises(LimitExceeded):
        b.charge(d, 'rows', 1)
    from scripts.stage1_batch1 import BatchLedger
    resumed = BatchLedger(b.work, b.grant)
    assert resumed.totals()['reserved_rows'] == 15
    assert resumed.totals()['cumulative_reserved_rows'] == 27672015
    assert json.loads((a/'budget.json').read_text())['reserved_rows'] == 9


def test_unapproved_month_and_counter_refunds_are_refused(tmp_path):
    b = ledger(tmp_path)
    with pytest.raises(ValueError):
        b.open_month('2025-03')
    work = b.open_month('2024-11')
    for value in (-1, 0, True):
        with pytest.raises(ValueError):
            b.charge(work, 'rows', value)


def test_recovery_does_not_reset_clock_and_phase_preserves_closeout(tmp_path):
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    start = json.loads((work/'budget.json').read_text())['month_start_epoch']
    assert b.open_month('2024-11') == work
    assert json.loads((work/'budget.json').read_text())['month_start_epoch'] == start
    with pytest.raises(LimitExceeded, match='closeout'):
        b.reserve_time(work, 'too_large', 70000)


class Response(io.BytesIO):
    def __init__(self, value, status, headers):
        super().__init__(value)
        self.status, self.headers = status, headers


def test_official_metadata_records_bounded_suffix_without_trip_decoding(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as queue
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as archive:
        archive.writestr('202411-citibike-tripdata.csv', b'header\nnot decoded\n')
    data = stream.getvalue()
    responses = [Response(b'', 200, {'Content-Length': str(len(data)), 'ETag': '"entity"'}),
                 Response(data, 206, {'Content-Length': str(len(data)), 'ETag': '"entity"',
                          'Content-Range': f'bytes 0-{len(data)-1}/{len(data)}'})]
    monkeypatch.setattr(queue, 'metadata_open', lambda request: responses.pop(0))
    result = queue.source_metadata(b, work, '2024-11', lambda: None)
    assert result['requests'][1]['members'][0]['name'] == '202411-citibike-tripdata.csv'
    assert result['requests'][1]['payload_bytes'] == len(data)
    assert json.loads((work/'budget.json').read_text())['metadata_requests'] == 2
    monkeypatch.setattr(queue, 'metadata_open', lambda request: pytest.fail('cache requested network'))
    assert queue.source_metadata(b, work, '2024-11', lambda: None) == result


def test_metadata_refuses_full_download_instead_of_range(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as queue
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    responses = [Response(b'', 200, {'Content-Length': '1000000', 'ETag': '"entity"'}),
                 Response(b'not read', 200, {'Content-Length': '1000000', 'ETag': '"entity"'})]
    monkeypatch.setattr(queue, 'metadata_open', lambda request: responses.pop(0))
    with pytest.raises(ValueError, match='range'):
        queue.source_metadata(b, work, '2024-11', lambda: None)
    assert not (work/'official-metadata.json').exists()


def test_cleanup_keeps_real_dependencies_even_when_named_root(tmp_path):
    from scripts.stage1_batch1 import cleanup_dependencies
    target = tmp_path/'must-retain.parquet'
    target.write_bytes(b'required')
    assert target.resolve() in cleanup_dependencies({'root': str(target)}, tmp_path)
    assert target.resolve() in cleanup_dependencies({'required_directory': str(tmp_path)}, tmp_path) or (
        tmp_path.resolve() in cleanup_dependencies({'required_directory': str(tmp_path)}, tmp_path))


def test_guard_counts_raw_outside_stage1_and_refuses_phase_space(tmp_path):
    from scripts.stage1_batch1 import BatchGuard
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    raw = tmp_path/'raw.zip'
    raw.write_bytes(b'raw')
    b.grant['monthly_new_owned_bytes'] = 18*1024**2
    guard = BatchGuard(b, work, [raw])
    assert guard.external_bytes()[0] == 3
    with pytest.raises(LimitExceeded, match='monthly.*disk'):
        guard.reserve_additional(3*1024**2)


def test_two_month_execution_handles_late_conflict_and_cache_without_csv_reparse(
        tmp_path, archive_factory, trip, monkeypatch):
    from scripts import stage1_batch1 as queue
    b = ledger(tmp_path)
    b.grant.update(monthly_row_reservations=10000, additional_row_reservations=20000,
                   cumulative_row_ceiling=27692000)
    monkeypatch.setattr(queue, 'source_metadata', lambda ledger, work, month, guard: dict(
        requests=[dict(url='https://s3.amazonaws.com/tripdata/a.zip',
                       headers={'Content-Length': '1', 'ETag': '"test"'}),
                  dict(payload_bytes=0, payload_sha256=__import__('hashlib').sha256(b'').hexdigest(),
                       members=[])]))
    specs = {}
    for month, rows in [('2024-11', [trip, trip]), ('2024-12', [dict(trip, end_station_id='changed')])]:
        specs[month] = archive_factory([('a.csv', rows)], month=month, filename=month+'.zip')
    def acquired(target, work, metadata, charge, guard):
        month = json.loads((work/'budget.json').read_text())['source_month']
        proof = dict(path=str(target), sha256=specs[month]['sha256'], bytes=target.stat().st_size)
        save_json(work/'transfer_complete.json', proof)
        return proof
    monkeypatch.setattr(queue.acquire, 'download', acquired)
    monkeypatch.setattr(queue, 'validate_suffix', lambda *args: None)
    monkeypatch.setattr(queue.fresh, 'inspect_source', lambda path, month, *args, **kwargs: specs[month])
    ref = queue.run_month(b, '2024-11', None, raw=Path(specs['2024-11']['path']))
    first = json.loads((b.month_path('2024-11')/'reconciliation.json').read_text())
    assert first['cumulative_outcomes'] == {'CANONICAL': 1, 'EXACT_DUPLICATE': 1}
    assert queue.parent_outcomes({'path': ref['path'], 'sha256': ref['sha256']}, lambda: None) == {
        'CANONICAL': 1, 'EXACT_DUPLICATE': 1}
    second_ref = queue.run_month(b, '2024-12', ref, raw=Path(specs['2024-12']['path']))
    second = json.loads((b.month_path('2024-12')/'reconciliation.json').read_text())
    assert second['cumulative_outcomes'].get('CANONICAL', 0) == 0
    assert second['cumulative_outcomes']['CONFLICTING_RIDE_ID'] == 3
    before = b.totals()['reserved_rows']
    monkeypatch.setattr(queue.fresh, 'stream_archive', lambda *a: pytest.fail('source reparse'))
    assert queue.run_month(b, '2024-12', ref, raw=Path(specs['2024-12']['path'])) == second_ref
    assert b.totals()['reserved_rows'] == before
    assert list(queue.logical.read_collection(ref, lambda: None, kind='canonical'))[0]['ride_id_raw'] == 'ride-1'


def test_metadata_cache_tampering_is_not_a_valid_recovery(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as queue
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    save_json(work/'official-metadata.json', {'requests': [{'url': 'https://s3.amazonaws.com/tripdata/202411-citibike-tripdata.zip'}]})
    monkeypatch.setattr(queue, 'metadata_open', lambda request: pytest.fail('unanchored cache made a request'))
    with pytest.raises(ValueError, match='anchor'):
        queue.source_metadata(b, work, '2024-11', lambda: None)


def test_cleanup_preserves_unknown_root_dependencies_and_ignores_only_verified_scope(tmp_path):
    from scripts.stage1_batch1 import operational_dependencies
    work = tmp_path/'month'
    work.mkdir()
    real = work/'duckdb_tmp/required.parquet'
    real.parent.mkdir()
    real.write_bytes(b'required')
    save_json(work/'unknown.json', {'root': str(real)})
    save_json(work/'writer_identity.json', {'work': str(work.resolve()), 'source_proof': {'path': str(real)}})
    dependencies = operational_dependencies(work)
    assert real.resolve() in dependencies
    assert work.resolve() not in dependencies


def test_recovery_refuses_unresolved_cleanup_intent(tmp_path):
    from scripts.stage1_batch1 import reconcile_cleanup_journal
    journal = tmp_path/'events.jsonl'
    journal.write_text(json.dumps({'status': 'DELETE_INTENT', 'path': str(tmp_path/'gone')})+'\n')
    with pytest.raises(ValueError, match='unresolved'):
        reconcile_cleanup_journal(journal)


def test_cleanup_journal_reconciles_exact_numerical_outcomes(tmp_path):
    from scripts.stage1_batch1 import reconcile_cleanup_journal
    journal = tmp_path/'events.jsonl'
    journal.write_text('\n'.join(json.dumps(r) for r in [
        {'status': 'DELETE_INTENT', 'path': 'a', 'bytes': 7},
        {'status': 'DELETED', 'path': 'a', 'deleted_bytes': 7},
        {'status': 'ABSENT_NO_ACTION', 'path': 'b', 'deleted_bytes': 0}])+'\n')
    assert reconcile_cleanup_journal(journal) == {'deleted_files': 1, 'deleted_bytes': 7}


def test_abrupt_exit_preserves_counters_and_owned_lock_can_be_handed_off(tmp_path):
    import subprocess
    import sys
    from scripts import stage1_batch1 as queue
    b = ledger(tmp_path)
    code = '''import json,os,sys
from pathlib import Path
from scripts.stage1_batch1 import BatchLedger,take_batch_lock
work=Path(sys.argv[1]); grant=json.loads((work/'authorization.json').read_text())
b=BatchLedger(work,grant); month=b.open_month('2024-11'); b.charge(month,'rows',7)
take_batch_lock(b)
os._exit(17)
'''
    result = subprocess.run([sys.executable, '-B', '-c', code, str(b.work)], capture_output=True)
    assert result.returncode == 17, result.stderr.decode()
    assert b.totals()['reserved_rows'] == 7
    queue.take_batch_lock(b)
    assert len(list(b.work.glob('batch_writer_recovered_*.json'))) == 1
    assert b.totals()['reserved_rows'] == 7
    with pytest.raises(ValueError, match='active'):
        queue.take_batch_lock(b)


def test_unknown_lock_is_not_reclaimed(tmp_path):
    from scripts.stage1_batch1 import take_batch_lock
    b = ledger(tmp_path)
    (b.work/'batch_writer.lock').write_text('unknown owner')
    with pytest.raises(ValueError, match='unknown'):
        take_batch_lock(b)
    assert (b.work/'batch_writer.lock').read_text() == 'unknown owner'


def test_closed_month_clock_is_not_charged_for_later_months(tmp_path):
    from scripts.stage1_batch1 import BatchGuard
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    from scripts.stage1_october import amend
    amend(work, month_start_epoch=time.time()-7*3600, month_closed_epoch=time.time()-5*3600)
    guard = BatchGuard(b, work, [])
    guard.check()


def test_identity_verification_estimate_preserves_closeout(tmp_path):
    from scripts.stage1_batch1 import BatchGuard
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    b.grant.update(execution_seconds=4000, closeout_reserved_seconds=1200)
    guard = BatchGuard(b, work, [])
    with pytest.raises(LimitExceeded, match='closeout'):
        guard.begin_phase('identity_verification', 1200, 'independent exact checks', 10, 'partition proofs')


def test_unaffordable_transfer_refused_before_any_archive_request(tmp_path):
    from scripts.stage1_batch1 import preflight_transfer
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    b.grant['monthly_downloaded_payload_bytes'] = 100
    b.charge(work, 'payload', 5)
    with pytest.raises(LimitExceeded, match='payload'):
        preflight_transfer(b, work, tmp_path/'raw.zip', {'bytes': 100})
    assert json.loads((work/'budget.json').read_text())['archive_requests'] == 0


def test_insufficient_free_space_refused_before_any_archive_request(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as queue
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    monkeypatch.setattr(queue.shutil, 'disk_usage', lambda path: type('Space', (), {'free': b.grant['min_free_bytes']+10})())
    with pytest.raises(LimitExceeded, match='free'):
        queue.preflight_transfer(b, work, tmp_path/'raw.zip', {'bytes': 100})
    assert json.loads((work/'budget.json').read_text())['archive_requests'] == 0


def test_measurable_progress_extends_slice_before_it_expires(tmp_path):
    from scripts.stage1_batch1 import BatchGuard
    from scripts.stage1_october import amend
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    amend(work, month_start_epoch=time.time()-14000)
    guard = BatchGuard(b, work, [])
    guard.progress('identity_verification', 3)
    state = json.loads((work/'budget.json').read_text())
    assert state['monthly_slice_seconds'] > 14400
    assert len(state['runtime_extensions']) == 1
    assert state['reserved_rows'] == 0


def test_new_phase_progress_is_not_compared_as_old_phase_row_count(tmp_path):
    from scripts.stage1_october import amend
    b = ledger(tmp_path)
    work = b.open_month('2024-11')
    amend(work, month_start_epoch=time.time()-14000,
          progress={'phase': 'identity_verification', 'completed': 1, 'epoch': time.time()},
          extension_progress_basis={'phase': 'source_parse', 'completed': 4000000})
    b.reserve_time(work, 'identity_verification', 900)
    assert json.loads((work/'budget.json').read_text())['monthly_slice_seconds'] > 14400


def test_executed_lineage_changes_fail_before_execution(tmp_path):
    import hashlib
    from scripts.stage1_batch1 import verify_capsule
    source = tmp_path/'code.py'
    source.write_bytes(b'old source')
    work = tmp_path/'work'
    work.mkdir()
    capsule = work/'executed-code-v1.json'
    save_json(capsule, {'files': {'code.py': {'sha256': hashlib.sha256(b'old source').hexdigest()}}})
    from src.v2.data.collections import _pin
    save_json(work/'execution_preflight.json', {'executed_code': _pin(capsule, lambda: None)})
    verify_capsule(work, tmp_path)
    source.write_bytes(b'changed source')
    with pytest.raises(ValueError, match='revision'):
        verify_capsule(work, tmp_path)


def test_recovery_uses_explicit_versioned_preflight_not_latest(tmp_path):
    import hashlib
    from scripts.stage1_batch1 import verify_capsule
    from src.v2.data.collections import _pin
    source = tmp_path/'source.py'
    source.write_bytes(b'new')
    work = tmp_path/'work'
    work.mkdir()
    capsule = work/'executed-code-v2.json'
    save_json(capsule, {'files': {'source.py': {'sha256': hashlib.sha256(b'new').hexdigest()}}})
    save_json(work/'execution_preflight-v2.json', {'executed_code': _pin(capsule, lambda: None)})
    assert verify_capsule(work, tmp_path, 'execution_preflight-v2.json')['executed_code']['path'] == str(capsule.resolve())
    assert not (work/'execution_preflight.json').exists()


def test_closed_month_end_time_and_receipt_are_immutable_on_resume(tmp_path):
    from scripts.stage1_batch1 import close_month
    pin = dict(path=str(tmp_path/'cleanup_result.json'), bytes=1, sha256='a'*64)
    save_json(tmp_path/'budget.json', dict(status='COMPLETE', finalized=True,
        public_cache_verified=True, month_closed_epoch=1000, cleanup=pin, reserved_rows=7))
    before = (tmp_path/'budget.json').read_bytes()
    assert close_month(tmp_path, pin, 5000) == 1000
    assert (tmp_path/'budget.json').read_bytes() == before


def test_first_month_closure_requires_finalization_and_preserves_debt(tmp_path):
    from scripts.stage1_batch1 import close_month
    pin = dict(path=str(tmp_path/'cleanup_result.json'), bytes=1, sha256='a'*64)
    save_json(tmp_path/'budget.json', dict(status='COMPLETE', finalized=False,
        public_cache_verified=True, reserved_rows=7))
    with pytest.raises(ValueError, match='final'):
        close_month(tmp_path, pin, 1000)
    state = json.loads((tmp_path/'budget.json').read_text())
    state['finalized'] = True
    save_json(tmp_path/'budget.json', state)
    assert close_month(tmp_path, pin, 1000) == 1000
    assert json.loads((tmp_path/'budget.json').read_text())['reserved_rows'] == 7


def test_closed_month_cannot_switch_cleanup_receipt_on_resume(tmp_path):
    from scripts.stage1_batch1 import close_month
    pin = dict(path=str(tmp_path/'cleanup_result.json'), bytes=1, sha256='a'*64)
    save_json(tmp_path/'budget.json', dict(status='COMPLETE', finalized=True,
        public_cache_verified=True, month_closed_epoch=1000, cleanup=pin, reserved_rows=7))
    with pytest.raises(ValueError, match='cleanup'):
        close_month(tmp_path, dict(pin, sha256='b'*64), 5000)
    assert json.loads((tmp_path/'budget.json').read_text())['month_closed_epoch'] == 1000

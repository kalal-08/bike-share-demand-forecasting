"""An expanded queue cannot borrow another batch's paths or closed accounting."""

import json
import time
from pathlib import Path

import pytest

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import BatchLedger


def grant():
    value = json.loads(Path('artifacts/v2/ingest/batch1_authorization_v1.json').read_text())
    value.update(task_start_epoch=time.time(), month_directory_prefix='batch2_')
    return value


def test_month_paths_and_debt_remain_in_the_new_batch(tmp_path):
    value = grant()
    batch = BatchLedger(tmp_path/'batch2_shared', value)
    month = batch.open_month('2024-11')
    assert month == tmp_path/'batch2_202411'
    batch.charge(month, 'rows', 17)
    assert not (tmp_path/'batch1_202411').exists()
    assert BatchLedger(batch.work, value).totals()['reserved_rows'] == 17


@pytest.mark.parametrize('prefix', ['../batch_', 'batch2/other_', '', 'batch1_'])
def test_explicit_batch_paths_refuse_escape_and_collision(tmp_path, prefix):
    value = grant()
    value.update(month_directory_prefix=prefix, work_relative_path='data/v2/stage1/batch2_shared')
    with pytest.raises(ValueError, match='prefix'):
        BatchLedger(tmp_path/'batch2_shared', value)


def test_legacy_default_month_path_is_unchanged(tmp_path):
    value = grant()
    value.pop('month_directory_prefix')
    batch = BatchLedger(tmp_path/'old_shared', value)
    assert batch.month_path('2024-11') == tmp_path/'batch1_202411'


def test_inherited_debt_uses_predecessor_aggregate_not_final_month_only(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as queue
    value = grant()
    value.pop('month_directory_prefix')
    previous = BatchLedger(tmp_path/'old_shared', value)
    month = previous.open_month('2025-02')
    previous.charge(month, 'rows', 11)
    (month/'accepted').mkdir()
    save_json(month/'accepted/manifest.json', dict(month='2025-02'))
    full_parent = queue.logical._pin(month/'accepted/manifest.json', lambda: None)
    parent = {k: full_parent[k] for k in ('path', 'sha256')}
    save_json(month/'budget.json', dict(json.loads((month/'budget.json').read_text()),
        status='COMPLETE', finalized=True, public_cache_verified=True,
        accepted_manifest_sha256=parent['sha256']))
    save_json(previous.work/'result.json', dict(status='FOUR_MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF',
        final_manifest=full_parent, **previous.totals()))
    current = grant()
    current.update(predecessor_accounting='old_shared',
        inherited_row_reservations=27672011)
    batch = BatchLedger(tmp_path/'new_shared', current)
    monkeypatch.setattr(queue, 'ROOT', tmp_path)
    queue.verify_inherited_accounting(batch, parent)
    state = json.loads((month/'budget.json').read_text())
    state['reserved_rows'] = 12
    save_json(month/'budget.json', state)
    with pytest.raises(ValueError, match='accounting'):
        queue.verify_inherited_accounting(batch, parent)


def test_closed_batch_is_not_another_execution_allowance(tmp_path):
    from scripts import stage1_batch1 as queue
    batch = BatchLedger(tmp_path/'batch2_shared', grant())
    save_json(batch.work/'result.json', dict(status='MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF'))
    with pytest.raises(ValueError, match='closed batch'):
        queue.require_open_batch(batch)


def test_closed_month_recovery_preserves_receipts_and_refuses_manifest_drift(tmp_path):
    from scripts import stage1_batch1 as queue
    batch = BatchLedger(tmp_path/'batch2_shared', grant())
    work = batch.open_month('2024-11')
    parent = dict(path='parent.json', sha256='p')
    (work/'accepted').mkdir()
    save_json(work/'accepted/manifest.json', dict(month='2024-11'))
    ref = queue.logical._pin(work/'accepted/manifest.json', lambda: None)
    save_json(work/'cleanup_result.json', dict(accepted=ref, cache_verified_zero_source_reparse=True))
    save_json(work/'month_handoff.json', dict(month='2024-11', accepted=ref))
    queue.amend(work, status='COMPLETE', finalized=True, public_cache_verified=True,
        cache_reuse_verified=True, month_closed_epoch=123, parent=parent,
        accepted_manifest_sha256=ref['sha256'],
        cleanup=queue.logical._pin(work/'cleanup_result.json', lambda: None))
    before = (work/'budget.json').read_bytes()
    receipt = queue.closed_month_receipt(batch, '2024-11', parent)
    assert receipt['accepted'] == ref
    assert (work/'budget.json').read_bytes() == before
    save_json(work/'accepted/manifest.json', dict(month='2024-12'))
    with pytest.raises(ValueError, match='closed month'):
        queue.closed_month_receipt(batch, '2024-11', parent)


def test_custom_companions_count_outside_shared_workspace(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as queue
    value = grant()
    value['owned_companions'] = ['public.json']
    (tmp_path/'public.json').write_bytes(b'12345')
    batch = BatchLedger(tmp_path/'batch2_shared', value)
    monkeypatch.setattr(queue, 'ROOT', tmp_path)
    guard = queue.BatchGuard(batch, batch.work, [])
    guard.sampled_owned_sizes = {}
    assert guard._owned_sizes() == (0, 5)


def test_closeout_reads_the_explicit_batch_not_legacy_results(tmp_path, monkeypatch):
    from scripts import stage1_batch1_closeout as reporting
    monkeypatch.setattr(reporting, 'ROOT', tmp_path)
    value = grant()
    value['work_relative_path'] = 'data/v2/stage1/batch2_shared'
    authority = tmp_path/'grant.json'
    save_json(authority, value)
    expected = tmp_path/'data/v2/stage1/batch2_shared/result.json'
    class ReachedResult(Exception):
        pass
    original_load = reporting.load
    def stop_at_result(path, expected_pin=None):
        if Path(path) == authority:
            return original_load(path, expected_pin)
        assert Path(path) == expected
        raise ReachedResult()
    monkeypatch.setattr(reporting, 'load', stop_at_result)
    with pytest.raises(ReachedResult):
        reporting.run(authority)


def test_closeout_cache_inventory_does_not_turn_absent_paths_into_files(tmp_path):
    from scripts import stage1_batch1_closeout as reporting
    archive = tmp_path/'cached.zip'
    archive.write_bytes(b'fixture')
    entries = [{}, {'local_archive_path': None}, {'local_archive_path': ''},
        {'local_archive_path': str(tmp_path)},
        {'local_archive_path': str(tmp_path/'missing.zip')},
        {'local_archive_path': str(archive)}]
    assert reporting.cached_archive_count(entries) == 1


def test_resource_census_keeps_exact_totals_without_depth_multiplied_ownership_work(tmp_path):
    import cProfile
    from src.v2.data.april_pilot import disk_census
    tree = tmp_path/'tree'
    for index in range(100):
        folder = tree/f'd{index}'/'a'/'b'/'c'/'d'
        folder.mkdir(parents=True)
        (folder/'file').write_bytes(b'x')
    owned = tuple(tmp_path/f'absent{i}' for i in range(8))+(tree,)
    profile = cProfile.Profile()
    result = profile.runcall(disk_census, tmp_path, owned)
    assert result == (100, 100, 0, {p: 100 if p == tree else 0 for p in owned})
    # Count calls rather than wall time so slow CI hosts do not change the gate.
    assert sum(item.callcount for item in profile.getstats()) < 150_000


def test_resource_census_does_not_reconstruct_deep_paths_per_directory(tmp_path, monkeypatch):
    from src.v2.data import april_pilot
    folder = tmp_path/'duckdb_tmp'/'nested'
    folder.mkdir(parents=True)
    (folder/'spill').write_bytes(b'123')
    constructions = []
    original_path = april_pilot.Path

    def counted_path(value):
        constructions.append(value)
        return original_path(value)

    monkeypatch.setattr(april_pilot, 'Path', counted_path)
    assert april_pilot.disk_census(tmp_path, (tmp_path,)) == (3, 3, 3, {tmp_path: 3})
    assert len(constructions) == 1


def test_request_extension_retains_original_anchor_and_all_failed_attempts(tmp_path):
    batch = BatchLedger(tmp_path/'batch2_shared', grant())
    month = batch.open_month('2024-11')
    batch.charge(month, 'archive_requests', 3)
    original = (batch.work/'authorization.json').read_bytes()
    save_json(batch.work/'archive_request_extension_v1.json', dict(
        status='OWNER_APPROVED_ARCHIVE_REQUEST_EXTENSION', base_authorization=batch.authorization,
        source_month='2024-11', original_archive_attempts=3, additional_archive_attempts=1,
        additional_owned_companions=[]))
    resumed = BatchLedger(batch.work, batch.grant)
    resumed.charge(month, 'archive_requests', 1)
    assert json.loads((month/'budget.json').read_text())['archive_requests'] == 4
    assert (batch.work/'authorization.json').read_bytes() == original
    with pytest.raises(LimitExceeded, match='ceiling'):
        resumed.charge(month, 'archive_requests', 1)
    other = resumed.open_month('2024-12')
    resumed.charge(other, 'archive_requests', 3)
    with pytest.raises(LimitExceeded, match='ceiling'):
        resumed.charge(other, 'archive_requests', 1)


def test_two_month_extensions_preserve_independent_pins_and_other_month_caps(tmp_path):
    batch = BatchLedger(tmp_path/'batch2_shared', grant())
    first = batch.open_month('2024-11')
    second = batch.open_month('2024-12')
    for work in (first, second):
        batch.charge(work, 'archive_requests', 3)
    original = (batch.work/'authorization.json').read_bytes()
    for month, name in [('2024-11', 'archive_request_extension_v1.json'),
                        ('2024-12', 'archive_request_extension_202412_v1.json')]:
        save_json(batch.work/name, dict(status='OWNER_APPROVED_ARCHIVE_REQUEST_EXTENSION',
            base_authorization=batch.authorization, source_month=month,
            original_archive_attempts=3, additional_archive_attempts=1,
            additional_owned_companions=[]))
    resumed = BatchLedger(batch.work, batch.grant)
    for month, work in [('2024-11', first), ('2024-12', second)]:
        resumed.charge(work, 'archive_requests', 1)
        state = json.loads((work/'budget.json').read_text())
        assert state['archive_requests'] == 4
        assert state['archive_request_extension'] == resumed.request_extensions[month][1]
        with pytest.raises(LimitExceeded, match='ceiling'):
            resumed.charge(work, 'archive_requests', 1)
    assert resumed.archive_attempt_limit('2025-01') == 3
    assert (batch.work/'authorization.json').read_bytes() == original


def test_duplicate_extension_cannot_stack_another_request_for_one_month(tmp_path):
    batch = BatchLedger(tmp_path/'batch2_shared', grant())
    value = dict(status='OWNER_APPROVED_ARCHIVE_REQUEST_EXTENSION',
        base_authorization=batch.authorization, source_month='2024-11',
        original_archive_attempts=3, additional_archive_attempts=1)
    save_json(batch.work/'archive_request_extension_v1.json', value)
    save_json(batch.work/'archive_request_extension_202411_v1.json', value)
    with pytest.raises(ValueError, match='duplicate'):
        BatchLedger(batch.work, batch.grant)


def test_fourth_request_resumes_only_the_authenticated_prefix(tmp_path, monkeypatch):
    import hashlib
    import io
    from src.v2.data import acquire
    class Response(io.BytesIO):
        status = 206
        headers = {'ETag': '"same"', 'Content-Length': '3', 'Content-Range': 'bytes 3-5/6'}
    work = tmp_path/'work'
    work.mkdir()
    target = tmp_path/'raw.zip'
    partial = target.with_suffix('.zip.october.partial')
    partial.write_bytes(b'abc')
    meta = dict(url='https://s3.amazonaws.com/tripdata/a.zip', bytes=6, etag='"same"')
    save_json(work/'transfer_preflight.json', dict(metadata=meta, target=str(target.resolve())))
    save_json(work/'transfer_prefix.json', dict(bytes=3, sha256=hashlib.sha256(b'abc').hexdigest(), metadata=meta))
    for number in range(1, 4):
        save_json(work/f'transfer-attempt-{number}.json', dict(failed_attempt=number))
    def opened(request):
        assert request.headers['Range'] == 'bytes=3-'
        assert request.headers['If-match'] == '"same"'
        return Response(b'def')
    monkeypatch.setattr(acquire, '_open', opened)
    charges = []
    proof = acquire.download(target, work, meta, lambda *args: charges.append(args),
        lambda: None, max_attempts=4)
    assert target.read_bytes() == b'abcdef' and proof['bytes'] == 6
    assert charges == [('archive_requests', 1), ('payload', 3)]
    assert len(list(work.glob('transfer-attempt-*.json'))) == 4
    assert json.loads((work/'transfer-attempt-1.json').read_text()) == {'failed_attempt': 1}


def test_reporting_accepts_distinct_identity_count_below_occurrence_count():
    from scripts import stage1_batch1_closeout as reporting
    scope = dict(output_descriptor_sha256='m'*64, verifier_sha256='v'*64, engine_wrapper_sha256='e'*64)
    value = dict(scope=scope, result=dict(status='PASS', identity_rows=1, source_csv_rows_parsed=0))
    reporting.validate_identity_result(value, scope, 3)
    with pytest.raises(ValueError, match='identity'):
        reporting.validate_identity_result(value, dict(scope, verifier_sha256='changed'), 3)
    value['result']['identity_rows'] = 4
    with pytest.raises(ValueError, match='identity'):
        reporting.validate_identity_result(value, scope, 3)


def test_dependency_walk_omits_only_registered_synthetic_metadata(tmp_path):
    from scripts.stage1_batch1 import operational_dependencies
    work = tmp_path/'work'
    fixtures = work/'final-tests'
    fixtures.mkdir(parents=True)
    (fixtures/'invalid.json').write_text('{')
    save_json(work/'scratch_registration.json', dict(boundary=str(work.resolve()), namespaces=[
        dict(path='final-tests', kind='SYNTHETIC_TEST_BULK', allowed_extensions=['.parquet'])]))
    protected = fixtures/'required.parquet'
    protected.write_bytes(b'required')
    save_json(work/'real_checkpoint.json', dict(required=str(protected)))
    assert protected.resolve() in operational_dependencies(work)


def test_empty_diagnostics_are_not_root_dependencies(tmp_path):
    from scripts.stage1_batch1 import cleanup_dependencies
    required = tmp_path/'required.parquet'
    required.write_bytes(b'protected')
    assert cleanup_dependencies(dict(stderr='', note='  ', required=str(required)), tmp_path) == {required}
    assert tmp_path in cleanup_dependencies(dict(explicit_scope=str(tmp_path)), tmp_path)


@pytest.mark.parametrize('path,kind,boundary', [('.', 'SYNTHETIC_TEST_BULK', True),
    ('../outside', 'SYNTHETIC_TEST_BULK', True), ('final-tests', 'SYNTHETIC_TEST_BULK', False)])
def test_dependency_walk_refuses_invalid_synthetic_ownership(tmp_path, path, kind, boundary):
    from scripts.stage1_batch1 import operational_dependencies
    save_json(tmp_path/'scratch_registration.json', dict(
        boundary=str(tmp_path.resolve()) if boundary else 'wrong',
        namespaces=[dict(path=path, kind=kind, allowed_extensions=[])]))
    with pytest.raises(ValueError):
        operational_dependencies(tmp_path)


def test_report_date_uses_owner_timezone_at_utc_day_boundary():
    from scripts import stage1_batch1_closeout as reporting
    assert reporting.report_date(68400) == '1970-01-02'


def test_reporting_retains_failed_guard_costs_and_marks_missing_recovery_telemetry(tmp_path):
    from types import SimpleNamespace
    from scripts import stage1_batch1_closeout as reporting
    shared, old, new = tmp_path/'shared', tmp_path/'old', tmp_path/'new'
    for path in (shared, old, new):
        path.mkdir()
    save_json(old/'budget.json', dict(resources=dict(peak_rss_bytes=900, runtime_seconds=700)))
    original = reporting.pin(old/'budget.json')
    save_json(shared/'recovery.json', dict(source_month='2025-08'))
    authority = reporting.pin(shared/'recovery.json')
    save_json(new/'month_handoff.json', dict(resources=dict(peak_rss_bytes=100, runtime_seconds=20)))
    (shared/'failures.jsonl').write_text(json.dumps(dict(epoch=1, error='runtime', recovery=authority))+'\n')
    ledger = SimpleNamespace(work=shared, month_recoveries={'2025-08': (
        dict(original_budget=original, original_work=str(old), replacement_work=str(new)), authority, True)})
    result = reporting.recovery_resource_history(ledger)[0]
    assert result['known_sampled_peak_rss_bytes'] == 900
    assert result['missing_failure_resource_measurements'] == 1
    assert result['all_attempt_peak_verified'] is False
    assert result['original_failed_budget']['resources']['runtime_seconds'] == 700
    assert result['closed_handoff']['resources']['runtime_seconds'] == 20
    save_json(old/'budget.json', dict(resources=dict(peak_rss_bytes=1)))
    with pytest.raises(ValueError, match='pinned receipt'):
        reporting.recovery_resource_history(ledger)

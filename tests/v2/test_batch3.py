"""Batch 3 reserves complete closeout work without borrowing protected authority."""
import json
import time
from pathlib import Path

import pytest


def test_all_closed_months_run_only_batch_cleanup(tmp_path, monkeypatch):
    from scripts import stage1_batch1 as runner
    grant = json.loads(Path('artifacts/v2/ingest/batch3_authorization_v1.json').read_text())
    grant['work_relative_path'] = 'data/v2/stage1/batch3_closed'
    grant['task_start_epoch'] = time.time()
    work = tmp_path / grant['work_relative_path']
    batch = BatchLedger(work, grant)
    authority = tmp_path / 'grant.json'
    save_json(authority, grant)
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    monkeypatch.setattr(runner, 'require_open_batch', lambda ledger: None)
    monkeypatch.setattr(runner, 'verify_capsule', lambda *args: dict(executed_code={}))
    monkeypatch.setattr(runner, 'digest', lambda *args: grant['parent_sha256'])
    monkeypatch.setattr(runner, 'verify_inherited_accounting', lambda *args: None)
    monkeypatch.setattr(runner, 'closed_month_receipt',
        lambda ledger, month, parent: dict(month=month, accepted=parent))
    monkeypatch.setattr(runner, 'run_month', lambda *args: pytest.fail('closed sources must not run'))
    calls = []

    class Guard:
        def __init__(self, ledger, boundary, external):
            calls.append((boundary, external))

        def start(self):
            pass

        def stop(self):
            pass

    monkeypatch.setattr(runner, 'BatchGuard', Guard)
    monkeypatch.setattr(runner, 'cleanup_owned', lambda ledger, boundary, parent, guard: dict(status='PASS'))
    before = batch.totals()
    runner.execute(authorization=authority)
    result = json.loads((work / 'result.json').read_text())
    assert calls == [(work, [])]
    assert len(result['completed']) == 8
    assert result['status'] == 'MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF'
    assert batch.totals() == before

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import BatchGuard, BatchLedger
from scripts.stage1_october import amend


def ledger(tmp_path, *, aggregate_remaining=None, legacy=False):
    grant = json.loads(Path('artifacts/v2/ingest/batch3_authorization_v1.json').read_text())
    grant['task_start_epoch'] = time.time()
    if aggregate_remaining is not None:
        grant['task_start_epoch'] -= grant['execution_seconds']-grant['closeout_reserved_seconds']-aggregate_remaining
    if legacy:
        grant.pop('monthly_closeout_reserved_seconds')
    return BatchLedger(tmp_path/'batch3_shared', grant)


def closeout(guard, estimate=900):
    guard.begin_phase('monthly_registered_cleanup_and_closeout', estimate,
        'Closed writers; exact dependencies and post-cleanup caches', 1,
        'Authenticated plan and durable intent/outcome journal')


def test_batch3_closeout_reserves_2700_before_work(tmp_path):
    batch = ledger(tmp_path)
    work = batch.open_month('2025-11')
    closeout(BatchGuard(batch, work, []))
    assert json.loads((work/'budget.json').read_text())['phase_reservations'][-1]['estimated_seconds'] == 2700


def test_closeout_refuses_insufficient_monthly_authority_without_refunds(tmp_path):
    batch = ledger(tmp_path)
    work = batch.open_month('2025-11')
    batch.charge(work, 'rows', 17)
    amend(work, month_start_epoch=time.time()-19600, monthly_slice_seconds=21600)
    before = batch.totals()
    with pytest.raises(LimitExceeded, match='monthly'):
        closeout(BatchGuard(batch, work, []))
    assert batch.totals() == before
    assert 'phase_reservations' not in json.loads((work/'budget.json').read_text())
    assert BatchLedger(batch.work, batch.grant).totals() == before


def test_closeout_refuses_borrowing_final_batch_reserve(tmp_path):
    batch = ledger(tmp_path, aggregate_remaining=2000)
    work = batch.open_month('2025-11')
    before = batch.totals()
    with pytest.raises(LimitExceeded, match='batch closeout'):
        closeout(BatchGuard(batch, work, []))
    assert batch.totals() == before
    assert 'phase_reservations' not in json.loads((work/'budget.json').read_text())


def test_closeout_extends_slice_only_from_recent_forward_progress(tmp_path):
    batch = ledger(tmp_path)
    work = batch.open_month('2025-11')
    amend(work, month_start_epoch=time.time()-13000,
        progress=dict(phase='identity_verification',completed=32,epoch=time.time()))
    closeout(BatchGuard(batch, work, []))
    state = json.loads((work/'budget.json').read_text())
    assert state['monthly_slice_seconds'] == 16200
    assert len(state['runtime_extensions']) == 1
    assert state['reserved_rows'] == 0


@pytest.mark.parametrize('progress', [None, dict(phase='identity_verification',completed=32,epoch=0)])
def test_closeout_cannot_extend_without_recent_progress(tmp_path, progress):
    batch = ledger(tmp_path)
    work = batch.open_month('2025-11')
    amend(work, month_start_epoch=time.time()-13000, progress=progress or {})
    with pytest.raises(LimitExceeded, match='recent forward progress'):
        closeout(BatchGuard(batch, work, []))


def test_closeout_does_not_reduce_larger_measured_requirement(tmp_path):
    batch = ledger(tmp_path)
    work = batch.open_month('2025-11')
    closeout(BatchGuard(batch, work, []), estimate=3600)
    assert json.loads((work/'budget.json').read_text())['phase_reservations'][-1]['estimated_seconds'] == 3600


def test_closed_legacy_grant_retains_900_second_policy(tmp_path):
    batch = ledger(tmp_path, legacy=True)
    work = batch.open_month('2025-11')
    closeout(BatchGuard(batch, work, []))
    assert json.loads((work/'budget.json').read_text())['phase_reservations'][-1]['estimated_seconds'] == 900


def july_runner():
    import runpy
    path = Path('data/v2/stage1/batch3_202511_202609/recover_july.py')
    assert path.exists(), 'July recovery must validate interrupted evidence before allocation'
    return runpy.run_path(str(path))


@pytest.mark.parametrize('prefix,status,proposal,scope', [
    ('batch1', 'BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY',
     'batch2_202503_202506_proposal.md', 'PROPOSED_BATCH2_202503_202506'),
    ('batch2', 'BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY', 'batch3_proposal.md', 'PROPOSED_BATCH3'),
    ('batch3', 'BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY',
     'docs/HANDOFF.md', 'STAGE1_REMAINING_ADMISSION_GATES'),
])
def test_final_report_names_actual_batch_and_stops_after_final_queue(prefix, status, proposal, scope):
    from scripts import stage1_batch1_closeout as reporting
    assert reporting.reporting_targets(prefix) == (status, proposal, scope)


def test_final_report_refuses_unknown_batch_instead_of_reusing_previous_label():
    from scripts import stage1_batch1_closeout as reporting
    with pytest.raises(ValueError, match='unsupported batch'):
        reporting.reporting_targets('batch4')


def july_finalization(tmp_path, **changes):
    from src.v2.data import collections as logical
    base = ledger(tmp_path)
    old = base.open_month('2026-07')
    amend(old, status='BLOCKED', reserved_rows=17, initial_identity_build_reserved=True)
    original = logical._pin(old/'budget.json', lambda: None)
    new = old.with_name(old.name+'_recovery1')
    new.mkdir()
    save_json(new/'budget.json', json.loads((old/'budget.json').read_text()))
    receipt = base.work/'month_recovery_202607_v1.json'
    save_json(receipt, dict(status='OWNER_APPROVED_REPLACEMENT_IDENTITY_RECOVERY',
        source_month='2026-07', base_authorization=base.authorization,
        original_work=str(old), replacement_work=str(new), original_budget=original,
        replacement_identity_builds=1, additional_source_row_reservations=0, downloads=0,
        execution_start_epoch=1, execution_seconds=12600, deadline_epoch=12601))
    recovery_pin = logical._pin(receipt, lambda: None)
    save_json(base.work/'month_recovery_activation_202607_v1.json', dict(authorization=recovery_pin))
    extension = dict(status='OWNER_APPROVED_TIME_ONLY_FINALIZATION', source_month='2026-07',
        base_authorization=base.authorization, recovery_authorization_sha256=recovery_pin['sha256'],
        execution_start_epoch=time.time(), execution_seconds=18000, deadline_epoch=time.time()+18000,
        additional_source_row_reservations=0, downloads=0, replacement_identity_builds=0,
        physical_and_aggregate_limits='UNCHANGED')
    extension.update(changes)
    save_json(base.work/'july_finalization_authorization_v1.json', extension)
    return base, old, new, original


def test_july_time_only_grant_reuses_debt_and_preserves_original(tmp_path):
    from src.v2.data import collections as logical
    base, old, new, original = july_finalization(tmp_path)
    resumed = BatchLedger(base.work, base.grant)
    resumed.reserve_time(new, 'remaining_verification_and_closeout', 15500)
    assert resumed.totals()['reserved_rows'] == 17
    assert logical._pin(old/'budget.json', lambda: None) == original
    with pytest.raises(LimitExceeded, match='recovery'):
        resumed.reserve_time(new, 'overrun', 18001)


@pytest.mark.parametrize('changes', [dict(execution_seconds=18001), dict(downloads=1),
    dict(replacement_identity_builds=1), dict(additional_source_row_reservations=1),
    dict(base_authorization={}), dict(recovery_authorization_sha256='wrong')])
def test_july_time_only_grant_refuses_extra_scope_or_unlinked_authority(tmp_path, changes):
    base, _, _, _ = july_finalization(tmp_path, **changes)
    with pytest.raises(ValueError, match='finalization'):
        BatchLedger(base.work, base.grant)


@pytest.mark.parametrize('missing_authority', [True, False])
def test_july_finalizer_refuses_unapproved_or_changed_state_before_recovery(tmp_path, monkeypatch,
                                                                        missing_authority):
    import runpy
    from types import SimpleNamespace
    runner = runpy.run_path('data/v2/stage1/batch3_202511_202609/finalize_july.py')
    entry = runner['finalize']
    authority = tmp_path/'grant.json'
    save_json(authority, {})
    save_json(tmp_path/'july_finalization_authorization_v1.json', {})
    save_json(tmp_path/'budget.json', dict(status='BLOCKED', reserved_rows=17))
    before = (tmp_path/'budget.json').read_bytes()
    extension = None if missing_authority else dict(source_month='2026-07', stopped_budget_sha256='wrong')
    ledger = SimpleNamespace(finalization_extension=extension, month_path=lambda month: tmp_path)
    monkeypatch.setitem(entry.__globals__, 'WORK', tmp_path)
    monkeypatch.setitem(entry.__globals__, 'AUTH', authority)
    monkeypatch.setitem(entry.__globals__, 'BatchLedger', lambda work, grant: ledger)
    with pytest.raises(ValueError, match='authority missing' if missing_authority else 'stopped budget differs'):
        entry()
    assert (tmp_path/'budget.json').read_bytes() == before
    assert not (tmp_path/'identity.sqlite').exists()


def test_july_recovery_accepts_interrupted_pending_without_rewriting_debt(tmp_path):
    from src.v2.data import collections as logical
    save_json(tmp_path/'budget.json', dict(status='PENDING', initial_identity_build_reserved=True,
        reserved_rows=17, month_start_epoch=1, progress=dict(partial_resumable=False)))
    before = (tmp_path/'budget.json').read_bytes()
    expected = logical._pin(tmp_path/'budget.json', lambda: None)
    july_runner()['validate_interruption'](tmp_path, expected)
    assert (tmp_path/'budget.json').read_bytes() == before


@pytest.mark.parametrize('failure', ['complete', 'unreserved', 'descriptor', 'changed_debt'])
def test_july_recovery_refuses_incompatible_original_state(tmp_path, failure):
    from src.v2.data import collections as logical
    save_json(tmp_path/'budget.json', dict(status='PENDING', initial_identity_build_reserved=True,
        reserved_rows=17, month_start_epoch=1))
    expected = logical._pin(tmp_path/'budget.json', lambda: None)
    state = json.loads((tmp_path/'budget.json').read_text())
    if failure == 'complete':
        save_json(tmp_path/'budget.json', dict(state, status='COMPLETE'))
        expected = logical._pin(tmp_path/'budget.json', lambda: None)
    elif failure == 'unreserved':
        save_json(tmp_path/'budget.json', dict(state, initial_identity_build_reserved=False))
        expected = logical._pin(tmp_path/'budget.json', lambda: None)
    elif failure == 'descriptor':
        save_json(tmp_path/'identity_descriptor.json', {})
    else:
        save_json(tmp_path/'budget.json', dict(state, reserved_rows=0))
    with pytest.raises(ValueError):
        july_runner()['validate_interruption'](tmp_path, expected)

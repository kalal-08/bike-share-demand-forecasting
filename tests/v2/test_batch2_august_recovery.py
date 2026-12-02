"""A replacement namespace must preserve failed debt and cannot widen its grant."""

import json
import time
from pathlib import Path

import pytest

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import BatchGuard, BatchLedger, logical


def recovery(tmp_path, *, activate=True):
    grant = json.loads(Path('artifacts/v2/ingest/batch2_authorization_v1.json').read_text())
    grant.update(task_start_epoch=time.time()-100, owned_companions=[])
    base = BatchLedger(tmp_path/'batch2_shared', grant)
    old = base.open_month('2025-08')
    state = json.loads((old/'budget.json').read_text())
    state.update(status='BLOCKED', reserved_rows=17, downloaded_payload_reserved_bytes=23,
                 initial_identity_build_reserved=True, month_start_epoch=time.time()-25000,
                 failures=[dict(error='monthly maximum runtime')])
    save_json(old/'budget.json', state)
    new = old.with_name(old.name+'_recovery1')
    new.mkdir()
    save_json(new/'budget.json', dict(state, status='PENDING', initial_identity_build_reserved=False,
                                    monthly_slice_seconds=35000))
    authority = dict(status='OWNER_APPROVED_REPLACEMENT_IDENTITY_RECOVERY', source_month='2025-08',
        base_authorization=base.authorization, original_work=str(old), replacement_work=str(new),
        original_budget=logical._pin(old/'budget.json', lambda: None),
        replacement_identity_builds=1, additional_source_row_reservations=0, downloads=0,
        execution_start_epoch=time.time(), issued_epoch=time.time(), execution_seconds=9000,
        deadline_epoch=time.time()+9000, additional_owned_companions=[])
    receipt = base.work/'month_recovery_202508_v1.json'
    save_json(receipt, authority)
    if activate:
        save_json(base.work/'month_recovery_activation_202508_v1.json',
                  dict(authorization=logical._pin(receipt, lambda: None)))
    return base, old, new, receipt


def test_active_replacement_preserves_original_debt_and_failed_bytes(tmp_path):
    base, old, new, _ = recovery(tmp_path)
    before = (old/'budget.json').read_bytes()
    resumed = BatchLedger(base.work, base.grant)
    assert resumed.month_path('2025-08') == new
    assert resumed.totals() == dict(reserved_rows=17, cumulative_reserved_rows=37861017,
                                   downloaded_payload_reserved_bytes=23)
    for kind in ('rows', 'payload', 'archive_requests', 'metadata_requests'):
        with pytest.raises(ValueError, match='zero'):
            resumed.charge(new, kind, 1)
    assert (old/'budget.json').read_bytes() == before
    assert resumed.month_path('2025-09') == base.month_path('2025-09')


def test_unactivated_recovery_does_not_redirect_readers(tmp_path):
    base, old, _, _ = recovery(tmp_path, activate=False)
    assert BatchLedger(base.work, base.grant).month_path('2025-08') == old


@pytest.mark.parametrize('tamper', ['old_debt', 'activation', 'escape'])
def test_recovery_refuses_changed_debt_unpinned_activation_or_foreign_namespace(tmp_path, tamper):
    base, old, _, receipt = recovery(tmp_path)
    if tamper == 'old_debt':
        save_json(old/'budget.json', dict(json.loads((old/'budget.json').read_text()), reserved_rows=0))
    elif tamper == 'activation':
        save_json(base.work/'month_recovery_activation_202508_v1.json', dict(authorization={}))
    else:
        save_json(receipt, dict(json.loads(receipt.read_text()), replacement_work=str(tmp_path/'foreign')))
    with pytest.raises(ValueError, match='recovery'):
        BatchLedger(base.work, base.grant)


def test_recovery_runtime_is_separate_but_cannot_borrow_batch_closeout(tmp_path):
    base, _, new, receipt = recovery(tmp_path)
    resumed = BatchLedger(base.work, base.grant)
    resumed.reserve_time(new, 'identity_build', 3600)
    with pytest.raises(LimitExceeded, match='recovery'):
        resumed.reserve_time(new, 'too_long', 9001)
    # A valid recovery deadline still cannot spend the batch's final reserve.
    resumed.grant['task_start_epoch'] = time.time()-resumed.grant['execution_seconds']+100
    with pytest.raises(LimitExceeded, match='closeout'):
        resumed.reserve_time(new, 'phase', 1)


def test_guard_counts_failed_and_replacement_namespaces_together(tmp_path):
    base, old, new, _ = recovery(tmp_path)
    resumed = BatchLedger(base.work, base.grant)
    (old/'identity.sqlite').write_bytes(b'x'*400)
    (new/'identity.sqlite').write_bytes(b'x'*600)
    raw = tmp_path/'202508-citibike-tripdata.zip'
    raw.write_bytes(b'x'*10)
    guard = BatchGuard(resumed, new, [raw])
    guard.sampled_owned_sizes = {old/'identity.sqlite': 400, new/'identity.sqlite': 600}
    monthly, total = guard._owned_sizes()
    assert monthly == 1010
    assert total == 1010
    assert old.resolve() in guard.owned_paths and new.resolve() in guard.owned_paths


def test_namespace_activation_reuses_objects_and_never_resets_a_started_build(tmp_path):
    from scripts import stage1_batch1 as queue
    activate = getattr(queue, 'activate_recovery_namespace', None)
    assert callable(activate), 'explicit checkpointed namespace activation is required'
    base, old, new, _ = recovery(tmp_path, activate=False)
    (new/'budget.json').unlink()
    new.rmdir()
    save_json(old/'source_proof.json', dict(source_month='2025-08', canonical_inputs=[{'path':'retained.parquet'}],
        budget_gate=dict(path=str(old/'budget.json'), authorization_sha256=base.authorization['sha256'])))
    save_json(old/'ordered_source_proof.json', dict(logical_reader={'path':'retained-reader.json'}))
    save_json(old/'archive_spec.json', {'source_month':'2025-08'})
    save_json(old/'official-metadata.json', {'source':'official'})
    inputs = {name:logical._pin(old/name, lambda: None) for name in
              ('source_proof.json','ordered_source_proof.json','archive_spec.json','official-metadata.json')}
    before = (old/'budget.json').read_bytes()
    ledger = BatchLedger(base.work, base.grant)
    assert activate(ledger, '2025-08', inputs) == new
    assert not (new/'source.parquet').exists()
    assert json.loads((new/'source_proof.json').read_text())['canonical_inputs'] == [{'path':'retained.parquet'}]
    current = json.loads((new/'budget.json').read_text())
    assert current['reserved_rows'] == 17 and current['initial_identity_build_reserved'] is False
    save_json(new/'budget.json', dict(current, initial_identity_build_reserved=True))
    activate(BatchLedger(base.work, base.grant), '2025-08', inputs)
    assert json.loads((new/'budget.json').read_text())['initial_identity_build_reserved'] is True
    assert (old/'budget.json').read_bytes() == before


def test_changed_recovery_counter_cannot_refund_inherited_rows(tmp_path):
    base, _, new, _ = recovery(tmp_path)
    save_json(new/'budget.json', dict(json.loads((new/'budget.json').read_text()), reserved_rows=0))
    with pytest.raises(ValueError, match='debt'):
        BatchLedger(base.work, base.grant).totals()


def test_time_only_finalization_extends_deadline_without_refunding_debt(tmp_path):
    base, old, new, receipt = recovery(tmp_path)
    authority = json.loads(receipt.read_text())
    authority.update(execution_start_epoch=time.time()-10000, deadline_epoch=time.time()-1000)
    save_json(receipt, authority)
    save_json(base.work/'month_recovery_activation_202508_v1.json',
              dict(authorization=logical._pin(receipt, lambda: None)))
    save_json(base.work/'august_finalization_authorization_v1.json', dict(
        status='OWNER_APPROVED_TIME_ONLY_FINALIZATION', source_month='2025-08',
        recovery_authorization_sha256=logical._pin(receipt, lambda: None)['sha256'],
        execution_start_epoch=time.time(), execution_seconds=2400, deadline_epoch=time.time()+2400,
        additional_source_row_reservations=0, downloads=0, replacement_identity_builds=0,
        physical_and_aggregate_limits='UNCHANGED'))
    ledger = BatchLedger(base.work, base.grant)
    ledger.reserve_time(new, 'finalization', 900)
    assert ledger.totals()['reserved_rows'] == 17
    assert json.loads(receipt.read_text()) == authority
    with pytest.raises(LimitExceeded, match='recovery'):
        ledger.reserve_time(new, 'overrun', 2401)


@pytest.mark.parametrize('field,value', [('replacement_identity_builds', 1), ('downloads', 1),
    ('additional_source_row_reservations', 1), ('recovery_authorization_sha256', 'wrong')])
def test_time_only_finalization_rejects_expanded_or_unlinked_authority(tmp_path, field, value):
    base, _, _, receipt = recovery(tmp_path)
    extension = dict(status='OWNER_APPROVED_TIME_ONLY_FINALIZATION', source_month='2025-08',
        recovery_authorization_sha256=logical._pin(receipt, lambda: None)['sha256'],
        execution_start_epoch=time.time(), execution_seconds=2400, deadline_epoch=time.time()+2400,
        additional_source_row_reservations=0, downloads=0, replacement_identity_builds=0,
        physical_and_aggregate_limits='UNCHANGED')
    extension[field] = value
    save_json(base.work/'august_finalization_authorization_v1.json', extension)
    with pytest.raises(ValueError, match='finalization'):
        BatchLedger(base.work, base.grant)


def test_finalization_requires_authenticated_completed_identity(tmp_path):
    from scripts import stage1_batch2_august_recovery as runner
    validate = getattr(runner, 'validate_finalization_checkpoint', None)
    assert callable(validate), 'finalization must refuse an absent completed identity'
    with pytest.raises(ValueError, match='complete identity'):
        validate(tmp_path, lambda: None)
    save_json(tmp_path/'identity_descriptor.json', dict(identity={'path':'unused'}))
    save_json(tmp_path/'accounting.json', dict(identity_descriptor_sha256='wrong'))
    with pytest.raises(ValueError, match='complete identity'):
        validate(tmp_path, lambda: None)


def test_time_only_finalization_uses_remaining_verification_phase_estimate(tmp_path, monkeypatch):
    base, _, new, _ = recovery(tmp_path)
    ledger = BatchLedger(base.work, base.grant)
    ledger.finalization_extension = {'source_month': '2025-08', 'deadline_epoch': time.time()+1500}
    guard = BatchGuard(ledger, new, [])
    monkeypatch.setattr(guard, 'check', lambda: None)
    guard.begin_phase('identity_verification', 1200, 'Reuse authenticated partitions', 32, 'checkpoint')
    assert json.loads((new/'budget.json').read_text())['phase_reservations'][-1]['estimated_seconds'] == 1200


def test_resuming_outer_candidate_keeps_failures_and_requires_same_authority(tmp_path):
    from scripts import stage1_batch2_august_recovery as runner
    prepare = getattr(runner, 'resume_outer_candidate', None)
    assert callable(prepare), 'recovered candidate must become PENDING, not remain BLOCKED'
    grant = {'sha256': 'approved'}
    save_json(tmp_path/'budget.json', dict(status='BLOCKED', finalization_authorization=grant,
                                         failures=[{'error':'previous'}], reserved_rows=17))
    prepare(tmp_path, grant)
    state = json.loads((tmp_path/'budget.json').read_text())
    assert state['status'] == 'PENDING'
    assert state['failures'] == [{'error':'previous'}] and state['reserved_rows'] == 17
    with pytest.raises(ValueError, match='authority'):
        prepare(tmp_path, {'sha256':'wrong'})
    save_json(tmp_path/'resource_stop.json', {'reason':'physical limit'})
    with pytest.raises(ValueError, match='resource'):
        prepare(tmp_path, grant)


def test_closeout_only_time_grant_keeps_original_deadlines_and_debt(tmp_path):
    base, _, new, receipt = recovery(tmp_path)
    finalization = dict(status='OWNER_APPROVED_TIME_ONLY_FINALIZATION', source_month='2025-08',
        recovery_authorization_sha256=logical._pin(receipt, lambda: None)['sha256'],
        execution_start_epoch=time.time()-3000, execution_seconds=2400, deadline_epoch=time.time()-600,
        additional_source_row_reservations=0, downloads=0, replacement_identity_builds=0,
        physical_and_aggregate_limits='UNCHANGED')
    prior = base.work/'august_finalization_authorization_v1.json'
    save_json(prior, finalization)
    save_json(base.work/'august_closeout_authorization_v1.json', dict(
        status='OWNER_APPROVED_CLOSEOUT_ONLY', source_month='2025-08',
        previous_finalization_authorization_sha256=logical._pin(prior, lambda: None)['sha256'],
        execution_start_epoch=time.time(), execution_seconds=1200, deadline_epoch=time.time()+1200,
        additional_source_row_reservations=0, downloads=0, replacement_identity_builds=0,
        physical_and_aggregate_limits='UNCHANGED'))
    ledger = BatchLedger(base.work, base.grant)
    ledger.reserve_time(new, 'closeout', 900)
    assert ledger.totals()['reserved_rows'] == 17
    assert json.loads(prior.read_text()) == finalization
    with pytest.raises(LimitExceeded, match='recovery'):
        ledger.reserve_time(new, 'overrun', 1201)

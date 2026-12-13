import hashlib
import json

import pytest

from src.v2.modeling.recovery_grant import prepare_recovery_authority


def test_recovery_inherits_charges_and_preserves_original():
    original = {'purpose': 'STAGE4_FULL_CONDITIONAL', 'created_epoch': 1,
                'limits': {'runtime_seconds': 14400, 'max_disk': 12 * 1024**3,
                           'hash_bytes': 16 * 1024**3, 'input_rows': 700}}
    raw = json.dumps(original).encode()
    budget = {'authorization_sha256': hashlib.sha256(raw).hexdigest(),
              'counters': {'input_rows': 138, 'hash_bytes': 23}}
    grant, counters = prepare_recovery_authority(raw, budget, 2)
    assert counters == budget['counters']
    assert grant['prior_authorization_sha256'] == budget['authorization_sha256']
    assert grant['limits']['input_rows'] == 700
    assert grant['limits']['hash_bytes'] == 23 + 20 * 1024**3
    assert original['limits']['runtime_seconds'] == 14400
    with pytest.raises(ValueError, match='do not match'):
        prepare_recovery_authority(raw, {'authorization_sha256': 'wrong'}, 2)


def test_recovery_guard_refuses_missing_inherited_budget(tmp_path):
    from src.v2.modeling.recovery_guard import RecoveryGuard

    with pytest.raises(ValueError, match='inherit previous counters'):
        RecoveryGuard(tmp_path, tmp_path / 'old')


def test_recovery_guard_tolerates_disappearing_budget_file(tmp_path, monkeypatch):
    from pathlib import Path
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.recovery_guard import RecoveryGuard

    pending = tmp_path / 'budget.json.pending'
    pending.write_text('temporary')
    original_stat = Path.stat
    calls = {'count': 0}
    def stat(path, *args, **kwargs):
        if path == pending:
            calls['count'] += 1
            if calls['count'] == 2:
                raise FileNotFoundError(path)
        return original_stat(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'stat', stat)
    monkeypatch.setattr(ConsumerGuard, 'check', lambda self: None)
    guard = object.__new__(RecoveryGuard)
    guard.path = tmp_path
    guard.check()


def test_record_recovery_authority_is_exclusive_and_durable(tmp_path):
    from src.v2.modeling.recovery_grant import record_recovery_authority

    raw = json.dumps({'purpose': 'STAGE4_FULL_CONDITIONAL', 'created_epoch': 1,
                      'limits': {'input_rows': 700}}).encode()
    old = {'authorization_sha256': hashlib.sha256(raw).hexdigest(), 'counters': {'input_rows': 138}}
    _, saved = record_recovery_authority(tmp_path, raw, old, 2)
    assert json.loads((tmp_path / 'budget.json').read_text()) == saved
    assert saved['authorization_sha256'] == hashlib.sha256((tmp_path / 'authorization.json').read_bytes()).hexdigest()
    with pytest.raises(ValueError, match='empty directory'):
        record_recovery_authority(tmp_path, raw, old, 3)


def test_recovery_guard_refuses_refunded_prior_charge(tmp_path):
    from src.v2.modeling.recovery_guard import RecoveryGuard
    from test_stage4_consumer import setup_collection

    _, recovery, grant = setup_collection(tmp_path)
    prior = tmp_path / 'prior'
    prior.mkdir()
    old = json.dumps({'purpose': 'original'}).encode()
    old_hash = hashlib.sha256(old).hexdigest()
    (prior / 'authorization.json').write_bytes(old)
    (prior / 'budget.json').write_text(json.dumps({'authorization_sha256': old_hash, 'counters': {'input_rows': 5}}))
    grant['prior_authorization_sha256'] = old_hash
    grant['recovery_scope'] = 'MIGRATE_COMMITTED_SAMPLES_AND_RETRY_PART_0138_ONCE'
    raw = json.dumps(grant).encode()
    (recovery / 'authorization.json').write_bytes(raw)
    (recovery / 'budget.json').write_text(json.dumps({'authorization_sha256': hashlib.sha256(raw).hexdigest(), 'counters': {'input_rows': 4}}))
    with pytest.raises(ValueError, match='omits prior charges'):
        RecoveryGuard(recovery, prior)


def test_recovery_entry_refuses_live_prior_worker(tmp_path):
    import os
    import psutil
    from src.v2.modeling.recovery_entry import start_recovery

    prior, recovery = tmp_path / 'prior', tmp_path / 'recovery'
    prior.mkdir()
    recovery.mkdir()
    (prior / 'resource_stop.json').write_text(json.dumps({'reason': 'additional scratch/output disk ceiling'}))
    (prior / 'full_stage.lock').write_text(json.dumps({'pid': os.getpid(), 'created': psutil.Process().create_time()}))
    with pytest.raises(RuntimeError, match='still running'):
        start_recovery(prior, recovery)
    assert not list(recovery.iterdir())

"""Recovery must never refund elapsed time, source rows or failure evidence."""

import json
import time

import pytest

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json
from scripts.stage1_batch1 import BatchLedger


def test_recovery_window_preserves_original_debt_and_is_month_scoped(tmp_path):
    from scripts.stage1_batch1_recovery import RecoveryLedger
    grant = json.loads(__import__('pathlib').Path('artifacts/v2/ingest/batch1_authorization_v1.json').read_text())
    grant['task_start_epoch'] = time.time()-100
    base = BatchLedger(tmp_path/'stage1/batch', grant)
    work = base.open_month('2025-02')
    state = json.loads((work/'budget.json').read_text())
    state.update(reserved_rows=123, month_start_epoch=time.time()-25000)
    save_json(work/'budget.json', state)
    receipt = dict(month='2025-02', deadline_epoch=time.time()+1000)
    resumed = RecoveryLedger(base, receipt)
    resumed.reserve_time(work, 'ordering', 100)
    assert resumed.totals()['reserved_rows'] == 123
    assert json.loads((work/'budget.json').read_text())['month_start_epoch'] == state['month_start_epoch']
    with pytest.raises(LimitExceeded, match='recovery'):
        resumed.reserve_time(work, 'too_long', 1001)
    with pytest.raises(ValueError, match='month'):
        resumed.reserve_time(base.open_month('2025-01'), 'other', 1)
    for kind in ('rows', 'archive_requests', 'metadata_requests', 'payload'):
        with pytest.raises(ValueError, match='zero'):
            resumed.charge(work, kind, 1)


def test_recovery_refuses_expired_window_and_original_batch_closeout(tmp_path):
    from scripts.stage1_batch1_recovery import RecoveryLedger
    grant = json.loads(__import__('pathlib').Path('artifacts/v2/ingest/batch1_authorization_v1.json').read_text())
    grant['task_start_epoch'] = time.time()-65000
    base = BatchLedger(tmp_path/'stage1/batch', grant)
    work = base.open_month('2025-02')
    resumed = RecoveryLedger(base, dict(month='2025-02', deadline_epoch=time.time()+5000))
    with pytest.raises(LimitExceeded, match='closeout'):
        resumed.reserve_time(work, 'phase', 1)
    resumed.recovery['deadline_epoch'] = time.time()-1
    with pytest.raises(LimitExceeded, match='recovery'):
        resumed.reserve_time(work, 'phase', 0)

import json
import time

import pytest

from src.v2.forecasting.controller import AggregateBudget, partitions


def test_global_accounting_survives_restart_and_refuses_without_refunds(tmp_path):
    (tmp_path/'authorization.json').write_text(json.dumps(dict(created_epoch=time.time(),limits=dict(runtime_seconds=30,lead_rows=10))))
    budget=AggregateBudget(tmp_path)
    budget.reserve('lead_rows',7)
    again=AggregateBudget(tmp_path)
    assert again.state['counters']['lead_rows']==7
    with pytest.raises(RuntimeError,match='global'):
        again.reserve('lead_rows',4)
    assert AggregateBudget(tmp_path).state['counters']['lead_rows']==7
    with pytest.raises(ValueError):again.reserve('lead_rows',-1)


def test_partition_membership_is_exact_and_does_not_overlap():
    from datetime import datetime,timezone
    start=datetime(2024,10,1,4,tzinfo=timezone.utc)
    end=datetime(2026,5,1,4,tzinfo=timezone.utc)
    result=list(partitions(start,end))
    assert len(result)==577
    assert result[0][0]==start and result[-1][1]==end
    assert all(a[1]==b[0] for a,b in zip(result,result[1:]))


def test_child_cannot_borrow_global_authority(tmp_path):
    from test_stage3_artifacts import authorization
    from src.v2.forecasting.controller import PartitionGuard
    parent=tmp_path/'parent';parent.mkdir()
    (parent/'authorization.json').write_text(json.dumps(dict(created_epoch=time.time(),limits=dict(runtime_seconds=300,lead_rows=10))))
    child=tmp_path/'child';authorization(child)
    global_budget=AggregateBudget(parent);guard=PartitionGuard(child,global_budget)
    guard.reserve('lead_rows',7)
    with pytest.raises(RuntimeError,match='global'):
        guard.reserve('lead_rows',4)
    assert guard.budget['counters']['lead_rows']==7
    assert AggregateBudget(parent).state['counters']['lead_rows']==7


def test_unknown_controller_lock_blocks_before_processing(tmp_path):
    from src.v2.forecasting.controller import run
    from src.v2.forecasting.artifacts import code_hashes
    from src.v2.data.station_hour import contract_hash
    contract=dict(schedule=dict(start='2026-02-01T00:00:00+00:00',end='2026-02-02T00:00:00+00:00'),partition=dict(count=1))
    (tmp_path/'authorization.json').write_text(json.dumps(dict(created_epoch=time.time(),contract_hash=contract_hash(contract),limits=dict(runtime_seconds=300))))
    (tmp_path/'approved_contract.json').write_text(json.dumps(dict(contract=contract,contract_hash=contract_hash(contract))))
    (tmp_path/'executed_revision.json').write_text(json.dumps(dict(code_hashes=code_hashes())))
    (tmp_path/'controller').mkdir();(tmp_path/'controller/writer.lock').write_text('unknown')
    with pytest.raises(FileExistsError):run(tmp_path)

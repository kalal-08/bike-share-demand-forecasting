"""October's raw location must not escape the approved combined disk allowance."""

import time

import pytest

from scripts.stage0_audit import LimitExceeded


def test_external_raw_is_reserved_and_closeout_cannot_be_spent(tmp_path):
    from scripts.stage1_october import OctoberGuard
    work=tmp_path/'stage1/october';work.mkdir(parents=True)
    raw=tmp_path/'raw.zip';raw.write_bytes(b'x'*(1536*1024))
    grant=dict(max_aggregate_rss=2*1024**3,stage1_total_bytes=36*1024**3,min_free_bytes=1,
        min_available_runtime=1,new_owned_bytes_all_paths=18*1024**2,stage1_original_baseline_bytes=0,
        stage1_additional_bytes=34*1024**3,task_start_epoch=time.time(),execution_seconds=3600,
        closeout_reserved_seconds=900)
    guard=OctoberGuard(work,grant,[raw])
    with pytest.raises(LimitExceeded,match='all-path disk reservation'):
        guard.reserve_additional(1024**2)
    with pytest.raises(LimitExceeded,match='closeout'):
        guard.begin_phase('too_expensive',3000,'test',1,'none')
    assert guard._external_bytes()==1536*1024


def test_phase_refuses_expired_goal_even_with_new_process(tmp_path):
    from scripts.stage1_october import OctoberGuard
    work=tmp_path/'stage1/october';work.mkdir(parents=True)
    grant=dict(task_start_epoch=time.time()-3600,execution_seconds=3600,closeout_reserved_seconds=900,
        max_aggregate_rss=2*1024**3,stage1_total_bytes=36*1024**3,min_free_bytes=1,
        min_available_runtime=1,new_owned_bytes_all_paths=10*1024**3,stage1_original_baseline_bytes=0,
        stage1_additional_bytes=34*1024**3)
    with pytest.raises(LimitExceeded,match='allowance exhausted'):
        OctoberGuard(work,grant,[])

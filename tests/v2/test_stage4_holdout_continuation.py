import hashlib
import json
import time

import pytest

from src.v2.modeling.holdout_continuation import HoldoutContinuationGuard


def setup(tmp_path):
    root=tmp_path/'recovery';root.mkdir()
    grant_root=root/'continuation';grant_root.mkdir()
    limits=dict(runtime_seconds=1,hash_bytes=100,max_rss=2*1024**3,max_disk=20*1024**3,
                min_free=0,min_before_ram=0,min_available_ram=0,input_rows=1000)
    raw=json.dumps(dict(limits=limits)).encode()
    (root/'authorization.json').write_bytes(raw)
    budget=dict(authorization_sha256=hashlib.sha256(raw).hexdigest(),counters=dict(input_rows=138,hash_bytes=23))
    previous=json.dumps(budget).encode();(grant_root/'prior_budget.json').write_bytes(previous)
    (root/'budget.json').write_bytes(previous)
    grant=dict(status='OWNER_APPROVED',purpose='STAGE4_HOLDOUT_CONTINUATION',runtime_seconds=28800,
               cumulative_hash_bytes=100+8*1024**3,created_epoch=time.time(),
               prior_authorization_sha256=budget['authorization_sha256'],
               prior_budget_sha256=hashlib.sha256(previous).hexdigest())
    (grant_root/'authorization.json').write_text(json.dumps(grant))
    return root,grant_root,budget,grant


def test_linked_continuation_preserves_charges_and_physical_limits(tmp_path):
    root,linked,budget,grant=setup(tmp_path)
    guard=HoldoutContinuationGuard(root,linked)
    assert guard.budget==budget
    assert guard.limits['input_rows']==1000
    assert guard.limits['max_disk']==20*1024**3
    assert guard.limits['hash_bytes']==100+8*1024**3
    assert json.loads((root/'authorization.json').read_text())['limits']['runtime_seconds']==1


@pytest.mark.parametrize('problem',['refund','tampered_anchor','expired','larger_grant'])
def test_linked_continuation_refuses_invalid_authority_or_accounting(tmp_path,problem):
    root,linked,budget,grant=setup(tmp_path)
    if problem=='refund':
        budget['counters']['input_rows']=137
        (root/'budget.json').write_text(json.dumps(budget))
    elif problem=='tampered_anchor':
        (linked/'prior_budget.json').write_text('{}')
    else:
        if problem=='expired':grant['created_epoch']-=28801
        else:grant['runtime_seconds']+=1
        (linked/'authorization.json').write_text(json.dumps(grant))
    with pytest.raises(ValueError):
        HoldoutContinuationGuard(root,linked)


def test_completion_grant_links_expired_parent_without_increasing_other_limits(tmp_path):
    root,linked,budget,grant=setup(tmp_path)
    parent=root/'previous';parent.mkdir();raw=(linked/'authorization.json').read_bytes()
    (parent/'authorization.json').write_bytes(raw)
    grant.update(authorization_version=2,runtime_seconds=14400,additional_hash_bytes=0,
        previous_execution_authorization=dict(path=str(parent/'authorization.json'),sha256=hashlib.sha256(raw).hexdigest()))
    (linked/'authorization.json').write_text(json.dumps(grant))
    guard=HoldoutContinuationGuard(root,linked)
    assert guard.budget==budget and guard.limits['runtime_seconds']==14400
    assert guard.limits['input_rows']==1000 and guard.limits['hash_bytes']==100+8*1024**3
    (parent/'authorization.json').write_text('{}')
    with pytest.raises(ValueError,match='execution parent'):
        HoldoutContinuationGuard(root,linked)


def test_dead_lock_handoff_keeps_previous_evidence(tmp_path,monkeypatch):
    import src.v2.modeling.holdout_continuation as module
    linked=tmp_path/'linked';linked.mkdir();lease=tmp_path/'full_stage.lock'
    old=linked/'prior_full_stage.lock.json';old.write_text('historical')
    def missing(pid):raise module.psutil.NoSuchProcess(pid)
    monkeypatch.setattr(module.psutil,'Process',missing)
    lease.write_text(json.dumps(dict(pid=123,created=1.,grant='approved')))
    retired=module.retire_dead_lock(lease,linked,'approved')
    assert old.read_text()=='historical' and retired.is_file() and not lease.exists()
    lease.write_text(json.dumps(dict(pid=123,created=1.,grant='unknown')))
    with pytest.raises(ValueError,match='unknown lock owner'):
        module.retire_dead_lock(lease,linked,'approved')


def test_live_lock_refuses_handoff(tmp_path):
    import os,psutil
    from src.v2.modeling.holdout_continuation import retire_dead_lock
    lease=tmp_path/'full_stage.lock'
    lease.write_text(json.dumps(dict(pid=os.getpid(),created=psutil.Process().create_time(),grant='approved')))
    with pytest.raises(ValueError,match='worker still active'):
        retire_dead_lock(lease,tmp_path,'approved')
    assert lease.exists()

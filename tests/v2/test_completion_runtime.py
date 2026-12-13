"""Runtime extensions require progress and never expand physical ownership limits."""

import json
import sys
from pathlib import Path

import pytest

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import ResourceGuard,save_json
from src.v2.data import collections
from tests.v2.test_collections import month_object


def make_guard(tmp_path,month_paths=None,month_bytes=2*1024**3):
    from scripts.stage1_complete_may_june import CompletionGuard
    work=tmp_path/'may';work.mkdir(exist_ok=True)
    paths=month_paths or [work]
    limits=dict(original_baseline_bytes=0,total_stage1_bytes=4*1024**3,
        additional_stage1_bytes=4*1024**3,new_pilot_bytes=2*1024**3,
        max_rss=2*1024**3,min_free=1,min_available_runtime=0)
    return CompletionGuard(tmp_path,work,limits,owned_paths=paths,
        month_paths=paths,month_bytes=month_bytes,authority={'sha256':'fixture'},
        inherited_seconds=14400)


def test_runtime_extension_retains_charges_and_requires_progress(tmp_path,monkeypatch):
    from scripts import stage1_complete_may_june as operator
    guard=make_guard(tmp_path)
    guard.begin_phase('identity_verification',1,'fixture estimate','one partition', 'partition proof')
    guard.progress('identity_verification',500,partitions_complete=1)
    monkeypatch.setattr(operator.time,'monotonic',lambda:guard.started+2)
    guard.check()
    assert guard.max_seconds>2
    assert guard.records['inherited_seconds']==14400
    assert len(guard.records['runtime_slices'])==2
    assert guard.records['runtime_slices'][-1]['extension_progress']['completed']==500


def test_runtime_without_progress_refuses_silent_extension(tmp_path,monkeypatch):
    from scripts import stage1_complete_may_june as operator
    guard=make_guard(tmp_path)
    guard.begin_phase('identity_verification',1,'fixture estimate','one partition','partition proof')
    monkeypatch.setattr(operator.time,'monotonic',lambda:guard.started+2)
    with pytest.raises(LimitExceeded):guard.check()
    assert len(guard.records['runtime_slices'])==1


def test_monthly_limit_includes_retained_failed_namespace(tmp_path):
    old=tmp_path/'old';old.mkdir();(old/'retained').write_bytes(b'x'*80)
    work=tmp_path/'may';work.mkdir();(work/'new').write_bytes(b'x'*40)
    guard=make_guard(tmp_path,[old,work],16*1024**2+100)
    with pytest.raises(LimitExceeded,match='monthly'):guard.check()


def test_runtime_resume_accepts_boot_estimate_drift_without_refunding_time(tmp_path,monkeypatch):
    from scripts import stage1_complete_may_june as operator
    first=make_guard(tmp_path)
    first.begin_phase('fixture',60,'fixture','one check','durable proof')
    original=first.runtime_path.read_bytes()
    monkeypatch.setattr(operator.psutil,'boot_time',lambda:first.records['boot_time']-2.5)
    resumed=make_guard(tmp_path)
    assert resumed.clock_origin==first.clock_origin
    assert resumed.records['charged_new_seconds']==first.records['charged_new_seconds']
    assert resumed.runtime_path.read_bytes()==original


@pytest.mark.parametrize('clock',['monotonic','wall'])
def test_runtime_resume_refuses_clock_discontinuity(tmp_path,monkeypatch,clock):
    from scripts import stage1_complete_may_june as operator
    first=make_guard(tmp_path)
    first.begin_phase('fixture',60,'fixture','one check','durable proof')
    original=first.runtime_path.read_bytes()
    if clock=='monotonic':
        monkeypatch.setattr(operator.time,'monotonic',lambda:first.clock_origin-100)
    else:
        monkeypatch.setattr(operator.time,'time',lambda:first.records['last_observed_utc_epoch']+30)
    with pytest.raises(ValueError,match='clock|boot'):make_guard(tmp_path)
    assert first.runtime_path.read_bytes()==original


def test_retained_source_requires_closed_ledger_binding(tmp_path):
    from scripts import stage1_complete_may_june as operator
    old=tmp_path/'old';old.mkdir()
    accepted=tmp_path/'recovered/accepted/manifest.json';accepted.parent.mkdir(parents=True)
    save_json(accepted,{'snapshot':'accepted-recovery-alias'})
    source=old/'proof.json';save_json(source,{'source_month':'2026-05','original_manifest':collections._pin(accepted,lambda:None)})
    proof=collections._pin(source,lambda:None)
    preflight=old/'preflight.json';value={'proof':proof};save_json(preflight,value)
    authority={'sha256':'closed-authority'}
    save_json(old/'budget.json',dict(phases={'input_preflight':collections._pin(preflight,lambda:None)},combined_authorization=authority))
    public=tmp_path/'artifacts/v2/ingest/may_june_source_once_preflight.json'
    public.parent.mkdir(parents=True)
    save_json(public,dict(authorization=authority,results={'2026-05':value}))
    guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    assert operator.retained_source(tmp_path,'2026-05',old,guard)==(proof,accepted.parent.parent)
    save_json(public,dict(authorization={'sha256':'different'},results={'2026-05':value}))
    with pytest.raises(ValueError,match='closed authorization'):
        operator.retained_source(tmp_path,'2026-05',old,guard)


def test_runtime_bridge_reuses_identity_and_preserves_old_gate(tmp_path,month_object):
    from scripts import stage1_complete_may_june as operator
    proof=month_object('2026-05',[dict(ride_id='a'),dict(ride_id='b')],1)
    old=tmp_path/'old';first=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    def interrupt(phase,completed,**details):
        if details.get('partitions_complete')==1:raise RuntimeError('stop')
    first.progress=interrupt
    with pytest.raises(RuntimeError,match='stop'):
        collections.publish_collection(old,proof,first,identity_bytes=4*1024**2)
    save_json(old/'budget.json',dict(status='BLOCKED_RUNTIME_CLOSEOUT',charged_seconds=14400))
    before={p:p.read_bytes() for p in old.rglob('*') if p.is_file()}
    work=tmp_path/'may';work.mkdir();guard=make_guard(tmp_path,[old,work])
    bridge=operator.prepare_may_recovery(old,work,None,2,guard,{'sha256':'fixture'})
    assert bridge['new_identity_builds']==0
    descriptor=json.loads((work/'identity_descriptor.json').read_text())
    assert descriptor['identity']==json.loads((old/'identity_descriptor.json').read_text())['identity']
    assert not (work/'identity.sqlite').exists()
    assert all(p.read_bytes()==value for p,value in before.items())
    ref=collections.publish_collection(work,bridge['source_proof'],guard,identity_bytes=4*1024**2)
    with pytest.raises(ValueError,match='budget acceptance'):
        list(collections.read_collection(ref,lambda:None))
    state=json.loads((work/'budget.json').read_text())
    state.update(status='COMPLETE',accepted_manifest_sha256=ref['sha256']);save_json(work/'budget.json',state)
    rows=list(collections.read_collection(ref,lambda:None))
    assert [(r['ride_id_dedup_key'],r['record_index'],r['row_outcome']) for r in rows]==[
        ('a',1,'CANONICAL'),('b',2,'CANONICAL')]
    assert all(p.read_bytes()==value for p,value in before.items())


@pytest.mark.parametrize('fail_may',[False,True])
def test_completion_driver_starts_june_only_after_may_success(tmp_path,monkeypatch,fail_may):
    from scripts import stage1_complete_may_june as operator
    initial={'sha256':'april'};calls=[]
    monkeypatch.setattr(operator,'ROOT',tmp_path,raising=False)
    monkeypatch.setattr(sys,'argv',['completion','--execute-completion-approved-may-june'])
    monkeypatch.setattr(operator,'load_authority',lambda root:({}, {}, {}, initial),raising=False)
    def complete(root,month,parent,*args):
        calls.append((month,parent))
        if fail_may:raise ValueError('May integrity fixture')
        return dict(accepted={'sha256':month},status='SOURCE_ONCE_INTEGRATION_PASS')
    monkeypatch.setattr(operator,'complete_month',complete,raising=False)
    if fail_may:
        with pytest.raises(ValueError,match='May integrity fixture'):operator.main()
        assert calls==[('2026-05',initial)]
    else:
        operator.main()
        assert calls==[('2026-05',initial),('2026-06',{'sha256':'2026-05'})]

"""Verification-only recovery must never turn partial identity bytes into a build."""

import json
from pathlib import Path

import pytest

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data import collections
from tests.v2.test_collections import month_object, publish


def test_recovery_guard_uses_both_month_ownership_paths(tmp_path,monkeypatch):
    from scripts import stage1_source_once_recover as recovery
    stage=tmp_path/'data/v2/stage1';work=stage/'may';work.mkdir(parents=True)
    reports=tmp_path/'artifacts/v2/ingest';reports.mkdir(parents=True)
    grant=dict(months={'2026-05':dict(work='data/v2/stage1/may',max_seconds=100,new_bytes=1000),
        '2026-06':dict(work='data/v2/stage1/june')},limits=dict(min_available_start=1,combined_new_bytes=2000))
    authority=reports/'may_june_source_once_authorization.json';save_json(authority,grant)
    save_json(reports/'may_june_source_once_preflight.json',dict(authorization=collections._pin(authority,lambda:None)))
    save_json(work/'budget.json',dict(status='PENDING',initial_build_reserved=True))
    save_json(work/'identity_descriptor.json',{})
    monkeypatch.setattr(recovery,'ROOT',tmp_path)
    monkeypatch.setattr(recovery.sys,'argv',['recovery','--execute-approved-may-checkpoint-recovery'])
    monkeypatch.setattr(recovery.integration,'remaining_clock',lambda *args:(0,100))
    def capture(*args,owned_paths,**kwargs):
        assert owned_paths==[stage/'may',stage/'june']
        raise RuntimeError('ownership paths reached guard')
    monkeypatch.setattr(recovery.integration,'IntegrationGuard',capture)
    with pytest.raises(RuntimeError,match='ownership paths reached guard'):
        recovery.main()


@pytest.mark.parametrize('damage',[None,'missing_descriptor','descriptor_hash','identity','parent'])
def test_only_complete_authenticated_identity_checkpoint_is_reusable(tmp_path,month_object,damage):
    from scripts.stage1_source_once_recover import authenticate_checkpoint
    proof=month_object('2026-05',[dict(ride_id='a'),dict(ride_id='b')],1)
    ref=publish(tmp_path,'may',proof)
    work=tmp_path/'may'
    old=json.loads(Path(ref['path']).read_text())
    original_identity=(work/'identity.sqlite').read_bytes()
    if damage=='missing_descriptor':
        (work/'identity_descriptor.json').rename(work/'retained-descriptor.json')
    elif damage=='descriptor_hash':
        value=json.loads((work/'accounting.json').read_text())
        value['identity_descriptor_sha256']='0'*64;save_json(work/'accounting.json',value)
    elif damage=='identity':
        with (work/'identity.sqlite').open('ab') as stream:stream.write(b'changed')
    parent={'path':'wrong','sha256':'0'*64} if damage=='parent' else None
    guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    if damage:
        with pytest.raises((ValueError,FileNotFoundError)):
            authenticate_checkpoint(work,parent,'2026-05',2,guard)
    else:
        result=authenticate_checkpoint(work,parent,'2026-05',2,guard)
        assert result['identity']==old['identity']
        assert result['total_rows']==2
        assert result['new_identity_builds']==0
        assert (work/'identity.sqlite').read_bytes()==original_identity

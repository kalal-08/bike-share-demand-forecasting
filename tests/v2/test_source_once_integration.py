"""Legacy admission must retain full occurrences and fail closed on lost proof."""

import json
from pathlib import Path

import pytest

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data import collections
from src.v2.data.ingest import POLICIES
from tests.v2.test_collections import month_object


def legacy(tmp_path, month_object):
    pin = month_object('2026-05', [dict(ride_id='a'), dict(ride_id='a')], 4)
    source = json.loads(Path(pin['path']).read_text())
    work = tmp_path/'legacy'; (work/'accepted').mkdir(parents=True)
    manifest = dict(source, parsed_rows=5, canonical_rows=4,
        sources=[dict(source_month='2026-05', zip_sha256=source['members'][0]['archive_sha256'])],
        parser_code_hashes={'recipe.py':'a'*64})
    path = work/'accepted/manifest.json'; save_json(path, manifest)
    accepted = collections._pin(path, lambda:None)
    save_json(work/'acceptance_accounting.json', dict(status='COMPLETE',
        accepted_manifest_sha256=accepted['sha256']))
    return work, accepted, source


def test_legacy_bridge_uses_all_occurrences_not_reduced_canonical(tmp_path, month_object):
    from src.v2.data.source_once_integration import legacy_envelope
    work, accepted, source = legacy(tmp_path, month_object)
    guard = ResourceGuard(tmp_path, max_disk=2*1024**3, min_free=1)
    proof = legacy_envelope(accepted, work/'acceptance_accounting.json', '2026-05',
        source['canonical_inputs'][0], 2, guard)
    assert proof['canonical_inputs']==source['canonical_inputs']
    assert proof['members'][0]['parsed_rows']==2
    assert proof['members'][0]['eof'] is True
    assert proof['provider_timezone_verified'] is False
    assert proof['original_manifest']==accepted


def test_failed_cache_check_never_exposes_public_acceptance(tmp_path,archive_factory,trip,monkeypatch):
    from src.v2.data import ingest
    from src.v2.data.source_once_integration import integrate_month
    from src.v2.contracts.archive import ArchiveSpec,Limits
    spec=ArchiveSpec.from_dict(archive_factory([('202605.csv',[dict(trip,ride_id='a')])],
        month='2026-05',filename='cache.zip'))
    legacy=tmp_path/'legacy';ingest.ingest([spec],legacy,Limits(batch_size=2))
    old=json.loads((legacy/'accepted/manifest.json').read_text())
    work=tmp_path/'new';work.mkdir()
    proof=dict(source_snapshot_complete=True,source_month='2026-05',policies=POLICIES,
        transformation_sha256='a'*64,
        canonical_inputs=[collections._pin(legacy/'staging/source-000.parquet',lambda:None)],
        members=[dict(m,archive_sha256=spec.sha256) for m in old['members']])
    save_json(work/'proof.json',proof)
    save_json(work/'budget.json',dict(status='PENDING',phases={},authorization_sha256='c'*64))
    original=collections.publish_collection;observed=[]
    def fail_cache(*args,**kwargs):
        state=work/'accounting.json'
        if state.exists() and json.loads(state.read_text())['status']=='COMPLETE':
            ref=collections._pin(work/'accepted/manifest.json',lambda:None)
            try:
                list(collections.read_collection(ref,lambda:None));observed.append(True)
            except ValueError as exc:
                assert 'budget acceptance' in str(exc);observed.append(False)
            raise RuntimeError('cache authentication injected failure')
        return original(*args,**kwargs)
    monkeypatch.setattr(collections,'publish_collection',fail_cache)
    guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
    with pytest.raises(RuntimeError,match='cache authentication injected failure'):
        integrate_month(work,legacy,collections._pin(work/'proof.json',guard.check),None,4*1024**2,guard)
    assert observed==[False]
    assert json.loads((work/'budget.json').read_text())['status']=='FAILED'
    monkeypatch.setattr(collections,'publish_collection',original)
    result=integrate_month(work,legacy,collections._pin(work/'proof.json',guard.check),None,4*1024**2,guard)
    assert result['cache_hit_zero_csv_reparse'] is True
    assert [r['ride_id_dedup_key'] for r in collections.read_collection(result['accepted'],lambda:None)]==['a']


@pytest.mark.parametrize('damage', ['receipt', 'eof', 'month', 'object'])
def test_legacy_bridge_refuses_missing_or_changed_provenance(tmp_path, month_object, damage):
    from src.v2.data.source_once_integration import legacy_envelope
    work, accepted, source = legacy(tmp_path, month_object)
    receipt = work/'acceptance_accounting.json'
    if damage=='receipt':
        save_json(receipt, dict(status='FAILED', accepted_manifest_sha256=accepted['sha256']))
    elif damage=='object':
        Path(source['canonical_inputs'][0]['path']).write_bytes(b'changed')
    else:
        path=Path(accepted['path']); value=json.loads(path.read_text())
        if damage=='eof': value['members'][0]['eof']=False
        else: value['sources'][0]['source_month']='2026-06'
        save_json(path,value)
    with pytest.raises(ValueError):
        legacy_envelope(accepted,receipt,'2026-05',source['canonical_inputs'][0],2,
            ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1))


def test_month_guard_does_not_borrow_sibling_disk(tmp_path):
    from src.v2.data.source_once_integration import IntegrationGuard
    work=tmp_path/'may'; work.mkdir(); sibling=tmp_path/'june'; sibling.mkdir()
    limits=dict(max_rss=2*1024**3,total_stage1_bytes=8*1024**3,
        additional_stage1_bytes=8*1024**3,original_baseline_bytes=0,
        new_pilot_bytes=128*1024**2,min_free=1,min_available_runtime=0)
    guard=IntegrationGuard(tmp_path,work,limits,60,owned_paths=[work,sibling],
        month_bytes=32*1024**2)
    with pytest.raises(Exception,match='month'):
        guard.reserve_additional(32*1024**2)


def test_ordered_reader_opens_one_source_once_not_once_per_group(tmp_path, month_object, monkeypatch):
    import pyarrow.parquet as pq
    from tests.v2.test_logical_ordering import shuffle, ordered_proof
    proof=month_object('2026-05',[dict(ride_id=str(n)) for n in range(6)],1)
    proof=shuffle(proof,[1,0,3,2,5,4])
    proof,reader=ordered_proof(tmp_path,tmp_path/'work',proof)
    value=json.loads(Path(proof['path']).read_text())
    original=pq.ParquetFile; opened=[]
    def counted(path,*args,**kwargs):
        opened.append(str(path)); return original(path,*args,**kwargs)
    monkeypatch.setattr(pq,'ParquetFile',counted)
    rows=list(collections._source_rows(value['canonical_inputs'],lambda:None,reader))
    assert [r['record_index'] for r in rows]==[1,2,3,4,5,6]
    assert len(opened)==1


def test_remaining_clock_uses_later_preflight_closure_without_refund(tmp_path):
    from src.v2.data.source_once_integration import remaining_clock
    save_json(tmp_path/'budget.json',dict(charged_seconds=632))
    save_json(tmp_path/'preflight-closure-001.json',dict(
        state=dict(charged_seconds=632,authentic_seconds=30),
        resources=dict(runtime_seconds=31)))
    charged,remaining=remaining_clock(tmp_path,14400)
    assert charged==633
    assert remaining==13767
    save_json(tmp_path/'attempt-001-closure.json',dict(charged_seconds=700))
    assert remaining_clock(tmp_path,14400)==(700,13700)


def test_month_guard_uses_one_metadata_census_per_sample(tmp_path,monkeypatch):
    from src.v2.data import source_once_integration as integration
    work=tmp_path/'may';work.mkdir()
    (work/'owned.bin').write_bytes(b'owned')
    limits=dict(max_rss=2*1024**3,total_stage1_bytes=8*1024**3,
        additional_stage1_bytes=8*1024**3,original_baseline_bytes=0,
        new_pilot_bytes=128*1024**2,min_free=1,min_available_runtime=0)
    guard=integration.IntegrationGuard(tmp_path,work,limits,60,owned_paths=[work],
        month_bytes=32*1024**2)
    def duplicate_walk(*args):raise AssertionError('secondary directory census')
    monkeypatch.setattr(integration,'disk_bytes',duplicate_walk)
    guard.check()
    assert guard.sampled_owned_sizes[work.resolve()]==5


def test_watchdog_and_row_checks_do_not_run_overlapping_censuses(tmp_path,monkeypatch):
    import os
    import threading
    from src.v2.data.april_pilot import PilotGuard
    from scripts.stage0_audit import LimitExceeded
    work=tmp_path/'work';work.mkdir()
    limits=dict(max_rss=2*1024**3,total_stage1_bytes=8*1024**3,
        additional_stage1_bytes=8*1024**3,original_baseline_bytes=0,
        new_pilot_bytes=128*1024**2,min_free=1,min_available_runtime=0)
    guard=PilotGuard(tmp_path,work,limits,60)
    entered=threading.Event();release=threading.Event();overlap=[];errors=[]
    original=os.scandir
    def delayed(path):
        if Path(path)==tmp_path:
            if threading.current_thread().name=='sampling-test':
                entered.set()
                if not release.wait(5):raise AssertionError('test sampling release timed out')
            else:overlap.append(str(path))
        return original(path)
    monkeypatch.setattr(os,'scandir',delayed)
    def sample():
        try:guard.check()
        except BaseException as exc:errors.append(exc)
    worker=threading.Thread(target=sample,name='sampling-test');worker.start()
    try:
        assert entered.wait(2)
        second=guard.check()
        guard.max_seconds=0
        with pytest.raises(LimitExceeded,match='runtime'):
            guard.check()
    finally:
        release.set();worker.join(5)
    assert not worker.is_alive() and not errors
    assert second is False
    assert overlap==[]


def test_equivalence_checks_late_conflicts_and_all_four_views(tmp_path, archive_factory, trip):
    from src.v2.data.source_once_integration import verify_equivalence, integrate_month
    from src.v2.data import ingest
    from src.v2.contracts.archive import ArchiveSpec, Limits
    specs=[ArchiveSpec.from_dict(archive_factory([
        ('202604-a.csv',[dict(trip,ride_id='same'),dict(trip,ride_id='late'),dict(trip,ride_id='keep')])],
        filename='a.zip')),
        ArchiveSpec.from_dict(archive_factory([
        ('202605-b.csv',[dict(trip,ride_id='same'),dict(trip,ride_id='late',end_station_id=''),dict(trip,ride_id='')])],
        month='2026-05',filename='b.zip'))]
    legacy=tmp_path/'old'; ingest.ingest(specs,legacy,Limits(batch_size=2))
    old=json.loads((legacy/'accepted/manifest.json').read_text())
    parent=None
    for n,spec in enumerate(specs):
        work=tmp_path/f'new-{n}';work.mkdir()
        objects=[collections._pin(legacy/f'staging/source-{n:03d}.parquet',lambda:None)]
        proof=dict(source_snapshot_complete=True,source_month=spec.source_month,policies=POLICIES,
            transformation_sha256='a'*64,canonical_inputs=objects,
            members=[dict(m,archive_sha256=spec.sha256) for m in old['members'] if m['member'].startswith(spec.source_month.replace('-',''))])
        save_json(work/'proof.json',proof)
        guard=ResourceGuard(tmp_path,max_disk=2*1024**3,min_free=1)
        if n==1:
            phases=[];progress=[]
            guard.begin_phase=lambda phase,*args:phases.append(phase)
            guard.progress=lambda phase,completed,**details:progress.append((phase,completed))
            save_json(work/'budget.json',dict(status='PENDING',phases={},authorization_sha256='c'*64))
            result=integrate_month(work,legacy,collections._pin(work/'proof.json',guard.check),
                parent,4*1024**2,guard)
            ref=result['accepted']
            assert result['status']=='SOURCE_ONCE_INTEGRATION_PASS'
            assert result['cache_hit_zero_csv_reparse'] is True
            assert {'retained_source_authentication','validated_logical_reader','exact_equivalence',
                'candidate_and_original_output_authentication','public_cache_hit_zero_csv_reparse'}.issubset(phases)
            assert ('exact_equivalence',6) in progress
        else:
            ref=collections.publish_collection(work,collections._pin(work/'proof.json',guard.check),guard,
                parent=parent,identity_bytes=4*1024**2)
        if n==1:
            result=verify_equivalence(json.loads(Path(ref['path']).read_text()),
                collections._chain(parent,guard.check),legacy,work,guard,{})
            assert result['occurrences']==6
            assert result['canonical']==2
            assert result['quality']==12
            assert result['quarantine']==3
            assert result['row_outcomes']=={'CANONICAL':2,'CONFLICTING_RIDE_ID':2,
                'EXACT_DUPLICATE':1,'MISSING_RIDE_ID':1}
            # A changed quality value must fail authentication rather than reuse a range proof.
            with (legacy/'accepted/quality.parquet').open('ab') as stream:stream.write(b'x')
            with pytest.raises(ValueError,match='hash'):
                verify_equivalence(json.loads(Path(ref['path']).read_text()),
                    collections._chain(parent,guard.check),legacy,work,guard,{})
        parent=ref

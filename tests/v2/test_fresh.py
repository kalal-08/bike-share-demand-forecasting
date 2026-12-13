"""Fresh-source proofs use authentic-shaped synthetic archives, never real rows."""

import json
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import ResourceGuard
from src.v2.contracts.archive import ArchiveSpec, Limits


def test_fresh_source_is_parse_once_and_preserves_all_occurrences(tmp_path, archive_factory, trip):
    from src.v2.data.fresh import inspect_source, parse_source
    value = archive_factory([('a.csv', [trip, trip]), ('b.csv', [dict(trip, ride_id='', start_station_id='')])])
    spec = ArchiveSpec.from_dict(value)
    guard = ResourceGuard(tmp_path, max_disk=3*1024**3, min_free=1)
    pinned = inspect_source(spec.path, spec.source_month, spec.source_url, Limits(), guard.check)
    assert pinned == value
    work = tmp_path/'fresh'; work.mkdir()
    reservations = []
    proof = parse_source(work, spec, Limits(batch_size=2), guard, reservations.append, first=10, row_group_rows=2)
    rows = pq.read_table(work/'source.parquet').to_pylist()
    assert [r['record_index'] for r in rows] == [10, 11, 12]
    assert rows[0]['raw_record_json'] == rows[1]['raw_record_json']
    assert rows[2]['departure_candidate'] is False and rows[2]['arrival_candidate'] is True
    assert all(r['production_departure_eligible'] is None and not r['replay_eligible'] for r in rows)
    assert sum(reservations) == 6
    before = dict(proof)
    assert parse_source(work, spec, Limits(batch_size=2), guard,
        lambda n: pytest.fail('cache reparsed source'), first=10, row_group_rows=2) == before
    assert sum(m['parsed_rows'] for m in json.loads(Path(proof['path']).read_text())['members']) == 3


def test_incomplete_parse_never_becomes_a_cache_or_silent_retry(tmp_path, archive_factory, trip):
    from src.v2.data.fresh import parse_source
    spec = ArchiveSpec.from_dict(archive_factory([('a.csv', [trip]*3)]))
    work = tmp_path/'fresh'; work.mkdir()
    guard = ResourceGuard(tmp_path, max_disk=3*1024**3, min_free=1)
    def refuse(n):
        raise RuntimeError('reservation refused')
    with pytest.raises(RuntimeError, match='reservation refused'):
        parse_source(work, spec, Limits(batch_size=2), guard, refuse)
    assert not (work/'source_proof.json').exists()
    with pytest.raises(ValueError, match='uncheckpointed'):
        parse_source(work, spec, Limits(batch_size=2), guard, lambda n: None)


def test_fresh_pin_rejects_unexpected_member_before_csv_parse(tmp_path, archive_factory, trip):
    from src.v2.data.fresh import inspect_source
    value = archive_factory([('a.csv', [trip])])
    with pytest.raises(ValueError, match='member metadata'):
        inspect_source(Path(value['path']), '2026-04', value['source_url'], Limits(), lambda: None,
            observed_members=[dict(name='different.csv', uncompressed_bytes=1, crc32=0)])


def test_row_group_size_does_not_change_logical_records(tmp_path, archive_factory, trip):
    from src.v2.data.fresh import parse_source
    spec = ArchiveSpec.from_dict(archive_factory([('a.csv', [dict(trip, ride_id=str(n)) for n in range(7)])]))
    guard = ResourceGuard(tmp_path, max_disk=3*1024**3, min_free=1)
    result=[]
    for size in (2, 5):
        work=tmp_path/str(size); work.mkdir()
        parse_source(work,spec,Limits(batch_size=3),guard,lambda n:None,row_group_rows=size)
        result.append(pq.read_table(work/'source.parquet').to_pylist())
    assert result[0] == result[1]


def test_fresh_out_of_order_generation_exactly_reconciles_late_parent_conflicts(tmp_path,archive_factory,trip):
    from collections import Counter
    from src.v2.data import collections
    from src.v2.data.fresh import parse_source,reconcile_month
    guard=ResourceGuard(tmp_path,max_disk=4*1024**3,min_free=1)
    previous=None;parent_counts={};total=0;old=None
    for month,rows in [('2026-06',[trip,trip,dict(trip,ride_id='stable')]),
                       ('2024-10',[dict(trip,end_station_id=''),dict(trip,ride_id='stable'),dict(trip,ride_id='')])]:
        spec=ArchiveSpec.from_dict(archive_factory([('a.csv',rows)],month=month,filename=month+'.zip'))
        work=tmp_path/month;work.mkdir()
        proof=parse_source(work,spec,Limits(batch_size=2),guard,lambda n:None,first=total+1)
        ref=collections.publish_collection(work,proof,guard,parent=previous,identity_bytes=1024*1024)
        manifests=collections._chain(ref,guard.check)
        result=reconcile_month(manifests[0],manifests[1:],work,guard,parent_counts)
        expected=Counter(r['row_outcome'] for r in collections.read_collection(ref,guard.check))
        assert Counter(result['cumulative_outcomes'])==expected
        assert result['monthly_endpoint_rows']==6
        if previous:
            assert list(collections.read_collection(previous,guard.check))==old
            assert result['parent_adjustments']=={'CANONICAL':-1,'EXACT_DUPLICATE':-1,'CONFLICTING_RIDE_ID':2}
        old=list(collections.read_collection(ref,guard.check))
        parent_counts=result['cumulative_outcomes'];total+=3;previous=ref
    assert expected=={'CANONICAL':1,'CONFLICTING_RIDE_ID':3,'EXACT_DUPLICATE':1,'MISSING_RIDE_ID':1}


def test_timestamp_dependency_changes_invalidate_parsed_recipe(tmp_path,monkeypatch):
    import importlib.util
    from scripts import stage0_followup
    from src.v2.data.fresh import transformation_hash
    before=transformation_hash(lambda:None)
    module_path=tmp_path/'replacement_time.py'
    module_path.write_text('def utc_candidates(raw):\n    return []\n')
    spec=importlib.util.spec_from_file_location('replacement_time',module_path)
    replacement=importlib.util.module_from_spec(spec);spec.loader.exec_module(replacement)
    monkeypatch.setattr(stage0_followup,'utc_candidates',replacement.utc_candidates)
    assert transformation_hash(lambda:None)!=before


def test_completed_acceptance_can_resume_missing_closeout_without_csv(tmp_path,archive_factory,trip,monkeypatch):
    from scripts import stage1_october
    from scripts.stage0_snapshot import save_json
    from src.v2.data import collections,fresh
    spec=ArchiveSpec.from_dict(archive_factory([('a.csv',[trip])]))
    work=tmp_path/'fresh';work.mkdir()
    guard=ResourceGuard(tmp_path,max_disk=4*1024**3,min_free=1)
    proof=fresh.parse_source(work,spec,Limits(),guard,lambda n:None)
    ref=collections.publish_collection(work,proof,guard,identity_bytes=1024*1024)
    reconciliation=work/'reconciliation.json'
    save_json(reconciliation,dict(status='PASS',manifest=ref,monthly_rows=1))
    save_json(work/'budget.json',dict(status='COMPLETE',accepted_manifest_sha256=ref['sha256'],
        cache_reuse_verified=True,reconciliation=collections._pin(reconciliation,guard.check)))
    monkeypatch.setattr(fresh,'stream_archive',lambda *a:pytest.fail('finalization parsed CSV'))
    original=stage1_october.save_json
    def interrupted(path,value,**kwargs):
        if path.name=='result.json':raise OSError('closeout interrupted')
        return original(path,value,**kwargs)
    monkeypatch.setattr(stage1_october,'save_json',interrupted)
    with pytest.raises(OSError,match='closeout interrupted'):
        stage1_october.finish_acceptance(work,ref,guard)
    assert not json.loads((work/'budget.json').read_text()).get('finalized')
    monkeypatch.setattr(stage1_october,'save_json',original)
    result=stage1_october.finish_acceptance(work,ref,guard)
    assert result['accepted']==ref and result['status']=='SOURCE_SNAPSHOT_ONLY_PASS'
    assert json.loads((work/'budget.json').read_text())['finalized'] is True


def test_abrupt_exit_after_source_proof_recovers_without_new_reservations(tmp_path,archive_factory,trip):
    import subprocess
    import sys
    from src.v2.data.fresh import parse_source
    value=archive_factory([('a.csv',[trip,trip])])
    work=tmp_path/'fresh';work.mkdir()
    code='''import json,os,sys
from pathlib import Path
from scripts.stage0_snapshot import ResourceGuard
from src.v2.contracts.archive import ArchiveSpec,Limits
from src.v2.data import fresh
work=Path(sys.argv[1]); spec=ArchiveSpec.from_dict(json.loads(sys.argv[2]))
original=fresh.save_json
def interrupted(path,value,**kwargs):
    original(path,value,**kwargs)
    if path.name=='source_proof.json':os._exit(83)
fresh.save_json=interrupted
fresh.parse_source(work,spec,Limits(batch_size=2),ResourceGuard(work.parent,max_disk=3*1024**3,min_free=1),lambda n:None)
'''
    result=subprocess.run([sys.executable,'-B','-c',code,str(work),json.dumps(value)],timeout=30,capture_output=True)
    assert result.returncode==83, result.stderr.decode(errors='replace')
    before=digest(work/'source.parquet',lambda:None)
    proof=parse_source(work,ArchiveSpec.from_dict(value),Limits(batch_size=2),
        ResourceGuard(tmp_path,max_disk=3*1024**3,min_free=1),lambda n:pytest.fail('recovery reserved rows'))
    assert proof['sha256']==digest(work/'source_proof.json',lambda:None)
    assert digest(work/'source.parquet',lambda:None)==before

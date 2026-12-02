"""Logical occurrence order must not depend on Parquet's physical row order."""

import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import ResourceGuard,save_json
from tests.v2.test_collections import month_object,publish


def shuffle(proof,indices,*,group_size=2):
    from src.v2.data import collections as c
    path=Path(proof['path']);value=json.loads(path.read_text())
    source=Path(value['canonical_inputs'][0]['path'])
    table=pq.ParquetFile(source).read().take(pa.array(indices))
    pq.write_table(table,source,row_group_size=group_size)
    value['canonical_inputs']=[c._pin(source,lambda:None)]
    save_json(path,value)
    return c._pin(path,lambda:None)


def ordered_proof(root,work,proof,first=1):
    from src.v2.data import collections as c
    work.mkdir(exist_ok=True)
    value=json.loads(Path(proof['path']).read_text())
    guard=ResourceGuard(root,max_disk=2*1024**3,min_free=1)
    reader=c.prepare_reader(work,value,guard,first=first)
    value['logical_reader']=reader
    save_json(Path(proof['path']),value)
    return c._pin(Path(proof['path']),lambda:None),reader


@pytest.mark.parametrize('order,mode',[
    ([1,0,3,2],'ROW_GROUP_RANGES'),
    ([2,3,0,1],'ROW_GROUP_RANGES'),
    ([0,2,1,3],'ORDINAL_WINDOWS'),
])
def test_complete_permutations_preserve_every_projection_and_cache(tmp_path,month_object,order,mode):
    from src.v2.data import collections as c
    proof=month_object('2026-04',[dict(ride_id=n) for n in ('a','b','c','d')],1)
    proof=shuffle(proof,order)
    proof,reader=ordered_proof(tmp_path,tmp_path/'a',proof)
    assert json.loads(Path(reader['path']).read_text())['mode']==mode
    assert not (tmp_path/'a/identity.sqlite').exists()
    ref=publish(tmp_path,'a',proof)
    for kind in ('canonical','occurrences'):
        rows=list(c.read_collection(ref,lambda:None,kind=kind))
        assert [r['record_index'] for r in rows]==[1,2,3,4]
        assert [r['ride_id_raw'] for r in rows]==['a','b','c','d']
    quality=list(c.read_collection(ref,lambda:None,kind='quality'))
    assert [r['record_index'] for r in quality]==[1,1,2,2,3,3,4,4]
    assert list(c.read_collection(ref,lambda:None,kind='quarantine'))==[]
    assert publish(tmp_path,'a',proof)==ref


@pytest.mark.parametrize('indices',[[0,1,1,3],[0,1,3]])
def test_missing_or_duplicate_ordinals_refused_before_identity(tmp_path,month_object,indices):
    proof=month_object('2026-04',[dict(ride_id=n) for n in ('a','b','c','d')],1)
    proof=shuffle(proof,indices)
    with pytest.raises(ValueError,match='ordinal|population'):
        ordered_proof(tmp_path,tmp_path/'a',proof)
    assert not (tmp_path/'a/identity.sqlite').exists()


def test_reader_reservation_refusal_precedes_identity(tmp_path,month_object):
    from src.v2.data import collections as c
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    work=tmp_path/'a';work.mkdir()
    with pytest.raises(Exception,match='disk|reservation'):
        c.prepare_reader(work,json.loads(Path(proof['path']).read_text()),
            ResourceGuard(tmp_path,max_disk=1024,min_free=1),first=1)
    assert not (work/'identity.sqlite').exists()


def test_ordering_does_not_hide_bad_member_provenance(tmp_path,month_object):
    from src.v2.data import collections as c
    proof=month_object('2026-04',[dict(ride_id='a'),dict(ride_id='b')],1)
    path=Path(proof['path']);value=json.loads(path.read_text())
    source=Path(value['canonical_inputs'][0]['path']);table=pq.ParquetFile(source).read()
    index=table.schema.get_field_index('source_row_number')
    pq.write_table(table.set_column(index,table.schema.field(index),pa.array([1,1],type=pa.int64())),source)
    value['canonical_inputs']=[c._pin(source,lambda:None)];save_json(path,value)
    proof,reader=ordered_proof(tmp_path,tmp_path/'a',c._pin(path,lambda:None))
    with pytest.raises(ValueError,match='ordinals'):
        publish(tmp_path,'a',proof)


def test_ordered_generations_preserve_old_decisions(tmp_path,month_object):
    from src.v2.data import collections as c
    a=shuffle(month_object('2026-04',[dict(ride_id='same'),dict(ride_id='late')],1),[1,0])
    a,_=ordered_proof(tmp_path,tmp_path/'a',a);first=publish(tmp_path,'a',a)
    old=list(c.read_collection(first,lambda:None))
    b=shuffle(month_object('2026-05',[dict(ride_id='same'),dict(ride_id='late',end_station_id='')],3),[1,0])
    b,_=ordered_proof(tmp_path,tmp_path/'b',b,first=3);second=publish(tmp_path,'b',b,first)
    assert [r['row_outcome'] for r in c.read_collection(second,lambda:None)]==[
        'CANONICAL','CONFLICTING_RIDE_ID','EXACT_DUPLICATE','CONFLICTING_RIDE_ID']
    assert list(c.read_collection(first,lambda:None))==old


def test_shared_pilot_ownership_counts_failed_and_new_files(tmp_path):
    from src.v2.data.april_pilot import PilotGuard
    old=tmp_path/'old';new=tmp_path/'new';old.mkdir();new.mkdir()
    with (old/'failed.bin').open('wb') as f:f.truncate(32*1024**2)
    guard=PilotGuard(tmp_path,new,dict(max_rss=2*1024**3,total_stage1_bytes=8*1024**3,
        additional_stage1_bytes=8*1024**3,original_baseline_bytes=0,new_pilot_bytes=48*1024**2,
        min_free=1,min_available_runtime=0),60,owned_paths=[old,new])
    with pytest.raises(Exception,match='pilot'):
        guard.reserve_additional(1024**2)

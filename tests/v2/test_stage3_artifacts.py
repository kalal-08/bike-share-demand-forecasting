import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _pin
from src.v2.forecasting.artifacts import Stage3Guard, admit_input, publish, read_result
from src.v2.forecasting.features import FeaturePolicy
from test_forecast_origin import fixture
from test_folds import O, plan


def authorization(root, source=None, **changes):
    root.mkdir(exist_ok=True)
    auth=dict(stage=3,scope='SYNTHETIC_FIXTURE_ONLY',status='OWNER_APPROVED',created_epoch=time.time(),
        approval_reference='synthetic fixture under implementation authorization',input_root=str(source or root),
        limits=dict(runtime_seconds=300,max_rss=2*1024**3,max_disk=128*1024**2,min_free=0,min_available_ram=0,
            hash_bytes=32*1024**2,input_rows=10000,input_bytes=32*1024**2,origin_rows=1000,lead_rows=24000,derived_rows=1000000,
            duckdb_memory_bytes=64*1024**2,duckdb_spill_bytes=1024**2))
    auth.update(changes);save_json(root/'authorization.json',auth)
    return Stage3Guard(root)


def contract():
    return dict(scope='SYNTHETIC_FIXTURE_ONLY',target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',
        features=dict(lags=[1,24,168],windows=[24,168],recent_window=24),
        origin_schedule=dict(start=O.isoformat(),hours=1),folds='explicit fixture plan',
        source_manifest_sha256='a'*64,cohort_hash='b'*64,
        timestamp_policy='NY_WALL_PROVISIONAL_V1',availability='RETROSPECTIVE_HISTORICAL_OBSERVATIONS')


def test_immutable_publication_cache_and_policy_invalidation(tmp_path):
    guard=authorization(tmp_path)
    with fixture() as db:
        ref=publish(db,tmp_path,'synthetic_v1',contract(),guard)
        before=dict(guard.budget['counters'])
        assert sum(batch.num_rows for batch in read_result(tmp_path,ref,guard,'leads.parquet'))==96
        assert guard.budget['counters'].get('input_rows',0)==before.get('input_rows',0)==0
        assert publish(db,tmp_path,'synthetic_v1',contract(),guard)==ref
        for field in ['features','origin_schedule','folds','source_manifest_sha256','cohort_hash','availability']:
            with pytest.raises(ValueError,match='immutable'):
                publish(db,tmp_path,'synthetic_v1',dict(contract(),**{field:'changed'}),guard)
        Path(json.loads(Path(ref['path']).read_text())['outputs']['leads.parquet']['path']).write_bytes(b'tampered')
        with pytest.raises(ValueError,match='authentication'):
            list(read_result(tmp_path,ref,guard,'leads.parquet'))


def test_new_grant_refusal_and_durable_failure_accounting(tmp_path):
    with pytest.raises(FileNotFoundError):
        Stage3Guard(tmp_path)
    guard=authorization(tmp_path)
    guard.reserve('input_rows',123)
    again=Stage3Guard(tmp_path)
    assert again.budget['counters']['input_rows']==123
    with pytest.raises(RuntimeError,match='input_rows'):
        again.reserve('input_rows',10000)
    assert json.loads((tmp_path/'budget.json').read_text())['counters']['input_rows']==123
    with fixture() as db:
        guard.max_disk=16*1024**2
        with pytest.raises(RuntimeError):
            publish(db,tmp_path,'refused',contract(),guard)
        assert not (tmp_path/'refused/manifest.json').exists()


def test_accepted_reader_uses_consumers_grant_without_reopening_producers_grant(tmp_path):
    producer=tmp_path/'producer';consumer=tmp_path/'consumer'
    source_guard=authorization(producer)
    with fixture() as db:
        ref=publish(db,producer,'accepted',contract(),source_guard)
    before=(producer/'budget.json').read_bytes()
    reader=authorization(consumer,producer)
    assert sum(b.num_rows for b in read_result(producer,ref,reader,'features.parquet'))==4
    assert (producer/'budget.json').read_bytes()==before
    assert reader.budget['counters']['derived_rows']==4


@pytest.mark.parametrize('boundary',['output_descriptor.json','candidate_verification.json','manifest.json'])
def test_abrupt_exit_preserves_lock_and_recovers_verified_outputs(tmp_path,boundary):
    authorization(tmp_path)
    program='''
import os,sys
from pathlib import Path
sys.path.insert(0,'tests/v2')
from test_stage3_artifacts import contract,fixture
from src.v2.forecasting import artifacts as module
root=Path(sys.argv[1]);boundary=sys.argv[2];original=module.save_json
def crash(path,*args,**kwargs):
 original(path,*args,**kwargs)
 if Path(path).name==boundary:os._exit(23)
module.save_json=crash
with fixture() as db:module.publish(db,root,'crashed',contract(),module.Stage3Guard(root))
'''
    child=subprocess.run([sys.executable,'-B','-c',program,str(tmp_path),boundary],capture_output=True,text=True)
    assert child.returncode==23,child.stderr
    assert (tmp_path/'crashed/writer.lock').exists()
    guard=Stage3Guard(tmp_path)
    with fixture() as db:
        with pytest.raises(FileExistsError):
            publish(db,tmp_path,'crashed',contract(),guard)
        from src.v2.data.station_hour_artifacts import recover_writer_lock
        recover_writer_lock(tmp_path,'crashed',_pin(tmp_path/'crashed/writer.lock',lambda:None))
        ref=publish(db,tmp_path,'crashed',contract(),guard)
        assert sum(b.num_rows for b in read_result(tmp_path,ref,guard,'features.parquet'))==4
        assert list((tmp_path/'crashed').glob('interrupted_writer_*.json'))


def test_manifest_input_uses_research_target_and_both_cohort_hashes(tmp_path):
    source=tmp_path/'source';source.mkdir();output=tmp_path/'output'
    with fixture() as db:
        db.execute(f"COPY panel TO '{str(source/'panel.parquet').replace(chr(92),'/')}' (FORMAT PARQUET)")
    save_json(source/'cohort.json',dict(cohort_hash='b'*64,source_station_ids=['A','B']))
    save_json(source/'ledger.json',dict(collection_root='c'*64))
    pins={name:_pin(source/name,lambda:None) for name in ['panel.parquet','cohort.json','ledger.json']}
    manifest=dict(target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',rows=1280,
        outputs={'station_hours.parquet':pins['panel.parquet'],'training_cohort.json':pins['cohort.json']},
        lineage=dict(cohort_hash='b'*64,data_scope='SYNTHETIC_FIXTURE_ONLY',quality_ledger=pins['ledger.json']))
    save_json(source/'manifest.json',manifest);ref=_pin(source/'manifest.json',lambda:None)
    guard=authorization(output,source)
    result=admit_input(source,ref,guard,cohort_hash='b'*64,cohort_file_hash=pins['cohort.json']['sha256'],collection_hash='c'*64)
    assert result['rows']==1280
    with pytest.raises(ValueError,match='cohort'):
        admit_input(source,ref,guard,cohort_hash='b'*64,cohort_file_hash='b'*64,collection_hash='c'*64)
    assert not (source/'budget.json').exists()


def test_partition_driver_and_input_checkpoint_reuse(tmp_path):
    from dataclasses import asdict
    from datetime import timedelta
    from src.v2.forecasting.pipeline import execute_partition
    source=tmp_path/'source';source.mkdir();output=tmp_path/'output'
    with fixture() as db:
        db.execute('COPY panel TO ? (FORMAT PARQUET)',[str(source/'panel.parquet')])
    save_json(source/'cohort.json',dict(cohort_hash='b'*64,source_station_ids=['A','B']))
    save_json(source/'ledger.json',dict(collection_root='c'*64))
    pins={name:_pin(source/name,lambda:None) for name in ['panel.parquet','cohort.json','ledger.json']}
    save_json(source/'manifest.json',dict(target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',rows=1280,
        outputs={'station_hours.parquet':pins['panel.parquet'],'training_cohort.json':pins['cohort.json']},
        lineage=dict(cohort_hash='b'*64,data_scope='SYNTHETIC_FIXTURE_ONLY',quality_ledger=pins['ledger.json'])))
    specification=dict(contract(),source=dict(manifest=_pin(source/'manifest.json',lambda:None),
        cohort_hash='b'*64,cohort_file_hash=pins['cohort.json']['sha256'],collection_hash='c'*64),
        stations=['A'],schedule=dict(start=O.isoformat(),end=(O+timedelta(hours=2)).isoformat(),step_hours=1),
        evaluation=asdict(plan()))
    guard=authorization(output,source)
    ref=execute_partition(guard,'native',specification)
    assert sum(b.num_rows for b in read_result(output,ref,guard,'leads.parquet'))==96
    charged=guard.budget['counters']['input_rows']
    assert charged==1280
    assert execute_partition(guard,'native',specification)==ref
    assert guard.budget['counters']['input_rows']==charged
    assert list(output.glob('input_*/input_descriptor.json'))
    assert not (source/'budget.json').exists()

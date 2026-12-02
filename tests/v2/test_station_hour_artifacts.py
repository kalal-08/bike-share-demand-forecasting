import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data.collections import _pin
from src.v2.data.station_hour_artifacts import publish_station_hours, read_station_hours, recover_writer_lock
from test_station_hour import HASH, endpoint, run


def inputs(tmp_path):
    result, ledger = run([endpoint()])
    ledger_path=tmp_path/'ledger.json'
    save_json(ledger_path, json.loads(json.dumps(ledger, default=str)))
    lineage=dict(cohort_hash=HASH, quality_ledger=_pin(ledger_path,lambda:None),
        timestamp_policy='NY_WALL_PROVISIONAL_V1', data_scope='SYNTHETIC_FIXTURE_ONLY')
    return result,lineage


def test_retired_snapshot_fails_before_authentication(tmp_path):
    save_json(tmp_path/'retired_snapshot.json',dict(status='RETIRED_OBSOLETE_BULK'))
    with pytest.raises(ValueError,match='snapshot retired'):
        read_station_hours(tmp_path,{},ResourceGuard(tmp_path,min_free=0))


def test_publication_cache_versioning_and_resource_refusal(tmp_path):
    result,lineage=inputs(tmp_path)
    guard=ResourceGuard(tmp_path,max_disk=64*1024**2,min_free=0)
    ref=publish_station_hours(tmp_path,'v1',result,lineage,guard)
    assert publish_station_hours(tmp_path,'v1',result,lineage,guard)==ref
    assert read_station_hours(tmp_path,ref,guard).column('completed_trip_count').to_pylist()==[0,0,1,0]
    with pytest.raises(ValueError,match='input'):
        publish_station_hours(tmp_path,'v1',result,dict(lineage,cohort_hash='b'*64),guard)
    assert read_station_hours(tmp_path,ref,guard).num_rows==4
    tight=ResourceGuard(tmp_path,max_disk=1,min_free=0)
    with pytest.raises(RuntimeError):
        publish_station_hours(tmp_path,'v2',result,lineage,tight)
    assert not (tmp_path/'v2/manifest.json').exists()


def test_abrupt_exit_checkpoint_recovery_and_unknown_lock(tmp_path):
    program='''
import sys
from pathlib import Path
from scripts.stage0_snapshot import ResourceGuard,save_json
from src.v2.data.collections import _pin
from src.v2.data import station_hour_artifacts as module
root=Path(sys.argv[1]);result=__import__('json').loads((root/'fixture.json').read_text())
from datetime import datetime
for row in result['rows']:
 for key in ['bucket_start_utc','bucket_end_utc']:row[key]=datetime.fromisoformat(row[key])
lineage=__import__('json').loads((root/'lineage.json').read_text())
original=module.checkpoint_outputs
def crash(*args):
 original(*args)
 __import__('os')._exit(23)
module.checkpoint_outputs=crash
module.publish_station_hours(root,'crash',result,lineage,ResourceGuard(root,max_disk=64*1024**2,min_free=0))
'''
    result,lineage=inputs(tmp_path)
    save_json(tmp_path/'fixture.json',json.loads(json.dumps(result,default=lambda value:value.isoformat())))
    save_json(tmp_path/'lineage.json',lineage)
    child=subprocess.run([sys.executable,'-B','-c',program,str(tmp_path)],capture_output=True,text=True)
    assert child.returncode==23, child.stderr
    work=tmp_path/'crash'
    assert (work/'output_descriptor.json').exists() and not (work/'manifest.json').exists()
    guard=ResourceGuard(tmp_path,max_disk=64*1024**2,min_free=0)
    with pytest.raises((ValueError,FileExistsError)):
        publish_station_hours(tmp_path,'crash',result,lineage,guard)
    recover_writer_lock(tmp_path,'crash',_pin(work/'writer.lock',lambda:None))
    ref=publish_station_hours(tmp_path,'crash',result,lineage,guard)
    assert read_station_hours(tmp_path,ref,guard).num_rows==4
    assert list(work.glob('interrupted_writer_*.json'))
    (tmp_path/'foreign').mkdir()
    (tmp_path/'foreign/writer.lock').write_text('{}')
    with pytest.raises((ValueError,KeyError)):
        recover_writer_lock(tmp_path,'foreign',_pin(tmp_path/'foreign/writer.lock',lambda:None))


def test_recovery_requires_exact_projection_not_only_matching_hashes(tmp_path,monkeypatch):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from src.v2.data import station_hour_artifacts as module

    result,lineage=inputs(tmp_path)
    guard=ResourceGuard(tmp_path,max_disk=64*1024**2,min_free=0)
    original=module.checkpoint_outputs
    def interrupt(*args):
        original(*args)
        raise RuntimeError('fixture interruption')
    monkeypatch.setattr(module,'checkpoint_outputs',interrupt)
    with pytest.raises(RuntimeError,match='fixture'):
        publish_station_hours(tmp_path,'wrong',result,lineage,guard)
    work=tmp_path/'wrong'
    parquet=work/'station_hours.parquet'
    table=pq.read_table(parquet)
    table=table.set_column(table.schema.get_field_index('completed_trip_count'),
        'completed_trip_count',pa.array([9]*4,type=pa.int64()))
    pq.write_table(table,parquet)
    descriptor=json.loads((work/'output_descriptor.json').read_text())
    descriptor['outputs']['station_hours.parquet']=_pin(parquet,guard.check)
    save_json(work/'output_descriptor.json',descriptor)
    with pytest.raises(ValueError,match='exact expected'):
        publish_station_hours(tmp_path,'wrong',result,lineage,guard)
    assert not (work/'manifest.json').exists()


def test_cache_rejects_changed_projection_even_with_rehashed_manifest(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    result,lineage=inputs(tmp_path)
    guard=ResourceGuard(tmp_path,max_disk=64*1024**2,min_free=0)
    ref=publish_station_hours(tmp_path,'cache',result,lineage,guard)
    manifest=json.loads(Path(ref['path']).read_text())
    parquet=Path(manifest['outputs']['station_hours.parquet']['path'])
    table=pq.read_table(parquet)
    table=table.set_column(table.schema.get_field_index('completed_trip_count'),
        'completed_trip_count',pa.array([3]*4,type=pa.int64()))
    pq.write_table(table,parquet)
    manifest['outputs']['station_hours.parquet']=_pin(parquet,guard.check)
    save_json(Path(ref['path']),manifest)
    with pytest.raises(ValueError,match='projection'):
        publish_station_hours(tmp_path,'cache',result,lineage,guard)


def test_live_writer_cannot_be_recovered(tmp_path):
    import os
    import psutil

    work=tmp_path/'live'
    work.mkdir()
    lock=work/'writer.lock'
    save_json(lock,dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=HASH))
    with pytest.raises(ValueError,match='still active'):
        recover_writer_lock(tmp_path,'live',_pin(lock,lambda:None))
    assert lock.exists()

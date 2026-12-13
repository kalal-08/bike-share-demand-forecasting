"""Exercise the replacement production path, not a benchmark stand-in."""

from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage0_snapshot import ResourceGuard
from src.v2.contracts.trip import arrow_schema
from src.v2.data.canonical import canonicalize
from src.v2.data.research import freeze_training_cohort, ResearchHours, source_scope
from src.v2.data.reconcile import endpoint_rows
from src.v2.data.stage2_repair import execute, cache_keys
from src.v2.data.station_hour_artifacts import read_station_hours

UTC = timezone.utc
START = datetime(2026, 4, 15, 12, tzinfo=UTC)
END = datetime(2026, 4, 15, 16, tzinfo=UTC)


def inputs(tmp_path, trip, extra=()):
    changes = [dict(ride_id='keep'), dict(ride_id='dup'), dict(ride_id='dup'),
        dict(ride_id='late'), dict(ride_id='one-sided', end_station_id=''),
        dict(ride_id='', start_station_id=''), dict(ride_id='unknown', started_at='bad'),
        dict(ride_id='amb', started_at='2025-11-02 01:10:00', ended_at='2025-11-02 02:10:00')]
    rows = [dict(asdict(canonicalize(dict(trip, **change), '2026-04', 'a'*64,
        'a.csv', 'b'*64, n)), record_index=n) for n, change in enumerate(changes, 1)]
    for row in rows:
        if row['ride_id_raw'] == 'amb':
            # Authentic DST conversion remains covered separately; place its two
            # candidate instants in this short panel to test mask propagation.
            row['start_candidates_utc'] = [START, START.replace(hour=13)]
    future = [dict(asdict(canonicalize(dict(trip, ride_id='late', end_station_id='C.03'),
        '2026-05', 'c'*64, 'b.csv', 'd'*64, 1)), record_index=9)] + list(extra)
    schema = arrow_schema().append(pa.field('record_index', pa.int64()))
    sources = []
    for month, data in [('2026-04', rows), ('2026-05', future)]:
        path = tmp_path / (month+'.parquet')
        pq.write_table(pa.Table.from_pylist(data, schema=schema), path, row_group_size=2)
        sources.append(dict(source_month=month, path=str(path), bytes=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(), rows=len(data),complete=True))
    # These are complete pinned decisions supplied by the collection adapter.
    decisions = {'dup': (2, False), 'late': (4, True)}
    return sources, rows, decisions


def test_production_training_and_labels_are_separate(tmp_path, trip):
    sources, rows, decisions = inputs(tmp_path, trip)
    guard = ResourceGuard(tmp_path, max_disk=128*1024**2, min_free=1)
    ref = execute(tmp_path, 'repair', sources, decisions, 'e'*64, guard,
        training_months={'2026-04'}, start=START, cutoff=END, end=END,
        min_activity=0, min_coverage=0, partitions=4, partition_rows=100,
        data_scope='SYNTHETIC_FIXTURE_ONLY')
    table = read_station_hours(tmp_path/'repair', ref, guard)
    assert table.num_rows == 2*2*4  # C appears only in holdout activity and cannot join the cohort.
    cohort = json.loads((tmp_path/'repair/training_cohort.json').read_text())
    oracle = freeze_training_cohort(rows, training_months={'2026-04'}, start=START,
        cutoff=END, training_scope_hash='f'*64, min_activity=0, min_coverage=0,
        max_rows=100, max_cells=100)
    assert cohort['source_station_ids'] == oracle['source_station_ids']
    assert cohort['training_summary'] == json.loads(json.dumps(oracle['training_summary']))
    ledger = pq.read_table(tmp_path/'repair/labels/2026-04/ledger.parquet').to_pylist()
    assert len(ledger) == 16
    pairs = {(r['record_index'], r['direction']): r['outcome'] for r in ledger}
    assert pairs[2, 'departures'] == 'COUNTED'
    assert pairs[3, 'departures'] == 'EXACT_DUPLICATE'
    assert pairs[4, 'arrivals'] == 'CONFLICTING_RIDE_ID'
    assert pairs[5, 'departures'] == 'COUNTED'
    assert pairs[5, 'arrivals'] == 'MISSING_STATION_ID'
    assert pairs[7, 'arrivals'] == 'COUNTED'
    cells = table.to_pylist()
    assert all(r['snapshot_recorded_endpoint_count'] is None for r in cells
        if r['source_station_id']=='A.01' and r['direction']=='departures')
    assert all(r['completed_trip_count'] is None for r in cells)
    all_rows=rows+pq.read_table(sources[1]['path']).to_pylist()
    expected=ResearchHours(source_scope('e'*64,[],[(START,END)]),cohort['source_station_ids'],
        [(START,END)],lambda e:None,max_cells=100)
    for row in all_rows:
        decision=decisions.get(row['ride_id_dedup_key'])
        outcome=('MISSING_RIDE_ID' if row['ride_id_dedup_key'] is None else
            'CONFLICTING_RIDE_ID' if decision and decision[1] else
            'EXACT_DUPLICATE' if decision and decision[0]!=row['record_index'] else row['row_status'])
        for event in endpoint_rows(dict(row,row_outcome=outcome)): expected.consume(event)
    for actual,reference in zip(cells,expected.finish(True)['rows'],strict=True):
        for field in ('source_station_id','direction','bucket_start_utc','diagnostic_known_count',
                      'snapshot_recorded_endpoint_count','research_eligible'):
            assert actual[field]==reference[field]
        assert set(actual['quality_reasons'])==set(reference['quality_reasons'])
    assert {(r['record_index'],r['direction']) for r in ledger}=={
        (n,d) for n in range(1,9) for d in ('departures','arrivals')}
    before = {str(p): p.read_bytes() for p in (tmp_path/'repair').rglob('*') if p.is_file()}
    assert execute(tmp_path, 'repair', sources, decisions, 'e'*64, guard,
        training_months={'2026-04'}, start=START, cutoff=END, end=END,
        min_activity=0, min_coverage=0, partitions=4, partition_rows=100,
        data_scope='SYNTHETIC_FIXTURE_ONLY') == ref
    assert before == {str(p): p.read_bytes() for p in (tmp_path/'repair').rglob('*') if p.is_file()}


def test_cache_dependencies_and_preexisting_lock(tmp_path, trip):
    sources, _, decisions = inputs(tmp_path, trip)
    a = cache_keys(sources, {'2026-04'}, START, END, END, 'a'*64, 'b'*64, 1000, .95)
    b = cache_keys(sources, {'2026-04'}, START, END, END, 'c'*64, 'b'*64, 1000, .95)
    assert a['training'] == b['training'] and a['labels'] != b['labels']
    folder=tmp_path/'locked'; folder.mkdir(); lock=folder/'writer.lock'; lock.write_text('foreign')
    guard=ResourceGuard(tmp_path,max_disk=128*1024**2,min_free=1)
    with pytest.raises(FileExistsError):
        execute(tmp_path,'locked',sources,decisions,'e'*64,guard,
            training_months={'2026-04'},start=START,cutoff=END,end=END,
            data_scope='SYNTHETIC_FIXTURE_ONLY')
    assert lock.read_text()=='foreign'


def options():
    return dict(training_months={'2026-04'},start=START,cutoff=END,end=END,
        min_activity=0,min_coverage=0,partitions=4,partition_rows=100,data_scope='SYNTHETIC_FIXTURE_ONLY')


def test_future_activity_cannot_change_training_cohort(tmp_path,trip):
    sources,_,decisions=inputs(tmp_path,trip)
    guard=ResourceGuard(tmp_path,max_disk=128*1024**2,min_free=1)
    execute(tmp_path,'before',sources,decisions,'e'*64,guard,**options())
    future=pq.read_table(sources[1]['path']).to_pylist()
    future[0]['end_station_raw']='FUTURE_ONLY'
    path=tmp_path/'mutated-future.parquet';pq.write_table(pa.Table.from_pylist(future,schema=arrow_schema().append(pa.field('record_index',pa.int64()))),path)
    amended=[sources[0],dict(sources[1],path=str(path),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())]
    execute(tmp_path,'after',amended,{},'f'*64,guard,**options())
    a=json.loads((tmp_path/'before/training_cohort.json').read_text())
    b=json.loads((tmp_path/'after/training_cohort.json').read_text())
    assert a['source_station_ids']==b['source_station_ids']
    assert a['training_summary']==b['training_summary']
    assert a['training_scope_hash']==b['training_scope_hash']
    assert a['training_correction_vintage_hash']==b['training_correction_vintage_hash']
    assert a['cohort_hash']==b['cohort_hash']


@pytest.mark.parametrize('failure',['partition','source_incomplete','unknown_quality','bounded_time'])
def test_production_edge_cases(tmp_path,trip,failure):
    sources,_,decisions=inputs(tmp_path,trip)
    guard=ResourceGuard(tmp_path,max_disk=128*1024**2,min_free=1)
    kwargs=options()
    if failure=='partition':
        kwargs['partition_rows']=1
        with pytest.raises(ValueError,match='partition endpoint ceiling'):
            execute(tmp_path,'edge',sources,decisions,'e'*64,guard,**kwargs)
        assert (tmp_path/'edge/writer.lock').exists()
        assert not (tmp_path/'edge/accepted/manifest.json').exists()
        return
    if failure=='source_incomplete': sources[1]['complete']=False
    else:
        rows=pq.read_table(sources[0]['path']).to_pylist()
        if failure=='unknown_quality': rows[0].update(row_status='QUARANTINED',reason_codes=['UNRECOGNIZED_NEW_REASON'])
        else: rows[6].update(start_station_raw='',start_identity_status='MISSING_STATION_ID')
        path=tmp_path/'changed.parquet'
        pq.write_table(pa.Table.from_pylist(rows,schema=arrow_schema().append(pa.field('record_index',pa.int64()))),path,row_group_size=2)
        sources[0].update(path=str(path),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    ref=execute(tmp_path,'edge',sources,decisions,'e'*64,guard,**kwargs)
    rows=read_station_hours(tmp_path/'edge',ref,guard).to_pylist()
    if failure=='source_incomplete':
        assert all(r['snapshot_recorded_endpoint_count'] is None and not r['research_eligible'] for r in rows)
    elif failure=='unknown_quality':
        assert any('UNSUPPORTED_QUALITY' in r['quality_reasons'] for r in rows)
    else:
        departures=[r for r in rows if r['source_station_id']=='A.01' and r['direction']=='departures']
        assert [r['snapshot_recorded_endpoint_count'] for r in departures]==[None,None,0,0]


@pytest.mark.parametrize('phase',['training/source-2026-04','candidate','changed_reducer'])
def test_abrupt_exit_preserves_checkpoint_and_reservations(tmp_path,trip,phase,monkeypatch):
    from src.v2.data.collections import _pin
    from src.v2.data.station_hour_artifacts import recover_writer_lock
    sources,_,decisions=inputs(tmp_path,trip)
    plan=tmp_path/'plan.json';plan.write_text(json.dumps(dict(sources=sources,decisions=decisions)))
    program='''
import json,os,sys
from pathlib import Path
from datetime import datetime
from scripts.stage0_snapshot import ResourceGuard
import src.v2.data.stage2_repair as repair
root=Path(sys.argv[1]);plan=json.loads((root/'plan.json').read_text())
class Guard(ResourceGuard):
    def reserve(self,name,n):
        with (root/'reservations.jsonl').open('a') as f:f.write(json.dumps([name,n])+'\\n')
guard=Guard(root,max_disk=128*1024**2,min_free=1)
original=repair._checkpoint
def checkpoint(work,name,*args):
    result=original(work,name,*args)
    if name==sys.argv[2]:os._exit(77)
    return result
repair._checkpoint=checkpoint
start=datetime.fromisoformat('2026-04-15T12:00:00+00:00');end=start.replace(hour=16)
repair.execute(root,'recover',plan['sources'],plan['decisions'],'e'*64,guard,
    training_months={'2026-04'},start=start,cutoff=end,end=end,min_activity=0,min_coverage=0,
    partitions=4,partition_rows=100,data_scope='SYNTHETIC_FIXTURE_ONLY')
'''
    target='candidate' if phase=='changed_reducer' else phase
    child=subprocess.run([sys.executable,'-B','-c',program,str(tmp_path),target],capture_output=True,text=True,timeout=45)
    assert child.returncode==77,child.stderr
    lock=tmp_path/'recover/writer.lock';pin=_pin(lock,lambda:None)
    recover_writer_lock(tmp_path,'recover',pin)
    assert list((tmp_path/'recover').glob('interrupted_writer_*.json'))
    class Guard(ResourceGuard):
        def reserve(self,name,n):
            with (tmp_path/'reservations.jsonl').open('a') as f:f.write(json.dumps([name,n])+'\n')
    guard=Guard(tmp_path,max_disk=128*1024**2,min_free=1)
    if phase=='changed_reducer':
        import src.v2.data.stage2_repair as repair
        original=repair.outcomes
        def revised(relation): return original(relation)
        monkeypatch.setattr(repair,'outcomes',revised)
        with pytest.raises(ValueError,match='checkpoint lineage differs'):
            execute(tmp_path,'recover',sources,decisions,'e'*64,guard,**options())
        assert not (tmp_path/'recover/accepted/manifest.json').exists()
        return
    ref=execute(tmp_path,'recover',sources,decisions,'e'*64,guard,**options())
    assert read_station_hours(tmp_path/'recover',ref,guard).num_rows==16
    reservations=[json.loads(line) for line in (tmp_path/'reservations.jsonl').read_text().splitlines()]
    assert sum(n for name,n in reservations if name=='source_reads')==17


def test_authentic_execution_and_resource_stop_fail_closed(tmp_path,trip):
    sources,_,decisions=inputs(tmp_path,trip)
    guard=ResourceGuard(tmp_path,max_disk=128*1024**2,min_free=1)
    args=options();args['data_scope']='AUTHENTIC_FULL_STAGE'
    with pytest.raises(ValueError,match='new numeric grant'):
        execute(tmp_path,'real',sources,decisions,'e'*64,guard,**args)
    folder=tmp_path/'stopped';folder.mkdir();marker=folder/'resource_stop.json';marker.write_text('{}')
    with pytest.raises(ValueError,match='resource stop'):
        execute(tmp_path,'stopped',sources,decisions,'e'*64,guard,**options())
    assert marker.read_text()=='{}'


def test_complete_pinned_identity_builder_and_recovery(tmp_path):
    import sqlite3
    from scripts.stage2_repair_v3 import complete_identity_exceptions
    from src.v2.data.collections import _pin, _authenticate
    manifests=[]
    for name,records in [('old',[('keep',b'a',1,0,1),('same',b'b',2,0,1),('late',b'c',3,0,1)]),
                         ('new',[('same',b'b',2,0,2),('late',b'c',3,1,2)])]:
        path=tmp_path/(name+'.sqlite')
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE ids(ride_id TEXT PRIMARY KEY,content_hash BLOB,first_row INTEGER,conflict INTEGER,occurrences INTEGER) WITHOUT ROWID')
            db.executemany('INSERT INTO ids VALUES(?,?,?,?,?)',records)
        obj=tmp_path/(name+'.parquet');pq.write_table(pa.table({'record_index':range(len(records))}),obj)
        manifests.insert(0,dict(identity=_pin(path,lambda:None),objects=[_pin(obj,lambda:None)]))
    class Meter:
        def __init__(self): self.work=tmp_path;self.budget={}
        def reserve(self,name,n):self.budget[name]=self.budget.get(name,0)+n
        def persist(self): pass
        def check(self): pass
        def pin(self,path):return _pin(path,self.check)
        def authenticate(self,pin,root):return _authenticate(pin,root,self.check)
        def reserve_identity_query(self,n):self.reserve('identity_selects',1);self.reserve('identity_probes',n)
        def note_identity_row(self):pass
    meter=Meter()
    decisions,proof=complete_identity_exceptions(manifests,meter,'e'*64)
    assert decisions=={'same':(2,False),'late':(3,True)}
    assert proof['complete'] and all(p['eof'] for p in proof['exhaustive_predicates'])
    charged=meter.budget['identity_scan_rows']
    assert complete_identity_exceptions(manifests,meter,'e'*64)[0]==decisions
    assert meter.budget['identity_scan_rows']==charged==5
    historical=Meter()
    assert complete_identity_exceptions(manifests[1:],historical,'f'*64)[0]=={}
    assert meter.budget['identity_generation_checkpoints']
    lost=Meter()
    unit=next(iter(meter.budget['identity_generation_checkpoints']))
    lost.budget['identity_generations_started']=[unit]
    with pytest.raises(ValueError,match='no automatic rescan'):
        complete_identity_exceptions(manifests,lost,'e'*64)


def test_closed_grant_cannot_launch_v3(tmp_path):
    from scripts.stage2_repair_v3 import Meter
    (tmp_path/'authorization.json').write_text(json.dumps(dict(execution_version='HISTORICAL_V2')))
    with pytest.raises(ValueError,match='new, explicit V3 numeric'):
        Meter(tmp_path)


def test_endpoint_projection_streams_without_correlated_delim_join(tmp_path,trip):
    from scripts.stage2_native_benchmark import project
    from src.v2.data.ingest import connection
    sources,_,_=inputs(tmp_path,trip)
    db=connection(tmp_path)
    try:
        db.read_parquet(sources[0]['path']).create_view('raw')
        plan=db.execute('EXPLAIN '+project('raw')).fetchone()[1]
        assert 'DELIM_JOIN' not in plan
        records=db.execute(project('raw')).to_arrow_table().to_pylist()
        assert len(records)==16
        assert {(r['record_index'],r['direction']) for r in records}=={
            (n,d) for n in range(1,9) for d in ('departures','arrivals')}
        assert next(r for r in records if r['record_index']==7 and r['direction']=='departures')['instant'] is None
    finally: db.close()


def test_native_meter_census_preserves_disk_refusal(tmp_path):
    import time
    from scripts.stage2_repair_v3 import Meter
    from scripts.stage0_audit import LimitExceeded
    limits=dict(runtime_seconds=600,max_rss=2*1024**3,max_disk=128*1024**2,min_free=1,min_ram_during=0)
    auth=dict(execution_version='STAGE2_NATIVE_REPAIR_V3',created_epoch=time.time(),limits=limits)
    path=tmp_path/'authorization.json';path.write_text(json.dumps(auth))
    (tmp_path/'budget.json').write_text(json.dumps(dict(authorization_sha256=hashlib.sha256(path.read_bytes()).hexdigest())))
    meter=Meter(tmp_path)
    meter.check()
    assert meter.peak_disk==sum(p.stat().st_size for p in tmp_path.iterdir() if p.is_file())
    meter.limits['new_pilot_bytes']=16*1024**2
    meter._last_sample=float('-inf')
    with pytest.raises(LimitExceeded,match='pilot owned disk ceiling'):
        meter.check()


def test_cohort_statistics_plan_avoids_correlated_antijoin(tmp_path,trip,monkeypatch):
    import src.v2.data.stage2_repair as repair
    original=repair.connection
    checked=[]
    class Connection:
        def __init__(self,db): self.db=db
        def __getattr__(self,name): return getattr(self.db,name)
        def execute(self,sql,*args):
            if 'mask_counts AS (' in sql:
                plan=self.db.execute('EXPLAIN '+sql,*args).fetchone()[1]
                assert 'DELIM_JOIN' not in plan
                checked.append(True)
            return self.db.execute(sql,*args)
    monkeypatch.setattr(repair,'connection',lambda p:Connection(original(p)))
    sources,_,decisions=inputs(tmp_path,trip)
    guard=ResourceGuard(tmp_path,max_disk=128*1024**2,min_free=1)
    repair.execute(tmp_path,'stats',sources,decisions,'e'*64,guard,**options())
    assert checked==[True]


def test_authenticated_statistics_only_checkpoint_compatibility(tmp_path):
    from scripts.stage2_repair_v3 import Meter
    from src.v2.data.collections import _pin,_authenticate
    phase=tmp_path/'phase.json';phase.write_text(json.dumps(dict(input_key='old',outputs={})))
    compatibility=tmp_path/'compatibility.json'
    compatibility.write_text(json.dumps(dict(producer_ast_equal=True,native_helpers_equal=True,
        checkpoints={'training/source-2026-04':dict(old_input_key='old',new_input_key='new',descriptor=_pin(phase,lambda:None))})))
    meter=Meter.__new__(Meter);meter.work=tmp_path
    meter.budget=dict(training_checkpoint_compatibility=_pin(compatibility,lambda:None))
    meter.authenticate=lambda pin,root:_authenticate(pin,root,lambda:None)
    meter.compatible_checkpoint_key('training/source-2026-04','new',dict(input_key='old'),phase)
    with pytest.raises(ValueError,match='compatibility differs'):
        meter.compatible_checkpoint_key('training/source-2026-04','unapproved',dict(input_key='old'),phase)
    phase.write_text(json.dumps(dict(input_key='tampered',outputs={})))
    with pytest.raises(ValueError,match='size/hash differs'):
        meter.compatible_checkpoint_key('training/source-2026-04','new',dict(input_key='old'),phase)


def test_authentication_cache_reuses_proof_and_invalidates_metadata_change(tmp_path):
    import time
    from scripts.stage2_repair_v3 import Meter
    limits=dict(runtime_seconds=600,max_rss=2*1024**3,max_disk=128*1024**2,min_free=1,min_ram_during=0,hash_bytes=1024**2)
    auth=dict(execution_version='STAGE2_NATIVE_REPAIR_V3',collection_sha256='e'*64,created_epoch=time.time(),limits=limits)
    path=tmp_path/'authorization.json';path.write_text(json.dumps(auth))
    (tmp_path/'budget.json').write_text(json.dumps(dict(authorization_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),hash_bytes=0)))
    meter=Meter(tmp_path);data=tmp_path/'value';data.write_bytes(b'abc')
    pin=meter.pin(data);before=meter.budget['hash_bytes']
    assert meter.authenticate(pin,tmp_path)==data and meter.budget['hash_bytes']==before
    meter.save_authentication_checkpoint();resumed=Meter(tmp_path);before=resumed.budget['hash_bytes']
    assert resumed.authenticate(pin,tmp_path)==data and resumed.budget['hash_bytes']==before
    info=data.stat();os.utime(data,ns=(info.st_atime_ns,info.st_mtime_ns+10000))
    resumed.authenticate(pin,tmp_path)
    assert resumed.budget['hash_bytes']==before+3
    data.write_bytes(b'abd')
    with pytest.raises(ValueError,match='authentication differs'):
        resumed.authenticate(pin,tmp_path)


def test_frozen_v3_cohort_recovery_does_not_repeat_training(tmp_path,trip,monkeypatch):
    import time
    import src.v2.data.stage2_repair as repair
    from scripts.stage2_repair_v3 import Meter
    sources,_,decisions=inputs(tmp_path,trip)
    work=tmp_path/'frozen';work.mkdir()
    limits=dict(runtime_seconds=600,max_rss=2*1024**3,max_disk=128*1024**2,min_free=1,min_ram_during=0,
        hash_bytes=16*1024**2,source_reads=1000,endpoint_projections=2000,derived_relation_reads=100000)
    auth=dict(execution_version='STAGE2_NATIVE_REPAIR_V3',collection_sha256='e'*64,created_epoch=time.time(),limits=limits)
    path=work/'authorization.json';path.write_text(json.dumps(auth))
    (work/'budget.json').write_text(json.dumps(dict(authorization_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        hash_bytes=0,source_reads=0,endpoint_projections=0,derived_relation_reads=0)))
    meter=Meter(work)
    ref=repair.execute(tmp_path,'frozen',sources,decisions,'e'*64,meter,**options())
    assert meter.budget['frozen_training_cohort']['path']==str(work/'training_cohort.json')
    (work/'accepted/manifest.json').unlink()
    original=repair.connection
    class Connection:
        def __init__(self,db): self.db=db
        def __getattr__(self,name): return getattr(self.db,name)
        def execute(self,sql,*args):
            assert 'mask_counts AS (' not in sql,'Frozen cohort must not be recomputed'
            return self.db.execute(sql,*args)
    monkeypatch.setattr(repair,'connection',lambda p:Connection(original(p)))
    before=meter.budget['source_reads']
    recovered=repair.execute(tmp_path,'frozen',sources,decisions,'e'*64,meter,**options())
    assert recovered==ref and meter.budget['source_reads']==before==17

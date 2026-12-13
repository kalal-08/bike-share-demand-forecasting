"""Owner-bounded performance experiment; never publishes production station-hours."""

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
from datetime import datetime, timezone

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data.collections import _safe, _lookup
from src.v2.data.ingest import connection, sql_literal
from src.v2.data.research import KNOWN_REASONS

GIB=1024**3
COLUMNS=['source_month','source_manifest_id','source_member','source_row_number','record_index',
    'ride_id_dedup_key','row_status','reason_codes']+[
    side+'_'+suffix for side in ('start','end') for suffix in
    ('station_raw','time_status','candidates_utc','identity_status')]+['started_at_utc','ended_at_utc']


def project(relation):
    return f"""SELECT source_month,source_manifest_id,source_member,source_row_number,
      record_index,ride_id_dedup_key AS ride,row_status,reason_codes,
      direction,station,instant,time_status,candidates,identity_status
      FROM (SELECT {','.join(COLUMNS)} FROM {relation}) UNPIVOT INCLUDE NULLS
      ((station,instant,time_status,candidates,identity_status) FOR direction IN (
      (start_station_raw,started_at_utc,start_time_status,start_candidates_utc,start_identity_status) AS departures,
      (end_station_raw,ended_at_utc,end_time_status,end_candidates_utc,end_identity_status) AS arrivals))"""


def training(db,relation,start,cutoff,months,profile_path=None):
    db.execute('DROP TABLE IF EXISTS training_decisions')
    db.execute('DROP TABLE IF EXISTS training_projected')
    db.execute(f"""CREATE TEMP TABLE training_projected AS SELECT *,
      CASE WHEN ride IS NULL THEN record_index ELSE NULL END AS missing_key,
      struct_pack(station:=station,instant:=instant,candidates:=candidates,
        invalid_duration:=list_contains(reason_codes,'INVALID_DURATION'),time_status:=time_status) AS signature
      FROM {relation} WHERE source_month IN ({','.join(sql_literal(m) for m in sorted(months))})
      AND ((instant>=? AND instant<?) OR (instant IS NULL AND
        (len(candidates)=0 OR list_count(list_filter(candidates,t -> t>=? AND t<?))>0)))""",
      [start,cutoff,start,cutoff])
    # Keep exact typed signatures: partition hashes must never substitute for equality.
    if profile_path:
        db.execute("SET enable_profiling = 'json'")
        db.execute('SET profiling_output = ?',[str(profile_path)])
    db.execute("""CREATE TEMP TABLE training_decisions AS WITH grouped AS (
      SELECT ride,direction,missing_key,min(record_index) first_record,
        min(signature) lo,max(signature) hi FROM training_projected GROUP BY ALL)
      SELECT p.* EXCLUDE(signature),CASE WHEN p.ride IS NULL THEN 'MISSING_RIDE_ID'
        WHEN g.lo IS DISTINCT FROM g.hi THEN 'CONFLICTING_RIDE_ID'
        WHEN p.record_index<>g.first_record THEN 'EXACT_DUPLICATE'
        ELSE p.row_status END AS row_outcome
      FROM training_projected p JOIN grouped g ON p.ride IS NOT DISTINCT FROM g.ride
        AND p.direction=g.direction AND p.missing_key IS NOT DISTINCT FROM g.missing_key""")
    if profile_path:db.execute('PRAGMA disable_profiling')


def outcomes(relation,status='row_outcome'):
    known='['+','.join(sql_literal(v) for v in sorted(KNOWN_REASONS))+']'
    return f"""SELECT *,CASE
      WHEN {status}='EXACT_DUPLICATE' THEN 'EXACT_DUPLICATE'
      WHEN {status}='CONFLICTING_RIDE_ID' THEN 'CONFLICTING_RIDE_ID'
      WHEN list_contains(reason_codes,'INVALID_DURATION') THEN 'INVALID_DURATION'
      WHEN identity_status IN ('MISSING_STATION_ID','INVALID_STATION_ID') THEN identity_status
      WHEN station IS NULL THEN 'MISSING_STATION_ID'
      WHEN {status}='MISSING_RIDE_ID' THEN 'UNRESOLVED_RIDE_ID'
      WHEN {status} NOT IN ('CANONICAL','QUARANTINED') OR len(list_filter(reason_codes,r -> NOT list_contains({known},r)))>0
        OR ({status}='QUARANTINED' AND len(reason_codes)=0) THEN
        CASE WHEN {status}='IDENTITY_NOT_BENCHMARKED' THEN 'IDENTITY_NOT_BENCHMARKED' ELSE 'UNSUPPORTED_QUALITY' END
      WHEN instant IS NULL THEN 'TEMPORAL_UNCERTAINTY'
      ELSE 'COUNTED' END AS outcome FROM {relation}"""


def summaries(db,relation,work,prefix):
    queries=dict(
      counts=f"SELECT station,direction,date_trunc('hour',instant) bucket,count(*) n FROM {relation} WHERE outcome='COUNTED' GROUP BY ALL",
      quality=f"SELECT source_month,direction,outcome,count(*) n FROM {relation} GROUP BY ALL",
      masks=f"""SELECT DISTINCT station,direction,date_trunc('hour',t) bucket,outcome FROM {relation}
        CROSS JOIN UNNEST(CASE WHEN instant IS NOT NULL THEN [instant]
          WHEN len(candidates)>0 THEN candidates ELSE [NULL::TIMESTAMPTZ] END) x(t)
        WHERE station IS NOT NULL AND identity_status NOT IN ('MISSING_STATION_ID','INVALID_STATION_ID')
          AND outcome IN ('CONFLICTING_RIDE_ID','UNRESOLVED_RIDE_ID','UNSUPPORTED_QUALITY','TEMPORAL_UNCERTAINTY','IDENTITY_NOT_BENCHMARKED')""")
    for kind,query in queries.items():
        db.execute(f"COPY ({query}) TO ? (FORMAT PARQUET,COMPRESSION ZSTD)",[str(work/f'{prefix}_{kind}.parquet')])


class Meter(ResourceGuard):
    def __init__(self,work):
        self.work=Path(work).resolve();self.auth=json.loads((self.work/'authorization.json').read_text())
        self.budget=json.loads((self.work/'budget.json').read_text());self.limits=self.auth['limits']
        assert hashlib.sha256((self.work/'authorization.json').read_bytes()).hexdigest()==self.budget['authorization_sha256']
        remaining=1800-(time.time()-self.auth['created_epoch'])
        if remaining<=0:raise RuntimeError('benchmark grant exhausted')
        super().__init__(self.work,max_seconds=remaining,max_rss=self.limits['max_rss'],max_disk=self.limits['max_disk'],
            min_free=self.limits['min_free'],min_available_ram=self.limits['min_ram_during'])
        self.timings={};self.guard_seconds=0;self.guard_calls=0

    def persist(self):
        self.budget['elapsed_seconds']=time.time()-self.auth['created_epoch'];save_json(self.work/'budget.json',self.budget)

    def reserve(self,name,n):
        if type(n) is not int or n<0 or self.budget[name]+n>self.limits[name]:raise RuntimeError(name+' ceiling')
        self.budget[name]+=n;self.persist()

    def pin(self,path):
        path=Path(path);self.reserve('hash_bytes',path.stat().st_size)
        h=hashlib.sha256()
        with path.open('rb') as f:
            while block:=f.read(8*1024**2):self.check();h.update(block)
        return dict(path=str(path.resolve()),bytes=path.stat().st_size,sha256=h.hexdigest())

    def authenticate(self,pin,root):
        path=_safe(pin['path'],root);actual=self.pin(path)
        if actual['sha256']!=pin['sha256'] or ('bytes'in pin and actual['bytes']!=pin['bytes']):raise ValueError('authentication differs')
        return path

    def check(self):
        started=time.monotonic();super().check();self.guard_seconds+=time.monotonic()-started;self.guard_calls+=1

    def reserve_identity_query(self,n):
        self.reserve('identity_selects',1);self.reserve('identity_probes',n)

    def note_identity_row(self):pass

    def phase(self,name,call):
        self.budget['phase']=name;self.persist();self.check()
        start=time.monotonic();cpu=time.process_time();io=self.process.io_counters()
        try:return call()
        finally:
            self.timings[name]=dict(seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
                process_read_bytes=self.process.io_counters().read_bytes-io.read_bytes)
            save_json(self.work/'timings.json',self.timings);self.check()
            print(name+': '+str(round(self.timings[name]['seconds'],3))+' seconds',flush=True)


def reuse_proofs(root,meter):
    old=root/'data/v2/stage2/research_pilot_20261028_v1';state=json.loads((old/'budget.json').read_text())
    if state['status']!='PASS_RESEARCH_PILOT_ONLY' or (old/'resource_stop.json').exists():raise ValueError('prior pilot is not accepted')
    receipt=json.loads(meter.authenticate(state['verification_receipt'],old).read_text())
    if receipt['output']['sha256']!=state['accepted_manifest_sha256']:raise ValueError('acceptance binding differs')
    desc=json.loads(meter.authenticate(state['completed_scan_anchor'],old).read_text())
    chain=json.loads(meter.authenticate(desc['outputs']['authenticated_chain.json'],old).read_text())
    for name,expected in chain['input_metadata'].items():
        path=_safe(name,root/'data/v2/stage1');s=path.stat()
        if [s.st_size,s.st_mtime_ns,s.st_ino]!=expected:raise ValueError('input continuity differs: '+str(path))
    result=[];ref=chain['root'];seen=set()
    while ref:
        path=meter.authenticate(ref,root/'data/v2/stage1');m=json.loads(path.read_text())
        if path in seen or len(seen)>=24:raise ValueError('invalid collection chain')
        seen.add(path)
        accepted=json.loads((path.parent.parent/'accounting.json').read_text())
        if accepted['status']!='COMPLETE' or accepted['accepted_manifest_sha256']!=ref['sha256']:raise ValueError('acceptance changed')
        if m.get('budget_gate'):
            gate=m['budget_gate'];s=json.loads(_safe(gate['path'],root/'data/v2/stage1').read_text())
            if s['status']!='COMPLETE' or s['accepted_manifest_sha256']!=ref['sha256'] or s['authorization_sha256']!=gate['authorization_sha256']:raise ValueError('budget gate changed')
            if (Path(gate['path']).parent/'resource_stop.json').exists():raise ValueError('parent resource stop')
        for pin in [m['identity'],m['source_proof'],*m['objects'],m['logical_reader']]:
            if pin['path'] not in chain['input_metadata']:raise ValueError('input absent from reused proof')
        result.append(m);ref=m['parent']
    if len(result)!=24 or len({m['source_month'] for m in result})!=24:raise ValueError('source scope differs')
    return result


def sample_plan(manifests):
    plan=[]
    for month in ['2024-10','2026-01','2026-04','2026-06']:
        m=next(m for m in manifests if m['source_month']==month)
        if len(m['objects'])!=1:raise ValueError('benchmark requires one admitted object per month')
        path=m['objects'][0]['path'];f=pq.ParquetFile(path)
        largest=max(f.metadata.row_group(i).num_rows for i in range(f.metadata.num_row_groups))
        k=min(f.metadata.num_row_groups,200000//largest)
        if k<2:raise ValueError('cannot represent first/last groups')
        indices=sorted({i*(f.metadata.num_row_groups-1)//(k-1) for i in range(k)})
        groups=[dict(group=i,rows=f.metadata.row_group(i).num_rows) for i in indices]
        plan.append(dict(month=month,path=path,groups=groups,rows=sum(g['rows']for g in groups)))
        f.close()
    return plan


def load(db,items,meter,table,*,stage=None):
    made=False;decoded=0;arrow_bytes=0
    for item in items:
        f=pq.ParquetFile(item['path'])
        for group in item['groups']:
            meter.reserve('source_reads',group['rows']);meter.check()
            batch=f.read_row_group(group['group'],columns=COLUMNS);decoded+=batch.num_rows;arrow_bytes+=batch.nbytes
            if batch.num_rows!=group['rows']:raise ValueError('row-group population differs')
            if stage:
                dest=stage/f"{item['month']}_{group['group']}.parquet";pq.write_table(batch,dest,compression='zstd')
            else:
                db.register('batch_input',batch)
                if not made:db.execute(f'CREATE TEMP TABLE {table} AS '+project('batch_input')+' LIMIT 0');made=True
                db.execute(f'INSERT INTO {table} '+project('batch_input'));db.unregister('batch_input')
        f.close()
    return dict(decoded=decoded,arrow_bytes=arrow_bytes)


def label_summary(db,base,work,prefix):
    db.execute('DROP VIEW IF EXISTS label_decisions');db.execute('DROP VIEW IF EXISTS classified')
    # Only the bounded pinned-key subset has final-vintage decisions in this benchmark.
    db.execute(f"""CREATE TEMP VIEW label_decisions AS SELECT p.*,CASE
      WHEN p.ride IS NULL THEN 'MISSING_RIDE_ID' WHEN i.ride IS NULL THEN 'IDENTITY_NOT_BENCHMARKED'
      WHEN i.conflict THEN 'CONFLICTING_RIDE_ID' WHEN p.record_index<>i.first_row THEN 'EXACT_DUPLICATE'
      ELSE p.row_status END row_outcome FROM {base} p LEFT JOIN identity_sample i ON p.ride=i.ride""")
    db.execute('CREATE TEMP VIEW classified AS '+outcomes('label_decisions'))
    summaries(db,'classified',work,prefix)


def bounded_identity_scan(path,meter,*,rows=125000):
    meter.reserve('identity_scan_rows',rows);meter.reserve('identity_selects',1)
    db=sqlite3.connect(Path(path).as_uri()+'?mode=ro',uri=True)
    try:
        db.execute('PRAGMA query_only=ON');db.execute('PRAGMA cache_size=-8192')
        # The inner LIMIT bounds examined records before the native aggregate.
        return db.execute('SELECT count(*),sum(length(ride_id)) FROM (SELECT ride_id FROM ids ORDER BY ride_id LIMIT ?)',[rows]).fetchone()
    finally:db.close()


def run(work):
    work=Path(work).resolve();root=Path.cwd()
    with (work/'worker.lock').open('x') as f:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time()),f);f.flush();os.fsync(f.fileno())
    meter=Meter(work)
    if meter.budget['status']!='SYNTHETIC_GATE_PASS':raise ValueError('synthetic gate not passed')
    if psutil.virtual_memory().available<meter.limits['min_ram_before']:raise RuntimeError('prelaunch RAM reserve')
    meter.budget['status']='RUNNING_ONE_BENCHMARK';meter.persist();meter.start();db=connection(work)
    try:
        manifests=meter.phase('reuse_authentication',lambda:reuse_proofs(root,meter))
        plan=sample_plan(manifests);total=sum(i['rows'] for i in plan);training_items=plan[:2]
        if 2*total+sum(i['rows']for i in training_items)>2000000:raise ValueError('sample exceeds cumulative ceiling')
        meter.reserve('unique_source_rows',total);save_json(work/'sample_plan.json',dict(items=plan,selection='fixed equally spaced whole groups; at most 200000 rows/month',unique_rows=total))
        save_json(work/'executed_code.json',{name:meter.pin(root/name) for name in ['scripts/stage2_native_benchmark.py','src/v2/data/research.py','src/v2/data/collections.py','src/v2/data/ingest.py']})
        start=datetime(2024,10,1,4,tzinfo=timezone.utc);cutoff=datetime(2026,2,1,5,tzinfo=timezone.utc)
        months={f'{y:04}-{m:02}' for y in [2024,2025,2026] for m in range(1,13) if '2024-10'<=f'{y:04}-{m:02}'<='2026-01'}
        meter.phase('A_training_source',lambda:load(db,training_items,meter,'direct_training'))
        def train_a():
            training(db,'direct_training',start,cutoff,months,work/'A_training_profile.json')
            db.execute('CREATE OR REPLACE TEMP VIEW classified AS '+outcomes('training_decisions'));summaries(db,'classified',work,'A_train')
        meter.phase('A_training_reduce',train_a)
        db.execute('DROP VIEW classified');db.execute('DROP TABLE training_decisions');db.execute('DROP TABLE training_projected');db.execute('DROP TABLE direct_training')
        meter.phase('A_full_source',lambda:load(db,plan,meter,'direct_all'))
        keys=[r[0]for r in db.execute('SELECT DISTINCT ride FROM direct_all WHERE ride IS NOT NULL ORDER BY ride LIMIT 2000').fetchall()]
        meter.reserve('identity_keys',len(keys))
        identities=meter.phase('pinned_identity_lookup',lambda:_lookup(manifests,set(keys),meter=meter))
        if len(identities)!=len(keys):raise ValueError('sample identity resolution incomplete')
        db.execute('CREATE TEMP TABLE identity_sample(ride VARCHAR,first_row BIGINT,conflict BOOLEAN)')
        db.executemany('INSERT INTO identity_sample VALUES(?,?,?)',[(k,v[1],bool(v[2]))for k,v in identities.items()])
        save_json(work/'identity_sample.json',dict(final_root=manifests[0]['source_month'],keys=len(keys),full_scope_identity_cache=False))
        meter.phase('A_final_aggregate',lambda:label_summary(db,'direct_all',work,'A_final'))
        db.execute('DROP VIEW classified');db.execute('DROP VIEW label_decisions');db.execute('DROP TABLE direct_all')
        stage=work/'compact';stage.mkdir()
        meter.phase('B_source_projection_write',lambda:load(db,plan,meter,'unused',stage=stage))
        files=[str(p)for p in sorted(stage.glob('*.parquet'))]
        db.read_parquet(files,hive_partitioning=False).create_view('compact_trips')
        db.execute('CREATE TEMP VIEW compact_endpoints AS '+project('compact_trips'))
        def train_b():
            training(db,'compact_endpoints',start,cutoff,months,work/'B_training_profile.json')
            db.execute('CREATE OR REPLACE TEMP VIEW classified AS '+outcomes('training_decisions'));summaries(db,'classified',work,'B_train')
        meter.phase('B_training_reduce',train_b)
        db.execute('DROP VIEW classified');db.execute('DROP TABLE training_decisions');db.execute('DROP TABLE training_projected')
        meter.phase('B_final_aggregate',lambda:label_summary(db,'compact_endpoints',work,'B_final'))
        def identity_scan():
            result=[]
            for item in plan:
                m=next(m for m in manifests if m['source_month']==item['month'])
                result.append(bounded_identity_scan(m['identity']['path'],meter))
            return result
        scans=meter.phase('bounded_identity_sequential',identity_scan)
        def verify():
            checks=[]
            for kind in ['train','final']:
                for part in ['counts','quality','masks']:
                    a=work/f'A_{kind}_{part}.parquet';b=work/f'B_{kind}_{part}.parquet'
                    for left,right in [(a,b),(b,a)]:
                        n=db.execute('SELECT count(*) FROM (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM read_parquet(?))',[str(left),str(right)]).fetchone()[0]
                        if n:raise ValueError('exact native/staged projection differs')
                    checks.append(dict(kind=kind,part=part,exact_equal=True,rows=pq.ParquetFile(a).metadata.num_rows))
            return checks
        checks=meter.phase('exact_reconciliation',verify)
        def publish():
            outputs={p.name:meter.pin(p) for p in work.glob('[AB]_*.parquet')}
            descriptor=dict(status='BENCHMARK_OUTPUTS_ONLY',outputs=outputs,sample_plan=meter.pin(work/'sample_plan.json'),
                target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',real_cohort_frozen=False,full_stage2_pass=False)
            save_json(work/'output_descriptor.json',descriptor)
            for pin in descriptor['outputs'].values():meter.authenticate(pin,work)
            save_json(work/'accepted_benchmark.json',dict(status='CHECKPOINT_NOT_FINAL_ACCEPTANCE',descriptor=meter.pin(work/'output_descriptor.json'),cache_source_row_increase=0))
        meter.phase('authentication_cache_publication',publish)
        db.close();meter.check()
        result=dict(status='PASS_BENCHMARK_ONLY',checks=checks,measurements=meter.measurements(),timings=meter.timings,
            budget=meter.budget,guard_seconds=meter.guard_seconds,guard_calls=meter.guard_calls,
            identity_scan_counts=scans,compact_bytes=sum(p.stat().st_size for p in stage.iterdir()),
            final_identity_keys=len(keys),unresolved_other_keys='IDENTITY_NOT_BENCHMARKED; never accepted labels or cohort',
            cache_conditions='A runs first; B may benefit from OS cache. No speedup claim independent of cache/layout.',
            profile_limitations='Phase wall/CPU/read-transfer and sampled process resources; no device/cache-miss measurements',
            real_cohort_frozen=False,full_stage2_pass=False)
        save_json(work/'result.json',result)
        meter.budget['status']='PASS_BENCHMARK_ONLY';meter.budget['result']=meter.pin(work/'result.json');meter.persist()
        print('PASS_BENCHMARK_ONLY',flush=True)
    except Exception as error:
        meter.budget['status']='BLOCKED';meter.budget['failures'].append(dict(phase=meter.budget['phase'],reason=str(error)))
        meter.persist();save_json(work/'failure.json',dict(reason=str(error),measurements=meter.measurements()));raise
    finally:db.close();meter.stop()


if __name__=='__main__':run(sys.argv[1])

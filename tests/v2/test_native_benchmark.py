"""Native benchmark semantics are checked without opening authentic inputs."""

from datetime import timedelta

import pyarrow as pa

from src.v2.contracts.trip import arrow_schema
from src.v2.data.ingest import connection
from test_research_scope import raw, aggregate, T
from scripts.stage2_native_benchmark import project, training, outcomes, summaries, COLUMNS


def test_native_independence_masks_and_training_dedup(tmp_path, trip):
    rows=[raw(trip,1,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00'),
          raw(trip,2,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00'),
          raw(trip,3,ride_id='independent',started_at='bad',ended_at='2026-04-15 00:10:00'),
          raw(trip,4,ride_id='missing',start_station_id='',started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')]
    db=connection(tmp_path)
    try:
        schema=arrow_schema().append(pa.field('record_index',pa.int64()))
        db.register('batch_input',pa.Table.from_pylist(rows,schema=schema).select(COLUMNS))
        db.execute('CREATE TABLE base AS '+project('batch_input'))
        training(db,'base',T,T+timedelta(hours=2),{'2026-01'})
        db.execute('CREATE VIEW classified AS '+outcomes('training_decisions'))
        summaries(db,'classified',tmp_path,'train')
        count=db.execute("SELECT sum(n) FROM read_parquet(?)",[str(tmp_path/'train_counts.parquet')]).fetchone()[0]
        # Two duplicate endpoints are excluded; the independently valid arrivals survive.
        assert count==4
        assert db.execute("SELECT count(*) FROM classified WHERE outcome='EXACT_DUPLICATE'").fetchone()[0]==2
        assert db.execute("SELECT count(*) FROM classified WHERE outcome='MISSING_STATION_ID'").fetchone()[0]==1
        assert db.execute("SELECT count(*) FROM read_parquet(?) WHERE bucket IS NULL",[str(tmp_path/'train_masks.parquet')]).fetchone()[0]==1
        before=db.execute('SELECT record_index,direction,row_outcome FROM training_decisions ORDER BY record_index,direction').fetchall()
        db.execute('ALTER TABLE base ADD COLUMN final_outcome VARCHAR')
        db.execute("UPDATE base SET final_outcome='CONFLICTING_RIDE_ID'")
        db.execute("INSERT INTO base SELECT * REPLACE ('2026-05' AS source_month,record_index+100 AS record_index) FROM base")
        training(db,'base',T,T+timedelta(hours=2),{'2026-01'})
        # Final-vintage row outcomes cannot enter the training selection branch.
        assert db.execute('SELECT record_index,direction,row_outcome FROM training_decisions ORDER BY record_index,direction').fetchall()==before
        assert db.execute("SELECT count(*) FROM training_decisions WHERE row_outcome='CONFLICTING_RIDE_ID'").fetchone()[0]==0
    finally:db.close()


def test_null_keys_conflicts_and_final_missing_decisions(tmp_path,trip):
    from scripts.stage2_native_benchmark import label_summary
    rows=[raw(trip,1,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00'),
          raw(trip,2,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:20:00'),
          raw(trip,3,ride_id='',started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00'),
          raw(trip,4,ride_id='',started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')]
    db=connection(tmp_path)
    try:
        db.register('batch_input',pa.Table.from_pylist(rows,schema=arrow_schema().append(pa.field('record_index',pa.int64()))).select(COLUMNS))
        db.execute('CREATE TABLE base AS '+project('batch_input'))
        training(db,'base',T,T+timedelta(hours=2),{'2026-01'},tmp_path/'profile.json')
        assert db.execute("SELECT count(*) FROM training_decisions WHERE row_outcome='CONFLICTING_RIDE_ID'").fetchone()[0]==2
        assert db.execute("SELECT count(*) FROM training_decisions WHERE row_outcome='MISSING_RIDE_ID'").fetchone()[0]==4
        assert (tmp_path/'profile.json').exists()
        db.execute('CREATE TABLE identity_sample(ride VARCHAR,first_row BIGINT,conflict BOOLEAN)')
        label_summary(db,'base',tmp_path,'labels')
        assert db.execute("SELECT count(*) FROM classified WHERE outcome='COUNTED'").fetchone()[0]==0
        assert db.execute("SELECT count(*) FROM classified WHERE outcome='IDENTITY_NOT_BENCHMARKED'").fetchone()[0]==4
    finally:db.close()


def test_bounded_native_spill(tmp_path):
    import json
    db=connection(tmp_path)
    try:
        db.execute("SET memory_limit='64MB'")
        db.execute('SET preserve_insertion_order=false')
        db.execute("SET enable_profiling='json'");db.execute('SET profiling_output = ?',[str(tmp_path/'spill_profile.json')])
        db.execute('COPY (SELECT i FROM range(2000000) t(i) ORDER BY md5(i::VARCHAR)) TO ? (FORMAT PARQUET,ROW_GROUP_SIZE 2048)',[str(tmp_path/'spill.parquet')])
        db.execute('PRAGMA disable_profiling')
        profile=json.loads((tmp_path/'spill_profile.json').read_text())
        assert profile['system_peak_temp_dir_size']>0
        import pyarrow.parquet as pq
        assert pq.ParquetFile(tmp_path/'spill.parquet').metadata.num_rows==2000000
    finally:db.close()


def test_identity_scan_charges_its_select(tmp_path):
    import sqlite3
    from scripts.stage2_native_benchmark import bounded_identity_scan
    path=tmp_path/'identity.sqlite';db=sqlite3.connect(path)
    db.execute('CREATE TABLE ids(ride_id TEXT PRIMARY KEY)');db.executemany('INSERT INTO ids VALUES(?)',[('a',),('b',)]);db.commit();db.close()
    class Meter:
        def __init__(self):self.charges={}
        def reserve(self,name,n):self.charges[name]=self.charges.get(name,0)+n
    meter=Meter();assert bounded_identity_scan(path,meter,rows=1)==(1,1)
    assert meter.charges=={'identity_scan_rows':1,'identity_selects':1}


def test_native_temporal_candidates_and_invalid_duration(tmp_path,trip):
    rows=[raw(trip,1,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00'),
          raw(trip,2,ride_id='invalid',started_at='2026-04-15 00:10:00',ended_at='2026-04-15 00:00:00')]
    rows[0].update(started_at_utc=None,start_candidates_utc=[T,T+timedelta(hours=1)],
        start_time_status='AMBIGUOUS_LOCAL_DST',reason_codes=['START_AMBIGUOUS_LOCAL_DST'],row_status='QUARANTINED')
    oracle,ledger=aggregate(rows)
    db=connection(tmp_path)
    try:
        schema=arrow_schema().append(pa.field('record_index',pa.int64()))
        db.register('batch_input',pa.Table.from_pylist(rows,schema=schema).select(COLUMNS))
        db.execute('CREATE TABLE base AS '+project('batch_input'))
        db.execute('CREATE VIEW classified AS '+outcomes('base',status='row_status'))
        summaries(db,'classified',tmp_path,'test')
        assert db.execute("SELECT count(*) FROM classified WHERE outcome='COUNTED'").fetchone()[0]==1
        assert db.execute("SELECT count(*) FROM read_parquet(?)",[str(tmp_path/'test_masks.parquet')]).fetchone()[0]==2
        assert sum(r['diagnostic_known_count'] for r in oracle['rows'])==1
    finally:db.close()

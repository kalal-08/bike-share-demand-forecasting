from datetime import timedelta
from dataclasses import replace
import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage5_synthetic import examples
from src.v2.contracts.scenario import ReplaySource
from src.v2.operations.extraction import extract_once, classify_trips, publish_cache, read_cache


class Meter:
    def __init__(self): self.counts={}
    def reserve(self,name,count): self.counts[name]=self.counts.get(name,0)+count
    def check(self): pass
    def authenticate(self,ref,root):
        import hashlib
        p=root/ref['path']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==ref['sha256']
        return p


def row(s,index,a='A',b='B',start=1,end=5,**changes):
    values=dict(record_index=index,ride_id_raw=str(index),ride_id_dedup_key=str(index),content_sha256='a'*64,
        source_month='2026-02',source_zip_sha256='z',source_member='member',source_member_sha256='m',
        source_row_number=index,started_at_raw='raw start',ended_at_raw='raw end',
        started_at_utc=s.origin+timedelta(minutes=start),ended_at_utc=s.origin+timedelta(minutes=end),
        start_time_status='UNAMBIGUOUS',end_time_status='UNAMBIGUOUS',start_station_raw=a,end_station_raw=b,
        start_identity_status='HISTORICAL_VALIDITY_UNVERIFIED',end_identity_status='HISTORICAL_VALIDITY_UNVERIFIED',
        reason_codes=[])
    return {**values,**changes}


def test_projected_source_once_retains_uncertainty_and_reconciles(tmp_path):
    s=examples()[0]['scenario'];rows=[row(s,1),row(s,2,'X','Y'),row(s,3,None,'B'),
        row(s,4,started_at_utc=None,start_time_status='AMBIGUOUS'),row(s,5,start=5,end=1500)]
    source=tmp_path/'source.parquet';pq.write_table(pa.Table.from_pylist(rows),source,row_group_size=2)
    meter=Meter();selected,summary=extract_once(source,s,meter,expected_rows=5)
    assert [x['record_index'] for x in selected]==[1,3,4,5]
    assert summary['source_rows']==5 and summary['outside_scope_rows']==1
    assert summary['global_quality_flags']['start_time_unresolved']==1
    assert summary['global_quality_flags']['start_id_unassigned']==1
    assert meter.counts['source_rows']==5


def test_pinned_decisions_conflicts_duplicates_and_occurrence_only():
    s=examples()[0]['scenario'];rows=[row(s,i) for i in range(1,5)]
    rows[-1]['ride_id_raw']=rows[-1]['ride_id_dedup_key']=None
    decisions={'1':(bytes.fromhex('a'*64),1,0,1),'2':(bytes.fromhex('a'*64),1,0,2),
               '3':(bytes.fromhex('b'*64),3,1,2)}
    trips=classify_trips(rows,decisions)
    assert [t.identity_status for t in trips]==['REPRESENTATIVE','EXACT_DUPLICATE','CONFLICTING_RIDE_ID','OCCURRENCE_ONLY']
    assert trips[0].provenance['record_index']==1
    with pytest.raises(ValueError,match='missing pinned'):classify_trips(rows,{})


def test_authentic_scope_and_cache_authentication(tmp_path):
    case=examples()[0];s=case['scenario'];trips=case['trips'];meter=Meter()
    source=ReplaySource('a'*64,'b'*64,data_scope='FEBRUARY_SOURCE_ONLY')
    ref=publish_cache(tmp_path,s,trips,source,{'source_rows':3,'outside_scope_rows':0},meter)
    loaded=read_cache(ref,tmp_path,meter)
    assert loaded['admission'].source.payload()['data_scope']=='FEBRUARY_SOURCE_ONLY'
    assert loaded['admission'].trips==tuple(sorted(trips,key=lambda t:t.occurrence_id))
    p=tmp_path/'trips.json';p.write_text('[]')
    with pytest.raises((AssertionError,ValueError)):read_cache(ref,tmp_path,meter)


def test_source_count_and_month_fail_closed(tmp_path):
    s=examples()[0]['scenario'];source=tmp_path/'source.parquet'
    pq.write_table(pa.Table.from_pylist([row(s,1,source_month='2026-01')]),source)
    with pytest.raises(ValueError,match='source month'):extract_once(source,s,Meter(),expected_rows=1)


def test_authentic_replay_descriptor_and_authentication_are_charged(tmp_path):
    from src.v2.operations.artifacts import run_scenario
    from src.v2.operations.events import admit_trips
    case=examples()[0];meter=Meter()
    source=ReplaySource('a'*64,'b'*64,'FEBRUARY_SOURCE_ONLY')
    admission=admit_trips(case['scenario'],case['trips'],source)
    result=run_scenario(tmp_path,'v1',case['scenario'],admission,meter=meter)
    manifest=json.loads((tmp_path/'v1/manifest.json').read_text())
    assert manifest['data_scope']=='FEBRUARY_SOURCE_ONLY'
    assert manifest['status']=='ACCEPTED_REPLAY_RESEARCH_SCOPE'
    assert meter.counts['authentication_bytes']>0


def test_durable_extraction_checkpoint_preserves_utc_rows(tmp_path):
    from src.v2.operations.extraction import save_scoped_rows, load_scoped_rows
    rows=[row(examples()[0]['scenario'],1)]
    path=tmp_path/'scoped_rows.json'
    save_scoped_rows(path,rows)
    assert load_scoped_rows(path)==rows


def test_pilot_durable_limits_and_expired_clock_refuse(tmp_path):
    import hashlib,time
    from scripts.stage5_pilot import PilotMeter
    auth=dict(activated_epoch=time.time(),limits={'source_rows':1})
    p=tmp_path/'authorization.json';p.write_text(json.dumps(auth))
    (tmp_path/'budget.json').write_text(json.dumps(dict(authorization_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),reservations={})))
    meter=PilotMeter(tmp_path);meter.reserve('source_rows',1)
    with pytest.raises(RuntimeError,match='ceiling'):meter.reserve('source_rows',1)
    assert json.loads((tmp_path/'budget.json').read_text())['reservations']['source_rows']==1
    meter.auth['activated_epoch']-=3601
    with pytest.raises(RuntimeError,match='clock'):meter.check()


def test_pilot_guard_avoids_per_megabyte_filesystem_census(tmp_path):
    import hashlib,time
    from scripts.stage5_pilot import PilotMeter
    p=tmp_path/'authorization.json';p.write_text(json.dumps(dict(activated_epoch=time.time(),limits={})))
    (tmp_path/'budget.json').write_text(json.dumps(dict(authorization_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),reservations={})))
    meter=PilotMeter(tmp_path);calls=[];meter.guard.check=lambda:calls.append(1)
    for _ in range(20):meter.check()
    assert len(calls)==1

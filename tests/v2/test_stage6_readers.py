from dataclasses import replace
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage5_synthetic import examples
from src.v2.contracts.scenario import ReplaySource
from src.v2.operations.extraction import extract_once,classify_trips,publish_cache,read_cache
from src.v2.operations.artifacts import run_scenario
from src.v2.modeling.final_acceptance import read_accepted_trajectories
from src.v2.modeling.artifacts import read_bundle
from test_simulation_extraction import row,Meter


def test_month_scope_extension_keeps_old_hash_and_rejects_mismatched_provenance(tmp_path):
    case=examples()[0];old=ReplaySource('a'*64,'b'*64,'FEBRUARY_SOURCE_ONLY')
    assert 'source_months' not in old.payload()
    source=ReplaySource('a'*64,'b'*64,'SOURCE_MONTH_SUBSET_V1',('2026-07',))
    s=case['scenario'];source_path=tmp_path/'source.parquet';rows=[row(s,1,source_month='2026-07')]
    pq.write_table(pa.Table.from_pylist(rows),source_path)
    selected,summary=extract_once(source_path,s,Meter(),expected_rows=1,source_month='2026-07')
    trips=classify_trips(selected,{'1':(bytes.fromhex('a'*64),1,0,1)})
    cache=tmp_path/'cache';cache.mkdir();ref=publish_cache(cache,s,trips,source,summary,Meter())
    loaded=read_cache(ref,tmp_path,Meter())
    assert loaded['admission'].source.payload()['source_months']==['2026-07']
    r=run_scenario(tmp_path/'runs','july',s,loaded['admission'])
    assert json.loads(Path(r['manifest']['path']).read_text())['data_scope']=='SOURCE_MONTH_SUBSET_V1'
    bad=replace(trips[0],provenance={**dict(trips[0].provenance),'source_month':'2026-08'})
    with pytest.raises(ValueError,match='source scope'):publish_cache(tmp_path,s,[bad],source,summary,Meter())


def pin(path):
    return dict(path=str(path.resolve()),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())


class ReaderGuard:
    def __init__(self,path,producer,ref):
        self.path=path;self.auth=dict(input_root=str(producer),bundle=ref,bundle_members=['test_one.parquet']);self.budget={};self.reads=[];self.counts={}
    def authenticate(self,ref,root):
        p=Path(ref['path']);assert p.resolve().is_relative_to(root.resolve());assert hashlib.sha256(p.read_bytes()).hexdigest()==ref['sha256']
        self.reads.append(p.name);return p
    def reserve(self,key,n):self.counts[key]=self.counts.get(key,0)+n


def forecast_bundle(tmp_path,prediction_status=False):
    producer=tmp_path/'producer';producer.mkdir();consumer=tmp_path/'consumer';consumer.mkdir()
    authorization=producer/'authorization.json';authorization.write_text('{}');ah=pin(authorization)['sha256']
    origin=datetime(2026,7,15,4,tzinfo=timezone.utc)
    data=dict(source_station_id=['A'],direction=['arrivals'],origin_utc=[origin],lead=[1],point=[2.],label=[999.])
    data['prediction_status' if prediction_status else 'status']=['AVAILABLE']
    table=pa.table(data)
    outputs={}
    for name in ['test_one.parquet','test_two.parquet']:
        p=producer/name;pq.write_table(table,p);outputs[name]=pin(p)
    lineage=dict(status='SCIENTIFIC_CHECKS_PASS_PENDING_READER',models={'arrivals':{'sha256':'a'*64}},
        stage2={'sha256':'b'*64},collection={'sha256':'c'*64},cohort='d'*64,feature_contract_hash='e'*64)
    version=producer/'accepted';version.mkdir();proof=dict(status='PASS_HASHED_OUTPUTS',input_key='key',outputs=outputs)
    (version/'verification.json').write_text(json.dumps(proof));state=dict(input_key='key',outputs=outputs,lineage=lineage,
        authorization_sha256=ah,verification=pin(version/'verification.json'))
    (version/'manifest.json').write_text(json.dumps(state));ref=pin(version/'manifest.json')
    p=producer/'scientific.json';p.write_text(json.dumps(dict(status='PASS_RESEARCH_SCOPE',accepted=ref)))
    (producer/'budget.json').write_text(json.dumps(dict(accepted_versions={'accepted':ref},authorization_sha256=ah,scientific_acceptance=pin(p))))
    return producer,ReaderGuard(consumer,producer,ref),ref


def test_selected_planning_reader_never_authenticates_or_decodes_other_days(tmp_path):
    producer,guard,ref=forecast_bundle(tmp_path)
    (producer/'test_two.parquet').write_text('unselected must not be opened')
    rows=list(read_accepted_trajectories(guard,ref,producer_root=producer,members=['test_one.parquet'],
        columns=['source_station_id','direction','origin_utc','lead','point']))
    assert sum(len(x) for x in rows)==1 and 'label' not in rows[0]
    assert 'test_two.parquet' not in guard.reads and guard.counts['forecast_rows']==1
    assert guard.counts['forecast_bytes']>0
    with pytest.raises(ValueError):read_bundle(guard,ref,producer_root=producer)


@pytest.mark.parametrize('mode',['unapproved_member','future_label','no_columns'])
def test_selected_reader_fails_closed(tmp_path,mode):
    producer,guard,ref=forecast_bundle(tmp_path)
    member='test_two.parquet' if mode=='unapproved_member' else 'test_one.parquet'
    columns=None if mode=='no_columns' else ['source_station_id','direction','origin_utc','label' if mode=='future_label' else 'point']
    with pytest.raises(ValueError):list(read_accepted_trajectories(guard,ref,producer_root=producer,members=[member],columns=columns))


def test_native_prediction_status_is_normalized_and_missing_columns_refuse_before_rows(tmp_path):
    producer,guard,ref=forecast_bundle(tmp_path,prediction_status=True)
    columns=['source_station_id','direction','origin_utc','point','status']
    rows=list(read_accepted_trajectories(guard,ref,producer_root=producer,members=['test_one.parquet'],columns=columns))
    assert rows[0]['status'].tolist()==['AVAILABLE'] and 'prediction_status' not in rows[0]
    guard.counts.clear()
    with pytest.raises(ValueError,match='schema'):
        list(read_accepted_trajectories(guard,ref,producer_root=producer,members=['test_one.parquet'],columns=columns+['lower']))
    assert guard.counts.get('forecast_rows',0)==0


def test_forecast_rows_are_reserved_before_native_decode(tmp_path,monkeypatch):
    from contextlib import contextmanager
    from types import SimpleNamespace
    producer,guard,ref=forecast_bundle(tmp_path)
    original=pq.ParquetFile
    @contextmanager
    def no_decode(path):
        with original(path) as native:
            yield SimpleNamespace(schema_arrow=native.schema_arrow,metadata=native.metadata,
                iter_batches=lambda **kw:pytest.fail('native decode preceded durable row reservation'))
    monkeypatch.setattr(pq,'ParquetFile',no_decode)
    def reserve(name,n):
        if name=='forecast_rows':raise RuntimeError('fixture row cap')
    guard.reserve=reserve
    with pytest.raises(RuntimeError,match='row cap'):
        list(read_accepted_trajectories(guard,ref,producer_root=producer,members=['test_one.parquet'],
            columns=['source_station_id','direction','origin_utc','point']))

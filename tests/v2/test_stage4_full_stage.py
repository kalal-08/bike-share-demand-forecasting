from datetime import timedelta
import json

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _pin
from src.v2.forecasting.artifacts import publish
from test_forecast_origin import fixture
from test_folds import O
from test_stage3_artifacts import authorization,contract
from test_stage4_consumer import setup_collection


def test_full_controller_reaches_candidate_through_frozen_holdout_gates(tmp_path):
    from src.v2.modeling.full_stage import run_full
    producer,consumer,auth=setup_collection(tmp_path);pin=lambda p:_pin(p,lambda:None)
    part=producer/'part_0001';g=authorization(part)
    with fixture() as db:
        for table in ('features','leads'):
            cols=['origin_utc']+(['max_feature_bucket_end'] if table=='features' else ['target_start','target_end'])
            db.execute('UPDATE '+table+' SET '+','.join(c+'='+c+'+INTERVAL 1 DAY' for c in cols))
        ref=publish(db,part,'accepted',contract(),g)
    cp=producer/'accepted_collection.json';collection=json.loads(cp.read_text());collection['members']['part_0001']={'output':ref};save_json(cp,collection)
    stage2=tmp_path/'stage2'/'accepted';stage2.mkdir(parents=True)
    with fixture() as db:
        count=db.execute('SELECT count(*) FROM panel').fetchone()[0]
        db.execute('COPY panel TO ? (FORMAT PARQUET)',[str(stage2/'panel.parquet')])
    save_json(stage2/'cohort.json',dict(cohort_hash='b'*64,source_station_ids=['A','B']))
    save_json(stage2/'ledger.json',{})
    save_json(stage2/'manifest.json',dict(rows=count,target='SOURCE_SNAPSHOT_RECORDED_IDS_V1',lineage=dict(data_scope='SYNTHETIC_FIXTURE_ONLY',quality_ledger=pin(stage2/'ledger.json')),outputs={'station_hours.parquet':pin(stage2/'panel.parquet'),'training_cohort.json':pin(stage2/'cohort.json')}))
    # Two calibration days leave enough mature h24 labels without weakening support gates.
    start=O;val=O+timedelta(days=1);cal=O+timedelta(days=2);test=O+timedelta(days=4);end=O+timedelta(days=5)
    blocks=[dict(role=role,start=a.isoformat(),end=b.isoformat()) for role,a,b in [('train',start,val),('validation',val,val+timedelta(hours=1)),('calibration',cal,test),('test',test,end)]]
    auth.update(purpose='STAGE4_FULL_CONDITIONAL',collection=pin(cp),members=['part_0000','part_0001'],stations=['A','B'],cohort='b'*64,stage2_manifest=pin(stage2/'manifest.json'),evaluation=dict(blocks=blocks,folds=[dict(name='v1',fit_cutoff=val.isoformat(),start=val.isoformat(),end=(val+timedelta(hours=1)).isoformat())]),policy=dict(training_cap=20,replacement_fits=0,prediction_headroom=0,max_iter=2,max_leaf_nodes=3,seed=42,tie_priority=['utc_day','utc_week','persistence','recent_average','point'],calibration_support=dict(min_pairs=4,min_origins=4,min_days=1,min_ids=1)))
    auth['limits'].update(model_fits=4,training_rows=80,prediction_rows=7008)
    save_json(consumer/'authorization.json',auth)
    result=run_full(consumer)
    assert result['status']=='COMPLETE_CANDIDATE_PENDING_ACCEPTANCE'
    assert set(result['decisions'])=={'selection','predictor','calibration','test_intent'}
    assert result['counters']['prediction_rows']==7008

import numpy as np
import pandas as pd
import pytest

from src.v2.modeling.acceptance import metric_sums, finalize_sums, verify_test_projection
from src.v2.modeling.intervals import apply_intervals
from src.v2.modeling.pilot import BASELINES


def example():
    start=pd.Timestamp('2026-07-01T04:00Z');end=start+pd.Timedelta(hours=24)
    data=pd.DataFrame([dict(source_station_id='A',direction=d,origin_utc=o,lead=h,
        target_start=o+pd.Timedelta(hours=h-1),target_end=o+pd.Timedelta(hours=h),
        max_feature_bucket_end=o,feature_eligible=True,label=2.,label_status='AVAILABLE',
        **{b:0. for b in BASELINES})
        for d in ('arrivals','departures') for o in pd.date_range(start,end,freq='h',inclusive='left')
        for h in range(1,25)])
    data.loc[data.target_end>end,['label','label_status']]=[np.nan,'WITHHELD_WINDOW']
    prediction=data.copy();prediction['point']=1.;prediction['selected_predictor']='point'
    prediction['fit_cutoff_utc']=start;prediction['prediction_status']='AVAILABLE'
    prediction['trajectory_status']='COMPLETE'
    cal=dict(status='AVAILABLE',groups={f'{d}_{h}':dict(status='AVAILABLE',radius=1.,n=1000)
        for d in ('arrivals','departures') for h in range(1,25)})
    return data,prediction,apply_intervals(prediction,cal),start,end,cal


def test_projection_reconciles_exactly_and_preserves_boundary_exclusions():
    source,predicted,output,start,end,cal=example()
    proof=verify_test_projection(source,predicted,output,start,end,end,['A'],cal,start,
        {'arrivals':'point','departures':'point'})
    assert proof['scheduled']==1152
    assert proof['available_labels']==600
    assert proof['withheld_boundary_labels']==552
    assert proof['complete_trajectories']==48
    bad=output.copy();bad.loc[0,'utc_week']=3
    with pytest.raises(AssertionError):
        verify_test_projection(source,predicted,bad,start,end,end,['A'],cal,start,
            {'arrivals':'point','departures':'point'})


@pytest.mark.parametrize('problem',['duplicate','feature_leak','interval','missing_lead'])
def test_reject_invalid_trajectory_or_interval(problem):
    source,predicted,output,start,end,cal=example()
    if problem=='duplicate':output=pd.concat([output,output.iloc[:1]])
    elif problem=='feature_leak':
        for frame in (source,predicted,output):frame.loc[0,'max_feature_bucket_end']+=pd.Timedelta(hours=1)
    elif problem=='interval':output.loc[0,'lower']=1.5
    else:output=output.iloc[1:]
    with pytest.raises((ValueError,AssertionError)):
        verify_test_projection(source,predicted,output,start,end,end,['A'],cal,start,
            {'arrivals':'point','departures':'point'})


def test_metrics_pool_sums_and_compare_only_common_rows():
    _,_,output,*_=example()
    output.loc[0,'utc_day']=np.nan
    sums=metric_sums(output,{'A':'HIGH'})
    metrics=finalize_sums(sums)
    group=metrics.loc[(metrics.dimension=='all')&(metrics.direction=='arrivals')&(metrics.lead==1)]
    assert group.n.eq(23).all()
    assert group.scheduled.eq(24).all()
    point=group.loc[group.predictor=='point'].iloc[0]
    assert point.mae==1 and point.rmse==1 and point.wape_percent==50
    assert point.bias==-1 and point.interval_n==24 and point.coverage==1 and point.mean_width==2
    zero=output.copy();zero['label']=0
    assert finalize_sums(metric_sums(zero,{'A':'HIGH'})).wape_percent.isna().all()


def test_normal_reader_attaches_pinned_row_lineage_without_source_processing(tmp_path):
    from src.v2.modeling.artifacts import publish_bundle
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.final_acceptance import read_accepted_trajectories
    from test_stage4_consumer import setup_collection
    _,root,_=setup_collection(tmp_path)
    guard=ConsumerGuard(root)
    _,_,output,*_=example();path=root/'test.parquet';output.to_parquet(path,index=False)
    ref=publish_bundle(guard,'test_acceptance',{'test_example.parquet':path},
        dict(status='SCIENTIFIC_CHECKS_PASS_PENDING_READER',models={d:dict(sha256=d) for d in ('arrivals','departures')},
             stage2=dict(sha256='data'),collection=dict(sha256='collection'),cohort='cohort',feature_contract_hash='features'))
    from scripts.stage0_snapshot import save_json
    save_json(root/'scientific_acceptance.json',dict(status='PASS_RESEARCH_SCOPE',accepted=ref))
    guard.budget['scientific_acceptance']=guard.pin(root/'scientific_acceptance.json')
    save_json(guard.budget_path,guard.budget)
    before=dict(guard.budget['counters'])
    reader=read_accepted_trajectories(guard,ref,batch_size=24)
    batch=next(reader);reader.close()
    assert len(batch)==24 and batch.model_hash.eq('arrivals').all()
    assert batch.data_hash.eq('data').all() and batch.feature_contract_hash.eq('features').all()
    assert batch.forecast_origin_utc.equals(batch.origin_utc)
    assert guard.budget['counters'].get('input_rows',0)==before.get('input_rows',0)
    (tmp_path/'reader').mkdir()
    _,consumer_root,auth=setup_collection(tmp_path/'reader')
    auth.update(input_root=str(root),bundle=ref)
    save_json(consumer_root/'authorization.json',auth)
    consumer=ConsumerGuard(consumer_root)
    reader=read_accepted_trajectories(consumer,ref,batch_size=24,producer_root=root)
    assert next(reader).data_hash.eq('data').all();reader.close()
    assert not consumer.budget['counters'].get('input_rows',0)
    guard.budget.pop('scientific_acceptance')
    with pytest.raises(ValueError,match='scientific acceptance required'):
        next(read_accepted_trajectories(guard,ref))


def test_synthetic_controller_candidate_reaches_scientific_acceptance(tmp_path,monkeypatch):
    import src.v2.modeling.full_stage as controller
    import test_stage4_full_stage as fixture
    from src.v2.modeling.consumer import ConsumerGuard
    from src.v2.modeling.final_acceptance import accept_completed
    original_save=fixture.save_json
    def save(path,value,*args,**kwargs):
        if path.name=='cohort.json':
            value={**value,'training_summary':{'A':[[1.,100],[1.,100]],'B':[[1.,10],[1.,10]]}}
        return original_save(path,value,*args,**kwargs)
    monkeypatch.setattr(fixture,'save_json',save)
    original_run=controller.run_full
    def run(root,**kwargs):
        candidate=original_run(root,**kwargs)
        guard=ConsumerGuard(root)
        receipt=accept_completed(guard)
        assert receipt['status']=='PASS_RESEARCH_SCOPE' and receipt['test_partitions']==1
        assert receipt['cache_source_reparse_rows']==0
        before=dict(guard.budget['counters'])
        assert accept_completed(guard)==receipt
        assert guard.budget['counters'].get('input_rows',0)==before.get('input_rows',0)
        assert guard.budget['counters'].get('model_fits',0)==before.get('model_fits',0)
        return candidate
    monkeypatch.setattr(controller,'run_full',run)
    fixture.test_full_controller_reaches_candidate_through_frozen_holdout_gates(tmp_path)


def test_acceptance_reports_are_not_rewritten_on_recovery(tmp_path):
    from src.v2.modeling.final_acceptance import _freeze_report
    path=tmp_path/'report.json';_freeze_report(path,{'charges':3})
    before=path.stat().st_mtime_ns
    _freeze_report(path,{'charges':3})
    assert path.stat().st_mtime_ns==before
    with pytest.raises(ValueError,match='immutable acceptance report differs'):
        _freeze_report(path,{'charges':2})
    assert path.read_text().find('3')>=0

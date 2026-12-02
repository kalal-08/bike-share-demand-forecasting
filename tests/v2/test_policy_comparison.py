from dataclasses import replace
from datetime import timedelta
import copy
import json

import pytest

from scripts.stage5_synthetic import examples
from src.v2.operations import compare
from src.v2.operations.events import admit_trips
from src.v2.operations.simulation import replay
from test_optimizer import inputs


def test_frozen_plans_are_cached_and_future_mutation_cannot_change_them(tmp_path,monkeypatch):
    p=inputs();ref=compare.freeze_plans(tmp_path/'plans',p)
    plans=compare.read_frozen(ref,tmp_path,p)
    case=examples()[0];future=case['trips']
    before=[r['plan_hash'] for r in plans['plans'].values()]
    results=compare.evaluate_frozen(p,plans,future,case['source'])
    altered=[replace(future[0],start_id='B',end_id='A'),*future[1:]]
    changed=compare.evaluate_frozen(p,plans,altered,case['source'])
    assert [r['plan_hash'] for r in plans['plans'].values()]==before
    assert results['offered_population_hash']!=changed['offered_population_hash']
    assert set(results['policies'])=={'NO_MOVE','HEURISTIC','OPTIMIZED'}
    assert all(r['validation']['conservation_violations']==0 for r in results['policies'].values())
    baseline=replay(p.scenario,admit_trips(p.scenario,future,case['source']))
    assert results['policies']['NO_MOVE']['result']['summary']==baseline['summary']
    assert all(len(r['inventory_timeline'])==25*2 for r in results['policies'].values())
    monkeypatch.setattr(compare,'solve',lambda *a,**k:pytest.fail('cache refit'))
    assert compare.freeze_plans(tmp_path/'plans',p)==ref
    with pytest.raises(ValueError,match='immutable'):compare.freeze_plans(tmp_path/'plans',inputs(budget=1))


def test_interrupted_plan_publication_reuses_completed_native_result(tmp_path,monkeypatch):
    p=inputs();original=compare._write_once
    def stop(path,value,*a,**kw):
        if path.name=='HEURISTIC.json':raise OSError('fixture interruption')
        return original(path,value,*a,**kw)
    monkeypatch.setattr(compare,'_write_once',stop)
    with pytest.raises(OSError):compare.freeze_plans(tmp_path/'plans',p)
    assert (tmp_path/'plans/NO_MOVE.json').exists() and not (tmp_path/'plans/manifest.json').exists()
    monkeypatch.setattr(compare,'_write_once',original)
    monkeypatch.setattr(compare,'no_move',lambda *a:pytest.fail('completed no-move solve repeated'))
    ref=compare.freeze_plans(tmp_path/'plans',p,resume=True)
    assert len(compare.read_frozen(ref,tmp_path,p)['plans'])==3


def trajectory_rows(p):
    s=p.scenario;out=[]
    for node in s.capacities:
        for direction,values in [('departures',p.departures[node]),('arrivals',p.arrivals[node])]:
            for h,value in enumerate(values,1):
                out.append(dict(source_station_id=node,direction=direction,origin_utc=s.origin,lead=h,
                    target_start=s.origin+timedelta(hours=h-1),target_end=s.origin+timedelta(hours=h),point=value,status='AVAILABLE',
                    fit_cutoff_utc=s.origin-timedelta(days=30),feature_eligible=True,max_feature_bucket_end=s.origin,
                    lower=max(0,value-1),upper=value+1,calibration_n=1000,nominal_coverage=.8))
    return out


def test_complete_origin_safe_forecasts_and_interval_admission():
    p=inputs();rows=trajectory_rows(p);available=p.scenario.origin-timedelta(days=1)
    parsed=compare.planning_from_rows(p.scenario,p.policy,rows,p.forecast_hash,
        model_available_at=available,calibration_available_at=available)
    assert parsed.planning_hash==p.planning_hash
    cases=[rows[:-1],rows+[rows[0]], [{**r,'label':999} for r in rows],
        [{**r,'target_start':r['target_start']+timedelta(hours=1)} for r in rows],
        [{**r,'lower':None} for r in rows], [{**r,'fit_cutoff_utc':p.scenario.end} for r in rows]]
    for invalid in cases:
        with pytest.raises(ValueError):compare.planning_from_rows(p.scenario,p.policy,invalid,p.forecast_hash,
            model_available_at=available,calibration_available_at=available)
    with pytest.raises(ValueError):compare.planning_from_rows(p.scenario,p.policy,rows,p.forecast_hash,
        model_available_at=available,calibration_available_at=p.scenario.end)


def test_policy_names_cannot_be_swapped_to_change_baseline(tmp_path):
    p=inputs();ref=compare.freeze_plans(tmp_path/'plans',p);frozen=compare.read_frozen(ref,tmp_path,p)
    wrong=copy.deepcopy(frozen);wrong['plans']['NO_MOVE'],wrong['plans']['HEURISTIC']=wrong['plans']['HEURISTIC'],wrong['plans']['NO_MOVE']
    with pytest.raises(ValueError,match='policy'):compare.evaluate_frozen(p,wrong,examples()[0]['trips'],examples()[0]['source'])


def test_abrupt_writer_exit_recovery_preserves_completed_plans(tmp_path,monkeypatch):
    import subprocess,sys
    p=inputs();work=tmp_path/'plans';compare.freeze_plans(work,p)
    (work/'manifest.json').rename(work/'manifest_before_exit.json')
    program="""
import os,json,psutil
from pathlib import Path
work=Path(__import__('sys').argv[1]);key=json.loads((work/'descriptor.json').read_text())['input_key']
(work/'writer.lock').write_text(json.dumps(dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=key)))
os._exit(86)
"""
    assert subprocess.run([sys.executable,'-B','-c',program,str(work)],timeout=10).returncode==86
    with pytest.raises(FileExistsError):compare.freeze_plans(work,p,resume=True)
    compare.recover_planner_lock(work,p)
    for name in ('no_move','heuristic','solve'):monkeypatch.setattr(compare,name,lambda *a:pytest.fail('completed native solve repeated'))
    ref=compare.freeze_plans(work,p,resume=True)
    assert compare.read_frozen(ref,tmp_path,p)['planning_hash']==p.planning_hash


def test_unknown_and_live_planner_leases_are_preserved(tmp_path):
    import os,psutil
    p=inputs();work=tmp_path/'plans';compare.freeze_plans(work,p)
    key=json.loads((work/'descriptor.json').read_text())['input_key'];lease=work/'writer.lock'
    for input_key,word in [(key,'live'),('unknown','unknown')]:
        lease.write_text(json.dumps(dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=input_key)))
        with pytest.raises(ValueError,match=word):compare.recover_planner_lock(work,p)
        assert lease.exists()

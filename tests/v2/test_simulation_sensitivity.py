from dataclasses import replace
from pathlib import Path
import json

import pytest

from scripts.stage5_synthetic import examples
from src.v2.operations.events import admit_trips
from src.v2.operations.artifacts import run_scenario
from src.v2.operations.sensitivity import cases, run_cases, read_scenarios


class Meter:
    def __init__(self):self.counts={}
    def reserve(self,name,n):self.counts[name]=self.counts.get(name,0)+n
    def check(self):pass
    def authenticate(self,ref,root):
        import hashlib
        p=Path(ref['path']);assert p.resolve().is_relative_to(root.resolve())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==ref['sha256'];return p


def base_inputs(tmp_path):
    c=examples()[0];base=replace(c['scenario'],scenario_id='february_no_move_v1',capacities={'A':20,'B':20},initial_stock={'A':10,'B':10})
    a=admit_trips(base,c['trips'],c['source']);baseline=run_scenario(tmp_path/'pilot','no_move_v1',base,a)
    return dict(scenario=base,trips=c['trips'],admission=a),baseline['manifest']


def test_frozen_twelve_cases_round_down_and_reuse_pilot(tmp_path,monkeypatch):
    from src.v2.operations import sensitivity
    loaded,baseline=base_inputs(tmp_path);planned=cases(loaded['scenario'])
    assert len(planned)==12 and len({x['scenario'].planning_hash for x in planned})==12
    assert sum(x['reuse_pilot'] for x in planned)==1
    assert planned[0]['scenario'].initial_stock=={'A':2,'B':2}
    calls=[];original=sensitivity.run_scenario
    def counted(*args,**kwargs):calls.append(args[1]);return original(*args,**kwargs)
    monkeypatch.setattr(sensitivity,'run_scenario',counted)
    ref=run_cases(tmp_path/'cases',loaded,baseline,Meter())
    assert len(calls)==11
    monkeypatch.setattr(sensitivity,'run_scenario',lambda *a,**k:pytest.fail('reader reran a scenario'))
    outputs=read_scenarios(ref,tmp_path,Meter())
    assert len(outputs)==12 and all(x['validation']['conservation_violations']==0 for x in outputs)


def test_scope_and_dispositions_cannot_change_across_cases(tmp_path):
    loaded,baseline=base_inputs(tmp_path)
    loaded['trips']=[]
    with pytest.raises(ValueError,match='population'):run_cases(tmp_path/'cases',loaded,baseline,Meter())


def test_slice_clock_uses_declared_900_seconds(tmp_path):
    from scripts.stage5_pilot import PilotMeter
    import hashlib,time
    p=tmp_path/'authorization.json';p.write_text(json.dumps(dict(activated_epoch=time.time()-901,max_seconds=900,
        physical={'cumulative_stage5_disk':4*1024**3},limits={})))
    (tmp_path/'budget.json').write_text(json.dumps(dict(authorization_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),reservations={})))
    with pytest.raises(RuntimeError,match='clock'):PilotMeter(tmp_path).check()

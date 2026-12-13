"""Predeclared cached replay cases; this module has no source reader or identity lookup."""

from dataclasses import replace
import json
from pathlib import Path

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _safe
from src.v2.operations.artifacts import run_scenario, read_result, pin
from src.v2.operations.events import admit_trips


def cases(base):
    result=[]
    for capacity in (10,20):
        for fraction in (25,50,75):
            for tie in ('RETURNS_FIRST','DEPARTURES_FIRST'):
                name=f'k{capacity}_p{fraction}_{tie.lower()}'
                reuse=capacity==20 and fraction==50 and tie=='RETURNS_FIRST'
                scenario=base if reuse else replace(base,scenario_id=name,
                    capacities={n:capacity for n in base.capacities},
                    initial_stock={n:capacity*fraction//100 for n in base.capacities},tie_order=tie)
                result.append(dict(name=name,capacity=capacity,stock_percent=fraction,tie_order=tie,
                    reuse_pilot=reuse,scenario=scenario))
    return result


def run_cases(work,loaded,pilot_ref,meter):
    work=Path(work);work.mkdir(parents=True,exist_ok=True);base=loaded['scenario'];baseline=loaded['admission']
    planned=cases(base);frozen=[{**{k:v for k,v in c.items() if k!='scenario'},'scenario':c['scenario'].payload()} for c in planned]
    frozen_path=work/'frozen_cases.json'
    if frozen_path.exists():
        if json.loads(frozen_path.read_text(encoding='utf-8'))!=frozen:raise ValueError('frozen cases differ')
    else:save_json(frozen_path,frozen)
    results=[];events={e.event_id for e in baseline.events}
    for case in planned:
        meter.check();scenario=case['scenario'];meter.reserve('derived_rows',len(loaded['trips'])+3*len(baseline.events))
        admission=admit_trips(scenario,loaded['trips'],baseline.source)
        if (admission.report!=baseline.report or {e.event_id for e in admission.events}!=events
                or len(admission.events)!=len(baseline.events)):
            raise ValueError('paired population or exclusions differ')
        if case['reuse_pilot']:
            path=meter.authenticate(pilot_ref,work.parent)
            result=read_result(path.parent,check=meter.check,meter=meter)
            if result['result']['planning_hash']!=scenario.planning_hash or result['result']['replay_hash']!=admission.replay_hash:
                raise ValueError('pilot input identity differs')
        else:
            meter.reserve('outcome_rows',len(admission.events))
            result=run_scenario(work/'runs',case['name'],scenario,admission,check=meter.check,meter=meter)
        if result['validation']['conservation_violations'] or result['validation']['capacity_violations']:
            raise ValueError('SIMULATION_INVALID')
        row={k:v for k,v in case.items() if k!='scenario'}
        row.update(planning_hash=scenario.planning_hash,replay_hash=admission.replay_hash,
            accepted_manifest=result['manifest'],outcomes=result['result']['summary'])
        save_json(work/(case['name']+'_receipt.json'),row);results.append(row)
    manifest=dict(status='ACCEPTED_STAGE5_SENSITIVITY_RESEARCH_SCOPE',cases=results,
        scope='FEBRUARY_SOURCE_ONLY',case_count=12,new_replays=11,reused_pilot=1,
        population=baseline.report,source=baseline.source.payload(),seed=base.seed,
        origin=base.origin.isoformat(),end=base.end.isoformat(),nodes=list(base.capacities),
        rounding='floor(capacity * stock_percent / 100)',inventory='SYNTHETIC',calendar_coverage='NOT_VERIFIED')
    path=work/'manifest.json'
    if path.exists():raise ValueError('collection already published; use normal reader')
    save_json(path,manifest);meter.reserve('authentication_bytes',path.stat().st_size)
    return pin(path,meter.check)


def read_scenarios(ref,root,meter):
    path=meter.authenticate(ref,root);manifest=json.loads(path.read_text(encoding='utf-8'))
    if (manifest.get('status')!='ACCEPTED_STAGE5_SENSITIVITY_RESEARCH_SCOPE' or len(manifest['cases'])!=12
            or len({c['planning_hash'] for c in manifest['cases']})!=12
            or sum(c['reuse_pilot'] for c in manifest['cases'])!=1):raise ValueError('sensitivity collection differs')
    results=[]
    for case in manifest['cases']:
        target=meter.authenticate(case['accepted_manifest'],root)
        output=read_result(target.parent,check=meter.check,meter=meter)
        if output['result']['planning_hash']!=case['planning_hash'] or output['result']['replay_hash']!=case['replay_hash']:
            raise ValueError('case lineage differs')
        results.append(output)
    return results

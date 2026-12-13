"""Approved 17-case expansion: two source scans, pinned caches and finite analytical views."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime,timedelta,timezone
import hashlib
import json
import math
import os
from pathlib import Path
from types import SimpleNamespace
import time

import pandas as pd
import psutil
from ortools.sat.python import cp_model

from scripts.stage0_snapshot import save_json
from scripts.stage5_pilot import PilotMeter,FINAL_SHA,COHORT_SHA
from scripts.stage6_july import load,pinned
from src.v2.contracts.scenario import Scenario,ReplaySource
from src.v2.contracts.optimization import OptimizationPolicy
from src.v2.data.collections import _lookup
from src.v2.data.station_hour import contract_hash
from src.v2.modeling.final_acceptance import read_accepted_trajectories
from src.v2.operations.artifacts import pin
from src.v2.operations.compare import planning_from_rows,freeze_plans,read_frozen,evaluate_frozen
from src.v2.operations.extraction import extract_once,classify_trips,publish_cache,read_cache,save_scoped_rows,load_scoped_rows,reported_coordinates
from src.v2.operations.catalog import node_metrics,read_selection

NODES=['6140.05','5788.13','6233.04']
FIELDS=['source_station_id','direction','origin_utc','lead','target_start','target_end','point','status',
    'fit_cutoff_utc','feature_eligible','max_feature_bucket_end','lower','upper','calibration_n','nominal_coverage']
TIMES=['origin_utc','target_start','target_end','fit_cutoff_utc','max_feature_bucket_end','forecast_origin_utc']


def planning_rows(path):
    rows=load(path)
    for row in rows:
        for field in TIMES:
            if field in row:row[field]=datetime.fromisoformat(row[field])
    return rows


def scenario(month,stock,budget):
    origin=datetime(2026,month,15,4,tzinfo=timezone.utc)
    name=f'{origin:%Y%m%d}_stock{stock}_budget{budget}'
    return Scenario(name,origin,origin+timedelta(hours=24),{n:20 for n in NODES},{n:stock for n in NODES},42)


def policy(budget):
    return OptimizationPolicy(budget,tuple((i,j,1) for i in NODES for j in NODES if i!=j),'SYNTHETIC_EDGE_COST',100,100,1,42,5)


def case_views(inputs,frozen,comparison,forecast,geometry):
    support={n:0 for n in NODES};policies={}
    for row in comparison['policies']['NO_MOVE']['result']['ledger']:support[row['node']]+=1
    for name,value in comparison['policies'].items():
        summary=value['result']['summary'];metrics=node_metrics(NODES,value['result']['ledger'])
        for key in ('offered_events','accepted_departures','rejected_departures','successful_returns','full_dock_returns','suppressed_returns'):
            if sum(m[key] for m in metrics.values())!=summary[key]:raise ValueError('node/scenario reconciliation '+key)
        paired={}
        for baseline in ('NO_MOVE','HEURISTIC'):
            other=comparison['policies'][baseline]['result']['summary']
            paired[baseline]={key:summary[key]-other[key] for key in ('rejected_departures','full_dock_returns','accepted_departures','successful_returns')}
        policies[name]=dict(plan=frozen['plans'][name],summary=summary,node_metrics=metrics,
            inventory_timeline=value['inventory_timeline'],validation=value['validation'],paired_deltas=paired,
            offered_population_hash=comparison['offered_population_hash'],evaluation_hash=value['evaluation_hash'])
    return dict(scenario=inputs.scenario.payload(),planning_hash=inputs.planning_hash,forecast_hash=inputs.forecast_hash,
        forecast=forecast,source_scope=comparison['source_scope'],admission=comparison['admission'],geometry=geometry,
        node_support={n:dict(offered_events=support[n],zero_offered_events=support[n]==0,
            geographic_position_available=geometry[n]['latitude'] is not None) for n in NODES},policies=policies,
        inventory='SYNTHETIC',transfer_abstraction='INSTANTANEOUS_NOT_TRUCK_ROUTING',rights='NOT_VERIFIED')


def run(repo,work,meter):
    old=work.parent/'batch2_july_v1';root1=repo/'data/v2/stage1';root4=Path(meter.auth['input_root'])
    # The immutable closure pins the proof; unchanged file identity is required for reuse.
    closure=load(repo/'artifacts/v2/stage6/batch2_closure.json')
    proof_ref=closure['authentication_proof'];proof=load(meter.authenticate(proof_ref,old))
    reused={}
    for name,entry in proof['entries'].items():
        stat=Path(name).stat()
        if entry[1]!=[stat.st_size,stat.st_mtime_ns,stat.st_ino]:raise ValueError('prior authentication continuity differs: '+name)
        reused[name]=entry
    meter.authenticated.update(reused)
    save_json(work/'reused_authentication_anchor.json',dict(proof=proof_ref,entries=reused,status='PINNED_UNCHANGED_FILE_IDENTITY'))
    manifests=[];ref=dict(path=str(root1/'batch3_202609_recovery1/accepted/manifest.json'),sha256=FINAL_SHA)
    with meter.phase('pinned_collection_and_forecast_inputs'):
        while ref:
            if len(manifests)>=24:raise ValueError('identity chain exceeds fixed membership')
            path=meter.authenticate(ref,root1);m=load(path);anchor=load(path.parent.parent/'accounting.json')
            if anchor['status']!='COMPLETE' or anchor['accepted_manifest_sha256']!=ref['sha256']:raise ValueError('unaccepted source generation')
            meter.authenticate(m['identity'],root1);manifests.append(m);ref=m.get('parent')
        if len(manifests)!=24 or len({m['source_month'] for m in manifests})!=24:raise ValueError('identity month coverage differs')
        bundle_ref={**meter.auth['bundle'],'bytes':Path(meter.auth['bundle']['path']).stat().st_size}
        bundle=load(meter.authenticate(bundle_ref,root4));lineage=bundle['lineage']
        if lineage['cohort']!=COHORT_SHA or lineage['target']!='SOURCE_SNAPSHOT_RECORDED_IDS_V1':raise ValueError('target/cohort differs')
        predictor=load(meter.authenticate(lineage['decisions']['predictor'],root4))
        cal=load(meter.authenticate(lineage['decisions']['calibration'],root4))
        summary=load(meter.authenticate(cal['payload']['calibration'],root4))
        if summary['status']!='AVAILABLE' or len(summary['groups'])!=48:raise ValueError('calibration unavailable')
        forecasts={7:planning_rows(old/'selected_planning_rows.json')}
        july_projection=load(meter.authenticate(pin(old/'forecast_projection_checkpoint.json'),old))
        meter.authenticate(july_projection['selected_rows'],old)
        forecast_hashes={7:july_projection['forecast_hash']}
        meter.reserve('cached_input_rows',144);meter.reserve('cached_input_bytes',(old/'selected_planning_rows.json').stat().st_size)
        consumer=SimpleNamespace(path=work,auth={**meter.auth,'bundle':bundle_ref},budget=meter.budget,
            authenticate=meter.authenticate,reserve=meter.reserve)
        for month in (8,9):
            member=f'test_2026{month:02d}15T04.parquet';origin=datetime(2026,month,15,4,tzinfo=timezone.utc);selected=[]
            for batch in read_accepted_trajectories(consumer,bundle_ref,producer_root=root4,members=[member],columns=FIELDS):
                chosen=batch.loc[batch.source_station_id.isin(NODES)&batch.origin_utc.eq(pd.Timestamp(origin))]
                for row in chosen.to_dict('records'):
                    if row['model_hash']!=predictor['payload']['models'][row['direction']]['sha256']:raise ValueError('model hash differs')
                    selected.append(row)
            forecasts[month]=selected
            forecast_hashes[month]=contract_hash(dict(bundle=bundle_ref['sha256'],member=bundle['outputs'][member],
                origin=origin.isoformat(),nodes=NODES,projection='PLANNING_COLUMNS_ONLY_V1'))
            save_scoped_rows(work/f'forecast_{month}.json',selected)
            save_json(work/f'forecast_{month}_checkpoint.json',dict(rows=pinned(work/f'forecast_{month}.json',meter),forecast_hash=forecast_hashes[month]))

    cases={}
    with meter.phase('freeze_all_remaining_plans_before_new_events'):
        native=cp_model.CpSolver.solve
        def charged(solver,*args,**kwargs):
            meter.reserve('solver_calls',1);meter.reserve('solver_milliseconds_reserved',math.ceil(solver.parameters.max_time_in_seconds*1000))
            return native(solver,*args,**kwargs)
        cp_model.CpSolver.solve=charged
        try:
            for month in (7,8,9):
                for stock in (6,10,14):
                    for budget in (5,10):
                        s=scenario(month,stock,budget)
                        if (month,stock,budget)==(7,10,5):
                            raw=load(old/'frozen_scenario.json');s=Scenario(raw['scenario_id'],datetime.fromisoformat(raw['origin']),datetime.fromisoformat(raw['end']),raw['capacities'],raw['initial_stock'],raw['seed'],raw['tie_order'])
                        inputs=planning_from_rows(s,policy(budget),forecasts[month],forecast_hashes[month],
                            model_available_at=datetime.fromisoformat(predictor['payload']['fit_cutoff']),
                            calibration_available_at=datetime.fromisoformat(summary['window'][1]))
                        folder=work/'cases'/s.scenario_id;folder.mkdir(parents=True)
                        plan_ref=load(old/'planning_checkpoint.json')['plans'] if (month,stock,budget)==(7,10,5) else freeze_plans(folder/'plans',inputs,check=meter.check)
                        frozen=read_frozen(plan_ref,work.parent,inputs,check=meter.check)
                        save_json(folder/'planning_checkpoint.json',dict(plans=plan_ref,planning_hash=inputs.planning_hash,
                            source_rows_at_freeze=meter.budget['reservations'].get('source_rows',0),reused_july=(month,stock,budget)==(7,10,5)))
                        cases[s.scenario_id]=(month,inputs,frozen,folder)
        finally:cp_model.CpSolver.solve=native

    caches={};geometry={}
    with meter.phase('two_projected_scans_and_scoped_identity'):
        july=load(meter.authenticate(closure['accepted_manifest'],old));jref=july['event_cache']
        meter.reserve('cached_input_bytes',sum(x['bytes'] for x in load(jref['path'])['outputs'].values()))
        caches[7]=read_cache(jref,old,meter);meter.reserve('cached_input_rows',len(caches[7]['trips']))
        geometry[7]=load(meter.authenticate(july['display_geometry'],old))
        for month,expected in ((8,5246236),(9,4982855)):
            meter.check();m=next(m for m in manifests if m['source_month']==f'2026-{month:02d}')
            if len(m['objects'])!=1:raise ValueError('unexpected source partition set')
            source_ref=m['objects'][0];meter.authenticate(source_ref,root1);folder=work/f'window_{month}';folder.mkdir()
            s=scenario(month,10,5)
            save_json(folder/'source_descriptor.json',dict(source=source_ref,expected_rows=expected,identity_generations=[m['identity'] for m in manifests],
                worst_case_output_reservation_bytes=256*1024**2,all_case_plans_frozen=True,geometry_for_planning=False))
            meter.reserve('extraction_attempts',1);save_json(folder/'source_intent.json',dict(status='STARTED',source=source_ref))
            rows,reconciliation=extract_once(source_ref['path'],s,meter,expected_rows=expected,source_month=f'2026-{month:02d}',with_geometry=True)
            save_scoped_rows(folder/'scoped_rows.json',rows);save_json(folder/'reconciliation.json',reconciliation)
            save_json(folder/'source_checkpoint.json',dict(status='COMPLETE',rows=pinned(folder/'scoped_rows.json',meter),summary=pinned(folder/'reconciliation.json',meter)))
            keys={r['ride_id_dedup_key'] for r in rows if r['ride_id_dedup_key'] is not None}
            meter.reserve('identity_keys',len(keys));meter.identity_returned=0;decisions=_lookup(manifests,keys,meter=meter)
            trips=classify_trips(rows,decisions);geometry[month]=reported_coordinates(rows,trips,s)
            save_json(folder/'geometry.json',geometry[month]);save_json(folder/'identity_decisions.json',
                {k:dict(content_sha256=bytes(v[0]).hex(),first_record=v[1],conflict=v[2],occurrences=v[3]) for k,v in decisions.items()})
            source=ReplaySource(FINAL_SHA,contract_hash([m['identity'] for m in manifests]),'SOURCE_MONTH_SUBSET_V1',(f'2026-{month:02d}',))
            cachefolder=folder/'event_cache';cachefolder.mkdir();cref=publish_cache(cachefolder,s,trips,source,reconciliation,meter)
            save_json(folder/'cache_checkpoint.json',dict(cache=cref,geometry=pinned(folder/'geometry.json',meter)))
            meter.reserve('cached_input_bytes',sum(x['bytes'] for x in load(cref['path'])['outputs'].values()))
            caches[month]=read_cache(cref,work,meter);meter.reserve('cached_input_rows',len(trips))
            if len(caches[month]['admission'].events)>40000:raise RuntimeError('offered event ceiling')

    refs={};summary_rows=[]
    with meter.phase('seventeen_cases_and_exact_views'):
        for case_id,(month,inputs,frozen,folder) in cases.items():
            cached=caches[month]
            source=ReplaySource(FINAL_SHA,contract_hash([m['identity'] for m in manifests]),'SOURCE_MONTH_SUBSET_V1',(f'2026-{month:02d}',))
            saved_refs={}
            def before(name,events):
                meter.reserve('replay_evaluations',1);meter.reserve('outcome_rows',events);meter.reserve('derived_rows',3*events+len(cached['trips'])+75)
                save_json(folder/(name+'_intent.json'),dict(status='STARTED',plans=frozen['manifest'],case=case_id))
            def checkpoint(name,value):
                save_json(folder/(name+'_evaluation.json'),value);saved_refs[name]=pinned(folder/(name+'_evaluation.json'),meter)
                save_json(folder/'evaluation_checkpoint.json',saved_refs)
            completed=None
            if case_id=='july15_k20_stock10_budget5':
                accepted=load(old/'accepted_manifest.json')
                completed={n:load(meter.authenticate(p,old)) for n,p in accepted['evaluations'].items()}
            comparison=evaluate_frozen(inputs,frozen,cached['trips'],source,completed=completed,before_replay=before,checkpoint=checkpoint)
            save_json(folder/'comparison.json',comparison)
            if not saved_refs:saved_refs=load(old/'accepted_manifest.json')['evaluations']
            before_counts=deepcopy(meter.budget['reservations'])
            checked={n:load(meter.authenticate(p,work.parent)) for n,p in saved_refs.items()}
            cache_result=evaluate_frozen(inputs,read_frozen(frozen['manifest'],work.parent,inputs,check=meter.check),cached['trips'],source,
                completed=checked,before_replay=lambda *args:(_ for _ in ()).throw(ValueError('cache attempted replay')))
            if contract_hash(cache_result)!=contract_hash(comparison):raise ValueError('cached exact comparison differs')
            for key in ('source_rows','solver_calls','replay_evaluations'):
                if meter.budget['reservations'].get(key,0)!=before_counts.get(key,0):raise ValueError('cache repeated processing')
            # Persist only planner fields; source labels never enter these trajectory views.
            forecast=[{k:(v.isoformat() if isinstance(v,datetime) else v) for k,v in row.items()} for row in forecasts[month]]
            view=case_views(inputs,frozen,comparison,forecast,geometry[month]);save_json(folder/'view.json',view)
            refs[case_id]=pinned(folder/'view.json',meter)
            for name,value in view['policies'].items():
                summary_rows.append(dict(case=case_id,policy=name,**value['summary'],moves=sum(t['bikes'] for t in value['plan']['transfers']),
                    native_status=value['plan']['native_status'],deltas=value['paired_deltas']))
            save_json(work/'case_checkpoints.json',dict(cases=refs,status='IN_PROGRESS'))

    with meter.phase('finite_catalog_acceptance'):
        if len(refs)!=18 or meter.budget['reservations'].get('replay_evaluations')!=51:raise ValueError('case/replay coverage differs')
        if meter.budget['reservations'].get('source_rows')!=10229091 or meter.budget['reservations'].get('solver_calls')!=51:raise ValueError('source/solver coverage differs')
        catalog=dict(status='FINITE_RESEARCH_CATALOG',cases=refs,nodes=NODES,origins=[f'2026-{m:02d}-15T04:00:00+00:00' for m in (7,8,9)],
            stocks=[6,10,14],budgets=[5,10],scope='THREE_FIXED_SOURCE_MONTH_WINDOWS_NOT_YEAR_ROUND',public_release_rights='NOT_VERIFIED')
        save_json(work/'scenario_catalog.json',catalog);save_json(work/'summary.json',summary_rows)
        candidate=dict(status='STAGE6_PASS_RESEARCH_SCOPE',catalog=pinned(work/'scenario_catalog.json',meter),summary=pinned(work/'summary.json',meter),
            prior_july=closure['accepted_manifest'],authorization=pinned(work/'authorization.json',meter),
            gates=dict(cases=18,policies=54,new_replays=51,new_source_scans=2,independent_transfer_and_replay='PASS',
                zero_reparse_cache='PASS',planning_before_new_evaluation='PASS'),stage7='NOT_STARTED',physical_operations='NOT_VERIFIED')
        save_json(work/'candidate_manifest.json',candidate);candidate_ref=pinned(work/'candidate_manifest.json',meter)
        a=read_selection(candidate_ref,work,'20260815_stock6_budget5','NO_MOVE',check=meter.check)
        b=read_selection(candidate_ref,work,'20260815_stock14_budget5','NO_MOVE',check=meter.check)
        if a['scenario']['initial_stock']==b['scenario']['initial_stock']:raise ValueError('distinct selection demonstration failed')
        save_json(work/'normal_reader_evidence.json',dict(status='PASS',selections=[a['scenario']['scenario_id'],b['scenario']['scenario_id']],
            first_initial_stock=a['scenario']['initial_stock'],second_initial_stock=b['scenario']['initial_stock'],new_source_rows=0,new_solves=0,new_replays=0))
        meter.assert_unchanged();save_json(work/'accepted_manifest.json',candidate)
    return candidate


def main():
    repo=Path(__file__).resolve().parents[1];work=repo/'data/v2/stage6/batch3_grid_v1'
    if (work/'worker.json').exists():raise ValueError('existing worker requires explicit checkpoint recovery')
    meter=PilotMeter(work);meter.guard.max_disk=min(meter.guard.max_disk,1024**3)
    if psutil.virtual_memory().available<1024**3:raise RuntimeError('prelaunch RAM reserve')
    save_json(work/'worker.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),status='RUNNING'))
    files=[Path(__file__),repo/'src/v2/operations/catalog.py']
    snapshots={}
    for path in files:
        target=work/('executed_'+path.name);target.write_bytes(path.read_bytes());snapshots[str(path)]=pin(target)
    save_json(work/'executed_code.json',snapshots)
    try:
        meter.guard.start();run(repo,work,meter)
        previous=deepcopy(meter.budget);meter.budget.update(status='SCIENTIFIC_ACCEPTANCE_COMPLETE_PENDING_CLOSEOUT',
            elapsed_seconds=time.time()-meter.auth['activated_epoch'],resources=meter.guard.measurements());meter.persist(previous)
        save_json(work/'worker_completion.json',dict(status='COMPLETE',elapsed_seconds=meter.budget['elapsed_seconds']))
        print(json.dumps(dict(status=meter.budget['status'],reservations=meter.budget['reservations'],phases=meter.budget['phases']),indent=2))
    except BaseException as exc:
        previous=deepcopy(meter.budget);meter.budget.update(status='BLOCKED',error=str(exc),elapsed_seconds=time.time()-meter.auth['activated_epoch'],resources=meter.guard.measurements());meter.persist(previous)
        save_json(work/'worker_failure.json',dict(error=str(exc),type=type(exc).__name__));raise
    finally:meter.guard.stop()


if __name__=='__main__':main()

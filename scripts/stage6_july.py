"""One approved July case: forecast-only plans, one extraction and checkpointed paired replay."""
from copy import deepcopy
from datetime import datetime,timezone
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
from src.v2.contracts.scenario import Scenario,ReplaySource
from src.v2.contracts.optimization import OptimizationPolicy
from src.v2.data.collections import _lookup
from src.v2.data.station_hour import contract_hash
from src.v2.modeling.final_acceptance import read_accepted_trajectories
from src.v2.operations.artifacts import pin
from src.v2.operations.optimizer import status_info
from src.v2.operations.compare import planning_from_rows,freeze_plans,read_frozen,evaluate_frozen
from src.v2.operations.extraction import extract_once,classify_trips,publish_cache,read_cache,save_scoped_rows,reported_coordinates


def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def pinned(path,meter):
    meter.reserve('authentication_bytes',Path(path).stat().st_size);return pin(path,meter.check)


def run(repo,work,meter):
    # Small fixture/planner reference hashes use a conservative reservation, not device-I/O telemetry.
    meter.reserve('authentication_bytes',1024**2)
    origin=datetime(2026,7,15,4,tzinfo=timezone.utc);end=datetime(2026,7,16,4,tzinfo=timezone.utc)
    nodes=['6140.05','5788.13','6233.04']
    scenario=Scenario('july15_k20_stock10_budget5',origin,end,{n:20 for n in nodes},{n:10 for n in nodes},42)
    policy=OptimizationPolicy(5,tuple((i,j,1) for i in nodes for j in nodes if i!=j),'SYNTHETIC_EDGE_COST',100,100,1,42,5)
    save_json(work/'frozen_scenario.json',scenario.payload());save_json(work/'frozen_policy.json',policy.payload())
    root4=Path(meter.auth['input_root']);ref={**meter.auth['bundle'],'bytes':Path(meter.auth['bundle']['path']).stat().st_size}
    consumer_auth={**meter.auth,'bundle':ref}
    consumer=SimpleNamespace(path=work,auth=consumer_auth,budget=meter.budget,authenticate=meter.authenticate,reserve=meter.reserve)
    save_json(work/'consumer_binding.json',dict(bundle=ref,source_authorization_sha256=meter.budget['authorization_sha256'],
        note='Full pinned-reference byte field is normalized from metadata; original path/hash/grant unchanged.'))
    with meter.phase('selected_forecast_and_plan_freeze'):
        bundle=load(meter.authenticate(ref,root4));lineage=bundle['lineage']
        if lineage['cohort']!=COHORT_SHA or lineage['target']!='SOURCE_SNAPSHOT_RECORDED_IDS_V1':raise ValueError('forecast cohort/target differs')
        decisions=lineage['decisions']
        predictor=load(meter.authenticate(decisions['predictor'],root4))
        calibration=load(meter.authenticate(decisions['calibration'],root4))
        summary=load(meter.authenticate(calibration['payload']['calibration'],root4))
        if summary['status']!='AVAILABLE' or len(summary['groups'])!=48:raise ValueError('calibration unavailable')
        fields=['source_station_id','direction','origin_utc','lead','target_start','target_end','point','status',
            'fit_cutoff_utc','feature_eligible','max_feature_bucket_end','lower','upper','calibration_n','nominal_coverage']
        selected=[]
        for batch in read_accepted_trajectories(consumer,ref,producer_root=root4,members=meter.auth['bundle_members'],columns=fields):
            chosen=batch.loc[batch.source_station_id.isin(nodes)&batch.origin_utc.eq(pd.Timestamp(origin))]
            for row in chosen.to_dict('records'):
                if row['model_hash']!=predictor['payload']['models'][row['direction']]['sha256']:raise ValueError('model lineage differs')
                selected.append(row)
        forecast_hash=contract_hash(dict(bundle=ref['sha256'],member=bundle['outputs'][meter.auth['bundle_members'][0]],
            origin=origin.isoformat(),nodes=nodes,projection='PLANNING_COLUMNS_ONLY_V1'))
        save_scoped_rows(work/'selected_planning_rows.json',selected)
        save_json(work/'forecast_projection_checkpoint.json',dict(status='SELECTED_PROJECTION_DURABLE_BEFORE_ADMISSION',
            selected_rows=pinned(work/'selected_planning_rows.json',meter),forecast_hash=forecast_hash))
        inputs=planning_from_rows(scenario,policy,selected,forecast_hash,
            model_available_at=datetime.fromisoformat(predictor['payload']['fit_cutoff']),
            calibration_available_at=datetime.fromisoformat(summary['window'][1]))
        native=cp_model.CpSolver.solve
        def charged(solver,*args,**kwargs):
            meter.reserve('solver_calls',1);meter.reserve('solver_milliseconds_reserved',math.ceil(solver.parameters.max_time_in_seconds*1000))
            return native(solver,*args,**kwargs)
        cp_model.CpSolver.solve=charged
        try:plan_ref=freeze_plans(work/'plans',inputs,check=meter.check)
        finally:cp_model.CpSolver.solve=native
        frozen=read_frozen(plan_ref,work,inputs,check=meter.check)
        save_json(work/'planning_checkpoint.json',dict(status='FROZEN_BEFORE_EVALUATION',plans=plan_ref,
            planning_hash=inputs.planning_hash,source_rows_at_freeze=meter.budget['reservations'].get('source_rows',0),
            coordinate_use='DISPLAY_ONLY_AFTER_FREEZE'))

    with meter.phase('pinned_source_and_identity_authentication'):
        root=repo/'data/v2/stage1';ref1=dict(path=str(root/'batch3_202609_recovery1/accepted/manifest.json'),sha256=FINAL_SHA)
        manifests=[];seen=set()
        while ref1:
            path=meter.authenticate(ref1,root)
            if str(path) in seen or len(seen)>=24:raise ValueError('identity chain cycle/size')
            seen.add(str(path));manifest=load(path);anchor=load(path.parent.parent/'accounting.json')
            if anchor['status']!='COMPLETE' or anchor['accepted_manifest_sha256']!=ref1['sha256']:raise ValueError('identity acceptance differs')
            manifests.append(manifest);ref1=manifest.get('parent')
        if len(manifests)!=24 or len({m['source_month'] for m in manifests})!=24:raise ValueError('month coverage differs')
        july=next(m for m in manifests if m['source_month']=='2026-07')
        if len(july['objects'])!=1 or july['objects'][0]['bytes']!=871865372:raise ValueError('July object metadata differs')
        source_ref=july['objects'][0]
        estimate=sum(m['identity']['bytes'] for m in manifests)+source_ref['bytes']
        if meter.budget['reservations'].get('authentication_bytes',0)+estimate>meter.auth['limits']['authentication_bytes']:
            raise RuntimeError('authentication headroom insufficient')
        for manifest in manifests:meter.authenticate(manifest['identity'],root)
        meter.authenticate(source_ref,root)
        save_json(work/'source_descriptor.json',dict(source=source_ref,identity_generations=[m['identity'] for m in manifests],
            expected_rows=4993137,source_month='2026-07',row_cap=5100000,planning_hash=inputs.planning_hash,
            geometry_rule='FIRST_VALID_SCOPED_ENDPOINT_BY_RECORD_INDEX_START_BEFORE_END_V1',geometry_used_for_planning=False,
            staged_output_reservation_bytes=256*1024**2))

    with meter.phase('one_july_extraction'):
        meter.reserve('extraction_attempts',1)
        save_json(work/'extraction_intent.json',dict(status='STARTED',source=source_ref,automatic_retries=0))
        rows,reconciliation=extract_once(source_ref['path'],scenario,meter,expected_rows=4993137,source_month='2026-07',with_geometry=True)
        save_scoped_rows(work/'scoped_rows.json',rows);save_json(work/'source_reconciliation.json',reconciliation)
        save_json(work/'extraction_checkpoint.json',dict(status='COMPLETE',rows=pinned(work/'scoped_rows.json',meter),
            reconciliation=pinned(work/'source_reconciliation.json',meter)))
        meter.assert_unchanged()

    with meter.phase('scoped_identity_geometry_and_event_cache'):
        keys={r['ride_id_dedup_key'] for r in rows if r['ride_id_dedup_key'] is not None}
        meter.reserve('identity_keys',len(keys));meter.identity_returned=0
        decisions=_lookup(manifests,keys,meter=meter);meter.reserve('derived_rows',3*len(rows))
        trips=classify_trips(rows,decisions)
        save_json(work/'identity_decisions.json',{k:dict(content_sha256=bytes(v[0]).hex(),first_record=v[1],conflict=v[2],occurrences=v[3]) for k,v in decisions.items()})
        geometry=reported_coordinates(rows,trips,scenario);save_json(work/'display_coordinates.json',geometry)
        geometry_ref=pinned(work/'display_coordinates.json',meter)
        event_source=ReplaySource(FINAL_SHA,contract_hash([m['identity'] for m in manifests]),'SOURCE_MONTH_SUBSET_V1',('2026-07',))
        cache_dir=work/'event_cache';cache_dir.mkdir()
        cache_ref=publish_cache(cache_dir,scenario,trips,event_source,reconciliation,meter)
        save_json(work/'event_cache_checkpoint.json',dict(cache=cache_ref,geometry=geometry_ref))

    with meter.phase('three_checkpointed_policy_replays'):
        loaded=read_cache(cache_ref,work,meter)
        if len(loaded['admission'].events)>40000:raise RuntimeError('offered event ceiling')
        evaluation_refs={}
        def before_replay(name,events):
            meter.reserve('replay_evaluations',1);meter.reserve('outcome_rows',events)
            meter.reserve('derived_rows',3*events+len(rows)+75)
            save_json(work/(name+'_replay_intent.json'),dict(plans=plan_ref,event_cache=cache_ref,status='STARTED'))
        def checkpoint(name,value):
            path=work/(name+'_evaluation.json');save_json(path,value);evaluation_refs[name]=pinned(path,meter)
            save_json(work/'evaluation_checkpoints.json',evaluation_refs)
        comparison=evaluate_frozen(inputs,frozen,loaded['trips'],event_source,before_replay=before_replay,checkpoint=checkpoint)
        save_json(work/'comparison.json',comparison)

    with meter.phase('normal_reader_cache_and_atomic_acceptance'):
        before=deepcopy(meter.budget['reservations'])
        cached_plans=read_frozen(plan_ref,work,inputs,check=meter.check)
        completed={name:load(meter.authenticate(ref,work)) for name,ref in evaluation_refs.items()}
        cached=evaluate_frozen(inputs,cached_plans,loaded['trips'],event_source,completed=completed,
            before_replay=lambda *a:(_ for _ in ()).throw(ValueError('cache attempted policy replay')))
        if contract_hash(cached)!=contract_hash(comparison):raise ValueError('accepted comparison differs')
        for key in ['source_rows','solver_calls','replay_evaluations']:
            if before.get(key,0)!=meter.budget['reservations'].get(key,0):raise ValueError('cache repeated expensive work')
        meter.assert_unchanged()
        acceptance=dict(status='STAGE6_BATCH2_PASS_RESEARCH_SCOPE',plans=plan_ref,event_cache=cache_ref,
            display_geometry=geometry_ref,comparison=pinned(work/'comparison.json',meter),evaluations=evaluation_refs,
            scenario=scenario.payload(),planning_hash=inputs.planning_hash,forecast_hash=inputs.forecast_hash,
            route='SYNTHETIC_COST1_W100_100_1',geometry_for_planning=False,source_reconciliation=loaded['reconciliation'],
            normal_reader_cache='PASS_ZERO_SOURCE_REPARSE_REFIT_REPLAY',full_stage6_pass=False,batch3='NOT_STARTED',stage7='NOT_STARTED')
        save_json(work/'accepted_manifest.json',acceptance)
    return acceptance


def main():
    repo=Path(__file__).resolve().parents[1];work=repo/'data/v2/stage6/batch2_july_v1'
    if (work/'extraction_intent.json').exists() or (work/'planning_checkpoint.json').exists():
        raise ValueError('existing attempt requires explicit checkpoint-only recovery; no automatic restart')
    meter=PilotMeter(work);save_json(work/'worker.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),status='RUNNING'))
    amendment=work/'forecast_row_amendment.json'
    if amendment.exists():
        correction=load(amendment)
        if (correction.get('status')!='OWNER_APPROVED' or correction.get('original_authorization_sha256')!=meter.budget['authorization_sha256']
                or correction.get('additional_rows')!=110400 or correction.get('new_forecast_row_limit')!=230400):
            raise ValueError('invalid linked forecast-row authority')
        meter.auth['limits']['forecast_rows']=230400
        old=deepcopy(meter.budget);meter.budget['forecast_row_amendment_sha256']=hashlib.sha256(amendment.read_bytes()).hexdigest();meter.persist(old)
    try:
        meter.guard.start();result=run(repo,work,meter)
        old=deepcopy(meter.budget);meter.budget.update(status='BATCH2_ACCEPTED',elapsed_seconds=time.time()-meter.auth['activated_epoch'],resources=meter.guard.measurements());meter.persist(old)
        save_json(work/'worker_completion.json',dict(pid=os.getpid(),status='COMPLETE'));print(json.dumps(result,indent=2))
    except BaseException as exc:
        old=deepcopy(meter.budget);meter.budget.update(status='BLOCKED',error=str(exc),elapsed_seconds=time.time()-meter.auth['activated_epoch'],resources=meter.guard.measurements());meter.persist(old)
        save_json(work/'worker_failure.json',dict(error=str(exc),type=type(exc).__name__));raise
    finally:meter.guard.stop()


if __name__=='__main__':main()

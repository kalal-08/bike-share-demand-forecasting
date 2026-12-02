"""One grant-bound Phase C evaluation; all plans freeze before candidate access."""

from contextlib import contextmanager, ExitStack
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from datetime import datetime,timezone
import functools
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import time
from types import SimpleNamespace
from urllib.parse import urlparse
from urllib.request import url2pathname

import psutil
from ortools.sat.python import cp_model

from scripts.stage0_snapshot import save_json
from scripts.stage0_audit import digest
from src.v2.data.cached_batches import SampledResourceGuard
from src.v2.data.collections import _safe,_lookup
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.contracts.scenario import Scenario,ReplaySource
from src.v2.contracts.optimization import OptimizationPolicy
from src.v2.operations import events,simulation,validation,compare,catalog,zone_policy as zone
from src.v2.operations.extraction import classify_trips

GIB=1024**3
ROOT=Path(__file__).resolve().parents[1]


class Meter:
    def __init__(self,work):
        self.work=Path(work).resolve();self.path=self.work/'budget.json'
        self.auth=json.loads((self.work/'authorization.json').read_text())
        self.budget=json.loads(self.path.read_text())
        if (self.auth['scope']!='OWNER_APPROVED_PHASE_C' or self.budget['status']!='ACTIVE'
                or hashlib.sha256((self.work/'authorization.json').read_bytes()).hexdigest()!=self.budget['authorization_sha256']):
            raise ValueError('active exact Phase C grant required')
        self.guard=SampledResourceGuard(self.work,max_seconds=max(.001,1800-(time.time()-self.auth['activated_epoch'])),
            max_rss=2*GIB,max_disk=2*GIB,min_free=10*GIB,min_available_ram=512*1024**2,
            extra_files=[Path(__file__)])
        self.authenticated={};self.identity_returned=0

    def check(self):
        if not 0<=time.time()-self.auth['activated_epoch']<1800:raise RuntimeError('continuous Phase C clock exhausted')
        self.guard.check()

    def reserve(self,name,count):
        self.check()
        if type(count) is not int or count<0 or self.budget['reservations'].get(name,0)+count>self.auth['limits'][name]:
            raise RuntimeError(name+' ceiling')
        old=deepcopy(self.budget);self.budget['reservations'][name]=self.budget['reservations'].get(name,0)+count
        save_json(self.path,self.budget,expected=old)

    def authenticate(self,ref,root):
        path=_safe(ref['path'],Path(root).resolve());stat=path.stat();meta=[stat.st_size,stat.st_mtime_ns,stat.st_ino]
        if self.authenticated.get(str(path))==[ref,meta]:self.check();return path
        self.reserve('authentication_bytes',stat.st_size)
        if stat.st_size!=ref.get('bytes',stat.st_size) or digest(path,self.check)!=ref['sha256']:
            raise ValueError('authenticated descriptor differs: '+str(path))
        after=path.stat()
        if meta!=[after.st_size,after.st_mtime_ns,after.st_ino]:raise ValueError('input changed during hashing')
        self.authenticated[str(path)]=[ref,meta]
        save_json(self.work/'authentication_checkpoint.json',self.authenticated)
        return path

    def read_json(self,path,ref=None):
        path=Path(path)
        if path.stat().st_size>8*1024**2:raise ValueError('bounded metadata file required')
        self.reserve('metadata_bytes',path.stat().st_size)
        if ref:path=self.authenticate(ref,ROOT)
        else:self.reserve('authentication_bytes',path.stat().st_size)
        return json.loads(path.read_text(encoding='utf-8'))

    def pin(self,path):
        path=Path(path);self.reserve('authentication_bytes',path.stat().st_size)
        return dict(path=str(path),bytes=path.stat().st_size,sha256=digest(path,self.check))

    def assert_unchanged(self):
        for name,(_,meta) in self.authenticated.items():
            s=Path(name).stat()
            if meta!=[s.st_size,s.st_mtime_ns,s.st_ino]:raise ValueError('authenticated file metadata changed')

    def reserve_identity_query(self,count):
        self.reserve('identity_probes',count);self.reserve('identity_selects',1)

    def note_identity_row(self):
        self.identity_returned+=1
        if self.identity_returned>self.budget['reservations']['identity_rows']:raise RuntimeError('identity row ceiling')

    @contextmanager
    def phase(self,name):
        if name in self.budget['phases']:raise ValueError('phase already attempted; no automatic retry')
        old=deepcopy(self.budget);self.budget['phases'][name]=dict(status='STARTED',started_epoch=time.time())
        save_json(self.path,self.budget,expected=old);start=time.monotonic()
        try:yield
        except BaseException as exc:
            old=deepcopy(self.budget);self.budget['phases'][name].update(status='FAILED',seconds=time.monotonic()-start,error=str(exc))
            save_json(self.path,self.budget,expected=old);raise
        else:
            old=deepcopy(self.budget);self.budget['phases'][name].update(status='COMPLETE',seconds=time.monotonic()-start)
            save_json(self.path,self.budget,expected=old)


@contextmanager
def hooks(meter,identities):
    """Charge shared native entry points, including aliases imported by scoring helpers."""
    from unittest.mock import patch
    stack=ExitStack()
    def aliases(original,replacement):
        for module in list(sys.modules.values()):
            if module is None or not getattr(module,'__name__','').startswith(('src.v2.','scripts.')):continue
            for name,value in list(vars(module).items()):
                if value is original:stack.enter_context(patch.object(module,name,replacement))
    native=cp_model.CpSolver.solve
    def solve(solver,*args,**kwargs):
        meter.reserve('solver_calls',1)
        requested=solver.parameters.max_time_in_seconds
        if not 0<requested<=5 or solver.parameters.num_search_workers!=1:raise RuntimeError('native solve settings exceed grant')
        meter.reserve('solver_milliseconds',int(requested*1000+.999999))
        return native(solver,*args,**kwargs)
    stack.enter_context(patch.object(cp_model.CpSolver,'solve',solve))
    admission=events.admit_trips
    def admit(scenario,trips,source,**kwargs):
        meter.reserve('admission_calls',1)
        rows=list(islice(trips,20001))
        if len(rows)>20000:raise RuntimeError('per-call admission input ceiling')
        meter.reserve('admission_records',len(rows));meter.reserve('derived_rows',8*len(rows))
        return admission(scenario,rows,source,**kwargs)
    aliases(admission,admit)
    replay=simulation.replay
    def play(scenario,admitted,**kwargs):
        if len(admitted.events)>21708:raise ValueError('offered events exceed pinned candidate membership bound')
        meter.reserve('replay_calls',1);meter.reserve('outcome_rows',len(admitted.events))
        meter.reserve('derived_rows',8*len(admitted.events))
        return replay(scenario,admitted,**kwargs)
    aliases(replay,play)
    verify=validation.validate_replay
    def ledger(scenario,admitted,result):
        meter.reserve('derived_rows',8*len(admitted.events));return verify(scenario,admitted,result)
    aliases(verify,ledger)
    transfers=validation.validate_transfers
    def transfer(inputs,result):
        meter.reserve('derived_rows',8*24*len(inputs.scenario.capacities));return transfers(inputs,result)
    aliases(transfers,transfer)
    metrics=catalog.node_metrics
    def node_metrics(nodes,rows):
        meter.reserve('derived_rows',len(rows));return metrics(nodes,rows)
    aliases(metrics,node_metrics)
    timeline=compare._timeline
    def hourly(scenario,result,policy):
        meter.reserve('derived_rows',len(result['ledger'])+25*len(scenario.capacities));return timeline(scenario,result,policy)
    stack.enter_context(patch.object(compare,'_timeline',hourly))
    connect=sqlite3.connect
    allowed={str(Path(p['path']).resolve()):p for p in identities}
    def identity_connection(database,*args,**kwargs):
        if not isinstance(database,str) or not database.startswith('file:') or 'mode=ro' not in database:
            raise ValueError('read-only pinned identity connection required')
        path=Path(url2pathname(urlparse(database).path)).resolve()
        if str(path) not in allowed:raise ValueError('identity generation outside grant')
        meter.reserve('identity_input_bytes',allowed[str(path)]['bytes'])
        return connect(database,*args,**kwargs)
    stack.enter_context(patch.object(sqlite3,'connect',identity_connection))
    try:yield
    finally:stack.close()


def stub_checks(meter):
    """Exercise the controller reservation adapters with fake native functions only."""
    from unittest.mock import patch
    class Fake:
        def __init__(self):self.counts={}
        def reserve(self,k,n):
            if self.counts.get(k,0)+n>meter.auth['limits'][k]:raise RuntimeError(k+' ceiling')
            self.counts[k]=self.counts.get(k,0)+n
    fake=Fake();calls=[]
    dummy=SimpleNamespace(events=[1,2])
    solver=SimpleNamespace(parameters=SimpleNamespace(max_time_in_seconds=5,num_search_workers=1))
    ref=dict(path=str(meter.work/'stub_identity.sqlite'),bytes=11)
    with patch.object(cp_model.CpSolver,'solve',lambda *a,**k:calls.append('stub-solve')),\
         patch.object(events,'admit_trips',lambda *a,**k:dummy),\
         patch.object(simulation,'replay',lambda *a,**k:'stub-replay'),\
         patch.object(validation,'validate_replay',lambda *a,**k:'stub-proof'),\
         patch.object(sqlite3,'connect',lambda *a,**k:'stub-db'):
        with hooks(fake,[ref]):
            cp_model.CpSolver.solve(solver,None)
            events.admit_trips(None,[1,2],None)
            simulation.replay(None,dummy)
            validation.validate_replay(None,dummy,None)
            sqlite3.connect(Path(ref['path']).as_uri()+'?mode=ro',uri=True)
            assert fake.counts==dict(solver_calls=1,solver_milliseconds=5000,admission_calls=1,
                admission_records=2,derived_rows=48,replay_calls=1,outcome_rows=2,identity_input_bytes=11)
            solver.parameters.max_time_in_seconds=6
            try:cp_model.CpSolver.solve(solver,None)
            except RuntimeError:pass
            else:raise AssertionError('solve settings refusal missing')
            assert calls==['stub-solve']
    exhausted=Fake();exhausted.counts['solver_calls']=9
    try:exhausted.reserve('solver_calls',1)
    except RuntimeError:pass
    else:raise AssertionError('budget refusal missing')
    meter.reserve('derived_rows',50000)
    save_json(meter.work/'controller_stub_verification.json',dict(status='PASS_STUBBED_ACCOUNTING',
        native_solver_calls=0,counters_tested=fake.counts,checks=['indirect entry points','setting refusal','budget refusal','SQLite descriptor charging'],
        real_grant_solver_calls=meter.budget['reservations'].get('solver_calls',0)))


def rate(n,d):return n/d if d else None


def summarize(inputs,frozen,evaluation):
    answer={};baseline=None
    for name,saved in evaluation['policies'].items():
        rows=saved['result']['ledger'];per_node=catalog.node_metrics(inputs.scenario.capacities,rows)
        totals={k:sum(v[k] for v in per_node.values()) for k in ('offered_departures','accepted_departures','rejected_departures',
            'offered_returns','attempted_returns','successful_returns','full_dock_returns','suppressed_returns')}
        totals['pickup_success_rate']=rate(totals['accepted_departures'],totals['offered_departures'])
        totals['return_success_rate']=rate(totals['successful_returns'],totals['attempted_returns'])
        plan=frozen['plans'][name]
        answer[name]=dict(totals=totals,nodes=per_node,transfers=plan['transfers'],moved_bikes=sum(t['bikes'] for t in plan['transfers']),
            objective=plan['objective'],native_status=plan['native_status'],best_bound=plan.get('best_bound'),gap=plan.get('absolute_gap'))
        if name=='NO_MOVE':baseline=totals
    # Never pool the three inventory sensitivities as independent historical windows.
    for name,value in answer.items():
        t=value['totals'];value['changes_vs_no_move']={}
        for field in ('rejected_departures','full_dock_returns'):
            value['changes_vs_no_move'][field]=dict(absolute=t[field]-baseline[field],relative_reduction_percent=
                100*(baseline[field]-t[field])/baseline[field] if baseline[field] else None)
        for field in ('pickup_success_rate','return_success_rate'):
            value['changes_vs_no_move'][field+'_percentage_points']=100*(t[field]-baseline[field]) if t[field] is not None and baseline[field] is not None else None
    return answer


def accepted_reader(manifest_ref,meter):
    state=meter.read_json(manifest_ref['path'],manifest_ref)
    if state['status']!='ACCEPTED_PHASE_C_RESEARCH_EVALUATION':raise ValueError('accepted Phase C bundle required')
    proof=meter.read_json(state['verification']['path'],state['verification'])
    if proof['status']!='PASS_ALL_REQUIRED_VERIFICATION' or proof['outputs']!=state['outputs']:
        raise ValueError('acceptance verification binding differs')
    return {name:meter.read_json(p['path'],p) for name,p in state['outputs'].items()}


def run(work):
    meter=Meter(work);work=meter.work
    if any((work/n).exists() for n in ('worker.lock','plans','candidate_intent.json','accepted.json')):
        raise ValueError('existing execution evidence; no automatic retry')
    with (work/'worker.lock').open('x') as stream:json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time()),stream)
    meter.guard.start()
    try:
        with meter.phase('controller_checks_preflight'):
            stub_checks(meter)
            b=ROOT/'data/v2/stage7/lower_manhattan_phase_b_20261127_v1'
            closure=meter.read_json(b/'phase_b_closure.json',meter.auth['phase_b_closure'])
            if closure['status']!='PHASE_B_SYNTHETIC_VERIFICATION_COMPLETE_NOT_PHASE_C_AUTHORITY':raise ValueError('closed Phase B required')
            verification=meter.read_json(closure['verification']['path'],closure['verification'])
            for name,p in verification['code'].items():meter.authenticate(dict(path=str(ROOT/name),**p),ROOT)
            configs=meter.read_json(b/'proposed_phase_c_cases.json')
            if configs['case_set_hash']!=meter.auth['case_set_hash'] or contract_hash(configs['cases'])!=configs['case_set_hash']:raise ValueError('case binding differs')
            graph=meter.read_json(b/'frozen_network.json')
            if graph['graph_sha256']!=meter.auth['graph_sha256'] or len(graph['nodes'])!=35 or len(graph['arcs'])!=408:raise ValueError('graph binding differs')
            derived_graph=zone.planning_graph(graph['points'])
            if (derived_graph['graph_sha256']!=graph['graph_sha256']
                    or contract_hash(derived_graph['arcs'])!=contract_hash(graph['arcs'])):
                raise ValueError('graph coordinates/arcs/costs differ')
            spec=meter.read_json(ROOT/'artifacts/v2/stage7/lower_manhattan_phase_a_preflight_v2.json')
            if graph['nodes']!=spec['nodes']:raise ValueError('pinned node population differs')
            phase_a=ROOT/'data/v2/stage7/lower_manhattan_phase_a_20261127_v1'
            phase_a_closure=meter.read_json(phase_a/'phase_a_closure.json')
            phase_a_proof=meter.read_json(phase_a_closure['completion_verification']['path'],phase_a_closure['completion_verification'])
            profile=meter.read_json(phase_a/'profile_manifest.json',phase_a_proof['pins']['profile_manifest.json'])
            if (phase_a_closure['status']!='PHASE_A_PROFILE_COMPLETE_NOT_REPLAY_ACCEPTANCE'
                    or phase_a_proof['forecast_compatibility']['selected_cells']!=1680
                    or profile['result']['counts']['internal_candidates']!=2216
                    or profile['result']['counts']['scoped_candidates']!=19492):
                raise ValueError('retained scope proof differs')
            identities=spec['identity_generations']
            if len(identities)!=24 or sum(p['bytes'] for p in identities)!=10421243904:raise ValueError('identity descriptors differ')
            for p in identities:
                if Path(p['path']).stat().st_size!=p['bytes']:raise ValueError('identity descriptor size differs')
            # N+internal=21,708 is a proved event upper bound (external candidates
            # have at most one in-network endpoint). Granted outcome cap stays unchanged.
            # 24 admissions, 9 primary/18 verifier ledger passes, metrics/timelines,
            # <=32 transfer checks per case, input/classification and stub work fit 11M.
            worst=11000000
            if worst>meter.auth['limits']['derived_rows']:raise RuntimeError('verified derived envelope insufficient')
            if psutil.virtual_memory().available<GIB or shutil.disk_usage(work).free<12*GIB:raise RuntimeError('prelaunch resources')
            # Everything executed, including the new controller, is frozen before authentic reads.
            code={}
            for name in list(verification['code'])+['scripts/stage7_zone_execute.py','src/v2/data/collections.py','src/v2/operations/extraction.py']:
                path=ROOT/name;meter.reserve('metadata_bytes',path.stat().st_size);raw=path.read_bytes()
                target=work/'executed_code'/name;target.parent.mkdir(parents=True,exist_ok=True)
                with target.open('xb') as stream:stream.write(raw)
                code[name]=hashlib.sha256(raw).hexdigest()
            save_json(work/'execution_frozen.json',dict(code=code,case_set_hash=configs['case_set_hash'],native_test_solves=0))
            save_json(work/'resource_preflight.json',dict(status='PASS',derived_worst_case=worst,identity_bytes=10421243904,
                free_disk=shutil.disk_usage(work).free,available_ram=psutil.virtual_memory().available,
                native_solves=9,primary_replays=9,admissions=24,admission_records=467808,
                verified_event_upper_bound=21708,granted_outcome_ceiling_unchanged=350856))
            stage4=meter.read_json(spec['bundle']['path'],spec['bundle'])
            predictor=meter.read_json(stage4['lineage']['decisions']['predictor']['path'],stage4['lineage']['decisions']['predictor'])
            calibration=meter.read_json(stage4['lineage']['decisions']['calibration']['path'],stage4['lineage']['decisions']['calibration'])
            calibration=meter.read_json(calibration['payload']['calibration']['path'],calibration['payload']['calibration'])
        with hooks(meter,identities):
            cases=[]
            with meter.phase('planning_projection_all_plans'):
                for c in configs['cases']:
                    origin=datetime.fromisoformat(c['origin'])
                    from datetime import timedelta
                    s=Scenario(c['scenario_id'],origin,origin+timedelta(hours=24),c['capacities'],c['initial_stock'],42)
                    policy=OptimizationPolicy(10,tuple(tuple(a) for a in graph['arcs']),'GEODESIC_PROXY_METERS',10001,10001,1,42,5,zone.VERSION)
                    cases.append(zone.load_planning(c['forecast'],ROOT,meter,s,policy,
                        model_available_at=datetime.fromisoformat(predictor['payload']['fit_cutoff']),
                        calibration_available_at=datetime.fromisoformat(calibration['window'][1])))
                collection=zone.freeze_zone_collection(work/'plans',cases,check=meter.check)
                save_json(work/'plans_frozen_before_events.json',dict(collection=collection,
                    solver_calls=meter.budget['reservations']['solver_calls'],candidate_rows=0,identity_selects=0))
            with meter.phase('candidate_identity_population'):
                save_json(work/'candidate_intent.json',dict(automatic_retries=0,collection=collection))
                rows=zone.load_phase_c_candidates(configs['cases'][0]['candidate'],ROOT,meter,collection=collection,cases=cases,expected_rows=19492)
                keys={r['ride_id_dedup_key'] for r in rows if r['ride_id_dedup_key'] is not None}
                meter.reserve('identity_keys',len(keys));meter.reserve('identity_rows',len(keys));meter.reserve('derived_rows',4*len(keys))
                for p in identities:meter.authenticate(p,ROOT)
                decisions=_lookup([dict(identity=p) for p in identities],keys,meter=meter)
                if set(decisions)!=keys:raise ValueError('complete pinned identity decisions required')
                meter.reserve('derived_rows',4*len(rows));trips=classify_trips(rows,decisions)
                meter.reserve('derived_rows',len(trips))
                save_json(work/'identity_summary.json',dict(keys=len(keys),returned=meter.identity_returned,
                    classifications=dict(Counter(t.identity_status for t in trips))))
                save_json(work/'classified_candidates.json',[t.payload() for t in trips])
                source=ReplaySource(spec['collection_sha256'],contract_hash(identities),'SOURCE_MONTH_SUBSET_V1',('2026-07',))
            summaries={};case_refs={};verifications={}
            with meter.phase('nine_primary_replays_and_cached_verification'):
                collection_state=meter.read_json(collection['path'],collection)
                for index,inputs in enumerate(cases):
                    directory=work/f'evaluation_{index}';directory.mkdir()
                    frozen=zone.read_zone_plans(collection_state['plans'][index],ROOT,inputs,check=meter.check)
                    completed={}
                    def checkpoint(name,value):
                        path=directory/(name+'.json');reserve_phase(meter.guard,output_bytes=len(json.dumps(value))*2)
                        save_json(path,value);completed[name]=value
                        save_json(directory/'checkpoints.json',{k:str(directory/(k+'.json')) for k in completed})
                    evaluated=zone.evaluate_zone(inputs,frozen,trips,source,checkpoint=checkpoint)
                    before=deepcopy(meter.budget['reservations'])
                    cached=zone.evaluate_zone(inputs,frozen,trips,source,completed=completed,
                        before_replay=lambda *a:(_ for _ in ()).throw(ValueError('cache attempted primary replay')))
                    if contract_hash(evaluated)!=contract_hash(cached):raise ValueError('cached evaluation differs')
                    if any(meter.budget['reservations'].get(k,0)!=before.get(k,0) for k in ('solver_calls','replay_calls','outcome_rows','candidate_rows')):
                        raise ValueError('cache repeated processing')
                    summaries[inputs.scenario.scenario_id]=dict(stock=configs['cases'][index]['initial_stock'][graph['nodes'][0]],
                        policies=summarize(inputs,frozen,evaluated),admission=evaluated['admission'],
                        qualifier=evaluated['retrospective_no_worsening'])
                    case_refs[inputs.scenario.scenario_id]={name:meter.pin(directory/(name+'.json')) for name in completed}
                    verifications[inputs.scenario.scenario_id]=dict(status='PASS_INDEPENDENT_AND_CACHE_VERIFICATION',
                        offered_population_hash=evaluated['offered_population_hash'],cache_source_reparse=0,cache_primary_replays=0,
                        plans=collection_state['plans'][index],policy_results=case_refs[inputs.scenario.scenario_id])
                    del evaluated,cached,completed
            with meter.phase('atomic_acceptance_normal_reader'):
                meter.assert_unchanged()
                save_json(work/'comparison_summary.json',summaries);save_json(work/'independent_verification.json',verifications)
                outputs={n:meter.pin(work/n) for n in ('comparison_summary.json','independent_verification.json','identity_summary.json')}
                save_json(work/'candidate_verification.json',dict(status='PASS_ALL_REQUIRED_VERIFICATION',outputs=outputs,
                    cases=3,policies=9,nodes=35,all_plans_before_events=True,phase_c_research_scope=True))
                proof=meter.pin(work/'candidate_verification.json')
                save_json(work/'candidate_manifest.json',dict(status='ACCEPTED_PHASE_C_RESEARCH_EVALUATION',outputs=outputs,
                    verification=proof,case_results=case_refs,collection=collection,authorization_sha256=meter.budget['authorization_sha256']))
                candidate=meter.pin(work/'candidate_manifest.json');before=deepcopy(meter.budget['reservations'])
                view=accepted_reader(candidate,meter)
                if contract_hash(view['comparison_summary.json'])!=contract_hash(summaries):raise ValueError('normal accepted reader differs')
                if any(before.get(k,0)!=meter.budget['reservations'].get(k,0) for k in ('solver_calls','replay_calls','candidate_rows','admission_calls')):
                    raise ValueError('normal reader repeated processing')
                # Publish the exact reader-verified bytes, only after all evidence is durable.
                if (work/'accepted.json').exists():raise ValueError('immutable accepted target exists')
                (work/'candidate_manifest.json').replace(work/'accepted.json')
                accepted={**candidate,'path':str(work/'accepted.json')}
                save_json(work/'accepted_reader_receipt.json',dict(status='PASS_NORMAL_ACCEPTED_READER',accepted=accepted,
                    extra_solves=0,extra_primary_replays=0,extra_source_parsing=0))
        meter.check()
        old=deepcopy(meter.budget);meter.budget.update(status='CLOSED_PHASE_C_COMPLETE',continuous_elapsed_seconds=time.time()-meter.auth['activated_epoch'])
        save_json(meter.path,meter.budget,expected=old)
        save_json(work/'closure.json',dict(status='PHASE_C_RESEARCH_EVALUATION_COMPLETE',accepted=accepted,
            resources=meter.guard.measurements(),continuous_elapsed_seconds=meter.budget['continuous_elapsed_seconds'],
            reservations=meter.budget['reservations'],phases=meter.budget['phases'],automatic_retries=0,prior_charges_preserved=True))
        (work/'worker.lock').rename(work/'completed_owner.json')
        print('Phase C completed; accepted reader verified. No further execution.',flush=True)
    except BaseException as exc:
        save_json(work/'execution_failure.json',dict(status='FAILED_NOT_ACCEPTED_NO_RETRY',type=type(exc).__name__,error=str(exc),
            elapsed_seconds=time.time()-meter.auth['activated_epoch'],reservations=meter.budget['reservations']))
        raise
    finally:meter.guard.stop()


if __name__=='__main__':run(Path(sys.argv[1]))

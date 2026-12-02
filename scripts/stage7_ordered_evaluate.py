"""One bounded July V2 development evaluation; no automatic recovery or expansion."""
from contextlib import contextmanager, ExitStack
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
from unittest.mock import patch

import psutil
import pyarrow.parquet as pq
from ortools.sat.python import cp_model

from scripts.stage0_snapshot import save_json
from scripts import stage7_zone_execute as legacy
from src.v2.data.cached_batches import SampledResourceGuard
from src.v2.data.collections import _lookup
from src.v2.data.station_hour import contract_hash
from src.v2.contracts.scenario import Scenario, ReplaySource
from src.v2.contracts.optimization import OptimizationPolicy
from src.v2.operations import ordered_policy as ordered, ordered_validation as independent
from src.v2.operations import events, simulation, validation, catalog, compare, zone_policy
from src.v2.operations.extraction import classify_trips, FIELDS

ROOT = Path(__file__).resolve().parents[1]
C = ROOT/'data/v2/stage7/lower_manhattan_phase_c_20261127_v1'
A = ROOT/'data/v2/stage7/lower_manhattan_phase_a_20261127_v1'
B = ROOT/'data/v2/stage7/lower_manhattan_phase_b_20261127_v1'
D2 = ROOT/'data/v2/stage7/lower_manhattan_phase_d2_20261127_v1'
C_HASH = 'accb45af1b0bf23cf82ded7030a57c66d6532ed957444690f44e0bafb5e9e34e'
GRAPH = '4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c'


class Meter(legacy.Meter):
    def __init__(self, work):
        self.work = Path(work).resolve()
        self.path = self.work/'budget.json'
        raw = (self.work/'authorization.json').read_bytes()
        self.auth = json.loads(raw)
        self.budget = json.loads(self.path.read_bytes())
        if (self.auth['scope'] != 'OWNER_APPROVED_D3' or self.budget['status'] != 'ACTIVE'
                or self.budget['authorization_sha256'] != hashlib.sha256(raw).hexdigest()):
            raise ValueError('active D.3 exact grant required')
        remaining = 1800-(time.time()-self.auth['activated_epoch'])
        if remaining <= 0: raise RuntimeError('continuous clock exhausted')
        self.guard = SampledResourceGuard(self.work,max_seconds=remaining,max_rss=2*1024**3,
            max_disk=256*1024**2,min_free=10*1024**3,min_available_ram=512*1024**2,
            extra_files=[Path(__file__)])
        self.authenticated = {}
        self.identity_returned = 0
        self.plans_frozen = False

    def payload(self, ref, *, planning=False):
        if not planning and not self.plans_frozen:
            raise PermissionError('all plans must freeze before evaluation payloads')
        self.reserve('payload_bytes',ref['bytes'])
        path = self.authenticate(ref,ROOT)
        return json.loads(path.read_bytes())


@contextmanager
def ordered_work(meter, name, allowance):
    """Durable prepaid ceiling; unused reservations and failed work are never refunded."""
    meter.reserve('derived_rows',allowance)
    consumed = 0
    def debit(category, count):
        nonlocal consumed
        if category != 'derived' or type(count) is not int or count < 0 or consumed+count > allowance:
            raise RuntimeError('ordered prepaid work exhausted')
        meter.check()
        consumed += count
    token = ordered.ACCOUNT.set(debit)
    try: yield
    finally:
        ordered.ACCOUNT.reset(token)
        save_json(meter.work/(name+'_work.json'),dict(reserved=allowance,consumed=consumed,
            unused_not_refunded=allowance-consumed,minimum_units_per_service_substep=2))


@contextmanager
def hooks(meter, identities):
    original = validation.validate_replay
    def verify(scenario,admitted,result):
        meter.reserve('verification_events',len(admitted.events))
        return original(scenario,admitted,result)
    # Install before the reused interceptor captures aliases, including indirect paths.
    with patch.object(validation,'validate_replay',verify),legacy.hooks(meter,identities):
        with patch.object(cp_model.CpSolver,'Solve',cp_model.CpSolver.solve):
            yield


def stub_checks(meter):
    legacy.stub_checks(meter)
    recorded = []
    with ordered_work(meter,'callback_stub',1000):
        ordered.charge('derived',4)
        assert ordered.ACCOUNT.get() is not None
    class Fake:
        def reserve(self,name,count): recorded.append((name,count))
    dummy = type('AdmissionStub',(),{'events':[1,2]})()
    with patch.object(validation,'validate_replay',lambda *a:'STUB'),hooks(Fake(),[]):
        assert validation.validate_replay(None,dummy,None) == 'STUB'
    assert ('verification_events',2) in recorded
    save_json(meter.work/'d3_stub_checks.json',dict(status='PASS_ZERO_NATIVE_STUBS',
        callback_bound=True,verification_accounted=True,native_solves=0))


def post_scenario(scenario, plan_hash, stock):
    return replace(scenario,scenario_id=scenario.scenario_id+'_post_'+plan_hash[:12],initial_stock=stock)


def population(admission):
    return contract_hash(dict(events=[e.payload() for e in admission.events],
        dispositions=list(admission.dispositions),source=admission.source.payload()))


def summary(nodes, ledger):
    per_node = catalog.node_metrics(nodes,ledger)
    totals = {k:sum(v[k] for v in per_node.values()) for k in (
        'offered_departures','accepted_departures','rejected_departures','offered_returns',
        'attempted_returns','successful_returns','full_dock_returns','suppressed_returns')}
    totals['pickup_success_rate'] = legacy.rate(totals['accepted_departures'],totals['offered_departures'])
    totals['return_success_rate'] = legacy.rate(totals['successful_returns'],totals['attempted_returns'])
    return dict(nodes=per_node,totals=totals)


def changes(candidate, baseline):
    a,b = candidate['totals'],baseline['totals']
    result = {}
    for field in ('rejected_departures','full_dock_returns'):
        result[field] = dict(absolute=a[field]-b[field],
            relative_reduction_percent=100*(b[field]-a[field])/b[field] if b[field] else None)
    for field in ('pickup_success_rate','return_success_rate'):
        result[field+'_percentage_points'] = 100*(a[field]-b[field]) if a[field] is not None and b[field] is not None else None
    result['station_counts'] = {label:0 for label in ('improved','unchanged','worsened')}
    for n in candidate['nodes']:
        diff = [candidate['nodes'][n][f]-baseline['nodes'][n][f] for f in ('rejected_departures','full_dock_returns')]
        label = 'worsened' if any(v>0 for v in diff) else 'improved' if any(v<0 for v in diff) else 'unchanged'
        result['station_counts'][label] += 1
    return result


def read_accepted(ref, meter):
    state = meter.read_json(ref['path'],ref)
    if state.get('status') != 'ACCEPTED_D3_JULY_DEVELOPMENT_EVALUATION':
        raise ValueError('D.3 accepted evaluation descriptor required')
    proof_ref = state['outputs']['independent_verification.json']
    proof = meter.read_json(proof_ref['path'],proof_ref)
    if (proof.get('status') != 'PASS_COMPLETE_D3_DEVELOPMENT_VERIFICATION'
            or (proof.get('cases'),proof.get('policies'),proof.get('nodes')) != (3,12,35)):
        raise ValueError('D.3 verification scope differs')
    return meter.payload(state['outputs']['comparison_summary.json'])


def run(work):
    meter = Meter(work)
    work = meter.work
    if any((work/p).exists() for p in ('worker.lock','plans','accepted.json','failure.json')):
        raise RuntimeError('existing attempt; no automatic retry')
    with (work/'worker.lock').open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time()),stream)
    meter.guard.start()
    try:
        with meter.phase('integration_preflight'):
            meter.reserve('metadata_bytes',2*1024**2)
            meter.reserve('derived_rows',250000)
            stub_checks(meter)
            if psutil.virtual_memory().available < 1024**3 or shutil.disk_usage(work).free < 10*1024**3:
                raise RuntimeError('launch headroom failed')
            c_ref = dict(path=str(C/'accepted.json'),bytes=(C/'accepted.json').stat().st_size,sha256=C_HASH)
            accepted = meter.read_json(c_ref['path'],c_ref)
            d2_closure = meter.read_json(D2/'closure.json')
            d2 = meter.read_json(D2/'accepted.json',dict(path=str(D2/'accepted.json'),
                bytes=(D2/'accepted.json').stat().st_size,sha256=d2_closure['accepted_sha256']))
            if d2['status'] != 'PASS_SYNTHETIC_IMPLEMENTATION_ONLY': raise ValueError('D.2 not accepted')
            for name in ('src/v2/operations/ordered_policy.py','src/v2/operations/ordered_validation.py'):
                meter.authenticate(dict(path=str(ROOT/name),**{k:d2['snapshots'][name][k] for k in ('bytes','sha256')}),ROOT)
            prior_execution = meter.read_json(C/'execution_frozen.json')
            prior_code = prior_execution['code']
            for name in prior_code:
                meter.authenticate(dict(path=str(ROOT/name),bytes=(ROOT/name).stat().st_size,sha256=prior_code[name]),ROOT)
            configs = meter.read_json(B/'proposed_phase_c_cases.json')
            graph = meter.read_json(B/'frozen_network.json')
            derived_graph = zone_policy.planning_graph(graph['points'])
            if (graph['graph_sha256'] != GRAPH or len(graph['nodes']) != 35 or len(graph['arcs']) != 408
                    or derived_graph['graph_sha256'] != GRAPH
                    or contract_hash(derived_graph['arcs']) != contract_hash(graph['arcs'])
                    or configs['case_set_hash'] != prior_execution['case_set_hash']
                    or contract_hash(configs['cases']) != configs['case_set_hash']):
                raise ValueError('configuration/graph mismatch')
            spec = meter.read_json(ROOT/'artifacts/v2/stage7/lower_manhattan_phase_a_preflight_v2.json')
            identities = spec['identity_generations']
            if len(identities) != 24 or sum(p['bytes'] for p in identities) != 10421243904:
                raise ValueError('identity chain domain differs')
            # Exact old payload sizes, bounded new results and all cache multiplicities.
            old_bytes = sum(p['bytes'] for case in accepted['case_results'].values() for p in case.values())
            read_bound = old_bytes+3*18*1024**2+16*1024**2+3048977+1767282
            disk_bound = 3*18*1024**2+24*1024**2
            if read_bound > meter.auth['limits']['payload_bytes'] or disk_bound > 256*1024**2:
                raise RuntimeError('coexistence/read schedule does not fit')
            save_json(work/'preflight.json',dict(status='PASS',retained_result_reads=9,new_result_cache_reads=3,
                payload_bound=read_bound,new_disk_bound=disk_bound,identity_hash_bytes=10421243904,
                proof_reuse='No accepted classified-cache descriptor; regenerate only classification. Identity checkpoint not independently pinned; authenticate each identity file once.',
                code_compatibility=True,source_rows=19492,automatic_retries=0))
            # Prepay the entire bounded own-plan/readback envelope, including hidden
            # reads inside the unchanged V2 publisher/reader; unused bytes stay charged.
            meter.reserve('payload_bytes',16*1024**2)
            source_files = set(prior_code)|{'scripts/stage7_ordered_evaluate.py',
                'src/v2/operations/ordered_policy.py','src/v2/operations/ordered_validation.py'}
            frozen_code = {}
            for name in source_files:
                raw = (ROOT/name).read_bytes()
                target = work/'executed_code'/name
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open('xb') as stream: stream.write(raw)
                frozen_code[name] = hashlib.sha256(raw).hexdigest()
            save_json(work/'execution_frozen.json',dict(code=frozen_code,scope='JULY_DEVELOPMENT_ONLY',graph=GRAPH,
                case_set_hash=configs['case_set_hash']))
            stage4 = meter.read_json(spec['bundle']['path'],spec['bundle'])
            predictor = meter.read_json(stage4['lineage']['decisions']['predictor']['path'],stage4['lineage']['decisions']['predictor'])
            cal_decision = meter.read_json(stage4['lineage']['decisions']['calibration']['path'],stage4['lineage']['decisions']['calibration'])
            calibration = meter.read_json(cal_decision['payload']['calibration']['path'],cal_decision['payload']['calibration'])
        cases, frozen = [], []
        with hooks(meter,identities):
            with meter.phase('freeze_three_plans'),ordered_work(meter,'planning',6000000):
                ref = configs['cases'][0]['forecast']
                rows = meter.payload(ref,planning=True)
                for row in rows:
                    for key in ('origin_utc','target_start','target_end','fit_cutoff_utc','max_feature_bucket_end','forecast_origin_utc'):
                        if isinstance(row.get(key),str): row[key] = datetime.fromisoformat(row[key])
                meter.reserve('forecast_cells',3*len(rows))
                for index,c in enumerate(configs['cases']):
                    if (c['graph_sha256'] != GRAPH or set(c['initial_stock'].values()) != [{6},{10},{14}][index]
                            or set(c['capacities'].values()) != {20} or c['move_budget'] != 10
                            or c['origin'] != '2026-07-15T04:00:00+00:00'):
                        raise ValueError('predeclared case differs')
                    origin = datetime.fromisoformat(c['origin'])
                    scenario = Scenario(c['scenario_id'],origin,origin+timedelta(hours=24),c['capacities'],c['initial_stock'],42)
                    policy = OptimizationPolicy(10,tuple(tuple(a) for a in graph['arcs']),'GEODESIC_PROXY_METERS',10001,10001,1,1,5,ordered.VERSION)
                    inputs = compare.planning_from_rows(scenario,policy,rows,ref['sha256'],
                        model_available_at=datetime.fromisoformat(predictor['payload']['fit_cutoff']),
                        calibration_available_at=datetime.fromisoformat(calibration['window'][1]))
                    cases.append(inputs)
                    view = ordered.freeze_ordered(work/'plans'/str(index),inputs)
                    if view['result']['planning_qualification'] not in ('NO_IMPROVEMENT','PREDICTED_IMPROVEMENT'):
                        raise RuntimeError('nonqualifying/unresolved plan retained; no evaluation access')
                    frozen.append(view)
                save_json(work/'plans_frozen.json',dict(status='ALL_THREE_FROZEN_BEFORE_EVENTS',
                    plans=[v['result']['plan_hash'] for v in frozen],native_calls=meter.budget['reservations'].get('solver_calls',0)))
                meter.plans_frozen = True
            with meter.phase('classify_authenticated_candidates'):
                ref = configs['cases'][0]['candidate']
                meter.reserve('payload_bytes',ref['bytes'])
                path = meter.authenticate(ref,ROOT)
                meter.reserve('candidate_rows',19492)
                meter.reserve('derived_rows',10*19492)
                rows = []
                with pq.ParquetFile(path) as reader:
                    if reader.metadata.num_rows != 19492: raise ValueError('candidate footer mismatch')
                    for batch in reader.iter_batches(batch_size=4096,columns=FIELDS,use_threads=False):
                        rows.extend(batch.to_pylist())
                        if len(rows)>19492: raise ValueError('candidate read overflow')
                if len(rows)!=19492 or len({r['record_index'] for r in rows})!=19492: raise ValueError('candidate uniqueness')
                keys = {r['ride_id_dedup_key'] for r in rows if r['ride_id_dedup_key'] is not None}
                meter.reserve('identity_keys',len(keys));meter.reserve('identity_rows',len(keys))
                for ref in identities: meter.authenticate(ref,ROOT)
                decisions = _lookup([dict(identity=p) for p in identities],keys,meter=meter)
                if set(decisions)!=keys: raise ValueError('incomplete identity decisions')
                trips = tuple(classify_trips(rows,decisions))
                del rows,decisions
                source = ReplaySource(spec['collection_sha256'],contract_hash(identities),'SOURCE_MONTH_SUBSET_V1',('2026-07',))
                save_json(work/'classification_proof.json',dict(method='REGENERATED_FROM_PINNED_CANDIDATES_AND_IDENTITIES',
                    candidate_rows=len(trips),classification_hash=contract_hash([t.payload() for t in trips]),
                    source=source.payload(),keys=len(keys),returned=meter.identity_returned))
            contexts, summaries, outputs = [], {}, {}
            with meter.phase('matched_comparisons_and_three_v2_cases'):
                old_summary = meter.payload(accepted['outputs']['comparison_summary.json'])
                for index,inputs in enumerate(cases):
                    view = frozen[index];plan = view['result'];s = inputs.scenario;case_id = s.scenario_id
                    base = events.admit_trips(s,trips,source)
                    pop = population(base)
                    if len(base.events)!=21660 or len(base.trips)!=19448: raise ValueError('population differs from Phase C')
                    before_nodes = None
                    old_no = None
                    compatibility = {}
                    for name,ref in accepted['case_results'][case_id].items():
                        saved = meter.payload(ref)
                        old_plan = old_summary[case_id]['policies'][name]
                        stock = dict(s.initial_stock)
                        for t in old_plan['transfers']:
                            stock[t['source']] -= t['bikes'];stock[t['destination']] += t['bikes']
                        post = post_scenario(s,saved['transfer_plan_hash'],stock)
                        # Admission eligibility/order is inventory-independent; rebind its
                        # immutable projection, then independently reconstruct it from trips.
                        admitted = replace(base,planning_hash=post.planning_hash)
                        meter.reserve('derived_rows',4*len(trips))
                        if (saved['offered_population_hash'] != pop or saved['post_stock_hash'] != contract_hash(stock)
                                or saved['evaluation_hash'] != contract_hash([saved['transfer_plan_hash'],pop,saved['result']])):
                            raise ValueError('comparator population/post-stock/evaluation binding differs')
                        validation.validate_replay(post,admitted,saved['result'])
                        measured = summary(s.capacities,saved['result']['ledger'])
                        if measured['nodes'] != old_plan['nodes'] or measured['totals'] != old_plan['totals']:
                            raise ValueError('accepted comparator summary differs')
                        compatibility[name] = dict(status='PASS',offered_population_hash=pop,
                            reused_result_sha256=ref['sha256'],extra_solves=0,extra_primary_replays=0)
                        if name == 'NO_MOVE':
                            before_nodes = measured['nodes'];old_no = (post,admitted,ref,saved['result'])
                        del saved
                    if old_no is None: raise ValueError('baseline missing')
                    if not plan['transfers']:
                        post,admitted,result_ref,result = old_no
                        reused = True
                    else:
                        post = post_scenario(s,plan['plan_hash'],plan['post_stock'])
                        admitted = events.admit_trips(post,trips,source)
                        if [e.payload() for e in admitted.events] != [e.payload() for e in base.events] or admitted.report != base.report:
                            raise ValueError('V2 offered population differs')
                        result = simulation.replay(post,admitted,max_events=21708)
                        result_path = work/f'v2_replay_{index}.json'
                        save_json(result_path,result)
                        result_ref = meter.pin(result_path)
                        reused = False
                    validation.validate_replay(post,admitted,result)
                    measured = summary(s.capacities,result['ledger'])
                    conditions = dict(planning_hash=inputs.planning_hash,offered_population_hash=pop,
                        source_hash=contract_hash(source.payload()),window=contract_hash([s.origin.isoformat(),s.end.isoformat()]))
                    qualifier = zone_policy.assess_outcomes(before_nodes,measured['nodes'],conditions,conditions,expected_nodes=s.capacities)
                    answer = deepcopy(old_summary[case_id])
                    answer['policies']['ORDERED_V2'] = dict(**measured,transfers=plan['transfers'],
                        moved_bikes=sum(t['bikes'] for t in plan['transfers']),objective=plan['objective'],
                        native_status=plan['native_status'],planning_qualification=plan['planning_qualification'],
                        reused_no_move_replay=reused,changes_vs_no_move=changes(measured,answer['policies']['NO_MOVE']))
                    answer['v2_qualifier'] = qualifier
                    answer['compatibility'] = compatibility
                    answer['allowed_stocks'] = {n:[r[0] for r in rows] for n,rows in view['tables']['allowed'].items()}
                    answer['v2_order_scores'] = {n:{q:dict(shortage=sum(r['shortage'] for r in hours),
                        overflow=sum(r['overflow'] for r in hours)) for q,hours in orders.items()}
                        for n,orders in plan['hourly'].items()}
                    summaries[case_id] = answer
                    contexts.append((post,admitted,result_ref,reused,measured))
                    save_json(work/f'case_{index}_verification.json',dict(compatibility=compatibility,
                        v2_independent_verified=True,qualifier=qualifier,offered_population_hash=pop,
                        synthetic_inventory=True,real_demand_not_established=True))
                    del result,old_no
                    save_json(work/f'case_{index}_summary.json',answer)
            with meter.phase('normal_reader_and_publication'),ordered_work(meter,'cache',2500000):
                before = deepcopy(meter.budget['reservations'])
                for index,(post,admitted,ref,reused,expected) in enumerate(contexts):
                    cached = meter.payload(ref)
                    result = cached['result'] if reused else cached
                    validation.validate_replay(post,admitted,result)
                    if summary(post.capacities,result['ledger']) != expected: raise ValueError('cached reader outcome differs')
                    ordered.read_ordered(work/'plans'/str(index),cases[index])
                for key in ('solver_calls','replay_calls','candidate_rows','admission_calls'):
                    if meter.budget['reservations'].get(key,0)!=before.get(key,0): raise ValueError('cache repeated primary work')
                save_json(work/'comparison_summary.json',summaries)
                save_json(work/'independent_verification.json',dict(status='PASS_COMPLETE_D3_DEVELOPMENT_VERIFICATION',
                    cases=3,policies=12,nodes=35,normal_reader=True,extra_cache_solves=0,extra_cache_replays=0,
                    extra_source_parsing=0,criterion_unchanged=True))
                for name in ('comparison_summary.json','independent_verification.json'):
                    outputs[name] = meter.pin(work/name)
                meter.assert_unchanged()
                candidate_path = work/'candidate_manifest.json'
                save_json(candidate_path,dict(status='ACCEPTED_D3_JULY_DEVELOPMENT_EVALUATION',outputs=outputs,
                    result_refs=[ctx[2] for ctx in contexts],authorization_sha256=meter.budget['authorization_sha256'],
                    service_improvement_cases=sum(v['v2_qualifier']['qualifies'] for v in summaries.values())))
                candidate_ref = meter.pin(candidate_path)
                before = deepcopy(meter.budget['reservations'])
                if read_accepted(candidate_ref,meter) != summaries: raise ValueError('normal accepted reader differs')
                for key in ('solver_calls','replay_calls','candidate_rows','admission_calls'):
                    if meter.budget['reservations'].get(key,0)!=before.get(key,0): raise ValueError('accepted reader repeated work')
                candidate_path.replace(work/'accepted.json')
                save_json(work/'accepted_reader_receipt.json',dict(status='PASS_NORMAL_ACCEPTED_READER',
                    extra_solves=0,extra_replays=0,extra_admissions=0,extra_source_parsing=0))
        meter.check()
        accepted_ref = meter.pin(work/'accepted.json')
        old = deepcopy(meter.budget)
        meter.budget.update(status='CLOSED_D3_COMPLETE',continuous_elapsed_seconds=time.time()-meter.auth['activated_epoch'])
        save_json(meter.path,meter.budget,expected=old)
        save_json(work/'closure.json',dict(status='D3_JULY_DEVELOPMENT_COMPLETE',reservations=meter.budget['reservations'],
            phases=meter.budget['phases'],resources=meter.guard.measurements(),
            continuous_elapsed_seconds=meter.budget['continuous_elapsed_seconds'],prior_charges_preserved=True,
            accepted=accepted_ref))
        (work/'worker.lock').rename(work/'completed_owner.json')
        print('D3 complete; development evidence only. No further execution.',flush=True)
    except BaseException as exc:
        save_json(work/'failure.json',dict(type=type(exc).__name__,error=str(exc),
            elapsed=time.time()-meter.auth['activated_epoch'],reservations=meter.budget['reservations']))
        raise
    finally:
        meter.guard.stop()


if __name__ == '__main__':
    run(sys.argv[1])

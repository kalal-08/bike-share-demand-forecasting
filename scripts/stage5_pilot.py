"""Owner-authorized February-only Stage 5 pilot; never acquires source data."""

from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import psutil

from scripts.stage0_snapshot import ResourceGuard, save_json
from scripts.stage0_audit import digest
from src.v2.data.collections import _safe, _lookup
from src.v2.data.station_hour import contract_hash
from src.v2.contracts.scenario import Scenario, ReplaySource
from src.v2.operations.extraction import extract_once, classify_trips, publish_cache, read_cache, save_scoped_rows
from src.v2.operations.artifacts import run_scenario, implementation_hash

GIB=1024**3
LIMITS=dict(source_rows=1300000,source_bytes=256*1024**2,authentication_bytes=16*GIB,
    identity_keys=20000,identity_probes=500000,identity_selects=2000,derived_rows=8000000,
    outcome_rows=100000,extraction_attempts=1)
FINAL_SHA='44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc'
COHORT_SHA='b690012a60efc552cc8bb94e8de6d72da9689a1faec73899d951a1eb41146c6d'


class PilotMeter:
    def __init__(self,work):
        self.work=Path(work);self.auth=json.loads((self.work/'authorization.json').read_text(encoding='utf-8'))
        self.path=self.work/'budget.json';self.budget=json.loads(self.path.read_text(encoding='utf-8'))
        if self.budget['authorization_sha256']!=hashlib.sha256((self.work/'authorization.json').read_bytes()).hexdigest():
            raise ValueError('authorization identity differs')
        inherited=sum(p.stat().st_size for p in self.work.parent.rglob('*') if p.is_file() and not p.is_relative_to(self.work))
        # One worker owns Batch 2; fixed inherited bytes need no per-hash historical census.
        self.guard=ResourceGuard(self.work,max_seconds=self.auth.get('max_seconds',3600),max_rss=2*GIB,
            max_disk=self.auth.get('physical',{}).get('cumulative_stage5_disk',3*GIB)-inherited-16*1024**2,
            min_free=10*GIB,min_available_ram=512*1024**2)
        self.authenticated={};self.last_guard_check=0
        anchor=self.work/'authentication_recovery_anchor.json'
        if anchor.exists():
            saved=json.loads(anchor.read_text(encoding='utf-8'));ref=saved['checkpoint'];path=_safe(ref['path'],self.work)
            if hashlib.sha256(path.read_bytes()).hexdigest()!=ref['sha256']:raise ValueError('recovery proof differs')
            self.authenticated=json.loads(path.read_text(encoding='utf-8'))

    def persist(self,old):save_json(self.path,self.budget,expected=old)

    def reserve(self,name,count):
        if type(count) is not int or count<0 or self.budget['reservations'].get(name,0)+count>self.auth['limits'][name]:
            raise RuntimeError(name+' ceiling')
        old=deepcopy(self.budget);self.budget['reservations'][name]=self.budget['reservations'].get(name,0)+count
        self.persist(old)

    def check(self):
        if time.time()-self.auth['activated_epoch']>=self.auth.get('max_seconds',3600):raise RuntimeError('continuous pilot clock exhausted')
        now=time.monotonic()
        if now-self.last_guard_check>=.5:
            self.guard.check();self.last_guard_check=now

    def authenticate(self,ref,root):
        path=_safe(ref['path'],root);stat=path.stat();metadata=[stat.st_size,stat.st_mtime_ns,stat.st_ino]
        if self.authenticated.get(str(path))==[ref,metadata]:self.check();return path
        self.reserve('authentication_bytes',stat.st_size)
        if ref.get('bytes',stat.st_size)!=stat.st_size or digest(path,self.check)!=ref['sha256']:
            raise ValueError('authenticated input differs: '+str(path))
        after=path.stat()
        if metadata!=[after.st_size,after.st_mtime_ns,after.st_ino]:raise ValueError('input changed during authentication')
        self.authenticated[str(path)]=[ref,metadata]
        save_json(self.work/'authentication_checkpoint.json',self.authenticated)
        return path

    def assert_unchanged(self):
        for name,(_,metadata) in self.authenticated.items():
            stat=Path(name).stat()
            if metadata!=[stat.st_size,stat.st_mtime_ns,stat.st_ino]:raise ValueError('authenticated input changed')

    def reserve_identity_query(self,count):
        self.reserve('identity_probes',count);self.reserve('identity_selects',1)

    def note_identity_row(self):self.identity_returned+=1

    @contextmanager
    def phase(self,name):
        old=deepcopy(self.budget)
        if name in self.budget['phases']:
            self.budget.setdefault('prior_phase_attempts',[]).append(dict(name=name,**self.budget['phases'][name]))
        self.budget['phases'][name]=dict(status='STARTED',started_epoch=time.time());self.persist(old)
        started=time.monotonic()
        try:
            yield
        except BaseException:
            old=deepcopy(self.budget);self.budget['phases'][name].update(status='FAILED',seconds=time.monotonic()-started);self.persist(old)
            raise
        else:
            old=deepcopy(self.budget);self.budget['phases'][name].update(status='COMPLETE',seconds=time.monotonic()-started);self.persist(old)


def activate(repo,work):
    """Freeze authority and planning inputs before activating the continuous authentic clock."""
    if (work/'authorization.json').exists():raise ValueError('existing attempt requires explicit checkpoint recovery')
    if psutil.virtual_memory().available<GIB:raise RuntimeError('prelaunch RAM reserve')
    review=repo/'artifacts/v2/stage5/owner_trace_acceptance.json'
    accepted=json.loads(review.read_text(encoding='utf-8'))
    closure=json.loads((repo/'artifacts/v2/stage5/batch1_closure.json').read_text(encoding='utf-8'))
    matrix=json.loads((repo/'artifacts/v2/stage5/metadata_compatibility.json').read_text(encoding='utf-8'))
    if accepted['status']!='OWNER_ACCEPTED_BOTH_TRACES' or closure['tests']['passed']!=37:
        raise ValueError('foundation or owner acceptance unavailable')
    if len(matrix['months'])!=24 or any(r['compatibility']!='COMPATIBLE_METADATA_ONLY' for r in matrix['months']):
        raise ValueError('metadata compatibility prerequisite differs')
    stage2_path=repo/'data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json'
    stage2_closure=json.loads((repo/'artifacts/v2/stage2/stage2_v3_closure.json').read_text(encoding='utf-8'))
    if hashlib.sha256(stage2_path.read_bytes()).hexdigest()!=stage2_closure['accepted_manifest']['sha256']:
        raise ValueError('accepted Stage 2 manifest differs')
    stage2=json.loads(stage2_path.read_text(encoding='utf-8'))
    cohort_ref=stage2['outputs']['training_cohort.json'];cohort_path=Path(cohort_ref['path'])
    if hashlib.sha256(cohort_path.read_bytes()).hexdigest()!=cohort_ref['sha256']:raise ValueError('cohort pin differs')
    cohort=json.loads(cohort_path.read_text(encoding='utf-8'))
    if cohort['cohort_hash']!=COHORT_SHA or cohort['source_station_ids'][:3]!=['6140.05','5788.13','6233.04']:
        raise ValueError('ordered frozen cohort differs')
    origin=datetime(2026,2,15,5,tzinfo=timezone.utc);end=datetime(2026,2,16,5,tzinfo=timezone.utc)
    scenario=Scenario('february_no_move_v1',origin,end,{n:20 for n in cohort['source_station_ids'][:3]},
        {n:10 for n in cohort['source_station_ids'][:3]},42)
    save_json(work/'frozen_scenario.json',scenario.payload())
    code_files=[Path(__file__),repo/'src/v2/operations/extraction.py',repo/'src/v2/contracts/scenario.py']
    auth=dict(status='OWNER_APPROVED_BATCH2_CONDITIONAL_ACTIVATED',activated_epoch=time.time(),max_seconds=3600,
        limits=LIMITS,physical=dict(aggregate_rss=2*GIB,cumulative_stage5_disk=3*GIB,free_disk_reserve=10*GIB,
            prelaunch_available_ram=GIB,during_available_ram=512*1024**2,native_memory=512*1024**2,spill=GIB),
        lineage=dict(prior_batch1_budget_sha256=hashlib.sha256((work.parent/'batch1_synthetic_v1/budget.json').read_bytes()).hexdigest(),
            owner_trace_acceptance_sha256=hashlib.sha256(review.read_bytes()).hexdigest(),cohort=cohort_ref,
            cohort_hash=COHORT_SHA,final_collection_sha256=FINAL_SHA,planning_hash=scenario.planning_hash,
            implementation_hash=implementation_hash(),code_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in code_files}),
        scope='ONE_FEBRUARY_EXTRACTION_ONLY_NO_BATCH3_OR_STAGE6')
    save_json(work/'authorization.json',auth)
    save_json(work/'budget.json',dict(authorization_sha256=hashlib.sha256((work/'authorization.json').read_bytes()).hexdigest(),
        reservations={},phases={},status='ACTIVE',prior_charges_preserved=True))
    return scenario


def run(repo,work,scenario,meter):
    root=repo/'data/v2/stage1';manifests=[];ref=dict(path=str(root/'batch3_202609_recovery1/accepted/manifest.json'),sha256=FINAL_SHA)
    with meter.phase('input_authentication'):
        seen=set()
        while ref:
            path=meter.authenticate(ref,root)
            if str(path) in seen or len(seen)>=24:raise ValueError('identity chain differs')
            seen.add(str(path));m=json.loads(path.read_text(encoding='utf-8'))
            anchor=json.loads((path.parent.parent/'accounting.json').read_text(encoding='utf-8'))
            if m['format']!='SOURCE_ONCE_COLLECTION_V1' or anchor['status']!='COMPLETE' or anchor['accepted_manifest_sha256']!=ref['sha256']:
                raise ValueError('unaccepted identity generation')
            manifests.append(m);ref=m.get('parent')
        if len(manifests)!=24 or len({m['source_month'] for m in manifests})!=24:raise ValueError('collection membership differs')
        feb=next(m for m in manifests if m['source_month']=='2026-02')
        if len(feb['objects'])!=1:raise ValueError('February source partition differs')
        source=feb['objects'][0]
        if Path(source['path'])!=root/'batch3_202602/source.parquet' or source['bytes']!=218250169:
            raise ValueError('fixed source scope differs')
        predicted=sum(m['identity']['bytes'] for m in manifests)+source['bytes']
        if predicted+meter.budget['reservations'].get('authentication_bytes',0)>16*GIB:raise RuntimeError('authentication preflight ceiling')
        for m in manifests:meter.authenticate(m['identity'],root)
        meter.authenticate(source,root)
        save_json(work/'input_descriptor.json',dict(source=source,identity_generations=[m['identity'] for m in manifests],
            collection_sha256=FINAL_SHA,planning_hash=scenario.planning_hash,
            projected_rows=1219444,authentication_estimate_bytes=predicted,additional_disk_reservation_bytes=256*1024**2,
            physical_scope='FEBRUARY_SOURCE_ONLY',calendar_coverage='NOT_VERIFIED'))
    with meter.phase('single_source_extraction'):
        meter.reserve('extraction_attempts',1)
        save_json(work/'extraction_intent.json',dict(status='STARTED',source=source,zero_automatic_retries=True))
        rows,summary=extract_once(source['path'],scenario,meter,expected_rows=1219444)
        save_scoped_rows(work/'scoped_rows.json',rows);save_json(work/'extraction_summary.json',summary)
        for name in ['scoped_rows.json','extraction_summary.json']:
            p=work/name;meter.reserve('authentication_bytes',p.stat().st_size)
        save_json(work/'extraction_checkpoint.json',dict(status='COMPLETE',scoped_rows=dict(path=str(work/'scoped_rows.json'),
            bytes=(work/'scoped_rows.json').stat().st_size,sha256=digest(work/'scoped_rows.json',meter.check)),summary=summary))
        meter.assert_unchanged()
    with meter.phase('pinned_identity_classification'):
        keys={r['ride_id_dedup_key'] for r in rows if r['ride_id_dedup_key'] is not None}
        meter.reserve('identity_keys',len(keys));meter.identity_returned=0
        decisions=_lookup(manifests,keys,meter=meter)
        meter.reserve('derived_rows',2*len(rows))
        trips=classify_trips(rows,decisions)
        save_json(work/'identity_decisions.json',{key:dict(content_sha256=bytes(v[0]).hex(),first_record=v[1],
            conflict=v[2],occurrences=v[3]) for key,v in decisions.items()})
    with meter.phase('event_cache_publication'):
        cache_dir=work/'event_cache';cache_dir.mkdir()
        source_identity=contract_hash([m['identity'] for m in manifests])
        cache=publish_cache(cache_dir,scenario,trips,ReplaySource(FINAL_SHA,source_identity,'FEBRUARY_SOURCE_ONLY'),summary,meter)
        save_json(work/'event_cache_ref.json',cache)
    with meter.phase('no_move_replay_and_independent_validation'):
        loaded=read_cache(cache,cache_dir,meter);admission=loaded['admission']
        if len(admission.trips)>20000 or len(admission.events)>40000:raise RuntimeError('admitted replay ceiling')
        meter.reserve('derived_rows',len(trips)+3*len(admission.events));meter.reserve('outcome_rows',len(admission.events))
        result=run_scenario(work/'runs','no_move_v1',scenario,admission,check=meter.check,meter=meter)
        if result['validation']['status']!='PASS_SYNTHETIC_REPLAY':raise ValueError('independent replay proof unavailable')
    with meter.phase('cache_and_acceptance'):
        meter.assert_unchanged();before=dict(meter.budget['reservations'])
        cached=run_scenario(work/'runs','no_move_v1',scenario,admission,check=meter.check,meter=meter)
        if not cached['cache_hit'] or cached['manifest']!=result['manifest']:raise ValueError('normal accepted cache differs')
        if meter.budget['reservations'].get('source_rows')!=before['source_rows']:raise ValueError('cache reparsed source')
        acceptance=dict(status='BATCH2_PASS_RESEARCH_SCOPE',event_cache=cache,replay_manifest=result['manifest'],
            planning_hash=scenario.planning_hash,replay_hash=admission.replay_hash,source_reconciliation=loaded['reconciliation'],
            no_move_outcomes=result['result']['summary'],final_stock=result['result']['final_stock'],
            validation=result['validation'],zero_source_reparse_cache=True,compatibility_scope='24_MONTHS_METADATA_ONLY',
            replayed_source_months=['2026-02'],full_stage5_pass=False,calendar_coverage='NOT_VERIFIED',physical_identity='NOT_VERIFIED')
        save_json(work/'accepted_manifest.json',acceptance)
    return acceptance


def main():
    repo=Path(__file__).resolve().parents[1];work=repo/'data/v2/stage5/batch2_february_v1'
    if '--resume-authentication' in sys.argv:
        if not (work/'authentication_recovery_anchor.json').exists() or (work/'extraction_intent.json').exists():
            raise ValueError('only authenticated pre-extraction recovery is supported')
        old=json.loads((work/'worker_original.json').read_text(encoding='utf-8'))
        try:
            if psutil.Process(old['pid']).create_time()==old['created']:raise ValueError('original worker still live')
        except psutil.NoSuchProcess:pass
        s=json.loads((work/'frozen_scenario.json').read_text(encoding='utf-8'))
        scenario=Scenario(s['scenario_id'],datetime.fromisoformat(s['origin']),datetime.fromisoformat(s['end']),
            s['capacities'],s['initial_stock'],s['seed'],s['tie_order'])
    else:scenario=activate(repo,work)
    meter=PilotMeter(work);lease=work/'worker.json'
    save_json(lease,dict(pid=os.getpid(),created=psutil.Process().create_time(),status='RUNNING'))
    try:
        meter.guard.start();result=run(repo,work,scenario,meter)
        old=deepcopy(meter.budget);meter.budget.update(status='BATCH2_ACCEPTED',elapsed_seconds=time.time()-meter.auth['activated_epoch'],
            resources=meter.guard.measurements());meter.persist(old)
        save_json(work/'worker_completion.json',dict(status='COMPLETE',pid=os.getpid()))
        print(json.dumps(result,indent=2))
    except BaseException as exc:
        old=deepcopy(meter.budget);meter.budget.update(status='BLOCKED',error=str(exc),elapsed_seconds=time.time()-meter.auth['activated_epoch'],
            resources=meter.guard.measurements());meter.persist(old)
        save_json(work/'worker_failure.json',dict(error=str(exc),type=type(exc).__name__));raise
    finally:meter.guard.stop()


if __name__=='__main__':main()

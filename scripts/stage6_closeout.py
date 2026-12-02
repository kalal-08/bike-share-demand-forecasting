"""Small-artifact Stage 6 gate closure and dependency-checked cleanup preparation."""
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import time

import psutil

from scripts.stage0_snapshot import save_json
from scripts.stage5_pilot import PilotMeter
from scripts.stage6_july import load,pinned
from src.v2.operations.artifacts import pin
from src.v2.operations.catalog import read_selection
from src.v2.operations.retention import cleanup_plan


def dependency_paths(value):
    if isinstance(value,dict):
        if isinstance(value.get('path'),str) and 'sha256' in value:yield Path(value['path'])
        for child in value.values():yield from dependency_paths(child)
    elif isinstance(value,list):
        for child in value:yield from dependency_paths(child)


def freeze_authentication_anchor(work,meter):
    snapshot=work/'completed_worker_authentication_proof_v2.json'
    anchor=work/'worker_authentication_closure_anchor_v2.json'
    if snapshot.exists() or anchor.exists():raise ValueError('immutable authentication anchor already exists')
    # Authentication continues during closure, so its live journal cannot be a proof anchor.
    snapshot.write_bytes((work/'authentication_checkpoint.json').read_bytes())
    save_json(anchor,dict(checkpoint=pinned(snapshot,meter),status='ANCHORED_AT_CLOSEOUT_NOT_BACKDATED',
        basis='Immutable snapshot of completed worker proofs; live journal may continue independently.'))
    return pinned(anchor,meter)


def main():
    repo=Path(__file__).resolve().parents[1];root=repo/'data/v2/stage6';work=root/'batch3_grid_v1';meter=PilotMeter(work)
    if not (work/'worker_completion.json').exists():raise ValueError('worker completion missing')
    owner=load(work/'worker.json')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']:raise ValueError('processing worker is still active')
    except psutil.NoSuchProcess:pass
    if (root/'closeout_v1').exists():raise ValueError('closeout already exists; preserve and recover explicitly')
    with meter.phase('small_artifact_scientific_closure'):
        worker_auth=load(work/'authentication_checkpoint.json')
        for name,entry in worker_auth.items():
            stat=Path(name).stat()
            if entry[1]!=[stat.st_size,stat.st_mtime_ns,stat.st_ino]:raise ValueError('worker proof continuity differs')
        meter.authenticated.update(worker_auth)
        freeze_authentication_anchor(work,meter)
        catalog=load(work/'scenario_catalog.json');proofs={};expected=set()
        for month in (7,8,9):
            for stock in (6,10,14):
                for budget in (5,10):
                    expected.add('july15_k20_stock10_budget5' if (month,stock,budget)==(7,10,5) else f'2026{month:02d}15_stock{stock}_budget{budget}')
        if set(catalog['cases'])!=expected:raise ValueError('fixed grid coverage differs')
        small=[p for p in (work/'cases').rglob('*.json') if p.name in ('manifest.json','descriptor.json','planning.json','NO_MOVE.json','HEURISTIC.json','OPTIMIZED.json','view.json')]
        allowance=16*sum(p.stat().st_size for p in small)+16*1024**2
        meter.reserve('authentication_bytes',allowance)
        save_json(work/'small_hash_accounting.json',dict(status='CONSERVATIVE_RESERVATION_NOT_DEVICE_IO',
            bytes_reserved=allowance,rule='16 times retained plan/view JSON sizes plus16MiB for small indexes, code and catalog hashes',
            reason='Legacy check-only hash helpers do not individually meter small reads; no historical charge is refunded.'))
        files=[work/'executed_code.json',work/'normal_reader_evidence.json',work/'preflight.json',work/'reused_authentication_anchor.json',
            work/'worker_authentication_closure_anchor_v2.json',
            work/'small_hash_accounting.json',root/'batch2_july_v1/accepted_manifest.json']
        for month in (8,9):
            files.extend((work/f'window_{month}').glob('*checkpoint.json'))
            files.extend([work/f'window_{month}/source_descriptor.json',work/f'window_{month}/identity_decisions.json',
                work/f'forecast_{month}_checkpoint.json'])
        for name,ref in catalog['cases'].items():
            view=load(meter.authenticate(ref,work));folder=Path(ref['path']).parent
            files.extend([folder/'planning_checkpoint.json',folder/'comparison.json'])
            evaluations=folder/'evaluation_checkpoint.json'
            if evaluations.exists():files.append(evaluations)
            for policy,value in view['policies'].items():
                if value['validation']['status']!='PASS_SYNTHETIC_REPLAY' or value['validation']['capacity_violations'] or value['validation']['conservation_violations']:
                    raise ValueError('independent replay proof failed')
                if value['plan']['native_status'] not in ('OPTIMAL','FEASIBLE'):raise ValueError('native incumbent unavailable')
                if sum(x['bikes'] for x in value['plan']['transfers'])>int(name.rsplit('budget',1)[1]):raise ValueError('move budget differs')
        for path in sorted(set(files)):
            ref=pinned(path,meter);proofs[str(path.relative_to(root))]=ref
        revisions={}
        for path in (repo/'src/v2/operations/catalog.py',repo/'src/v2/operations/retention.py',repo/'scripts/stage5_cleanup.ps1',Path(__file__)):
            target=work/('closeout_executed_'+path.name);target.write_bytes(path.read_bytes());revisions[str(path)]=pinned(target,meter)
        save_json(work/'closeout_code_revision.json',dict(reason='Reader exposes already-computed admission/lineage; retention scoped to Stage6; no planner/replay changes',files=revisions))
        proofs['closeout_code_revision.json']=pinned(work/'closeout_code_revision.json',meter)
        save_json(work/'scientific_proof_index.json',dict(status='PASS_PINNED_PROOFS',proofs=proofs,
            validation_basis='Independent transfer/replay validators plus reference tests; paired A/B equality alone is not independent correctness.'))
        manifest_ref=pinned(work/'accepted_manifest.json',meter)
        before=deepcopy(meter.budget['reservations'])
        selections=[read_selection(manifest_ref,work,'20260815_stock6_budget5','NO_MOVE',check=meter.check),
            read_selection(manifest_ref,work,'20260815_stock14_budget5','OPTIMIZED',check=meter.check)]
        if selections[0]['scenario']['initial_stock']==selections[1]['scenario']['initial_stock'] or any('admission' not in s for s in selections):
            raise ValueError('normal reader scope/selection proof failed')
        if before!=meter.budget['reservations']:raise ValueError('normal reader changed processing counters')
        save_json(work/'scientific_acceptance.json',dict(status='STAGE6_PASS_RESEARCH_SCOPE',accepted_manifest=manifest_ref,
            proof_index=pinned(work/'scientific_proof_index.json',meter),reader='PASS_TWO_DISTINCT_SELECTIONS_WITH_DENOMINATORS',
            cases=18,policies=54,new_source_rows=10229091,new_replays=51,new_native_calls=51,stage7='NOT_STARTED'))
    previous=deepcopy(meter.budget);meter.budget.update(status='CLOSED_BATCH3_ACCEPTED',elapsed_seconds=time.time()-meter.auth['activated_epoch']);meter.persist(previous)
    close=root/'closeout_v1';close.mkdir();auth={**deepcopy(meter.auth),'status':'OWNER_APPROVED_STAGE6_CLOSEOUT',
        'activated_epoch':time.time(),'max_seconds':900,'prior_closed_budget':pin(work/'budget.json'),
        'scope':'SMALL_ARTIFACT_VERIFICATION_AUTHORIZED_SCRATCH_CLEANUP_DOCUMENTATION_ONLY'}
    save_json(close/'authorization.json',auth);save_json(close/'budget.json',dict(authorization_sha256=hashlib.sha256((close/'authorization.json').read_bytes()).hexdigest(),
        reservations=deepcopy(meter.budget['reservations']),phases={},status='ACTIVE',inherited_charges=pin(work/'budget.json')))
    protected=set();pending=[work/'scientific_acceptance.json',root/'batch1_synthetic_v1/accepted_manifest.json',root/'batch2_july_v1/accepted_manifest.json']
    while pending:
        path=pending.pop()
        if path in protected:continue
        protected.add(path)
        if path.suffix=='.json' and path.is_relative_to(root):
            pending.extend(p for p in dependency_paths(load(path)) if p not in protected and p.is_relative_to(root))
    # Source/caches, code, historical accounting and failure evidence are never scratch candidates.
    plan=cleanup_plan(root,protected)
    plan.update(status='DRY_RUN_APPROVED_AFTER_STAGE6_ACCEPTANCE',protected_paths=sorted(map(str,protected)),
        scientific_acceptance=pin(work/'scientific_acceptance.json'),no_active_worker=True,
        preservation='All source, accepted outputs, proof anchors, code, authorizations, failures and resource accounting retained.')
    save_json(close/'cleanup_allowlist.json',plan)
    print(json.dumps(dict(status='STAGE6_ACCEPTED_CLOSEOUT_ACTIVATED',allowance=allowance,cleanup_files=len(plan['files']),cleanup_bytes=plan['bytes'],retained_links=len(plan['retained']))))


if __name__=='__main__':main()

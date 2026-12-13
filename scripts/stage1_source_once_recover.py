"""Verify a built May identity after a sampler-only fix; never allocate a replacement."""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from scripts.stage0_audit import digest, LimitExceeded
from scripts.stage0_snapshot import save_json
from src.v2.data import collections as logical
from src.v2.data import source_once_integration as integration

ROOT=Path(__file__).resolve().parents[1]
CANDIDATE_SHA256='af052eff5e2b4f95f07d03c521305b7468a7650ee1a061fe64e5db9160b30232'


def authenticate_checkpoint(work,parent,month,total,guard):
    """Authenticate a completed build descriptor without treating it as acceptance."""
    work=logical._safe(work,guard.path)
    state=json.loads((work/'accounting.json').read_text())
    if state.get('status') not in {'PENDING','COMPLETE'}:
        raise ValueError('library state cannot authenticate a built checkpoint')
    descriptor=logical._authenticate(dict(path=str(work/'identity_descriptor.json'),
        sha256=state['identity_descriptor_sha256']),guard.path,guard.check)
    value=json.loads(descriptor.read_text())
    if (value.get('format')!=logical.FORMAT or value.get('parent')!=parent
            or value.get('source_month')!=month or value.get('total_rows')!=total
            or value.get('policies')!=integration.POLICIES
            or value.get('root')!=str(guard.path.resolve())
            or Path(value['identity']['path']).resolve()!=work/'identity.sqlite'
            or value.get('source_proof')!=state.get('source_proof')):
        raise ValueError('built checkpoint membership, interpretation or identity differs')
    logical._authenticate(value['identity'],guard.path,guard.check)
    proof=json.loads(logical._authenticate(value['source_proof'],guard.path,guard.check).read_text())
    if (proof.get('canonical_inputs')!=value['objects'] or proof.get('policies')!=value['policies']
            or proof.get('source_snapshot_complete') is not True
            or any(m.get('eof') is not True or m.get('crc_status')!='PASS' for m in proof['members'])):
        raise ValueError('built checkpoint has no complete authenticated source proof')
    return dict(descriptor=logical._pin(descriptor,guard.check),identity=value['identity'],
        source_proof=value['source_proof'],total_rows=total,new_identity_builds=0,
        independent_verification='NOT_IMPLIED_BY_CHECKPOINT_AUTHENTICATION')


def main():
    import psutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-approved-may-checkpoint-recovery',action='store_true',required=True)
    parser.parse_args()
    reports=ROOT/'artifacts/v2/ingest';stage=ROOT/'data/v2/stage1'
    authority=reports/'may_june_source_once_authorization.json'
    grant=json.loads(authority.read_text());auth=logical._pin(authority,lambda:None)
    preflight=json.loads((reports/'may_june_source_once_preflight.json').read_text())
    if preflight['authorization']!=auth:raise ValueError('authority differs from admitted source scope')
    spec=grant['months']['2026-05'];work=ROOT/spec['work']
    if (work/'resource_stop.json').exists():raise LimitExceeded('terminal resource boundary remains binding')
    # remaining_clock refuses a matching live owner and retains every closed charge.
    base,remaining=integration.remaining_clock(work,spec['max_seconds'])
    if remaining<=2:raise LimitExceeded('no remaining May recovery time')
    if psutil.virtual_memory().available<grant['limits']['min_available_start']:
        raise LimitExceeded('available RAM below approved launch reserve')
    state=json.loads((work/'budget.json').read_text())
    if state.get('status')=='COMPLETE':raise ValueError('May is already accepted; do not repeat completed work')
    lock=stage/'source_once_writer.lock'
    if lock.exists():
        owner=json.loads(lock.read_text())
        if not isinstance(owner,dict) or 'pid' not in owner or 'created' not in owner:raise ValueError('unknown writer lock')
        try:
            if psutil.Process(owner['pid']).create_time()==owner['created']:
                raise ValueError('a source-once writer is still active')
        except psutil.NoSuchProcess:pass
    if not state.get('initial_build_reserved') or not (work/'identity_descriptor.json').exists():
        raise ValueError('verification-only recovery requires a completed initial identity build')
    scratch=logical._safe(work/'duckdb_tmp',stage)
    if scratch.exists() and any(scratch.iterdir()):
        raise ValueError('retained spill requires separately owned verification scratch; delete nothing')
    limits=dict(grant['limits'],new_pilot_bytes=grant['limits']['combined_new_bytes'])
    guard=integration.IntegrationGuard(stage,work,limits,remaining,
        owned_paths=[ROOT/m['work'] for m in grant['months'].values()],month_bytes=spec['new_bytes'])
    guard.started-=2
    attempt=len(list(work.glob('launch-*.json')))+1
    save_json(work/f'launch-{attempt:03d}.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),
        boot_time=psutil.boot_time(),started_monotonic=guard.started,prior_charged_seconds=base,
        authorization=auth,scope='BUILT_IDENTITY_VERIFICATION_ONLY_SAMPLER_FIX'))
    passed=False
    try:
        guard.start()
        old_path=work/'executed_code-revision-002.json'
        old=json.loads(old_path.read_text())
        pilot=ROOT/'src/v2/data/april_pilot.py'
        candidate=work/'sampler_candidate/april_pilot.py'
        validation=json.loads((candidate.parent/'validation.json').read_text())
        if (digest(pilot,guard.check)!=CANDIDATE_SHA256 or digest(candidate,guard.check)!=CANDIDATE_SHA256
                or validation.get('returncode')!=0 or validation.get('candidate_sha256')!=CANDIDATE_SHA256):
            raise ValueError('only the independently tested sampler candidate is authorized here')
        for name,pin in old.items():
            if Path(name).resolve()!=pilot.resolve():
                logical._authenticate(pin,ROOT,guard.check)
            elif not any(digest(p,guard.check)==pin['sha256']
                    for p in (work/'executed_code-revision-002').glob('*-april_pilot.py')):
                raise ValueError('original executed guard code is not preserved')
        parent=dict(path=str(stage/'source_once_april_pilot_2/accepted/manifest.json'),bytes=2263,
            sha256='1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06')
        checkpoint=authenticate_checkpoint(work,parent,'2026-05',spec['total_rows'],guard)
        receipt=work/f'verification-recovery-{attempt:03d}.json'
        if receipt.exists():raise ValueError('recovery execution namespace is immutable')
        shutil.copy2(Path(__file__),work/f'executed-recovery-{attempt:03d}.py')
        save_json(receipt,dict(authority=auth,original_execution=logical._pin(old_path,guard.check),
            resource_adapter=logical._pin(pilot,guard.check),operator=logical._pin(Path(__file__),guard.check),
            checkpoint=checkpoint,remaining_seconds=remaining,new_initial_builds=0))
        result=integration.integrate_month(work,stage/'may_initial',preflight['results']['2026-05']['proof'],
            parent,spec['identity_bytes'],guard)
        result.update(resources=guard.measurements(),authorization=auth,month='2026-05')
        save_json(work/'result.json',result)
        save_json(reports/'source_once_2026-05_result.json',result)
        passed=True
    finally:
        state=json.loads((work/'budget.json').read_text())
        charge=max(state['charged_seconds'],base+guard.measurements()['runtime_seconds'])
        state.update(charged_seconds=charge,authentic_seconds=max(state.get('authentic_seconds',0),
            charge-state.get('synthetic_reserved_seconds',0)-state.get('prior_import_failure_reserved_seconds',0)))
        save_json(work/'budget.json',state)
        save_json(work/f'attempt-{attempt:03d}-closure.json',dict(charged_seconds=charge,
            resources=guard.measurements(),new_identity_builds=0,new_row_reservations=0))
        guard.stop()
    if passed:
        sys.argv=[sys.argv[0],'--execute-approved-may-june','--resume-checkpoints']
        integration.main()  # Accepted May is reused; June keeps its separate unchanged grant.


if __name__=='__main__':main()

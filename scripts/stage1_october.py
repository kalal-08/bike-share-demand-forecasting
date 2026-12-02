"""Execute only the owner's fixed October grant; no implicit next month or cleanup."""

import argparse
import hashlib
import json
import os
import shutil
import threading
import time
from pathlib import Path

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import save_json
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data import acquire, collections as logical, fresh
from src.v2.data.april_pilot import PilotGuard, disk_census
from src.v2.data.ingest import timed_operation

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'data/v2/stage1/october_202410_1'
AUTH=ROOT/'artifacts/v2/ingest/october_authorization_v1.json'
PARENT=ROOT/'data/v2/stage1/source_once_june_v2/accepted/manifest.json'
PARENT_HASH='a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4'
RAW=ROOT/'data/raw/202410-citibike-tripdata.zip'


class OctoberGuard(PilotGuard):
    """Charge owned raw files outside Stage 1 without moving accepted archives."""
    def __init__(self,work,grant,external):
        self.grant=grant;self.external=tuple(Path(p).absolute() for p in external)
        self.peak_external=0;self.peak_all_owned=0;self.last_progress=0
        limits=dict(max_rss=grant['max_aggregate_rss'],total_stage1_bytes=grant['stage1_total_bytes'],
            min_free=grant['min_free_bytes'],min_available_runtime=grant['min_available_runtime'],
            new_pilot_bytes=grant['new_owned_bytes_all_paths'],original_baseline_bytes=grant['stage1_original_baseline_bytes'],
            additional_stage1_bytes=grant['stage1_additional_bytes'])
        remaining=grant['task_start_epoch']+grant['execution_seconds']-time.time()-grant['closeout_reserved_seconds']
        if remaining<=0:raise LimitExceeded('October execution allowance exhausted; closeout only')
        super().__init__(Path(work).parent,Path(work),limits,remaining)

    def _external_bytes(self):
        total=0
        for path in self.external:
            if path.exists():
                if path.is_symlink() or path.is_junction() or not path.is_file():
                    raise ValueError('owned raw path is not an ordinary file')
                total+=path.stat().st_size
        return total

    def _sample(self):
        sampled=super()._sample()
        if sampled:
            external=self._external_bytes()
            owned=sum(self.sampled_owned_sizes.values())+external
            self.peak_external=max(self.peak_external,external);self.peak_all_owned=max(self.peak_all_owned,owned)
            if owned>=self.grant['new_owned_bytes_all_paths']-16*1024**2:
                raise LimitExceeded('October all-path owned disk ceiling')
        return sampled

    def reserve_additional(self,growth):
        super().reserve_additional(growth)
        total,owned,temporary,sizes=disk_census(self.path,self.owned_paths)
        if owned+self._external_bytes()+growth>=self.grant['new_owned_bytes_all_paths']-16*1024**2:
            raise LimitExceeded('October all-path disk reservation')

    def begin_phase(self,name,estimate,reason,workload,recovery):
        self.check()
        remaining=self.grant['task_start_epoch']+self.grant['execution_seconds']-time.time()
        if estimate+self.grant['closeout_reserved_seconds']>remaining:
            raise LimitExceeded(f'phase {name} estimate plus closeout exceeds remaining runtime')
        state=json.loads((self.work/'budget.json').read_text())
        history=state.setdefault('phase_reservations',[])
        history.append(dict(name=name,estimated_seconds=estimate,workload=workload,reason=reason,
            recovery=recovery,started_epoch=time.time(),remaining_total_seconds=remaining))
        save_json(self.work/'budget.json',state)
        print(json.dumps(dict(phase=name,estimate_seconds=estimate,workload=workload)),flush=True)

    def progress(self,phase,completed,**details):
        if time.monotonic()-self.last_progress<30:return
        self.last_progress=time.monotonic()
        state=json.loads((self.work/'budget.json').read_text())
        state['progress']=dict(phase=phase,completed=completed,epoch=time.time(),**details)
        save_json(self.work/'budget.json',state)
        print(json.dumps(state['progress']),flush=True)

    def measurements(self):
        return dict(super().measurements(),sampled_peak_external_raw_bytes=self.peak_external,
            sampled_peak_all_owned_bytes=self.peak_all_owned,
            charged_goal_elapsed_seconds=time.time()-self.grant['task_start_epoch'])


def amend(work,**values):
    path=work/'budget.json';old=json.loads(path.read_text());new=dict(old,**values)
    save_json(path,new,expected=old)


def finish_acceptance(work,ref,guard):
    """Recover public authentication and closeout independently of parsing/building."""
    work=Path(work);state=json.loads((work/'budget.json').read_text())
    if state.get('status')!='COMPLETE' or state.get('accepted_manifest_sha256')!=ref['sha256']:
        raise ValueError('finalization requires the matching accepted budget')
    result_pin=state['reconciliation']
    proof_path=logical._authenticate(result_pin,work,guard.check)
    proof=json.loads(proof_path.read_text())
    if proof.get('status')!='PASS' or proof.get('manifest')!=ref:
        raise ValueError('finalization reconciliation proof differs')
    with timed_operation(work,'public_cache_zero_source_reparse'):
        logical._chain(ref,guard.check)
    value=dict(status='SOURCE_SNAPSHOT_ONLY_PASS',accepted=ref,
        reconciliation=result_pin,resources=guard.measurements(),budgets=state,cleanup='NOT_YET_EXECUTED')
    manifest=json.loads(Path(ref['path']).read_text());value['parent']=manifest['parent']
    if not (work/'result.json').exists():save_json(work/'result.json',value)
    else:
        existing=json.loads((work/'result.json').read_text())
        if existing['accepted']!=ref or existing['reconciliation']!=result_pin:
            raise ValueError('existing closeout result differs')
        value=existing
    amend(work,finalized=True,public_cache_verified=True)
    return value


def execute():
    grant=json.loads(AUTH.read_text());grant_hash=digest(AUTH,lambda:None)
    state=json.loads((WORK/'budget.json').read_text())
    if state['task_start_epoch']!=grant['task_start_epoch'] or state['cumulative_inherited_rows']!=22516000:
        raise ValueError('October inherited authority/accounting differs')
    if (WORK/'resource_stop.json').exists():raise ValueError('retained resource stop requires review')
    if (WORK.parent/'source_once_writer.lock').exists():raise ValueError('existing writer lock blocks launch')
    if __import__('psutil').virtual_memory().available<grant['min_available_start']:
        raise LimitExceeded('available launch RAM below approved reserve')
    guard=OctoberGuard(WORK,grant,[RAW,RAW.with_suffix(RAW.suffix+'.october.partial')])
    guard.check()
    gate=dict(path=str((WORK/'budget.json').resolve()),authorization_sha256=grant_hash)
    if state.get('status')=='COMPLETE':
        ref=logical._pin(WORK/'accepted/manifest.json',guard.check)
        guard.start()
        try:finish_acceptance(WORK,ref,guard)
        finally:guard.stop()
        print(json.dumps(dict(status='ACCEPTED_CLOSEOUT_VERIFIED',accepted=ref)),flush=True);return
    amend(WORK,status='PENDING',authorization_sha256=grant_hash)
    def charge(kind,n):
        state=json.loads((WORK/'budget.json').read_text())
        key='downloaded_payload_reserved_bytes' if kind=='payload' else kind
        ceiling=grant['downloaded_payload_bytes'] if kind=='payload' else grant['archive_http_attempts']
        if state.get(key,0)+n>ceiling:raise LimitExceeded(f'October {kind} allowance')
        state[key]=state.get(key,0)+n;save_json(WORK/'budget.json',state)
    def reserve(n):
        state=json.loads((WORK/'budget.json').read_text())
        count=state['reserved_rows']+n
        if count>grant['additional_row_reservations'] or count+state['cumulative_inherited_rows']>grant['cumulative_row_ceiling']:
            raise LimitExceeded('October cumulative row reservation ceiling')
        amend(WORK,reserved_rows=count)
    guard.start()
    try:
        with timed_operation(WORK,'parent_authentication'):
            parent=dict(path=str(PARENT),sha256=PARENT_HASH)
            parents=logical._chain(parent,guard.check)
        metadata=json.loads((WORK/'official-metadata.json').read_text())
        head=metadata['requests'][0];observed=metadata['requests'][1]
        remote=dict(url=head['url'],bytes=int(head['headers']['Content-Length']),etag=head['headers']['ETag'])
        if not (WORK/'transfer_complete.json').exists():
            guard.begin_phase('acquisition',900,'Observed 1.01-GB archive; finite transfer slices',remote['bytes'],
                'Authenticated entity/prefix; at most three HTTP attempts')
            guard.reserve_additional(remote['bytes']+16*1024**2)
        with timed_operation(WORK,'acquisition'):
            transfer=acquire.download(RAW,WORK,remote,charge,guard.check)
        with RAW.open('rb') as stream:
            stream.seek(-observed['payload_bytes'],2)
            if hashlib.sha256(stream.read()).hexdigest()!=observed['payload_sha256']:
                raise ValueError('complete archive differs from official suffix observation')
        limits=Limits(max_rows=grant['additional_row_reservations'],max_seconds=grant['execution_seconds'],
            max_disk=grant['new_owned_bytes_all_paths'])
        spec_path=WORK/'archive_spec.json'
        if spec_path.exists():
            value=json.loads(spec_path.read_text())
            if value['sha256']!=transfer['sha256']:raise ValueError('archive spec identity differs')
        else:
            guard.begin_phase('member_byte_integrity',180,'Hash and CRC admitted bytes before rows',len(observed['members']),
                'Complete member pins before parse')
            with timed_operation(WORK,'member_byte_integrity'):
                value=fresh.inspect_source(RAW,'2024-10',remote['url'],limits,guard.check,
                    observed_members=observed['members'])
                save_json(spec_path,value)
        spec=ArchiveSpec.from_dict(value)
        if not (WORK/'source_proof.json').exists():
            guard.begin_phase('source_parse',1800,'Bounded 16,384-row groups; no second parse',remote['bytes'],
                'Only complete source object and EOF proof are resumable')
        with timed_operation(WORK,'source_parse'):
            proof=fresh.parse_source(WORK,spec,limits,guard,reserve,first=parents[0]['total_rows']+1,budget_gate=gate)
        source=json.loads(Path(proof['path']).read_text())
        amend(WORK,source_csv_rows_parsed=sum(m['parsed_rows'] for m in source['members']),
            downloaded_payload_observed_bytes=metadata['requests'][1]['payload_bytes']+transfer['bytes'])
        ordered_path=WORK/'ordered_source_proof.json'
        with timed_operation(WORK,'logical_ordering'):
            if ordered_path.exists():ordered=logical._pin(ordered_path,guard.check)
            else:
                reader=logical.prepare_reader(WORK,source,guard,first=parents[0]['total_rows']+1)
                save_json(ordered_path,dict(source,logical_reader=reader,original_source_proof=proof))
                ordered=logical._pin(ordered_path,guard.check)
        if not (WORK/'identity_descriptor.json').exists():
            state=json.loads((WORK/'budget.json').read_text())
            if state['initial_identity_build_reserved']:raise ValueError('initial identity build already consumed')
            amend(WORK,initial_identity_build_reserved=True)
        with timed_operation(WORK,'identity_and_independent_verification'):
            ref=logical.publish_collection(WORK,ordered,guard,parent=parent,identity_bytes=grant['identity_bytes'])
        manifest=json.loads(Path(ref['path']).read_text())
        result_path=WORK/'reconciliation.json'
        if not result_path.exists():
            guard.begin_phase('endpoint_reconciliation',1200,'New-month stream plus only affected parent lookups',source['members'],
                'Completed exact reconciliation is pinned; partial scan may restart without CSVs')
            with timed_operation(WORK,'endpoint_reconciliation'):
                previous=json.loads((ROOT/'artifacts/v2/ingest/completion_2026-06_result.json').read_text())
                if previous['accepted']!=logical._pin(PARENT,guard.check):
                    raise ValueError('parent outcome evidence differs from pinned June manifest')
                result=fresh.reconcile_month(manifest,parents,WORK,guard,previous['equivalence']['row_outcomes'])
                save_json(result_path,dict(result,manifest=ref,verifier_sha256=digest(Path(fresh.__file__),guard.check)))
        result=json.loads(result_path.read_text())
        if result['manifest']!=ref or result['verifier_sha256']!=digest(Path(fresh.__file__),guard.check):
            raise ValueError('reconciliation checkpoint dependency differs')
        with timed_operation(WORK,'candidate_cache_zero_source_reparse'):
            cached=logical.publish_collection(WORK,ordered,guard,parent=parent,identity_bytes=grant['identity_bytes'])
            if cached!=ref:raise ValueError('candidate cache manifest differs')
        amend(WORK,status='COMPLETE',accepted_manifest_sha256=ref['sha256'],cache_reuse_verified=True,
            reconciliation=logical._pin(result_path,guard.check))
        finish_acceptance(WORK,ref,guard)
        print(json.dumps(dict(status='SOURCE_SNAPSHOT_ONLY_PASS',accepted=ref)),flush=True)
    except BaseException as exc:
        state=json.loads((WORK/'budget.json').read_text())
        state.setdefault('failures',[]).append(dict(epoch=time.time(),type=type(exc).__name__,error=str(exc)))
        if state['status']!='COMPLETE' or not state.get('cache_reuse_verified'):
            state['status']='BLOCKED'
        state['resources']=guard.measurements();save_json(WORK/'budget.json',state)
        raise
    finally:
        guard.stop()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute',action='store_true',required=True)
    parser.parse_args()
    execute()

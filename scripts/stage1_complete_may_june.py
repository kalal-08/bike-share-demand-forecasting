"""Completion-authorized May/June recovery with unchanged physical safeguards."""

import json
import argparse
import os
import shutil
import threading
import time
from pathlib import Path

import psutil

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json
from src.v2.data import collections as logical
from src.v2.data.april_pilot import PilotGuard
from src.v2.data.cached_batches import disk_bytes
from scripts.stage1_source_once_recover import authenticate_checkpoint

ROOT=Path(__file__).resolve().parents[1]


def load_authority(root):
    """Accept only the recorded owner amendment and unchanged closed grants."""
    path=root/'artifacts/v2/ingest/may_june_completion_authorization_v2.json'
    authority=logical._pin(path,lambda:None);grant=json.loads(path.read_text())
    diagnostic=root/'data/v2/stage1/source_once_may_runtime_v2/diagnostic-001-launch.json'
    if (json.loads(diagnostic.read_text())['authority']!=authority
            or grant['status']!='OWNER_APPROVED'
            or grant['runtime_policy']['basis']!='COMPLETION_BASED_OWNER_APPROVED'):
        raise ValueError('completion authority differs from the admitted owner amendment')
    previous=grant['predecessor_authorization']
    old_path=logical._authenticate(dict(previous,path=str(root/previous['path'])),root,lambda:None)
    old=json.loads(old_path.read_text());physical=grant['physical_limits']
    for key,value in old['limits'].items():
        if key!='combined_seconds' and physical.get(key)!=value:
            raise ValueError('runtime amendment changes a physical limit')
    for month,label in [('2026-05','May'),('2026-06','June')]:
        for field,suffix in [('new_bytes','new_bytes_including_prior_failures'),
                ('identity_bytes','identity_bytes'),('journal_bytes','journal_bytes')]:
            if physical[label+'_'+suffix]!=old['months'][month][field]:
                raise ValueError('monthly physical limit differs')
        if physical['spill_bytes']!=old['months'][month]['spill_bytes']:
            raise ValueError('spill limit differs')
    for name,digest in grant['preserved_ledger_pins'].items():
        logical._authenticate(dict(path=str(root/name),sha256=digest),root,lambda:None)
    parent=logical._pin(root/'data/v2/stage1/source_once_april_pilot_2/accepted/manifest.json',lambda:None)
    if parent['sha256']!='1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06':
        raise ValueError('approved April parent differs')
    return authority,grant,old,parent


def retained_source(root,month,old,guard):
    """Use only the preflight proof anchored by the immutable original ledger."""
    budget=json.loads((old/'budget.json').read_text())
    pinned=json.loads(logical._authenticate(budget['phases']['input_preflight'],guard.path,guard.check).read_text())
    public=json.loads((root/'artifacts/v2/ingest/may_june_source_once_preflight.json').read_text())
    if (public['authorization']!=budget['combined_authorization']
            or public['results'][month]!=pinned):
        raise ValueError('retained preflight differs from the closed authorization evidence')
    source=logical._authenticate(pinned['proof'],guard.path,guard.check)
    manifest=logical._authenticate(json.loads(source.read_text())['original_manifest'],guard.path,guard.check)
    if manifest.name!='manifest.json' or manifest.parent.name!='accepted':
        raise ValueError('original source snapshot is not an accepted manifest')
    return pinned['proof'],manifest.parent.parent


def complete_month(root,month,parent,authority,grant,old_grant):
    """Run one admitted month, charging continuous elapsed work and all failures."""
    from src.v2.data.source_once_integration import integrate_month
    from src.v2.data.april_pilot import handoff_owned_lock
    stage=root/'data/v2/stage1';label='may' if month=='2026-05' else 'june'
    if month not in {'2026-05','2026-06'}:raise ValueError('month is outside owner scope')
    old=logical._safe(root/old_grant['months'][month]['work'],stage)
    work=logical._safe(stage/f'source_once_{label}_v2',stage);work.mkdir(exist_ok=True)
    launches=sorted(work.glob('launch-*.json'))
    if launches:
        owner=json.loads(launches[-1].read_text())
        try:
            if psutil.Process(owner['pid']).create_time()==owner['created']:
                raise ValueError('completion worker is still active')
        except psutil.NoSuchProcess:pass
    physical=grant['physical_limits'];spec=old_grant['months'][month]
    if psutil.virtual_memory().available<physical['min_available_start']:
        raise LimitExceeded('available RAM below launch reserve')
    old_may=logical._safe(root/old_grant['months']['2026-05']['work'],stage)
    old_june=logical._safe(root/old_grant['months']['2026-06']['work'],stage)
    may_paths=[old_may,stage/'source_once_may_runtime_v2',stage/'source_once_may_v2']
    june_paths=[old_june,stage/'source_once_june_v2']
    origin=time.monotonic()-2
    if month=='2026-05':
        diagnostic=json.loads((may_paths[1]/'diagnostic-001-launch.json').read_text())
        diagnostic_budget=json.loads((may_paths[1]/'budget.json').read_text())
        origin=diagnostic['started_monotonic']-diagnostic_budget['setup_reserved_seconds']
    guard=CompletionGuard(stage,work,dict(physical,new_pilot_bytes=physical['combined_new_bytes']),
        owned_paths=may_paths+june_paths,month_paths=may_paths if month=='2026-05' else june_paths,
        month_bytes=spec['new_bytes'],authority=authority,
        inherited_seconds=json.loads((old/'budget.json').read_text())['charged_seconds'],clock_start=origin)
    attempt=len(launches)+1
    save_json(work/f'launch-{attempt:03d}.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),
        authority=authority,started_monotonic=guard.started,month=month))
    guard.begin_phase('admission_preflight',600,'Authenticate retained inputs and code lineage',
        'One scoped month','Source/identity pins; no CSV decoding')
    result=None
    try:
        guard.start()
        executed=work/f'executed-{attempt:03d}';executed.mkdir()
        files=[Path(__file__),root/'src/v2/data/collections.py',
            root/'src/v2/data/source_once_integration.py',root/'src/v2/data/april_pilot.py']
        pins={}
        for n,path in enumerate(files):
            copy=executed/f'{n}-{path.name}';shutil.copy2(path,copy)
            pin=logical._pin(copy,guard.check)
            if pin['sha256']!=logical._pin(path,guard.check)['sha256']:
                raise ValueError('executed code changed during preservation')
            pins[str(path)]=pin
        save_json(executed/'lineage.json',dict(authority=authority,files=pins))
        if (work/'resource_stop.json').exists():
            raise LimitExceeded('preserved resource stop requires diagnosis, not a blind retry')
        if month=='2026-05':
            prepare_may_recovery(old,work,parent,spec['total_rows'],guard,authority)
        elif not (work/'budget.json').exists():
            if (json.loads((old/'budget.json').read_text()).get('initial_build_reserved')
                    or list(old.glob('identity*'))):
                raise ValueError('June initial identity allocation was already consumed')
            save_json(work/'budget.json',dict(status='PENDING',authorization_sha256=authority['sha256'],
                phases={},new_csv_rows=0,new_row_reservations=0))
        lock=stage/'source_once_writer.lock'
        if lock.exists():
            owner=json.loads(lock.read_text())
            if owner.get('work')==str(old.resolve()) and month=='2026-05':
                gate=json.loads((old/'identity_descriptor.json').read_text())['budget_gate']
                handoff_owned_lock(stage,old,gate)
            elif owner.get('work')==str(work.resolve()):
                handoff_owned_lock(stage,work,dict(path=str(work/'budget.json'),authorization_sha256=authority['sha256']))
            else:raise ValueError('unknown preexisting writer lock')
        source,legacy=retained_source(root,month,old,guard)
        budget=json.loads((work/'budget.json').read_text())
        if budget['status']=='COMPLETE':
            phase=json.loads(logical._authenticate(budget['phases']['validated_logical_reader'],stage,guard.check).read_text())
            ref=logical.publish_collection(work,phase['result'],guard,parent=parent,identity_bytes=spec['identity_bytes'])
            if ref['sha256']!=budget.get('accepted_manifest_sha256') or not budget.get('cache_reuse_verified'):
                raise ValueError('completed gate has no matching cache acceptance')
            exact=json.loads(logical._authenticate(budget['phases']['exact_equivalence'],stage,guard.check).read_text())['result']
            result=dict(status='SOURCE_ONCE_INTEGRATION_PASS',accepted=ref,equivalence=exact,
                cache_hit_zero_csv_reparse=True,source_csv_rows_parsed=0,new_row_reservations=0)
        else:
            result=integrate_month(work,legacy,source,parent,spec['identity_bytes'],guard)
        result.update(month=month,authority=authority,resources=guard.measurements())
        save_json(work/'result.json',result)
        save_json(root/f'artifacts/v2/ingest/completion_{month}_result.json',result)
        print(f'{month} SOURCE_ONCE_INTEGRATION_PASS',flush=True)
        return result
    finally:
        guard.stop()
        with guard.runtime_lock:
            guard.records['status']='PASS' if result is not None else 'UNACCEPTED'
            guard._save_runtime()
        save_json(work/f'closure-{attempt:03d}.json',dict(month=month,accepted=result is not None,
            runtime=guard.records,resources=guard.measurements(),new_csv_rows=0,new_row_reservations=0))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-completion-approved-may-june',action='store_true',required=True)
    parser.parse_args()
    authority,grant,old,parent=load_authority(ROOT)
    results=[]
    for month in ('2026-05','2026-06'):
        result=complete_month(ROOT,month,parent,authority,grant,old)
        parent=result['accepted'];results.append(result)
    return results


def prepare_may_recovery(old,work,parent,total_rows,guard,authority):
    """Rebind admission metadata, never the original identity or closed ledger."""
    old=logical._safe(old,guard.path);work=logical._safe(work,guard.path)
    built=authenticate_checkpoint(old,parent,'2026-05',total_rows,guard)
    original=json.loads((old/'identity_descriptor.json').read_text())
    proof=json.loads(logical._authenticate(original['source_proof'],guard.path,guard.check).read_text())
    if (proof.get('logical_reader')!=original.get('logical_reader')
            or proof.get('budget_gate')!=original.get('budget_gate')):
        raise ValueError('original identity interpretation bindings differ')
    for item in original['objects']:
        logical._authenticate(item,guard.path,guard.check)
    if original.get('logical_reader'):
        logical._authenticate(original['logical_reader'],guard.path,guard.check)
    key=logical.parsed_cache_key([[proof['source_month'],m['archive_sha256'],m['member'],m['sha256']]
        for m in proof['members']],proof['policies'],proof['transformation_sha256'])
    if key!=original['parsed_cache_key']:
        raise ValueError('runtime bridge cannot change parsed-cache interpretation')
    work.mkdir(exist_ok=True)
    def write(path,value):
        if path.exists():
            if json.loads(path.read_text())!=value:raise ValueError('immutable recovery metadata differs')
        else:save_json(path,value)
        return logical._pin(path,guard.check)
    gate=dict(path=str(work/'budget.json'),authorization_sha256=authority['sha256'])
    source=dict(proof,budget_gate=gate,runtime_predecessor_source_proof=original['source_proof'],
        runtime_authority=authority)
    source_ref=write(work/'runtime_source_proof.json',source)
    descriptor=dict(original,source_proof=source_ref,budget_gate=gate,
        identity_recovery_origin=built['descriptor'],identity_owner=str(old))
    descriptor_ref=write(work/'identity_descriptor.json',descriptor)
    if not (work/'accounting.json').exists():
        save_json(work/'accounting.json',dict(status='PENDING',parent=parent,
            source_proof=source_ref,identity_descriptor_sha256=descriptor_ref['sha256']))
    else:
        state=json.loads((work/'accounting.json').read_text())
        if (state.get('source_proof')!=source_ref or state.get('parent')!=parent
                or state.get('identity_descriptor_sha256')!=descriptor_ref['sha256']):
            raise ValueError('existing recovery accounting differs')
    reader=write(work/'validated_logical_reader.json',dict(result=source_ref))
    if not (work/'budget.json').exists():
        save_json(work/'budget.json',dict(status='PENDING',authorization_sha256=authority['sha256'],
            initial_build_reserved=True,new_csv_rows=0,new_row_reservations=0,
            phases=dict(validated_logical_reader=reader)))
    else:
        budget=json.loads((work/'budget.json').read_text())
        if (budget.get('authorization_sha256')!=authority['sha256']
                or budget['phases'].get('validated_logical_reader')!=reader):
            raise ValueError('existing admission budget differs')
    result=dict(source_proof=source_ref,original_checkpoint=built,new_identity_builds=0,
        original_closed_budget=logical._pin(old/'budget.json',guard.check))
    write(work/'identity_recovery_origin.json',result)
    return result


class CompletionGuard(PilotGuard):
    """Extend recorded runtime slices only after observable semantic progress."""

    def __init__(self,root,work,limits,*,owned_paths,month_paths,month_bytes,
                 authority,inherited_seconds,clock_start=None):
        self.month_paths=tuple(Path(p).resolve() for p in month_paths)
        if not set(self.month_paths).issubset({Path(p).resolve() for p in owned_paths}):
            raise ValueError('monthly ownership is not encompassed by the guard')
        self.month_bytes=month_bytes
        self.runtime_lock=threading.RLock()
        self.sequence=self.lease_sequence=0
        self.latest_progress={};self.last_report=0;self.slice_seconds=300
        super().__init__(root,work,limits,300,owned_paths=owned_paths)
        self.work.mkdir(exist_ok=True)
        self.runtime_path=self.work/'runtime_accounting.json'
        if self.runtime_path.exists():
            self.records=json.loads(self.runtime_path.read_text())
            if (self.records['authorization']!=authority
                    or self.records['inherited_seconds']!=inherited_seconds):
                raise ValueError('runtime lineage differs; reconcile preserved receipts')
            # Windows boot_time is an estimate; reject resets using the charged
            # monotonic timeline and its independently recorded wall-clock interval.
            elapsed=time.monotonic()-(self.records['clock_origin']+self.records['charged_new_seconds'])
            wall_elapsed=time.time()-self.records['last_observed_utc_epoch']
            if elapsed<0 or abs(elapsed-wall_elapsed)>1:
                raise ValueError('runtime clock continuity differs; reconcile preserved receipts')
            self.clock_origin=self.records['clock_origin']
        else:
            self.clock_origin=time.monotonic() if clock_start is None else clock_start
            self.records=dict(authorization=authority,inherited_seconds=inherited_seconds,
                boot_time=psutil.boot_time(),clock_origin=self.clock_origin,
                charged_new_seconds=0,runtime_slices=[])

    def _save_runtime(self):
        self.records['charged_new_seconds']=max(self.records['charged_new_seconds'],
            time.monotonic()-self.clock_origin)
        self.records['last_observed_utc_epoch']=time.time()
        save_json(self.runtime_path,self.records)

    def _slice(self,phase,seconds,estimate,remaining,checkpoint,extension_progress=None):
        value=dict(phase=phase,seconds=seconds,recorded_monotonic=time.monotonic(),
            estimate=estimate,remaining=remaining,checkpoint_strategy=checkpoint,
            extension_progress=extension_progress)
        index=len(self.records['runtime_slices'])+1
        save_json(self.work/f'runtime-slice-{index:03d}.json',value)
        self.records['runtime_slices'].append(value)
        self._save_runtime()
        self.phase,self.slice_seconds=phase,seconds
        self.max_seconds=time.monotonic()-self.started+seconds
        self.lease_sequence=self.sequence

    def begin_phase(self,phase,seconds,estimate,remaining,checkpoint):
        with self.runtime_lock:
            self._slice(phase,seconds,estimate,remaining,checkpoint)

    def progress(self,phase,completed,**details):
        with self.runtime_lock:
            value=dict(phase=phase,completed=completed,**details)
            if value!=self.latest_progress:
                self.latest_progress=value;self.sequence+=1
            if time.monotonic()-self.last_report>=15:
                path=self.work/f'progress-{time.time_ns()}.json'
                save_json(path,dict(value,observed_monotonic=time.monotonic(),
                    acceptance_proof=False))
                self.records['last_progress_snapshot']=logical._pin(path,lambda:None)
                self._save_runtime();self.last_report=time.monotonic()

    def check(self):
        if time.monotonic()-self.started>=self.max_seconds:
            with self.runtime_lock:
                if self.sequence>self.lease_sequence:
                    previous=self.records['runtime_slices'][-1]
                    self._slice(self.phase,self.slice_seconds,previous['estimate'],
                        previous['remaining'],previous['checkpoint_strategy'],dict(self.latest_progress))
        return super().check()

    def _sample(self):
        sampled=super()._sample()
        if sampled and sum(self.sampled_owned_sizes[p] for p in self.month_paths)>=self.month_bytes-16*1024**2:
            raise LimitExceeded('monthly owned disk ceiling including retained failures')
        return sampled

    def reserve_additional(self,growth):
        super().reserve_additional(growth)
        if sum(disk_bytes(p) for p in self.month_paths)+growth>=self.month_bytes-16*1024**2:
            raise LimitExceeded('monthly owned disk reservation including retained failures')


if __name__=='__main__':main()

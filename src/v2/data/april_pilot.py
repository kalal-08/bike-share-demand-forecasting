"""One budget-gated, zero-copy April source-once admission; no CSV or network path."""

import hashlib
import json
import os
import shutil
import threading
import time
from collections import Counter
from itertools import batched
from pathlib import Path

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import save_json
from src.v2.data import collections as logical
from src.v2.data.cached_batches import SampledResourceGuard, disk_bytes, check_retained_budget
from src.v2.data.ingest import POLICIES, connection, timed_operation
from src.v2.data.reconcile import endpoint_rows

ROOT=Path(__file__).resolve().parents[3]


def disk_census(root, owned_paths):
    """Measure every file, resolving non-overlapping ownership once per directory."""
    root, owned_paths = Path(root), tuple(owned_paths)
    total = owned = temporary = 0
    owned_sizes = {p: 0 for p in owned_paths}
    exact_owners = {os.path.normcase(str(p)): p for p in owned_paths}
    priority = {p: i for i, p in enumerate(owned_paths)}
    initial_owner = next((p for p in owned_paths if root.is_relative_to(p)), None)
    pending = [(str(root), initial_owner, 'duckdb_tmp' in root.parts)]
    while pending:
        directory, owner, temporary_directory = pending.pop()
        exact = exact_owners.get(os.path.normcase(directory))
        if exact is not None and (owner is None or priority[exact] < priority[owner]):
            owner = exact
        try:
            scan=os.scandir(directory)
        except FileNotFoundError:
            if Path(directory)==root: raise
            continue  # DuckDB may remove an enumerated spill directory during shutdown.
        with scan as entries:
            for entry in entries:
                try:
                    info = entry.stat(follow_symlinks=False)
                    if getattr(info, 'st_file_attributes', 0) & 1024 or entry.is_symlink():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        # Inherit ownership instead of rebuilding every deep ancestry per owner.
                        pending.append((entry.path, owner, temporary_directory or entry.name == 'duckdb_tmp'))
                    elif entry.is_file(follow_symlinks=False):
                        total += info.st_size
                        file_owner = owner if owner is not None else exact_owners.get(os.path.normcase(entry.path))
                        if file_owner is not None:
                            owned += info.st_size
                            owned_sizes[file_owner] += info.st_size
                            if temporary_directory or entry.name == 'duckdb_tmp' or entry.name.endswith(('-journal', '-wal', '-shm', '.tmp')):
                                temporary += info.st_size
                except FileNotFoundError:
                    pass  # SQLite can remove a rollback journal during the census.
    return total, owned, temporary, owned_sizes


class PilotGuard(SampledResourceGuard):
    """Encompass aliased objects while charging new files only to the pilot's ownership."""
    def __init__(self,root,work,limits,seconds,*,owned_paths=None):
        self.work,self.limits=Path(work),limits
        self.owned_paths=tuple(logical._safe(Path(p),Path(root)) for p in (owned_paths or [work]))
        if any(a==b or a.is_relative_to(b) or b.is_relative_to(a)
                for i,a in enumerate(self.owned_paths) for b in self.owned_paths[i+1:]):
            raise ValueError('overlapping pilot ownership paths')
        self.peak_owned=self.peak_temporary=0
        self._sampling_lock=threading.Lock()
        super().__init__(Path(root),max_seconds=seconds,max_rss=limits['max_rss'],
            max_disk=limits['total_stage1_bytes'],min_free=limits['min_free'],
            min_available_ram=limits['min_available_runtime'])

    def reserve_additional(self,growth):
        margin=16*1024**2
        if sum(disk_bytes(p) for p in self.owned_paths)+growth>=self.limits['new_pilot_bytes']-margin:
            raise LimitExceeded('pilot owned disk reservation')
        if disk_bytes(self.path)-self.limits['original_baseline_bytes']+growth>=self.limits['additional_stage1_bytes']-margin:
            raise LimitExceeded('pilot cumulative additional disk reservation')

    def check(self):
        # Row-level checks must not duplicate an in-flight watchdog census.
        if time.monotonic()-self.started>=self.max_seconds:raise LimitExceeded('runtime ceiling')
        if not self._sampling_lock.acquire(blocking=False):return False
        try:
            return self._sample()
        finally:
            self._sampling_lock.release()

    def _sample(self):
        now=time.monotonic()
        if now-self.started>=self.max_seconds:raise LimitExceeded('runtime ceiling')
        if threading.current_thread() is threading.main_thread() and now-getattr(self,'_last_sample',float('-inf'))<.1:
            return False
        # DirEntry reuses Windows directory metadata; repeated Path.stat walks can
        # otherwise cost more than the bounded verification they are protecting.
        total,owned,temporary,owned_sizes=disk_census(self.path,self.owned_paths)
        rss=0
        for process in [self.process]+self.process.children(recursive=True):
            info=process.memory_info();rss+=max(info.rss,getattr(info,'peak_wset',info.rss))
        free=shutil.disk_usage(self.path).free;available=self.available_memory().available
        self.peak_rss=max(self.peak_rss,rss);self.peak_disk=max(self.peak_disk,total)
        self.lowest_free=min(self.lowest_free,free);self.lowest_available_ram=min(self.lowest_available_ram,available)
        margin=16*1024**2
        if rss>=self.max_rss-margin:raise LimitExceeded('RSS ceiling including processing children')
        if free<self.min_free+margin:raise LimitExceeded('free disk reserve')
        if available<self.min_available_ram:raise LimitExceeded('available RAM reserve')
        check_retained_budget(total,self.limits['original_baseline_bytes'],
            self.limits['total_stage1_bytes'],self.limits['additional_stage1_bytes'])
        self.peak_owned=max(self.peak_owned,owned)
        self.peak_temporary=max(self.peak_temporary,temporary)
        self.sampled_owned_sizes=owned_sizes
        if owned>=self.limits['new_pilot_bytes']-16*1024**2:
            raise LimitExceeded('pilot owned disk ceiling')
        self._last_sample=time.monotonic()
        return True

    def start(self):
        self.check()
        def watch():
            while not self.stopped.wait(.1):
                try:
                    self.check()
                except LimitExceeded as exc:
                    def record():
                        save_json(self.work/'resource_stop.json',dict(self.measurements(),reason=str(exc)))
                    writer=threading.Thread(target=record,daemon=True);writer.start();writer.join(.05)
                    os._exit(124)
        self.thread=threading.Thread(target=watch,daemon=True);self.thread.start()

    def measurements(self):
        return dict(super().measurements(),sampled_peak_total_stage1_bytes=self.peak_disk,
            sampled_peak_owned_bytes=self.peak_owned,sampled_peak_temporary_bytes=self.peak_temporary)


def bridge(legacy,work,grant,guard):
    """Adapt complete, accepted all-occurrence April evidence; never infer missing proof."""
    manifest_path=legacy/'accepted/manifest.json'
    for name,value in grant['preserved_small_pins'].items():
        if digest(Path(name),guard)!=value:
            raise ValueError('preserved receipt changed')
    manifest=json.loads(manifest_path.read_text())
    receipt=json.loads((legacy/'accounting.json').read_text())
    if (receipt['status']!='COMPLETE' or digest(manifest_path,guard)!=receipt['accepted_manifest_sha256']
            or manifest.get('proof')!='FRESH_PINNED_SOURCE_ALL_FIELDS_AND_OUTCOMES'
            or manifest['policies']!=POLICIES or not manifest['source_snapshot_complete']
            or manifest['row_outcomes']!={'CANONICAL':grant['expected_rows']}
            or manifest['canonical_rows']!=grant['expected_rows']):
        raise ValueError('accepted April is not a complete all-occurrence canonical object')
    sources=manifest['sources']
    if len(sources)!=1 or sources[0]['source_month']!='2026-04':
        raise ValueError('pilot permits April only')
    archive=sources[0]['zip_sha256']
    if digest(ROOT/'data/raw/202604-citibike-tripdata.zip',guard)!=archive:
        raise ValueError('cached April ZIP bytes differ')
    if any(not m['eof'] or m['crc_status']!='PASS' for m in manifest['members']) or sum(m['parsed_rows'] for m in manifest['members'])!=grant['expected_rows']:
        raise ValueError('member integrity proof incomplete')
    authority=json.loads((ROOT/'artifacts/v2/ingest/fresh_verification_authorization.json').read_text())
    if any(authority['executed_code_hashes'].get(n)!=h for n,h in manifest['parser_code_hashes'].items()):
        raise ValueError('original parser authority differs')
    if set(grant['original_recipe_files'])!=set(manifest['parser_code_hashes']):
        raise ValueError('original recipe file coverage incomplete')
    for name,ref in grant['original_recipe_files'].items():
        if ref['sha256']!=manifest['parser_code_hashes'][name] or digest(Path(ref['path']),guard)!=ref['sha256']:
            raise ValueError('original executed recipe unavailable')
    objects=[]
    for entry in manifest['files']:
        path=legacy/'accepted'/entry['path']
        logical._authenticate(dict(entry,path=str(path.resolve())),legacy.parent,guard)
        if entry['path']=='source_month=2026-04/canonical.parquet':
            objects.append(dict(entry,path=str(path.resolve())))
    if len(objects)!=1:
        raise ValueError('April canonical object is missing')
    transform=hashlib.sha256(json.dumps(dict(parser_code=manifest['parser_code_hashes'],
        original_snapshot=manifest['data_snapshot_hash'],policies=POLICIES),sort_keys=True).encode()).hexdigest()
    proof=dict(source_month='2026-04',source_snapshot_complete=True,policies=POLICIES,
        canonical_inputs=objects,members=[dict(m,archive_sha256=archive) for m in manifest['members']],
        transformation_sha256=transform,original_manifest=dict(path=str(manifest_path),sha256=receipt['accepted_manifest_sha256']),
        original_snapshot_hash=manifest['data_snapshot_hash'],provider_timezone_verified=False,
        timestamp_basis='OWNER_APPROVED_PROVISIONAL',budget_gate=dict(path=str((work/'budget.json').resolve()),
            authorization_sha256=grant['authorization_sha256']))
    path=work/'source_proof.json';save_json(path,proof)
    return logical._pin(path,guard)


def handoff_owned_lock(root,work,gate):
    """Archive only this pilot's dead, recorded owner; never remove a foreign lock."""
    import psutil
    lock=root/'source_once_writer.lock'
    if not lock.exists():
        return
    raw=lock.read_bytes()
    try:
        owner=json.loads(raw)
    except (ValueError,UnicodeError) as exc:
        raise ValueError('unknown preexisting writer lock') from exc
    record=work/'writer_identity.json'
    if (owner.get('work')!=str(work.resolve()) or owner.get('budget_gate')!=gate
            or not record.exists() or json.loads(record.read_text())!=owner):
        raise ValueError('unknown preexisting writer lock')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']:
            raise ValueError('pilot writer is still active')
    except psutil.NoSuchProcess:
        pass
    target=work/f'archived-writer-{len(list(work.glob("archived-writer-*.json")))+1:03d}.json'
    if lock.read_bytes()!=raw or target.exists():
        raise ValueError('writer ownership changed during handoff')
    lock.rename(target)


def equivalence(manifest,legacy,work,guard,budget):
    """Compare bounded logical projections as multisets; physical ordering is not a contract."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    oracle=legacy/'accepted'
    paths=dict(canonical=oracle/'source_month=2026-04/canonical.parquet',
        occurrences=oracle/'occurrences.parquet',quality=oracle/'quality.parquet')
    schemas={k:pq.ParquetFile(p).schema_arrow for k,p in paths.items()}
    db=connection(work)
    scope=dict(descriptor_sha256=digest(work/'output_descriptor.json',guard),
        verifier_sha256=digest(Path(__file__),guard))
    completed=[]
    if budget.get('equivalence_progress'):
        saved=json.loads(logical._authenticate(budget['equivalence_progress'],work,guard).read_text())
        if saved['scope']!=scope:raise ValueError('equivalence checkpoint scope differs')
        completed=saved['ranges']
        total=manifest['total_rows']
        if completed!=[min(total,n) for n in range(16384,total+16384,16384)][:len(completed)]:
            raise ValueError('equivalence checkpoint ranges differ')
    count=0;logical_hash=hashlib.sha256();missing=Counter()
    try:
        for batch in batched(logical._rows([manifest],guard,'occurrences'),16384):
            guard();lower=count+1;count+=len(batch);upper=count
            if any(r['record_index']!=lower+i or r['row_outcome']!='CANONICAL' for i,r in enumerate(batch)):
                raise ValueError('April logical population or decisions differ')
            for row in batch:
                logical_hash.update((json.dumps([row[n] for n in ('source_manifest_id','source_member','source_row_number','content_sha256','row_outcome')],separators=(',',':'))+'\n').encode())
            quality=[e for r in batch for e in endpoint_rows(r)]
            for e in quality:
                if e['identity_status']=='MISSING_STATION_ID':missing[e['direction']]+=1
            if len(completed)>0 and upper<=completed[-1]:
                continue
            for kind in ('canonical','occurrences','quality'):
                rows=quality if kind=='quality' else batch
                actual=pa.Table.from_pylist([{n:r[n] for n in schemas[kind].names} for r in rows],schema=schemas[kind])
                db.register('actual',actual)
                fields=','.join('"'+n+'"' for n in schemas[kind].names)
                expected=f'SELECT {fields} FROM read_parquet(?,hive_partitioning=false) WHERE record_index BETWEEN ? AND ?'
                for query in (f'SELECT {fields} FROM actual EXCEPT ALL ({expected})',f'({expected}) EXCEPT ALL SELECT {fields} FROM actual'):
                    if db.execute('SELECT count(*) FROM ('+query+')',[str(paths[kind]),lower,upper]).fetchone()[0]:
                        raise ValueError('logical projection differs: '+kind)
                db.unregister('actual')
            completed.append(upper)
            progress=work/f'equivalence-{upper:08d}.json'
            value=dict(scope=scope,ranges=list(completed))
            if progress.exists():
                if json.loads(progress.read_text())!=value:raise ValueError('existing range proof differs')
            else:save_json(progress,value)
            budget['equivalence_progress']=logical._pin(progress,guard)
            save_json(work/'budget.json',budget)
            if len(completed)%20==0:print(f'April equivalence rows={upper:,}',flush=True)
        old=json.loads((oracle/'manifest.json').read_text())
        if (count!=old['parsed_rows'] or logical_hash.hexdigest()!=old['logical_content_sha256']
                or pq.ParquetFile(oracle/'quarantine.parquet').metadata.num_rows!=0):
            raise ValueError('logical population/digest/quarantine differs')
        return dict(status='PASS',canonical=count,occurrences=count,quality=2*count,quarantine=0,
            missing_station_assignments=dict(missing),logical_content_sha256=logical_hash.hexdigest(),ranges=len(completed))
    finally:
        db.close()


def execute(work,legacy,grant,guard):
    state_path=work/'budget.json';state=json.loads(state_path.read_text())
    state.update(status='PENDING',authorization_sha256=grant['authorization_sha256'])
    state.setdefault('phases',{})
    save_json(state_path,state)
    def phase(name,fn):
        ref=state['phases'].get(name)
        if ref:
            return json.loads(logical._authenticate(ref,work,guard.check).read_text())['result']
        with timed_operation(work,name):
            result=fn()
            path=work/(name+'.json');save_json(path,dict(result=result))
            state['phases'][name]=logical._pin(path,guard.check)
            state['authentic_charged_seconds']=grant['inherited_authentic_seconds']+guard.measurements()['runtime_seconds']
            save_json(state_path,state)
            return result
    try:
        for name,value in grant['verification_code_hashes'].items():
            if digest(Path(name),guard.check)!=value:raise ValueError('pilot verifier changed')
        proof=phase('legacy_bridge',lambda:bridge(legacy,work,grant,guard.check))
        if grant.get('logical_ordering_required'):
            def bind_reader():
                value=json.loads(logical._authenticate(proof,work.parent,guard.check).read_text())
                value['logical_reader']=logical.prepare_reader(work,value,guard,first=1)
                path=work/'ordered_source_proof.json';save_json(path,value)
                return logical._pin(path,guard.check)
            proof=phase('validated_logical_reader',bind_reader)
        gate=json.loads(Path(proof['path']).read_text())['budget_gate']
        handoff_owned_lock(work.parent,work,gate)
        if (work/'identity.sqlite').exists() and not (work/'identity_descriptor.json').exists():
            raise ValueError('uncheckpointed identity cannot be rebuilt')
        if not (work/'accepted/manifest.json').exists():
            with timed_operation(work,'identity_generation_and_independent_verification'):
                ref=logical.publish_collection(work,proof,guard,identity_bytes=grant['limits']['sqlite_bytes'])
        else:
            ref=logical._pin(work/'accepted/manifest.json',guard.check)
        manifest=json.loads(Path(ref['path']).read_text())
        receipt=json.loads((work/'accounting.json').read_text())
        if receipt.get('status')!='COMPLETE' or receipt.get('accepted_manifest_sha256')!=ref['sha256']:
            raise ValueError('library publication not complete')
        phase('exact_equivalence',lambda:equivalence(manifest,legacy,work,guard.check,state))
        def authenticate_candidate():
            for pin in manifest['objects']+[manifest['identity'],manifest['source_proof'],ref]+([manifest['logical_reader']] if manifest.get('logical_reader') else []):
                logical._authenticate(pin,work.parent,guard.check)
            return dict(status='PASS',source_csv_rows_parsed=0,manifest_sha256=ref['sha256'])
        phase('candidate_cache_authentication',authenticate_candidate)
        def preserve_originals():
            old=json.loads((legacy/'accepted/manifest.json').read_text())
            for entry in old['files']:
                logical._authenticate(dict(entry,path=str((legacy/'accepted'/entry['path']).resolve())),work.parent,guard.check)
            return dict(status='PASS',authenticated_original_files=len(old['files']))
        phase('original_output_preservation',preserve_originals)
        for name,value in grant['preserved_small_pins'].items():
            if digest(Path(name),guard.check)!=value:raise ValueError('preserved receipt changed')
        guard.check()
        state.update(status='COMPLETE',accepted_manifest_sha256=ref['sha256'],
            authentic_charged_seconds=grant['inherited_authentic_seconds']+guard.measurements()['runtime_seconds'])
        save_json(state_path,state)
        with timed_operation(work,'public_cache_hit_zero_reparse'):
            cached=logical.publish_collection(work,proof,guard,identity_bytes=grant['limits']['sqlite_bytes'])
            if cached!=ref:raise ValueError('cache manifest changed')
        guard.check()
        return dict(status='APRIL_SOURCE_ONCE_PILOT_PASS',accepted=ref,
            equivalence=phase('exact_equivalence',lambda:None),source_csv_rows_parsed=0,
            new_reservations=0,new_parquet_copies=0,resources=guard.measurements())
    except BaseException as exc:
        state.update(status='FAILED',error=type(exc).__name__+': '+str(exc),
            authentic_charged_seconds=grant['inherited_authentic_seconds']+guard.measurements()['runtime_seconds'])
        save_json(state_path,state)
        raise


def main():
    import argparse
    import psutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-approved-april-pilot',action='store_true',required=True)
    parser.add_argument('--resume-checkpoints',action='store_true')
    parser.add_argument('--ordered-rebuild',action='store_true')
    args=parser.parse_args()
    grant_path=ROOT/'artifacts/v2/ingest/april_source_once_frozen.json'
    recovery=grant_path.with_name('april_source_once_frozen_recovery.json')
    if args.resume_checkpoints and recovery.exists():grant_path=recovery
    if args.ordered_rebuild:grant_path=grant_path.with_name('april_ordering_frozen.json')
    grant=json.loads(grant_path.read_text())
    authorization=ROOT/'artifacts/v2/ingest/april_source_once_authorization.json'
    if args.ordered_rebuild:authorization=authorization.with_name('april_ordering_authorization.json')
    if digest(authorization,lambda:None)!=grant['authorization_sha256']:
        raise ValueError('owner grant changed')
    owner=json.loads(authorization.read_text())
    for key in ('limits','workspace','prior_stage1_seconds','cumulative_row_reservations',
            'new_csv_rows','new_reservations','downloads','preserved_small_pins','expected_rows','expected_quality'):
        if grant.get(key)!=owner[key]:raise ValueError('frozen grant differs from owner authority: '+key)
    if args.ordered_rebuild:
        if (grant.get('owned_workspaces')!=owner['owned_workspaces']
                or grant.get('logical_ordering_required') is not True
                or owner['initial_builds_this_scope']!=1
                or digest(ROOT/'artifacts/v2/ingest/april_source_once_authorization.json',lambda:None)!=owner['original_authorization_sha256']):
            raise ValueError('ordering continuation scope differs')
        for name,value in owner['preserved_failed_pins'].items():
            if digest(Path(name),lambda:None)!=value:raise ValueError('preserved failed pilot changed')
    work=ROOT/grant['workspace'];state=json.loads((work/'budget.json').read_text())
    if (work/'resource_stop.json').exists():raise LimitExceeded('pilot terminal resource stop preserved')
    if state['synthetic_charged_seconds']!=600 or state['cumulative_reserved_rows']!=22516000:
        raise ValueError('pilot reservations or synthetic debt changed')
    if not 0<=state['synthetic_actual_seconds']<=600:raise LimitExceeded('synthetic allowance exhausted')
    if (work/'launch-001.json').exists() and not args.resume_checkpoints:
        raise ValueError('no automatic fresh pilot retry')
    inherited=state['authentic_charged_seconds']
    if args.ordered_rebuild:
        inherited=max(inherited,owner['inherited_authentic_charged_seconds'])
    for p in work.glob('attempt-*-closure.json'):
        inherited=max(inherited,json.loads(p.read_text())['authentic_charged_seconds'])
    launches=sorted(work.glob('launch-*.json'))
    if launches and not (work/f'attempt-{len(launches):03d}-closure.json').exists():
        launch=json.loads(launches[-1].read_text())
        try:
            if psutil.Process(launch['pid']).create_time()==launch['created']:
                raise ValueError('pilot writer is active')
        except psutil.NoSuchProcess:pass
        inherited=max(inherited,launch['inherited_authentic_seconds']+time.monotonic()-launch['started_monotonic']
            if launch['boot_time']==psutil.boot_time() else 6600)
    remaining=6600-inherited
    if remaining<=0:raise LimitExceeded('pilot clock exhausted')
    if psutil.virtual_memory().available<grant['limits']['min_available_start']:
        raise LimitExceeded('pilot start RAM reserve')
    owned=[ROOT/p for p in grant['owned_workspaces']] if args.ordered_rebuild else [work]
    guard=PilotGuard(work.parent,work,grant['limits'],remaining,owned_paths=owned);guard.started-=2
    grant['inherited_authentic_seconds']=inherited
    attempt=len(launches)+1
    save_json(work/f'launch-{attempt:03d}.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),
        started_monotonic=guard.started,boot_time=psutil.boot_time(),inherited_authentic_seconds=inherited,
        interrupted_upper_seconds=remaining,authorization_sha256=grant['authorization_sha256']))
    try:
        guard.start()
        result=execute(work,ROOT/'data/v2/stage1/april_fresh_verify_1',grant,guard)
        guard.check()
        result_path='april_ordering_result.json' if args.ordered_rebuild else 'april_source_once_result.json'
        save_json(ROOT/'artifacts/v2/ingest'/result_path,result)
        guard.check()
        print('APRIL SOURCE-ONCE PILOT ACCEPTED '+result['accepted']['sha256'],flush=True)
    except BaseException as exc:
        state=json.loads((work/'budget.json').read_text())
        state.update(status='FAILED',error=type(exc).__name__+': '+str(exc),
            authentic_charged_seconds=inherited+guard.measurements()['runtime_seconds'])
        save_json(work/'budget.json',state)
        raise
    finally:
        save_json(work/f'attempt-{attempt:03d}-closure.json',dict(resources=guard.measurements(),
            authentic_charged_seconds=inherited+guard.measurements()['runtime_seconds'],synthetic_charged_seconds=600,
            cumulative_reserved_rows=22516000,new_csv_rows=0,new_reservations=0))
        guard.stop()


if __name__=='__main__':main()

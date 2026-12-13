"""Budgeted legacy monthly admission; never decode ZIP/CSV or acquire source data."""

import hashlib
import json
import os
import time
from collections import Counter
from itertools import batched
from pathlib import Path

from scripts.stage0_audit import LimitExceeded
from scripts.stage0_snapshot import save_json
from src.v2.data import collections as logical
from src.v2.data.april_pilot import PilotGuard
from src.v2.data.april_pilot import handoff_owned_lock
from src.v2.data.cached_batches import disk_bytes
from src.v2.data.ingest import POLICIES
from src.v2.data.ingest import connection
from src.v2.data.ingest import timed_operation
from src.v2.data.reconcile import endpoint_rows
from src.v2.data.verification import output_root


class IntegrationGuard(PilotGuard):
    """Enforce both monthly ownership and the combined May/June physical ceiling."""

    def __init__(self, *args, month_bytes, **kwargs):
        self.month_bytes = month_bytes
        super().__init__(*args, **kwargs)

    def reserve_additional(self, growth):
        super().reserve_additional(growth)
        if disk_bytes(self.work)+growth >= self.month_bytes-16*1024**2:
            raise LimitExceeded('month owned disk reservation')

    def check(self):
        sampled = super().check()
        if sampled and self.sampled_owned_sizes[self.work.resolve()] >= self.month_bytes-16*1024**2:
            raise LimitExceeded('month owned disk ceiling')
        return sampled


def legacy_envelope(accepted, receipt_path, month, candidate, rows, guard):
    """Bind a complete legacy snapshot to its retained all-occurrence monthly input."""
    manifest_path = logical._authenticate(accepted, guard.path, guard.check)
    receipt_path = logical._safe(receipt_path, guard.path)
    receipt = json.loads(receipt_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    if (receipt.get('status') != 'COMPLETE'
            or receipt.get('accepted_manifest_sha256') != accepted['sha256']
            or manifest.get('source_snapshot_complete') is not True
            or manifest.get('policies') != POLICIES):
        raise ValueError('legacy acceptance or parsed interpretation is incomplete')
    sources = [s for s in manifest['sources'] if s['source_month'] == month]
    if len(sources) != 1 or manifest['canonical_inputs'].count(candidate) != 1:
        raise ValueError('monthly source or original all-occurrence object differs')
    logical._authenticate(candidate, guard.path, guard.check)
    # Legacy member names are month-prefixed. Single-source synthetic contracts
    # need no filename inference; multi-source receipts must identify this month.
    members = (manifest['members'] if len(manifest['sources']) == 1 else
        [m for m in manifest['members'] if m['member'].startswith(month.replace('-', ''))])
    if (not members or len({m['member'] for m in members}) != len(members)
            or any(m.get('eof') is not True or m.get('crc_status') != 'PASS'
                or not isinstance(m.get('sha256'), str) or len(m['sha256']) != 64
                for m in members)
            or sum(m['parsed_rows'] for m in members) != rows):
        raise ValueError('monthly member EOF/provenance accounting is incomplete')
    transform = hashlib.sha256(json.dumps(dict(parser=manifest['parser_code_hashes'],
        original_manifest=accepted, policies=POLICIES), sort_keys=True).encode()).hexdigest()
    return dict(source_month=month, source_snapshot_complete=True, policies=POLICIES,
        canonical_inputs=[candidate], members=[dict(m, archive_sha256=sources[0]['zip_sha256'])
            for m in members], transformation_sha256=transform,
        original_manifest=accepted, original_receipt=logical._pin(receipt_path, guard.check),
        original_parser_code_hashes=manifest['parser_code_hashes'],
        provider_timezone_verified=False, timestamp_basis='OWNER_APPROVED_PROVISIONAL')


def inspect_input(proof, guard):
    """Inspect schema/metadata and a bounded sample, not claim full value verification."""
    import pyarrow.parquet as pq
    from src.v2.contracts.trip import arrow_schema
    path = Path(proof['canonical_inputs'][0]['path'])
    file = pq.ParquetFile(path)
    missing = set(arrow_schema().names+['record_index'])-set(file.schema_arrow.names)
    if missing or file.metadata.num_rows != sum(m['parsed_rows'] for m in proof['members']):
        raise ValueError('all-occurrence schema or metadata population differs')
    names = ['record_index', 'source_month', 'source_member', 'source_member_sha256',
        'source_zip_sha256', 'source_row_number', 'raw_record_json']
    batch = next(file.iter_batches(batch_size=1, columns=names))
    sample = batch.to_pylist()[0]
    member = next((m for m in proof['members'] if m['member']==sample['source_member']), None)
    if not member or sample['source_zip_sha256']!=member['archive_sha256']:
        raise ValueError('sample provenance disagrees with authenticated member receipt')
    if sample['source_member_sha256'] not in (None, '', member['sha256']):
        raise ValueError('sample member hash conflicts with authenticated EOF evidence')
    return dict(rows=file.metadata.num_rows, row_groups=file.metadata.num_row_groups,
        schema_matches=True, sample_first_record_index=sample['record_index'],
        sample_member_hash_final=sample['source_member_sha256']==member['sha256'],
        full_value_verification='NOT_YET_PERFORMED')


def verify_equivalence(manifest, parents, legacy, work, guard, budget):
    """Compare every legacy projection in bounded ranges, including late exclusions."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    old = json.loads((legacy/'accepted/manifest.json').read_text())
    oracle = output_root(legacy, old)
    paths = dict(canonical=[], occurrences=[], quality=[], quarantine=[])
    for item in old['files']:
        path = oracle/item['path']
        logical._authenticate(dict(item,path=str(path)), guard.path, guard.check)
        kind = 'canonical' if path.name=='canonical.parquet' else path.stem
        if kind in paths: paths[kind].append(str(path))
    if any(not value for value in paths.values()):
        raise ValueError('legacy projection descriptor is incomplete')
    schemas = {k:pq.ParquetFile(v[0]).schema_arrow for k,v in paths.items()}
    population = {k:sum(pq.ParquetFile(p).metadata.num_rows for p in v) for k,v in paths.items()}
    scope = dict(manifest=manifest, legacy=logical._pin(legacy/'accepted/manifest.json',guard.check),
        verifier_sha256=logical._pin(Path(__file__),guard.check)['sha256'])
    completed=[]
    if budget.get('equivalence_progress'):
        saved=json.loads(logical._authenticate(budget['equivalence_progress'],guard.path,guard.check).read_text())
        if saved['scope']!=scope:raise ValueError('equivalence checkpoint scope differs')
        completed=saved['ranges']
        valid=[min(manifest['total_rows'],n) for n in range(16384,manifest['total_rows']+16384,16384)]
        if completed!=valid[:len(completed)]:raise ValueError('equivalence checkpoint ranges differ')
    count=0; outcomes=Counter(); observed=Counter(); missing=Counter(); logical_hash=hashlib.sha256()
    db=connection(work)
    try:
        for batch in batched(logical._rows([manifest]+parents,guard.check,'occurrences'),16384):
            guard.check(); lower=count+1;count+=len(batch);upper=count
            if any(r['record_index']!=lower+i for i,r in enumerate(batch)):
                raise ValueError('logical collection ordinal population differs')
            outcomes.update(r['row_outcome'] for r in batch)
            for row in batch:
                logical_hash.update((json.dumps([row[n] for n in ('source_manifest_id','source_member',
                    'source_row_number','content_sha256','row_outcome')],separators=(',',':'))+'\n').encode())
            quality=[e for row in batch for e in endpoint_rows(row)]
            missing.update(e['direction'] for e in quality if e['identity_status']=='MISSING_STATION_ID')
            views=dict(occurrences=batch,quality=quality,
                canonical=[r for r in batch if r['row_outcome']=='CANONICAL'],
                quarantine=[r for r in batch if r['row_outcome'] not in ('CANONICAL','EXACT_DUPLICATE')])
            observed.update({k:len(v) for k,v in views.items()})
            if report:=getattr(guard,'progress',None):
                report('exact_equivalence',upper,checkpointed_ranges=len(completed),stream_only=True)
            if completed and upper<=completed[-1]:continue
            for kind,rows in views.items():
                table=pa.Table.from_pylist([{n:r[n] for n in schemas[kind].names} for r in rows],schema=schemas[kind])
                db.register('actual',table)
                fields=','.join('"'+n+'"' for n in schemas[kind].names)
                expected=f'SELECT {fields} FROM read_parquet(?,hive_partitioning=false) WHERE record_index BETWEEN ? AND ?'
                for query in (f'SELECT {fields} FROM actual EXCEPT ALL ({expected})',
                        f'({expected}) EXCEPT ALL SELECT {fields} FROM actual'):
                    if db.execute('SELECT count(*) FROM ('+query+')',[paths[kind],lower,upper]).fetchone()[0]:
                        raise ValueError('logical projection differs: '+kind)
                db.unregister('actual')
            completed.append(upper)
            path=work/f'equivalence-{upper:08d}.json'
            value=dict(scope=scope,ranges=completed)
            if path.exists():
                if json.loads(path.read_text())!=value:raise ValueError('existing equivalence proof differs')
            else:save_json(path,value)
            budget['equivalence_progress']=logical._pin(path,guard.check)
            save_json(work/'budget.json',budget)
            if report:=getattr(guard,'progress',None):
                report('exact_equivalence',upper,checkpointed_ranges=len(completed),stream_only=False)
            if len(completed)%20==0:print(f'Equivalence {manifest["source_month"]} occurrences={upper:,}',flush=True)
        if (count!=old['parsed_rows'] or observed!=Counter(population)
                or dict(outcomes)!=old['row_outcomes']
                or logical_hash.hexdigest()!=old['logical_content_sha256']):
            raise ValueError('legacy population, outcomes or ordered logical digest differs')
        return dict(status='PASS',**dict(observed),row_outcomes=dict(outcomes),
            missing_station_assignments=dict(missing),logical_content_sha256=logical_hash.hexdigest(),
            ranges=len(completed))
    finally:db.close()


def integrate_month(work, legacy, proof_ref, parent, identity_bytes, guard):
    """Accept only after independent equivalence, authentication and budget-gated cache reuse."""
    state_path=work/'budget.json';state=json.loads(state_path.read_text())
    state['status']='PENDING';save_json(state_path,state)

    def phase(name, action):
        if name in state['phases']:
            saved=logical._authenticate(state['phases'][name],guard.path,guard.check)
            return json.loads(saved.read_text())['result']
        if begin:=getattr(guard,'begin_phase',None):
            begin(name,1800 if name=='exact_equivalence' else 600,
                'Initial bounded slice; actual phase cost is recorded',
                'Uncompleted phase only','Authenticated phase or ordinal-range checkpoint')
        with timed_operation(work,name):
            result=action();path=work/(name+'.json')
            save_json(path,dict(result=result))
            state['phases'][name]=logical._pin(path,guard.check)
            save_json(state_path,state)
            return result

    try:
        if begin:=getattr(guard,'begin_phase',None):
            begin('retained_source_authentication',600,'Retained files and pinned parent chain',
                'Required input authentication','Immutable source and parent pins')
        source=json.loads(logical._authenticate(proof_ref,guard.path,guard.check).read_text())
        for item in source.get('original_recipe_files',{}).values():
            logical._authenticate(item,Path(__file__).resolve().parents[3],guard.check)
        parents=logical._chain(parent,guard.check) if parent else []
        first=parents[0]['total_rows']+1 if parents else 1

        def ordered():
            value=dict(source)
            value['logical_reader']=logical.prepare_reader(work,value,guard,first=first)
            value['budget_gate']=dict(path=str(state_path.resolve()),
                authorization_sha256=state['authorization_sha256'])
            path=work/'ordered_source_proof.json';save_json(path,value)
            return logical._pin(path,guard.check)

        proof=phase('validated_logical_reader',ordered)
        proof_value=json.loads(logical._authenticate(proof,guard.path,guard.check).read_text())
        # Recovery authenticates the descriptor before using a library-published
        # candidate. Its budget gate remains closed until all migration checks pass.
        handoff_owned_lock(guard.path,work,proof_value['budget_gate'])
        if (work/'identity.sqlite').exists() and not (work/'identity_descriptor.json').exists():
            raise ValueError('uncheckpointed identity cannot be rebuilt')
        manifest_path=work/'accepted/manifest.json'
        if not manifest_path.exists():
            if not (work/'identity_descriptor.json').exists():
                if state.get('initial_build_reserved'):
                    raise ValueError('initial identity build already consumed without a reusable checkpoint')
                state['initial_build_reserved']=True
                save_json(state_path,state)
            with timed_operation(work,'identity_generation_and_independent_verification'):
                ref=logical.publish_collection(work,proof,guard,parent=parent,identity_bytes=identity_bytes)
        else:
            ref=logical._pin(manifest_path,guard.check)
            receipt=json.loads((work/'accounting.json').read_text())
            if (receipt.get('status')!='COMPLETE' or receipt.get('accepted_manifest_sha256')!=ref['sha256']
                    or receipt.get('source_proof')!=proof or receipt.get('parent')!=parent):
                raise ValueError('candidate recovery lacks a COMPLETE pinned library receipt')
        manifest=json.loads(manifest_path.read_text())
        if manifest.get('parent')!=parent or manifest.get('source_proof')!=proof:
            raise ValueError('candidate membership or source proof differs')
        equivalence=phase('exact_equivalence',lambda:verify_equivalence(manifest,parents,legacy,work,guard,state))

        def authenticate():
            for item in manifest['objects']+[manifest['identity'],manifest['source_proof'],manifest['logical_reader'],ref]:
                logical._authenticate(item,guard.path,guard.check)
            old=json.loads((legacy/'accepted/manifest.json').read_text())
            oracle=output_root(legacy,old)
            for item in old['files']:
                logical._authenticate(dict(item,path=str(oracle/item['path'])),guard.path,guard.check)
            return dict(status='PASS',manifest_sha256=ref['sha256'])

        phase('candidate_and_original_output_authentication',authenticate)
        guard.check()
        if begin:=getattr(guard,'begin_phase',None):
            begin('public_cache_hit_zero_csv_reparse',600,'Candidate cache authentication before admission',
                'One zero-CSV cache hit','Atomic COMPLETE marker only after cache success')
        with timed_operation(work,'public_cache_hit_zero_csv_reparse'):
            cached=logical.publish_collection(work,proof,guard,parent=parent,identity_bytes=identity_bytes)
            if cached!=ref:raise ValueError('cache returned a different collection')
        guard.check()
        state.update(status='COMPLETE',accepted_manifest_sha256=ref['sha256'],cache_reuse_verified=True)
        save_json(state_path,state)
        return dict(status='SOURCE_ONCE_INTEGRATION_PASS',accepted=ref,equivalence=equivalence,
            cache_hit_zero_csv_reparse=True,source_csv_rows_parsed=0,new_row_reservations=0)
    except BaseException as exc:
        state.update(status='FAILED',error=type(exc).__name__+': '+str(exc))
        save_json(state_path,state)
        raise


def remaining_clock(work, ceiling):
    """An unclosed launch consumes uncertain downtime; recovery never refunds debt."""
    import psutil
    state=json.loads((work/'budget.json').read_text())
    charged=state['charged_seconds']
    for path in work.glob('preflight-closure-*.json'):
        closed=json.loads(path.read_text())
        charged=max(charged,closed['state']['charged_seconds']-closed['state']['authentic_seconds']
            +closed['resources']['runtime_seconds'])
    for path in work.glob('attempt-*-closure.json'):
        charged=max(charged,json.loads(path.read_text())['charged_seconds'])
    launches=sorted(work.glob('launch-*.json'))
    if launches:
        launch=json.loads(launches[-1].read_text())
        if not (work/f'attempt-{len(launches):03d}-closure.json').exists():
            try:
                if psutil.Process(launch['pid']).create_time()==launch['created']:
                    raise ValueError('integration worker is still active')
            except psutil.NoSuchProcess:pass
            stop=work/'resource_stop.json'
            if stop.exists():
                runtime=json.loads(stop.read_text()).get('runtime_seconds')
                charged=max(charged,launch['prior_charged_seconds']+runtime if runtime is not None else ceiling)
            else:
                charged=max(charged,launch['prior_charged_seconds']+time.monotonic()-launch['started_monotonic']
                    if launch['boot_time']==psutil.boot_time() else ceiling)
    return charged,max(0,ceiling-charged)


def main():
    import argparse
    import shutil
    import psutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute-approved-may-june',action='store_true',required=True)
    parser.add_argument('--resume-checkpoints',action='store_true')
    parser.add_argument('--preallocation-fix',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[3];stage=root/'data/v2/stage1';reports=root/'artifacts/v2/ingest'
    auth_path=reports/'may_june_source_once_authorization.json'
    grant=json.loads(auth_path.read_text());auth=logical._pin(auth_path,lambda:None)
    pre=json.loads((reports/'may_june_source_once_preflight.json').read_text())
    if pre['authorization']!=auth or pre['identity_builds']!=0:
        raise ValueError('both monthly retained-input preflights must match current authority')
    owned=[root/spec['work'] for spec in grant['months'].values()]
    parent=dict(path=str(stage/'source_once_april_pilot_2/accepted/manifest.json'),
        bytes=2263,sha256='1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06')
    for month,legacy_name in [('2026-05','may_initial'),('2026-06','june_admission_2')]:
        spec=grant['months'][month];work=root/spec['work']
        if (work/'result.json').exists():
            result=json.loads((work/'result.json').read_text())
            if result.get('status')!='SOURCE_ONCE_INTEGRATION_PASS':raise ValueError('invalid prior result')
            # Reuse only a budget-accepted result; admission of the next child
            # authenticates its parent chain afresh within that child's clock.
            state=json.loads((work/'budget.json').read_text())
            if state.get('status')!='COMPLETE' or state.get('accepted_manifest_sha256')!=result['accepted']['sha256']:
                raise ValueError('prior monthly result is not budget accepted')
            parent=result['accepted'];continue
        if (work/'resource_stop.json').exists():raise LimitExceeded('terminal monthly resource stop preserved')
        if list(work.glob('launch-*.json')) and not args.resume_checkpoints:
            raise ValueError('recovery requires explicit checkpoint-only mode; no automatic fresh attempt')
        base,remaining=remaining_clock(work,spec['max_seconds'])
        if remaining<=2:raise LimitExceeded('monthly clock exhausted')
        other=sum(json.loads((p/'budget.json').read_text())['charged_seconds'] for p in owned if p!=work)
        if base+remaining+other>grant['limits']['combined_seconds']:
            remaining=min(remaining,grant['limits']['combined_seconds']-base-other)
        if psutil.virtual_memory().available<grant['limits']['min_available_start']:
            raise LimitExceeded('available RAM below launch reserve')
        limits=dict(grant['limits'],new_pilot_bytes=grant['limits']['combined_new_bytes'])
        guard=IntegrationGuard(stage,work,limits,remaining,owned_paths=owned,month_bytes=spec['new_bytes'])
        guard.started-=2
        attempt=len(list(work.glob('launch-*.json')))+1
        save_json(work/f'launch-{attempt:03d}.json',dict(pid=os.getpid(),created=psutil.Process().create_time(),
            boot_time=psutil.boot_time(),started_monotonic=guard.started,prior_charged_seconds=base,
            authorization=auth,scope='CHECKPOINT_RECOVERY' if attempt>1 else 'ONE_INITIAL_BUILD'))
        guard.start()
        try:
            saved_revision=work/'executed_code-revision-002.json'
            revision=saved_revision.exists() or (args.preallocation_fix and (work/'executed_code.json').exists())
            if revision and not saved_revision.exists():
                state=json.loads((work/'budget.json').read_text())
                stopped=work/'attempt-001-closure.json'
                if (not stopped.exists() or not json.loads(stopped.read_text()).get('identity_absent')
                        or list(work.glob('identity*')) or state.get('initial_build_reserved')
                        or (work/'accounting.json').exists()
                        or set(state['phases'])!={'input_preflight'}):
                    raise ValueError('code revision requires verified preallocation-only interruption')
            frozen=work/('executed_code-revision-002.json' if revision else 'executed_code.json')
            files=[Path(__file__),Path(logical.__file__),Path(PilotGuard.__init__.__code__.co_filename),
                Path(connection.__code__.co_filename),Path(legacy_envelope.__code__.co_filename),
                Path(endpoint_rows.__code__.co_filename),Path(output_root.__code__.co_filename),
                Path(save_json.__code__.co_filename),root/'scripts/stage0_audit.py',
                root/'scripts/stage0_followup.py',root/'src/v2/data/cached_batches.py',
                root/'src/v2/data/canonical.py',root/'src/v2/contracts/trip.py']
            current={str(p):logical._pin(p,guard.check) for p in set(files)}
            if frozen.exists():
                if json.loads(frozen.read_text())!=current:raise ValueError('executed-code lineage changed; no silent proof reuse')
            else:
                folder=work/('executed_code-revision-002' if revision else 'executed_code');folder.mkdir()
                for index,(name,pin) in enumerate(sorted(current.items())):
                    target=folder/f'{index:02d}-{Path(name).name}'
                    shutil.copy2(name,target)
                    if logical._pin(target,guard.check)['sha256']!=pin['sha256']:
                        raise ValueError('executed-code preservation differs')
                save_json(frozen,current)
            proof=pre['results'][month]['proof']
            result=integrate_month(work,stage/legacy_name,proof,parent,spec['identity_bytes'],guard)
            result.update(resources=guard.measurements(),authorization=auth,month=month)
            save_json(work/'result.json',result)
            save_json(reports/f'source_once_{month}_result.json',result)
            parent=result['accepted']
            print(f'{month} SOURCE-ONCE ACCEPTED '+parent['sha256'],flush=True)
        finally:
            state=json.loads((work/'budget.json').read_text())
            charge=base+guard.measurements()['runtime_seconds']
            state['charged_seconds']=max(state['charged_seconds'],charge)
            state['authentic_seconds']=state.get('authentic_seconds',0)+guard.measurements()['runtime_seconds']
            save_json(work/'budget.json',state)
            save_json(work/f'attempt-{attempt:03d}-closure.json',dict(charged_seconds=state['charged_seconds'],
                resources=guard.measurements(),source_csv_rows_parsed=0,new_row_reservations=0))
            guard.stop()


if __name__=='__main__':main()

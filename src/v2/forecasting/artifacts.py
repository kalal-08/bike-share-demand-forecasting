"""Stage 3 owns its accounting; accepted Stage 2 evidence stays read-only."""

from copy import deepcopy
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import platform
import time

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.data.collections import _pin, _safe
from src.v2.data.station_hour import contract_hash
from src.v2.data.station_hour_artifacts import _read_manifest
from src.v2.data.verification import reserve_phase
from src.v2.forecasting.baselines import metrics, trajectory_summary, verify_pilot_population


class Stage3Guard(ResourceGuard):
    def __init__(self, root):
        root=Path(root).resolve()
        raw=(root/'authorization.json').read_bytes()
        self.auth=json.loads(raw)
        if (self.auth.get('stage')!=3 or self.auth.get('status')!='OWNER_APPROVED'
                or self.auth.get('scope') not in {'SYNTHETIC_FIXTURE_ONLY','AUTHENTIC_PILOT_ONLY','AUTHENTIC_STAGE3'}
                or not self.auth.get('approval_reference')):
            raise ValueError('new explicit Stage 3 grant required')
        if (root/'resource_stop.json').exists():
            raise ValueError('unresolved Stage 3 resource stop')
        limits=self.auth['limits'];self.limits=limits
        required=('runtime_seconds','max_rss','max_disk','hash_bytes','input_rows','input_bytes','origin_rows','lead_rows','derived_rows')
        if any(type(limits.get(k)) is not int or limits[k]<=0 for k in required):
            raise ValueError('numeric Stage 3 limits are required')
        super().__init__(root,max_seconds=limits['runtime_seconds'],max_rss=limits['max_rss'],
            max_disk=limits['max_disk'],min_free=limits['min_free'],min_available_ram=limits['min_available_ram'])
        if (self.auth['scope']!='SYNTHETIC_FIXTURE_ONLY'
                and psutil.virtual_memory().available<limits['min_before_ram']):
            raise RuntimeError('available RAM is below the launch reserve')
        elapsed=time.time()-self.auth['created_epoch']
        if elapsed<0:
            raise ValueError('future-dated grant')
        self.started-=elapsed
        self.budget_path=root/'budget.json'
        key=hashlib.sha256(raw).hexdigest()
        if self.budget_path.exists():
            self.budget=json.loads(self.budget_path.read_text())
            if self.budget['authorization_sha256']!=key:
                raise ValueError('grant changed; counters cannot be reset')
        else:
            self.budget=dict(authorization_sha256=key,counters={},authentication_cache={},accepted_versions={})
            with self.budget_path.open('x') as stream:
                json.dump(self.budget,stream)

    def reserve(self, name, amount):
        if type(amount) is not int or amount<0 or self.budget['counters'].get(name,0)+amount>self.limits[name]:
            raise RuntimeError(name+' reservation ceiling')
        previous=deepcopy(self.budget)
        self.budget['counters'][name]=self.budget['counters'].get(name,0)+amount
        self.budget['elapsed_seconds']=time.monotonic()-self.started
        save_json(self.budget_path,self.budget,expected=previous)

    @staticmethod
    def metadata(path):
        info=Path(path).stat()
        return [info.st_size,info.st_mtime_ns,info.st_ino]

    def pin(self,path):
        path=Path(path).resolve();before=self.metadata(path)
        self.reserve('hash_bytes',before[0])
        pin=_pin(path,self.check)
        if self.metadata(path)!=before:
            raise ValueError('file changed during authentication')
        previous=deepcopy(self.budget)
        self.budget['authentication_cache'][str(path)]=dict(pin=pin,metadata=before)
        save_json(self.budget_path,self.budget,expected=previous)
        return pin

    def authenticate(self,pin,root):
        path=_safe(pin['path'],root)
        known=self.budget['authentication_cache'].get(str(path))
        if (known and known['pin']['sha256']==pin['sha256']
                and known['pin']['bytes']==pin.get('bytes',known['pin']['bytes'])
                and self.metadata(path)==known['metadata']):
            self.check()
            return path
        observed=self.pin(path)
        if observed['sha256']!=pin['sha256'] or observed['bytes']!=pin.get('bytes',observed['bytes']):
            raise ValueError('artifact authentication differs')
        return path

    def import_stage2_proofs(self, source_root, closure_ref, collection_hash):
        """Import real prior hash proofs, never construct a Stage 2 execution meter."""
        source_root=Path(source_root).resolve()
        closure=json.loads(self.authenticate(closure_ref,source_root).read_text())
        if closure['status']!='CLOSED_ACCEPTED_AND_CLEANED':
            raise ValueError('Stage 2 closure is incomplete')
        for name in ('budget.json','authorization.json'):
            self.authenticate(dict(path=str(source_root/name),sha256=closure['receipt_hashes'][name]),source_root)
        budget=json.loads((source_root/'budget.json').read_text())
        checkpoint=json.loads(self.authenticate(budget['authentication_checkpoint'],source_root).read_text())
        if (checkpoint['authorization_sha256']!=budget['authorization_sha256']
                or checkpoint['collection_sha256']!=collection_hash):
            raise ValueError('prior authentication scope differs')
        previous=deepcopy(self.budget)
        for name,item in checkpoint['entries'].items():
            path=_safe(name,source_root)
            if (path!=_safe(item['pin']['path'],source_root)
                    or item['pin']['bytes']!=item['metadata'][0]):
                raise ValueError('invalid prior hash proof')
            if path.is_file() and self.metadata(path)==item['metadata']:
                self.budget['authentication_cache'][str(path)]=item
        save_json(self.budget_path,self.budget,expected=previous)


def admit_input(source_root, ref, guard, *, cohort_hash, cohort_file_hash, collection_hash):
    if not isinstance(guard,Stage3Guard):
        raise ValueError('Stage 3 reader requires its own grant and accounting')
    source_root=Path(source_root).resolve()
    if source_root!=Path(guard.auth['input_root']).resolve() or source_root==guard.path:
        raise ValueError('input/output ownership differs')
    manifest=_read_manifest(source_root,ref,guard)
    synthetic=manifest['lineage']['data_scope']=='SYNTHETIC_FIXTURE_ONLY'
    if synthetic!=(guard.auth['scope']=='SYNTHETIC_FIXTURE_ONLY'):
        raise ValueError('synthetic grant cannot admit authentic payloads')
    cohort_pin=manifest['outputs']['training_cohort.json']
    cohort=json.loads(guard.authenticate(cohort_pin,source_root).read_text())
    ledger=json.loads(guard.authenticate(manifest['lineage']['quality_ledger'],source_root).read_text())
    if (manifest['target']!='SOURCE_SNAPSHOT_RECORDED_IDS_V1'
            or cohort_pin['sha256']!=cohort_file_hash or cohort['cohort_hash']!=cohort_hash
            or manifest['lineage']['cohort_hash']!=cohort_hash):
        raise ValueError('research target or cohort semantic/file hash differs')
    if ledger['collection_root']!=collection_hash:
        raise ValueError('source collection vintage differs')
    return manifest


def code_hashes():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('*.py'))}


def runtime_versions():
    return dict(python=platform.python_version(),duckdb=importlib.metadata.version('duckdb'),
        pyarrow=importlib.metadata.version('pyarrow'))


def publish(db,root,version,contract,guard):
    root=Path(root).resolve()
    if root!=guard.path or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,79}',version):
        raise ValueError('publication ownership/version differs')
    if contract.get('scope')!=guard.auth['scope']:
        raise ValueError('grant and output scope differ')
    key=contract_hash(dict(contract=contract,code=code_hashes(),runtime=runtime_versions()))
    work=_safe(root/version,root);work.mkdir(exist_ok=True)
    manifest_path=work/'manifest.json';descriptor=work/'output_descriptor.json'
    if (work/'writer.lock').exists():
        raise FileExistsError('live or unresolved publication writer')
    if manifest_path.exists():
        ref=guard.pin(manifest_path)
        manifest=json.loads(manifest_path.read_text())
        if manifest['input_key']!=key:
            raise ValueError('immutable contract differs; use a new version')
        accepted=guard.budget['accepted_versions'].get(version)
        if accepted is not None and accepted!=ref:
            raise ValueError('accepted manifest authentication differs')
        checkpoint=guard.budget['authentication_cache'].get(manifest['verification']['path'])
        if accepted is None and (not checkpoint or checkpoint['pin']!=manifest['verification']):
            raise ValueError('acceptance recovery lacks its durable verification anchor')
        guard.authenticate(manifest['verification'],root)
        for pin in manifest['outputs'].values():guard.authenticate(pin,root)
        if accepted is None:
            # The marker may have reached disk just before the acceptance registry.
            # Recover only an already durable exact-verification anchor, not fresh proof.
            saved=json.loads(descriptor.read_text())
            verified=json.loads(Path(manifest['verification']['path']).read_text())
            if (not checkpoint or checkpoint['pin']!=manifest['verification'] or saved!=manifest
                    or verified['status']!='PASS_EXACT_OUTPUTS' or verified['input_key']!=key
                    or verified['outputs']!=manifest['outputs']):
                raise ValueError('acceptance recovery lacks its durable verification anchor')
            owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=key)
            with (work/'writer.lock').open('x') as stream:
                json.dump(owner,stream);stream.flush();os.fsync(stream.fileno())
            previous=deepcopy(guard.budget);guard.budget['accepted_versions'][version]=ref
            save_json(guard.budget_path,guard.budget,expected=previous)
            (work/'writer.lock').unlink()
        return ref
    owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=key)
    with (work/'writer.lock').open('x') as stream:
        json.dump(owner,stream);stream.flush();os.fsync(stream.fileno())
    if descriptor.exists():
        state=json.loads(descriptor.read_text())
        if state['input_key']!=key:raise ValueError('immutable checkpoint differs')
        for pin in state['outputs'].values():guard.authenticate(pin,root)
    else:
        if any(p.name!='writer.lock' and not p.name.startswith('interrupted_writer_') for p in work.iterdir()):
            raise ValueError('uncheckpointed publication requires inspection')
        state=dict(format='STAGE3_ORIGIN_ARTIFACTS_V1',input_key=key,contract=contract,
            authorization_sha256=guard.budget['authorization_sha256'],
            code_hashes=code_hashes(),runtime_versions=runtime_versions(),scope=contract['scope'],outputs={})
        save_json(descriptor,state)
    snapshots=work/'executed_code';snapshots.mkdir(exist_ok=True)
    for source in sorted(Path(__file__).parent.glob('*.py')):
        name='executed_code/'+source.name
        if name not in state['outputs']:
            target=snapshots/source.name
            if not target.exists():target.write_bytes(source.read_bytes())
            pin=guard.pin(target)
            if pin['sha256']!=state['code_hashes'][source.name]:
                raise ValueError('executed code snapshot differs')
            state['outputs'][name]=pin;save_json(descriptor,state)
    tables={'features.parquet':'features','leads.parquet':'leads'}
    for name,table in tables.items():
        path=work/name
        if name not in state['outputs']:
            if path.exists():raise ValueError('uncheckpointed output cannot be silently rebuilt')
            rows=db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
            guard.reserve('derived_rows',rows*3)
            reserve_phase(guard,output_bytes=rows*1024+65536)
            db.execute(f"COPY (SELECT * FROM {table} ORDER BY source_station_id,direction,origin_utc) TO ? (FORMAT PARQUET,COMPRESSION ZSTD)",[str(path)])
            save_json(work/(name+'.pending.json'),dict(path=str(path),metadata=guard.metadata(path),input_key=key,rows=rows))
            state['outputs'][name]=guard.pin(path)
            save_json(descriptor,state)
        # Exact multiset checks protect resumed outputs; matching row totals alone do not.
        difference=db.execute(f"""SELECT count(*) FROM ((SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM {table})
          UNION ALL (SELECT * FROM {table} EXCEPT ALL SELECT * FROM read_parquet(?)))""",[str(path),str(path)]).fetchone()[0]
        if difference:raise ValueError('exact output projection differs')
    metric_report=dict(target_definition_version=contract['target'],source=contract.get('source',{}),
        source_manifest_sha256=contract.get('source_manifest_sha256',contract.get('source',{}).get('manifest',{}).get('sha256')),
        cohort_hash=contract.get('cohort_hash',contract.get('source',{}).get('cohort_hash')),
        availability_basis=contract.get('availability'),comparison_population='BASELINES_ONLY_PER_DIRECTION_AND_LEAD',
        pooled_summary='Each origin/lead forecast cell contributes once; overlapping target hours are not independent observations.',
        rows=metrics(db))
    for name,value in [('baseline_metrics.json',metric_report),('trajectory_summary.json',trajectory_summary(db)),('fold_manifest.json',contract)]:
        path=work/name
        if name not in state['outputs']:
            if path.exists():raise ValueError('uncheckpointed summary requires inspection')
            save_json(path,value);state['outputs'][name]=guard.pin(path);save_json(descriptor,state)
    pilot_gate=None
    if contract['scope']=='AUTHENTIC_PILOT_ONLY':
        minimum=contract['pilot_acceptance']['minimum_complete_common_origins']
        pilot_gate=dict(minimum=minimum,observed=verify_pilot_population(db,minimum=minimum))
    save_json(work/'candidate_verification.json',dict(input_key=key,status='PASS_EXACT_OUTPUTS',outputs=state['outputs'],pilot_population=pilot_gate))
    state['verification']=guard.pin(work/'candidate_verification.json')
    state['status']={'SYNTHETIC_FIXTURE_ONLY':'SYNTHETIC_VALIDATED_NOT_AUTHENTIC',
        'AUTHENTIC_PILOT_ONLY':'PASS_PILOT_ONLY','AUTHENTIC_STAGE3':'VERIFIED_PARTITION_NOT_FULL_STAGE3_PASS'}[contract['scope']]
    save_json(descriptor,state)
    guard.check();save_json(manifest_path,state)
    ref=guard.pin(manifest_path)
    previous=deepcopy(guard.budget);guard.budget['accepted_versions'][version]=ref
    save_json(guard.budget_path,guard.budget,expected=previous)
    (work/'writer.lock').unlink()
    return ref


def read_result(root,ref,guard,name):
    root=Path(root).resolve();path=guard.authenticate(ref,root)
    manifest=json.loads(path.read_text())
    producer_state=json.loads((root/'budget.json').read_text())
    accepted=producer_state['accepted_versions'].get(path.parent.name)
    if (accepted!=ref or producer_state['authorization_sha256']!=manifest['authorization_sha256']
            or (path.parent/'writer.lock').exists()):
        raise ValueError('publication is not accepted')
    if manifest['code_hashes']!=code_hashes() or manifest['runtime_versions']!=runtime_versions():
        raise ValueError('reader code changed; compatibility proof required')
    guard.authenticate(manifest['verification'],root)
    for pin in manifest['outputs'].values():guard.authenticate(pin,root)
    source=guard.authenticate(manifest['outputs'][name],root)
    if source.suffix!='.parquet':raise ValueError('bounded batch reader requires Parquet')
    with pq.ParquetFile(source) as parquet:
        guard.reserve('derived_rows',parquet.metadata.num_rows)
        for batch in parquet.iter_batches(batch_size=65536):
            guard.check();yield batch

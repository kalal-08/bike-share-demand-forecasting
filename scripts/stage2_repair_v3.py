"""New-grant-only Stage 2 entry point; closed v1/v2 allowances cannot launch it."""

from datetime import datetime, timezone
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import threading
import time

if str(Path.cwd()) not in sys.path: sys.path.insert(0,str(Path.cwd()))

import psutil
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from scripts.stage0_audit import LimitExceeded
from scripts.stage2_repaired_execution import RepairedFullStageMeter
from scripts.stage2_native_benchmark import reuse_proofs
from src.v2.data.collections import _lookup, _safe
from src.v2.data.stage2_repair import VERSION, execute
from src.v2.data.station_hour import contract_hash
from src.v2.data.station_hour_artifacts import iter_station_hours
from src.v2.data.april_pilot import PilotGuard


class Meter(RepairedFullStageMeter):
    def __init__(self,work):
        auth=json.loads((Path(work)/'authorization.json').read_text())
        if auth.get('execution_version')!=VERSION:
            raise ValueError('new, explicit V3 numeric authorization required; closed grants are not reusable')
        if (Path(work)/'resource_stop.json').exists(): raise ValueError('resource stop is unresolved')
        super().__init__(work)
        # Reuse the proven native census/watchdog; these aliases preserve the same caps.
        self.limits=dict(self.limits,original_baseline_bytes=0,total_stage1_bytes=self.max_disk,
            additional_stage1_bytes=self.max_disk,new_pilot_bytes=self.max_disk)
        self.owned_paths=(self.work,)
        self.peak_owned=self.peak_temporary=0
        self._sampling_lock=threading.Lock()
        self._authenticated_files={}
        self.authentication_cache_hits=0
        checkpoint=self.budget.get('authentication_checkpoint')
        if checkpoint:
            saved=json.loads(self.authenticate(checkpoint,self.work).read_text())
            if (saved['authorization_sha256']!=self.budget['authorization_sha256']
                    or saved['collection_sha256']!=self.auth['collection_sha256']):
                raise ValueError('authentication checkpoint scope differs')
            for name,item in saved['entries'].items():
                path=_safe(name,self.work)
                if (path!=_safe(item['pin']['path'],self.work)
                        or item['pin']['bytes']!=item['metadata'][0]):
                    raise ValueError('authentication checkpoint entry provenance differs')
                if path.is_file() and self.file_metadata(path)==item['metadata']:
                    self._authenticated_files[str(path)]=item

    _sample=PilotGuard._sample

    @staticmethod
    def file_metadata(path):
        info=Path(path).stat()
        return [info.st_size,info.st_mtime_ns,info.st_ino]

    def pin(self,path):
        path=Path(path).resolve();before=self.file_metadata(path)
        result=super().pin(path)
        after=self.file_metadata(path)
        if before!=after: raise ValueError('file changed during authentication')
        self._authenticated_files[str(path)]=dict(pin=result,metadata=after)
        return result

    def authenticate(self,pin,root):
        path=_safe(pin['path'],root);known=self._authenticated_files.get(str(path))
        if (known and known['pin']['sha256']==pin['sha256']
                and known['pin']['bytes']==pin.get('bytes',known['pin']['bytes'])
                and self.file_metadata(path)==known['metadata']):
            self.check();self.authentication_cache_hits+=1
            return path
        return super().authenticate(pin,root)

    def save_authentication_checkpoint(self):
        sequence=self.budget.get('authentication_checkpoint_sequence',0)+1
        path=self.work/f'authentication_checkpoint_{sequence:04}.json'
        entries={name:value for name,value in self._authenticated_files.items()
            if Path(name).is_relative_to(self.work)}
        save_json(path,dict(authorization_sha256=self.budget['authorization_sha256'],
            collection_sha256=self.auth['collection_sha256'],entries=entries,
            basis='COMPLETED_HASH_PROOFS_WITH_SIZE_MTIME_INODE_CONTINUITY'))
        self.budget['authentication_checkpoint']=self.pin(path)
        self.budget['authentication_checkpoint_sequence']=sequence
        self.budget['authentication_cache_hits']=self.budget.get('authentication_cache_hits',0)+self.authentication_cache_hits
        self.authentication_cache_hits=0
        self.persist()

    def check(self):
        started=time.monotonic()
        try:
            return PilotGuard.check(self)
        except OSError as exc:
            raise LimitExceeded('resource census failed closed: '+str(exc)) from exc
        finally:
            self.guard_seconds+=time.monotonic()-started
            self.guard_calls+=1

    def reserve(self,name,n):
        # Identity examination is not a point lookup: keep distinct denominators.
        if type(n) is not int or n<0 or self.budget.get(name,0)+n>self.limits[name]:
            raise RuntimeError(name+' ceiling')
        self.budget[name]=self.budget.get(name,0)+n
        self.persist()

    def phase(self,name,call):
        try:
            return super().phase(name,call)
        finally:
            save_json(self.work/'resource_measurements.json',self.measurements())
            self.save_authentication_checkpoint()

    def compatible_checkpoint_key(self,name,key,receipt,path):
        pin=self.budget.get('training_checkpoint_compatibility')
        if not pin: raise ValueError('checkpoint lineage differs: '+name)
        if not hasattr(self,'_training_compatibility'):
            self._training_compatibility=json.loads(self.authenticate(pin,self.work).read_text())
        if (not self._training_compatibility.get('producer_ast_equal')
                or not self._training_compatibility.get('native_helpers_equal')):
            raise ValueError('checkpoint producer equivalence is not proven')
        item=self._training_compatibility['checkpoints'].get(name)
        if (not item or item['old_input_key']!=receipt['input_key'] or item['new_input_key']!=key
                or Path(item['descriptor']['path'])!=path):
            raise ValueError('checkpoint compatibility differs: '+name)
        self.authenticate(item['descriptor'],self.work)


def complete_identity_exceptions(manifests,meter,root_hash,*,max_keys=10000):
    """Accepted deltas pin first occurrences; exhaustively collect every non-singleton.

    A unique key needs no per-row lookup. All repeated/conflicting keys must be
    resolved newest-to-oldest; a prefix sample cannot certify the complement.
    """
    keys=set();predicates=[]
    for number,manifest in enumerate(manifests):
        population=sum(pq.ParquetFile(p['path']).metadata.num_rows for p in manifest['objects'])
        unit=contract_hash(dict(identity=manifest['identity'],objects=manifest['objects'],root=root_hash))
        saved=meter.budget.setdefault('identity_generation_checkpoints',{}).get(unit)
        if saved:
            receipt=json.loads(meter.authenticate(saved,meter.work).read_text())
            if receipt['input_key']!=unit or receipt.get('eof') is not True: raise ValueError('identity EOF checkpoint differs')
            local_keys=receipt['keys']
        else:
            started=meter.budget.setdefault('identity_generations_started',[])
            if unit in started: raise ValueError('identity scan started without anchored EOF proof; no automatic rescan')
            started.append(unit);meter.persist()
            meter.reserve('identity_scan_rows',population);meter.reserve('identity_selects',1)
            local_keys=[]
            with closing(sqlite3.connect(Path(manifest['identity']['path']).as_uri()+'?mode=ro',uri=True)) as db:
                db.execute('PRAGMA query_only=ON');db.execute('PRAGMA cache_size=-8192')
                cursor=db.execute('SELECT ride_id FROM ids WHERE occurrences>1 OR conflict<>0')
                while chunk:=cursor.fetchmany(500):
                    meter.check();local_keys.extend(row[0] for row in chunk)
                    if len(local_keys)>max_keys: raise ValueError('exception-key ceiling; incomplete proof is unusable')
            folder=meter.work/'identity_scans';folder.mkdir(exist_ok=True)
            path=folder/(str(number)+'-'+unit[:12]+'.json')
            save_json(path,dict(input_key=unit,keys=local_keys,eof=True))
            meter.budget['identity_generation_checkpoints'][unit]=meter.pin(path);meter.persist()
        keys.update(local_keys)
        if len(keys)>max_keys: raise ValueError('exception-key ceiling; incomplete proof is unusable')
        predicates.append(dict(identity=manifest['identity'],reserved_population_upper_bound=population,eof=True))
    found=_lookup(manifests,keys,meter=meter)
    if set(found)!=keys: raise ValueError('complete exceptional identity resolution differs')
    decisions={k:(v[1],bool(v[2])) for k,v in found.items()}
    return decisions,dict(root=root_hash,complete=True,exhaustive_predicates=predicates,
        decisions_hash=contract_hash(decisions),keys=len(keys),method='ALL_PINNED_DELTA_NON_SINGLETONS_V1')


def main(work):
    work=Path(work).resolve()
    meter=Meter(work)
    if meter.budget.get('status') not in {'OWNER_AUTHORIZED_REPAIR','RUNNING_STAGE2_FULL','PASS_RESEARCH_SCOPE'}:
        raise ValueError('repair launch state is not authorized')
    if psutil.virtual_memory().available<meter.limits['min_ram_before']: raise RuntimeError('prelaunch RAM reserve')
    owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=meter.budget['authorization_sha256'])
    with (work/'writer.lock').open('x') as stream:
        json.dump(owner,stream);stream.flush();os.fsync(stream.fileno())
    success=False
    try:
        if meter.budget['status']=='PASS_RESEARCH_SCOPE':
            receipt=json.loads(meter.authenticate(meter.budget['verification_receipt'],work).read_text())
            if receipt.get('candidate_reader_verified') is not True:
                raise ValueError('post-publication recovery has no complete precommit proof')
            meter.start()
            ref=receipt['output'];count=sum(batch.num_rows for batch in iter_station_hours(work,ref,meter))
            if count!=receipt['rows']: raise ValueError('post-publication cache count differs')
            save_json(work/'default_reader_validation.json',dict(output=ref,rows=count,source_reparse_rows=0))
            success=True
            return
        meter.budget['status']='RUNNING_STAGE2_FULL';meter.persist();meter.start()
        manifests=meter.phase('input_authentication',lambda:reuse_proofs(Path.cwd(),meter))
        root_hash='44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc'
        current=meter.pin(Path.cwd()/'data/v2/stage1/batch3_202609_recovery1/accepted/manifest.json')
        if meter.auth.get('collection_sha256')!=root_hash or current['sha256']!=root_hash: raise ValueError('grant collection differs')
        code_pins={p:meter.pin(Path(p)) for p in
            ['scripts/stage2_repair_v3.py','src/v2/data/stage2_repair.py','scripts/stage2_native_benchmark.py',
             'src/v2/data/collections.py','src/v2/data/station_hour_artifacts.py','src/v2/data/research.py',
             'src/v2/data/april_pilot.py','src/v2/data/cached_batches.py','scripts/stage0_snapshot.py',
             'scripts/stage2_repaired_execution.py','src/v2/data/ingest.py']}
        revision=contract_hash(code_pins)
        descriptor=work/('executed_code_'+revision[:16]+'.json')
        if not descriptor.exists():
            snapshots=work/'executed_code'/revision[:16];snapshots.mkdir(parents=True)
            for name,pin in code_pins.items():
                target=snapshots/Path(name).name
                with target.open('xb') as out: out.write(Path(name).read_bytes())
                if meter.pin(target)['sha256']!=pin['sha256']: raise ValueError('code snapshot changed')
            save_json(descriptor,code_pins)
        inputs=[]
        for m in manifests:
            if len(m['objects'])!=1: raise ValueError('this repair expects one immutable monthly object')
            obj=m['objects'][0]
            inputs.append(dict(obj,source_month=m['source_month'],complete=True,
                source_proof=m['source_proof'],rows=pq.ParquetFile(obj['path']).metadata.num_rows))
        identity_path=work/'identity_proof.json'
        if identity_path.exists():
            anchor=meter.budget.get('identity_checkpoint')
            if not anchor: raise ValueError('unanchored identity checkpoint')
            saved=json.loads(meter.authenticate(anchor,work).read_text())
            decisions=saved['decisions'];proof=saved['proof']
            if proof['root']!=root_hash or proof['decisions_hash']!=contract_hash(decisions): raise ValueError('identity checkpoint scope differs')
        else:
            decisions,proof=meter.phase('complete_identity',lambda:complete_identity_exceptions(manifests,meter,root_hash))
            save_json(identity_path,dict(decisions=decisions,proof=proof))
            meter.budget['identity_checkpoint']=meter.pin(identity_path);meter.persist()
        utc=timezone.utc
        months={f'{y:04}-{m:02}' for y in (2024,2025,2026) for m in range(1,13) if '2024-10'<=f'{y:04}-{m:02}'<='2026-01'}
        ref=meter.phase('native_repair',lambda:execute(work.parent,work.name,inputs,decisions,root_hash,meter,
            training_months=months,start=datetime(2024,10,1,4,tzinfo=utc),cutoff=datetime(2026,2,1,5,tzinfo=utc),
            end=datetime(2026,10,1,4,tzinfo=utc),data_scope='AUTHENTIC_FULL_STAGE',identity_proof=proof,lock_owner=owner))
        before=meter.budget['source_reads']
        count=meter.phase('candidate_reader_cache',lambda:sum(batch.num_rows for batch in iter_station_hours(work,ref,meter,_candidate=True)))
        manifest=json.loads(Path(ref['path']).read_text())
        if count!=manifest['rows'] or meter.budget['source_reads']!=before: raise ValueError('candidate cache proof differs')
        receipt_path=work/'repair_validation.json'
        save_json(receipt_path,dict(status='PASS_RESEARCH_SCOPE_CHECKS',output=ref,
            candidate_reader_verified=True,source_reparse_rows=0,rows=count))
        meter.budget.update(status='PASS_RESEARCH_SCOPE',accepted_manifest_sha256=ref['sha256'],verification_receipt=meter.pin(receipt_path))
        meter.persist()
        count=meter.phase('default_reader_cache',lambda:sum(batch.num_rows for batch in iter_station_hours(work,ref,meter)))
        if count!=manifest['rows'] or meter.budget['source_reads']!=before: raise ValueError('accepted cache proof differs')
        save_json(work/'default_reader_validation.json',dict(output=ref,rows=count,source_reparse_rows=0))
        success=True
    except Exception as exc:
        meter.budget['status']='BLOCKED'
        meter.budget.setdefault('failures',[]).append(dict(phase=meter.budget.get('phase'),reason=str(exc)))
        meter.persist()
        raise
    finally:
        meter.stop()
        if success and json.loads((work/'writer.lock').read_text())==owner: (work/'writer.lock').unlink()


if __name__=='__main__':
    main(sys.argv[1])

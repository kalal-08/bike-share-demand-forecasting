"""Source-once collections with immutable identity deltas and explicit reader pins.

This library has no acquisition or real-data execution command. Callers must
provide authenticated source proofs and a separately authorized resource guard.
"""

import hashlib
import importlib.metadata
import inspect
import json
import os
import re
import sqlite3
from dataclasses import asdict
from itertools import batched
from pathlib import Path

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.contracts.trip import arrow_schema
from src.v2.data.canonical import canonicalize
from src.v2.data.ingest import POLICIES, connection
from src.v2.data.reconcile import endpoint_rows
from src.v2.data.verification import reserve_phase

FORMAT = 'SOURCE_ONCE_COLLECTION_V1'


def _engine_wrapper_hash(guard):
    return digest(Path(inspect.unwrap(connection).__code__.co_filename), guard)


def parsed_cache_key(source_hashes, policies, transformation_hash):
    """Verifier, target, mapping and identity generations do not change parsed values."""
    return hashlib.sha256(json.dumps([source_hashes, policies, transformation_hash,
        importlib.metadata.version('tzdata')],sort_keys=True).encode()).hexdigest()


def _safe(path, root):
    path, root = Path(path).absolute(), Path(root).resolve()
    if not path.resolve().is_relative_to(root):
        raise ValueError('artifact crosses collection boundary')
    for part in (path, *path.parents):
        if part.is_symlink() or part.is_junction():
            raise ValueError('reparse point in artifact path')
        if part == root:
            break
    return path.resolve()


def _pin(path, guard):
    return dict(path=str(path.resolve()),bytes=path.stat().st_size,sha256=digest(path,guard))


def _authenticate(pin, root, guard):
    path = _safe(pin['path'],root)
    if not path.is_file():
        raise ValueError('pinned artifact is missing')
    if (('bytes' in pin and path.stat().st_size != pin['bytes'])
            or digest(path,guard) != pin['sha256']):
        raise ValueError('artifact size/hash differs from pinned descriptor')
    return path


def _chain(ref, guard, *, _candidate_budget=None):
    result, seen = [], set()
    root = Path(ref['path']).resolve().parents[2]
    while ref:
        path = _authenticate(ref,root,guard)
        if path.name != 'manifest.json' or path.parent.name != 'accepted':
            raise ValueError('collection reference is not an accepted manifest path')
        if path in seen or len(seen) >= 24:
            raise ValueError('cyclic or oversized collection generation chain')
        seen.add(path)
        manifest = json.loads(path.read_text())
        if manifest.get('format') != FORMAT:
            raise ValueError('legacy snapshots require the legacy reader, not implicit migration')
        state = json.loads((path.parent.parent/'accounting.json').read_text())
        if state.get('status') != 'COMPLETE' or state.get('accepted_manifest_sha256') != ref['sha256']:
            raise ValueError('collection has no COMPLETE acceptance anchor')
        if manifest.get('budget_gate'):
            gate=manifest['budget_gate']; budget_path=_safe(gate['path'],root)
            budget=json.loads(budget_path.read_text())
            # Producers authenticate their own candidate cache before the outer
            # acceptance marker. Public readers and every parent remain strict.
            pending_candidate=(not result and _candidate_budget==gate and budget.get('status')=='PENDING')
            accepted_hash=budget.get('accepted_manifest_sha256')
            if (budget_path.parent!=path.parent.parent
                    or (budget.get('status')!='COMPLETE' and not pending_candidate)
                    or budget.get('authorization_sha256')!=gate['authorization_sha256']
                    or (not pending_candidate and accepted_hash!=ref['sha256'])
                    or (pending_candidate and accepted_hash not in (None,ref['sha256']))
                    or (budget_path.parent/'resource_stop.json').exists()):
                raise ValueError('collection budget acceptance is incomplete or stopped')
        if manifest['root'] != str(root):
            raise ValueError('collection root differs')
        _authenticate(manifest['identity'],root,guard)
        proof_path = _authenticate(manifest['source_proof'],root,guard)
        proof = json.loads(proof_path.read_text())
        if proof['canonical_inputs'] != manifest['objects']:
            raise ValueError('monthly objects differ from source proof')
        if proof.get('budget_gate')!=manifest.get('budget_gate'):
            raise ValueError('source proof budget binding differs')
        if proof.get('logical_reader')!=manifest.get('logical_reader'):
            raise ValueError('source proof logical reader differs')
        if manifest.get('logical_reader'):
            _authenticate(manifest['logical_reader'],root,guard)
        for item in manifest['objects']:
            _authenticate(item,root,guard)
        result.append(manifest)
        ref = manifest['parent']
    months = [m['source_month'] for m in result]
    if len(months) != len(set(months)):
        raise ValueError('duplicate source month in collection')
    return result


def _lookup(manifests, keys, *, meter=None):
    """Resolve only a bounded batch against the pinned newest-to-oldest delta chain."""
    result = {}
    for manifest in manifests:
        pending = sorted(set(keys)-result.keys())
        if not pending:
            break
        db = sqlite3.connect(Path(manifest['identity']['path']).as_uri()+'?mode=ro',uri=True)
        try:
            db.execute('PRAGMA query_only=ON')
            db.execute('PRAGMA cache_size=-8192')
            for start in range(0,len(pending),500):
                part = pending[start:start+500]
                if meter is not None:
                    meter.reserve_identity_query(len(part))
                for ride, content, first, conflict, count in db.execute(
                        'SELECT * FROM ids WHERE ride_id IN ('+','.join('?' for _ in part)+')',part):
                    if meter is not None:
                        meter.note_identity_row()
                    result[ride] = (content,first,conflict,count)
        finally:
            db.close()
    return result


def prepare_reader(work,proof,guard,*,first=1):
    """Prove exact ordinals before allocation; overlapping groups use bounded windows."""
    import pyarrow.parquet as pq
    work=Path(work);root=work.parent.resolve()
    reserve_phase(guard,spill_bytes=1024**3)
    objects=proof['canonical_inputs'];groups=[];population=0;group_complete=True
    max_rows,max_bytes,window=100000,256*1024**2,65536
    for item in objects:
        path=_authenticate(item,root,guard.check);file=pq.ParquetFile(path)
        if str(file.schema_arrow.field('record_index').type)!='int64':
            raise ValueError('ordinal type is not int64')
        for index in range(file.metadata.num_row_groups):
            guard.check();meta=file.metadata.row_group(index);n=meta.num_rows;population+=n
            bound=meta.total_byte_size
            group=dict(path=str(path),group=index,rows=n,uncompressed_bytes=bound)
            if n<=max_rows and bound<=max_bytes and n:
                values=file.read_row_group(index,columns=['record_index']).column(0).to_pylist()
                if any(v is None for v in values):raise ValueError('NULL ordinal')
                values.sort();group.update(first=values[0],last=values[-1])
                group_complete &= values==list(range(values[0],values[0]+n))
            else:group_complete=False
            groups.append(group)
    if population!=sum(m['parsed_rows'] for m in proof['members']):
        raise ValueError('ordinal source population differs from EOF proof')
    ordered=sorted(groups,key=lambda g:g.get('first',0));next_row=first
    for group in ordered:
        group_complete &= group.get('first')==next_row
        next_row+=group['rows']
    mode='ROW_GROUP_RANGES' if group_complete else 'ORDINAL_WINDOWS'
    if mode=='ORDINAL_WINDOWS':
        sql=connection(work)
        try:
            for lower in range(first,first+population,window):
                guard.check();upper=min(first+population-1,lower+window-1)
                # LIMIT also bounds hostile duplicate populations before Python materialization.
                rows=sql.execute('SELECT record_index FROM read_parquet(?,hive_partitioning=false) '
                    'WHERE record_index BETWEEN ? AND ? ORDER BY record_index LIMIT ?',
                    [[p['path'] for p in objects],lower,upper,window+1]).fetchall()
                if [r[0] for r in rows]!=list(range(lower,upper+1)):
                    raise ValueError('missing, duplicate or out-of-range ordinals')
        finally:sql.close()
    descriptor=dict(format='BOUNDED_LOGICAL_ORDINAL_V1',mode=mode,inputs=objects,first=first,
        rows=population,groups=ordered if mode=='ROW_GROUP_RANGES' else [],window_rows=window,
        max_group_rows=max_rows,max_group_uncompressed_bytes=max_bytes,
        reader_code_sha256=digest(Path(__file__),guard.check))
    target=work/'logical_reader.json'
    if target.exists():
        if json.loads(target.read_text())!=descriptor:raise ValueError('reader checkpoint differs')
    else:save_json(target,descriptor)
    return _pin(target,guard.check)


def _source_rows(objects,guard,reader=None,*,meter=None):
    import pyarrow.parquet as pq
    names = arrow_schema().names + ['record_index']
    if reader:
        path=(meter.authenticate(reader,Path(reader['path']).resolve().parents[1]) if meter is not None
            else _authenticate(reader,Path(reader['path']).resolve().parents[1],guard))
        plan=json.loads(path.read_text())
        if plan.get('format')!='BOUNDED_LOGICAL_ORDINAL_V1' or plan['inputs']!=objects:
            raise ValueError('logical reader inputs or version differ')
        if not (0<plan['max_group_rows']<=100000 and 0<plan['max_group_uncompressed_bytes']<=256*1024**2
                and 0<plan['window_rows']<=65536):
            raise ValueError('logical reader allocation bounds differ')
        if plan['mode']=='ROW_GROUP_RANGES':
            file=None;current=None
            try:
                for group in plan['groups']:
                    guard()
                    if group['path'] not in {p['path'] for p in objects}:raise ValueError('reader group outside pinned objects')
                    # Thousands of small groups must not repeatedly decode the same footer.
                    if current!=group['path']:
                        if file is not None:file.close()
                        file=pq.ParquetFile(group['path']);current=group['path']
                    meta=file.metadata.row_group(group['group'])
                    if (meta.num_rows>plan['max_group_rows']
                            or meta.total_byte_size>plan['max_group_uncompressed_bytes']):
                        raise ValueError('logical reader group exceeds allocation bound')
                    if meter is not None:
                        meter.reserve_source(meta.num_rows)
                    table=file.read_row_group(group['group'],columns=names)
                    if meter is not None:
                        meter.note_source_decoded(table.num_rows)
                    table=table.sort_by([('record_index','ascending')])
                    for batch in table.to_batches(max_chunksize=4096):
                        guard();yield from batch.to_pylist()
            finally:
                if file is not None:file.close()
        elif plan['mode']=='ORDINAL_WINDOWS':
            if meter is not None:
                raise ValueError('metered pilot requires proven single-pass row groups')
            sql=connection(path.parent)
            try:
                fields=','.join('"'+n+'"' for n in names)
                for lower in range(plan['first'],plan['first']+plan['rows'],plan['window_rows']):
                    guard();upper=min(plan['first']+plan['rows']-1,lower+plan['window_rows']-1)
                    cursor=sql.execute('SELECT '+fields+' FROM read_parquet(?,hive_partitioning=false) '
                        'WHERE record_index BETWEEN ? AND ? ORDER BY record_index LIMIT ?',
                        [[p['path'] for p in objects],lower,upper,plan['window_rows']+1])
                    count=lower
                    for batch in cursor.to_arrow_reader(4096):
                        guard()
                        for row in batch.to_pylist():
                            if row['record_index']!=count or count>upper:raise ValueError('logical reader ordinal differs')
                            count+=1;yield row
                    if count!=upper+1:raise ValueError('logical reader ordinal population differs')
            finally:sql.close()
        else:raise ValueError('unsupported logical ordering algorithm')
        return
    if meter is not None:
        raise ValueError('metered pilot requires a pinned logical reader')
    for item in objects:
        file = pq.ParquetFile(item['path'])
        for batch in file.iter_batches(batch_size=4096,columns=names):
            guard()
            yield from batch.to_pylist()


def _rows(manifests,guard,kind):
    for manifest in reversed(manifests):
        batch = []
        for row in _source_rows(manifest['objects'],guard,manifest.get('logical_reader')):
            batch.append(row)
            if len(batch)==4096:
                yield from _classify(batch,manifests,kind)
                batch=[]
        yield from _classify(batch,manifests,kind)


def _classify(batch,manifests,kind,*,meter=None):
    decisions = _lookup(manifests,{r['ride_id_dedup_key'] for r in batch if r['ride_id_dedup_key'] is not None},meter=meter)
    for row in batch:
        key = row['ride_id_dedup_key']
        first,conflict = decisions[key][1:3] if key is not None else (None,False)
        status = ('MISSING_RIDE_ID' if key is None else 'CONFLICTING_RIDE_ID' if conflict
                  else 'EXACT_DUPLICATE' if row['record_index']!=first else row['row_status'])
        row = dict(row,row_outcome=status,duplicate_of=first)
        if kind=='quality':
            yield from endpoint_rows(row)
        elif kind=='occurrences' or (kind=='canonical' and status=='CANONICAL') or (kind=='quarantine' and status not in ('CANONICAL','EXACT_DUPLICATE')):
            yield row


def read_collection(ref, guard, *, kind='occurrences'):
    """Read one explicit, authenticated generation; never consult a latest pointer."""
    if kind not in {'occurrences','canonical','quarantine','quality'}:
        raise ValueError('unsupported collection reader kind')
    path = Path(ref['path']).resolve()
    if path.name != 'manifest.json' or path.parent.name != 'accepted':
        raise ValueError('reader requires the accepted manifest, not an unaccepted descriptor')
    root = path.parents[2]
    _authenticate(ref,root,guard)
    manifest = json.loads(path.read_text())
    if manifest.get('format') == FORMAT:
        yield from _rows(_chain(ref,guard),guard,kind)
    else:
        import pyarrow.parquet as pq
        from src.v2.data.ingest import verify_ingest
        work = path.parent.parent
        verify_ingest(work,guard)
        _authenticate(ref,root,guard)
        from src.v2.data.verification import output_root
        accepted = output_root(work, manifest)
        files = sorted(accepted.glob('source_month=*/canonical.parquet')) if kind=='canonical' else [accepted/f'{kind}.parquet']
        for file in files:
            for batch in pq.ParquetFile(file).iter_batches(batch_size=4096):
                guard()
                yield from batch.to_pylist()


def _build_identity(work,proof,parents,guard,identity_bytes):
    file = work/'identity.sqlite'
    if file.exists():
        raise ValueError('uncheckpointed identity output retained; use an approved fresh namespace')
    db = sqlite3.connect(file)
    try:
        db.execute('PRAGMA journal_mode=DELETE')
        db.execute('PRAGMA page_size=4096')
        db.execute('PRAGMA cache_size=-8192')
        db.execute('PRAGMA temp_store=FILE')
        db.execute(f'PRAGMA max_page_count={identity_bytes//4096}')
        db.execute('CREATE TABLE ids(ride_id TEXT PRIMARY KEY,content_hash BLOB,first_row INTEGER,conflict INTEGER,occurrences INTEGER) WITHOUT ROWID')
        db.execute('CREATE TABLE provenance(member TEXT,ordinal INTEGER,PRIMARY KEY(member,ordinal)) WITHOUT ROWID')
        total = parents[0]['total_rows'] if parents else 0
        initial_total = total
        counts = {m['member']:0 for m in proof['members']}
        fields = arrow_schema().names
        for batch in batched(_source_rows(proof['canonical_inputs'],guard.check,proof.get('logical_reader')),4096):
            inherited = _lookup(parents,{r['ride_id_dedup_key'] for r in batch if r['ride_id_dedup_key'] is not None})
            for row in batch:
                total += 1
                if row['record_index'] != total or row['source_month'] != proof['source_month']:
                    raise ValueError('source ordinal or month differs from append-only admission order')
                member = next((m for m in proof['members'] if m['member']==row['source_member']),None)
                if (not member or member['sha256']!=row['source_member_sha256']
                        or member['archive_sha256']!=row['source_zip_sha256']):
                    raise ValueError('source member provenance differs')
                counts[row['source_member']] += 1
                if row['source_row_number'] != counts[row['source_member']]:
                    raise ValueError('source member logical ordinals are incomplete')
                expected = asdict(canonicalize(json.loads(row['raw_record_json']),row['source_month'],
                    row['source_zip_sha256'],row['source_member'],row['source_member_sha256'],row['source_row_number']))
                if any(row[n]!=expected[n] for n in fields):
                    raise ValueError('canonical values differ from the preserved raw record and policy')
                db.execute('INSERT INTO provenance VALUES(?,?)',(row['source_member'],row['source_row_number']))
                key = row['ride_id_dedup_key']
                if key is not None:
                    found = db.execute('SELECT content_hash,first_row,conflict,occurrences FROM ids WHERE ride_id=?',(key,)).fetchone()
                    if found is None:
                        found = inherited.get(key)
                    content = bytes.fromhex(row['content_sha256'])
                    values = (content,row['record_index'],0,1) if found is None else (
                        found[0],found[1],int(bool(found[2]) or found[0]!=content),found[3]+1)
                    db.execute('INSERT OR REPLACE INTO ids VALUES(?,?,?,?,?)',(key,*values))
            db.commit(); guard.check()
            if report:=getattr(guard,'progress',None):
                report('identity_build',total-initial_total,partial_resumable=False)
        if counts != {m['member']:m['parsed_rows'] for m in proof['members']}:
            raise ValueError('member EOF populations do not reconcile')
        db.commit()
        return total
    finally:
        db.close()


def _verify_identity(manifest,parents,work,guard,*,checkpoint_state=None):
    """Independently aggregate only the new month, then compare every changed ID."""
    sql = connection(work)
    db = sqlite3.connect(Path(manifest['identity']['path']).as_uri()+'?mode=ro',uri=True)
    try:
        sql.read_parquet([p['path'] for p in manifest['objects']],hive_partitioning=False).create_view('new_rows')
        groups = reused = 0
        report = getattr(guard,'progress',None)
        scope = dict(manifest=manifest,parents=[m['identity'] for m in parents],
            verifier_sha256=digest(Path(__file__),guard.check),
            engine_wrapper_sha256=_engine_wrapper_hash(guard.check))
        scope_hash = hashlib.sha256(json.dumps(scope,sort_keys=True).encode()).hexdigest()
        saved = (checkpoint_state.setdefault('identity_partition_checkpoints',{})
            .setdefault(scope_hash,{}) if checkpoint_state is not None else {})
        for part in range(32):
            guard.check()
            if str(part) in saved:
                path = _authenticate(saved[str(part)],guard.path,guard.check)
                previous = json.loads(path.read_text())
                if (path.parent!=work.resolve() or previous.get('scope')!=scope
                        or previous.get('partition')!=part
                        or type(previous.get('identity_rows')) is not int
                        or previous['identity_rows']<0):
                    raise ValueError('independent identity partition proof differs')
                groups += previous['identity_rows']; reused += 1
                if report:report('identity_verification',groups,partitions_complete=part+1,reused=True)
                continue
            before = groups
            cursor = sql.execute('''SELECT ride_id_dedup_key,arg_min(content_sha256,record_index),min(record_index),
                min(content_sha256)<>max(content_sha256),count(*) FROM new_rows
                WHERE ride_id_dedup_key IS NOT NULL AND hash(ride_id_dedup_key)%32=? GROUP BY 1''',[part])
            while rows := cursor.fetchmany(500):
                inherited = _lookup(parents,{r[0] for r in rows})
                actual_rows = _lookup([manifest],{r[0] for r in rows})
                for key,content,first,conflict,count in rows:
                    old = inherited.get(key)
                    expected = (bytes.fromhex(content),first,int(conflict),count) if old is None else (
                        old[0],old[1],int(bool(old[2]) or conflict or old[0]!=bytes.fromhex(content)),old[3]+count)
                    actual = actual_rows.get(key)
                    if actual != expected:
                        raise ValueError('independent identity reconciliation failed')
                    groups += 1
                if report:report('identity_verification',groups,partitions_complete=part,partition=part)
            if checkpoint_state is not None:
                # The full scope stays in the proof and anchor; keep Windows paths short.
                path = work/f'iv-{scope_hash[:12]}-{part:02d}.json'
                value = dict(scope=scope,partition=part,identity_rows=groups-before)
                if path.exists():
                    if json.loads(path.read_text())!=value:
                        raise ValueError('existing independent identity partition proof differs')
                else:save_json(path,value)
                saved[str(part)] = _pin(path,guard.check)
                save_json(work/'accounting.json',checkpoint_state)
            if report:report('identity_verification',groups,partitions_complete=part+1,reused=False)
        if groups != db.execute('SELECT count(*) FROM ids').fetchone()[0]:
            raise ValueError('identity delta contains missing or extra decisions')
        return dict(status='PASS',identity_rows=groups,reused_partitions=reused,source_csv_rows_parsed=0)
    finally:
        db.close(); sql.close()


def publish_collection(work,source_proof,guard,*,parent=None,identity_bytes):
    """Publish/recover one month from a pre-authenticated source cache, never a CSV."""
    work = Path(work).absolute(); root = work.parent.resolve()
    _safe(work,root)
    if not isinstance(guard,ResourceGuard) or guard.path.resolve()!=root:
        raise ValueError('collection requires an encompassing authorized resource guard')
    if type(identity_bytes) is not int or identity_bytes<65536:
        raise ValueError('identity allocation must be declared explicitly')
    proof_path = _authenticate(source_proof,root,guard.check)
    proof = json.loads(proof_path.read_text())
    if proof.get('policies') != POLICIES:
        raise ValueError('source policy is not the approved parsed interpretation')
    if (proof.get('source_snapshot_complete') is not True or not re.fullmatch(r'20\d\d-(0[1-9]|1[0-2])',proof['source_month'])
            or not proof.get('members') or not proof.get('canonical_inputs')
            or any(not m['eof'] or m['crc_status']!='PASS' for m in proof['members'])):
        raise ValueError('source proof is not complete')
    if parent:
        _authenticate(parent,root,guard.check)
    parents = _chain(parent,guard.check) if parent else []
    if parents and parents[0]['root'] != str(root):
        raise ValueError('parent and child collection roots differ')
    if any(m['source_month']==proof['source_month'] for m in parents):
        raise ValueError('source month already admitted; use its accepted cache')
    if parents and parents[0]['policies'] != proof['policies']:
        raise ValueError('parsed interpretation differs from parent generation')
    for item in proof['canonical_inputs']:
        _authenticate(item,root,guard.check)
    if proof.get('logical_reader'):
        plan=json.loads(_authenticate(proof['logical_reader'],root,guard.check).read_text())
        if plan['inputs']!=proof['canonical_inputs'] or plan['first']!=(parents[0]['total_rows']+1 if parents else 1):
            raise ValueError('logical reader source or admission range differs')
    work.mkdir(exist_ok=True)
    receipt = work/'accounting.json'
    if receipt.exists():
        state = json.loads(receipt.read_text())
        if state['source_proof']!=source_proof or state['parent']!=parent:
            raise ValueError('recovery inputs differ from durable preflight')
        if state['status']=='COMPLETE':
            ref = _pin(work/'accepted/manifest.json',guard.check)
            _chain(ref,guard.check,_candidate_budget=proof.get('budget_gate'))
            return ref
    else:
        state = dict(status='PENDING',source_proof=source_proof,parent=parent,source_csv_rows_parsed=0)
        save_json(receipt,state)
    lock = root/'source_once_writer.lock'
    # An exclusive writer file serializes cooperating writers. A crash-stale lock
    # fails closed; removing it is a separate, explicitly authorized recovery action.
    with lock.open('x') as stream:
        if proof.get('budget_gate'):
            import psutil
            owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),work=str(work.resolve()),
                source_proof=source_proof,budget_gate=proof['budget_gate'])
            stream.write(json.dumps(owner,sort_keys=True))
            save_json(work/'writer_identity.json',owner)
        else:
            stream.write(str(os.getpid()))
        stream.flush(); os.fsync(stream.fileno())
    try:
        saved = work/'identity_descriptor.json'
        growth = 0 if saved.exists() else identity_bytes
        reserve_phase(guard,output_bytes=growth,journal_bytes=2*growth,spill_bytes=1024**3)
        if saved.exists():
            manifest = json.loads(saved.read_text())
            if digest(saved,guard.check)!=state.get('identity_descriptor_sha256'):
                raise ValueError('identity checkpoint lacks its durable acceptance pin')
            _authenticate(manifest['identity'],root,guard.check)
        else:
            if begin:=getattr(guard,'begin_phase',None):
                begin('identity_build',1800,'Bounded retained-object build; extend only with committed-row progress',
                    sum(m['parsed_rows'] for m in proof['members']),'Complete identity descriptor; partial build is not resumable')
            total = _build_identity(work,proof,parents,guard,identity_bytes)
            manifest = dict(format=FORMAT,root=str(root),source_month=proof['source_month'],parent=parent,
                objects=proof['canonical_inputs'],source_proof=source_proof,policies=proof['policies'],
                parsed_cache_key=parsed_cache_key([[proof['source_month'],m['archive_sha256'],m['member'],m['sha256']]
                    for m in proof['members']],proof['policies'],proof['transformation_sha256']),
                total_rows=total,identity=_pin(work/'identity.sqlite',guard.check),
                representative_rule='FIRST_ADMITTED_RECORD_INDEX_V1',
                timestamp_basis='OWNER_APPROVED_PROVISIONAL',provider_timezone_verified=False,
                historical_station_validity='NOT_VERIFIED',calendar_window_complete='NOT_VERIFIED')
            if proof.get('budget_gate'):
                manifest['budget_gate']=proof['budget_gate']
            if proof.get('logical_reader'):
                manifest['logical_reader']=proof['logical_reader']
            # Pin before later writes: a descriptor alone is not acceptance.
            state['identity_descriptor_sha256']=hashlib.sha256((json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()).hexdigest()
            save_json(receipt,state)
            save_json(saved,manifest)
        state['output_descriptor_sha256']=hashlib.sha256((json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()).hexdigest()
        save_json(receipt,state)
        save_json(work/'output_descriptor.json',manifest)
        scope = dict(output_descriptor_sha256=state['output_descriptor_sha256'],
            verifier_sha256=digest(Path(__file__),guard.check),
            engine_wrapper_sha256=_engine_wrapper_hash(guard.check))
        previous = state.get('verification_checkpoint')
        restored = None
        if previous and _safe(previous['path'],root).exists():
            proof_file = _authenticate(previous,root,guard.check)
            if proof_file.parent != work.resolve():
                raise ValueError('verification checkpoint is outside its generation')
            candidate = json.loads(proof_file.read_text())
            if candidate['scope']==scope:
                restored = candidate
        if restored is None:
            if begin:=getattr(guard,'begin_phase',None):
                begin('identity_verification',1200,'Batched lookup probe suggests a shorter phase; full cost remains measured',
                    32,'Hash-bound independent partition proofs')
            result = dict(scope=scope,result=_verify_identity(manifest,parents,work,guard,checkpoint_state=state))
            target = work/'verification.json'
            if target.exists():
                target = work/('verification-'+hashlib.sha256(json.dumps(scope,sort_keys=True).encode()).hexdigest()+'.json')
            state['verification_checkpoint'] = dict(path=str(target.resolve()),
                sha256=hashlib.sha256((json.dumps(result,indent=2,sort_keys=True)+'\n').encode()).hexdigest())
            save_json(receipt,state)
            save_json(target,result)
        # Cache authentication is a fresh descriptor/byte read, not a second ingestion.
        for item in manifest['objects']+[manifest['identity']]:
            _authenticate(item,root,guard.check)
        _authenticate(source_proof,root,guard.check)
        if parent:
            _chain(parent,guard.check)
        accepted = work/'accepted'; accepted.mkdir(exist_ok=True)
        save_json(accepted/'manifest.json',manifest)
        state.update(status='COMPLETE',accepted_manifest_sha256=digest(accepted/'manifest.json',guard.check),cache_reuse_verified=True)
        save_json(receipt,state)
        return _pin(accepted/'manifest.json',guard.check)
    finally:
        lock.unlink()

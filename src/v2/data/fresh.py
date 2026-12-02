"""One-pass source objects; source completeness never implies production eligibility."""

import csv
import hashlib
import importlib.metadata
import inspect
import io
import json
import os
import sqlite3
import zipfile
from collections import Counter
from itertools import batched
from pathlib import Path

from scripts.stage0_audit import digest, validate_member
from scripts.stage0_snapshot import save_json
from src.v2.contracts.archive import ArchiveSpec
from src.v2.contracts.trip import arrow_schema
from src.v2.data import canonical, collections as logical
from src.v2.data.ingest import POLICIES
from src.v2.data.verification import reserve_phase
from src.v2.data.zipstream import HEADER, stream_archive


def inspect_source(path, month, url, limits, guard, *, observed_members=None):
    """Hash and CRC every admitted member before any trip record is decoded."""
    path = Path(path)
    archive_hash = digest(path, guard)
    members = []
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        names = [i.filename for i in infos]
        if len(set(names)) != len(names) or not names:
            raise ValueError('duplicate or empty ZIP member set')
        if sum(i.file_size for i in infos) > limits.max_uncompressed_bytes:
            raise ValueError('aggregate uncompressed size limit')
        if observed_members is not None:
            observed = {m['name']:(m['uncompressed_bytes'],m['crc32']) for m in observed_members}
            actual = {i.filename:(i.file_size,i.CRC) for i in infos}
            if actual != observed:
                raise ValueError('official observed member metadata differs')
        for info in infos:
            validate_member(info,max_ratio=limits.max_ratio,max_size=limits.max_member_bytes)
            if (info.is_dir() or not info.filename.endswith('.csv') or info.flag_bits & 1
                    or (info.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError('unsupported encrypted, symbolic or non-CSV member')
            sha = hashlib.sha256()
            with archive.open(info) as stream:
                header_bytes = stream.readline(65537)
                if len(header_bytes) > 65536:
                    raise ValueError('CSV header exceeds bound')
                header = tuple(next(csv.reader([header_bytes.decode('utf-8-sig')])))
                if header != HEADER:
                    raise ValueError('unapproved CSV header/schema')
                sha.update(header_bytes)
                while block := stream.read(1024*1024):
                    guard(); sha.update(block)
            members.append(dict(name=info.filename,size_bytes=info.file_size,
                sha256=sha.hexdigest(),header=list(header)))
    value = dict(path=str(path),source_month=month,source_url=url,sha256=archive_hash,members=members)
    ArchiveSpec.from_dict(value)
    return value


def transformation_hash(guard):
    """Do not invalidate parsed values for an acquisition or verifier-only revision."""
    from scripts import stage0_audit, stage0_followup
    from src.v2.contracts import trip
    from src.v2.data import zipstream
    recipe = dict(parse_source=inspect.getsource(parse_source),
        utc_candidates=inspect.getsource(stage0_followup.utc_candidates),
        source_zone=stage0_audit.NY.key,
        dependencies={str(Path(m.__file__).name):digest(Path(m.__file__),guard)
            for m in (canonical, trip, zipstream, stage0_followup)},
        policies=POLICIES,tzdata=importlib.metadata.version('tzdata'),
        pyarrow=importlib.metadata.version('pyarrow'))
    return hashlib.sha256(json.dumps(recipe,sort_keys=True).encode()).hexdigest()


def parse_source(work, spec, limits, guard, reserve, *, first=1, row_group_rows=16384, budget_gate=None):
    """Emit all occurrences once; only a complete pinned proof permits zero-row reuse."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    work = Path(work)
    proof_path = work/'source_proof.json'
    recipe = transformation_hash(guard.check)
    if proof_path.exists():
        proof = json.loads(proof_path.read_text())
        if (proof['transformation_sha256'] != recipe or proof['archive_sha256'] != spec.sha256
                or proof['first_record_index'] != first or proof.get('budget_gate') != budget_gate):
            raise ValueError('parsed checkpoint inputs differ')
        for item in proof['canonical_inputs']:
            logical._authenticate(item,work.parent,guard.check)
        return logical._pin(proof_path,guard.check)
    path, pending = work/'source.parquet', work/'source.parquet.pending'
    if path.exists() or pending.exists() or (work/'parse_started.json').exists():
        raise ValueError('uncheckpointed parse retained; no automatic source retry')
    if not 1 <= row_group_rows <= 16384 or type(first) is not int or first < 1:
        raise ValueError('invalid bounded writer configuration')
    reserve_phase(guard,output_bytes=2*1024**3,buffer_bytes=64*1024**2)
    save_json(work/'parse_started.json',dict(archive_sha256=spec.sha256,
        transformation_sha256=recipe,first=first,row_group_rows=row_group_rows))
    schema = arrow_schema().append(pa.field('record_index',pa.int64()))
    completed, rows, count, buffered_bytes = [], [], 0, 0
    raw_outcomes = Counter()
    with pending.open('xb') as stream:
        with pq.ParquetWriter(stream,schema,compression='zstd') as writer:
            for raw in stream_archive(spec,limits,reserve,guard.check,completed):
                member,ordinal,member_hash = (raw.pop(k) for k in
                    ('source_member','source_row_number','source_member_sha256'))
                record = vars(canonical.canonicalize(raw,spec.source_month,spec.sha256,member,member_hash,ordinal))
                record['record_index'] = first + count
                count += 1; raw_outcomes[record['row_status']] += 1
                rows.append(record); buffered_bytes += len(record['raw_record_json'].encode('utf-8')) + 2048
                if len(rows) >= row_group_rows or buffered_bytes >= 48*1024**2:
                    guard.check()
                    writer.write_table(pa.Table.from_pylist(rows,schema=schema))
                    if report:=getattr(guard,'progress',None):
                        report('source_parse',count,partial_resumable=False)
                    rows=[]; buffered_bytes=0
            if rows:
                writer.write_table(pa.Table.from_pylist(rows,schema=schema))
        stream.flush(); os.fsync(stream.fileno())
    if count != sum(m['parsed_rows'] for m in completed) or len(completed)!=len(spec.members):
        raise ValueError('source EOF reconciliation differs')
    pending.rename(path)
    proof = dict(source_snapshot_complete=True,source_month=spec.source_month,policies=POLICIES,
        transformation_sha256=recipe,archive_sha256=spec.sha256,archive_path=str(spec.path.resolve()),
        canonical_inputs=[logical._pin(path,guard.check)],first_record_index=first,
        members=[dict(m,archive_sha256=spec.sha256) for m in completed],raw_outcomes=dict(raw_outcomes),
        provider_timezone_verified=False,timestamp_basis='OWNER_APPROVED_PROVISIONAL',
        historical_station_validity='NOT_VERIFIED',calendar_window_complete='NOT_VERIFIED')
    if budget_gate is not None:
        proof['budget_gate']=budget_gate
    save_json(proof_path,proof)
    return logical._pin(proof_path,guard.check)


def reconcile_month(manifest, parents, work, guard, parent_counts):
    """Reconcile the new object and only parent decisions affected by late conflicts."""
    from src.v2.data.ingest import connection
    from src.v2.data.reconcile import endpoint_rows
    import pyarrow.parquet as pq
    proof=json.loads(Path(manifest['source_proof']['path']).read_text())
    count=0;outcomes=Counter();quality=Counter();member_counts=Counter();logical_hash=hashlib.sha256()
    for item in manifest['objects']:
        if pq.ParquetFile(item['path']).schema_arrow != arrow_schema().append(__import__('pyarrow').field('record_index',__import__('pyarrow').int64())):
            raise ValueError('typed canonical schema differs')
    for batch in batched(logical._source_rows(manifest['objects'],guard.check,manifest.get('logical_reader')),4096):
        for row in logical._classify(batch,[manifest]+parents,'occurrences'):
            if row['record_index'] != proof['first_record_index']+count:
                raise ValueError('reconciliation ordinal differs')
            if (row['production_departure_eligible'] is not None or row['production_arrival_eligible'] is not None
                    or row['replay_eligible'] or row['provider_timezone_verified']
                    or row['policy_basis']!='OWNER_APPROVED_PROVISIONAL'):
                raise ValueError('snapshot production/timezone safeguards differ')
            count+=1;outcomes[row['row_outcome']]+=1;member_counts[row['source_member']]+=1
            logical_hash.update((json.dumps([row[n] for n in ('record_index','source_member','source_row_number',
                'content_sha256','row_outcome','duplicate_of')],separators=(',',':'))+'\n').encode())
            for endpoint in endpoint_rows(row):
                quality[(endpoint['direction'],endpoint['identity_status'],endpoint['time_status'],
                    endpoint['raw_id_time_candidate'])]+=1
        if report:=getattr(guard,'progress',None):report('endpoint_reconciliation',count,partial_resumable=False)
    if member_counts != Counter({m['member']:m['parsed_rows'] for m in proof['members']}):
        raise ValueError('member row reconciliation differs')
    if sum(outcomes.values())!=count or sum(quality.values())!=2*count:
        raise ValueError('row/endpoint populations differ')
    cumulative=Counter(parent_counts)
    adjustments=Counter();affected=[];affected_count=0;affected_hash=hashlib.sha256()
    parent_total=parents[0]['total_rows'] if parents else 0
    db=sqlite3.connect(Path(manifest['identity']['path']).as_uri()+'?mode=ro',uri=True)
    sql=connection(work)
    try:
        cursor=db.execute('SELECT ride_id,first_row,conflict,occurrences FROM ids WHERE first_row<=?',[parent_total])
        while rows:=cursor.fetchmany(500):
            guard.check()
            inherited=logical._lookup(parents,{r[0] for r in rows})
            changed={key:inherited[key] for key,first,conflict,n in rows if conflict and not inherited[key][2]}
            if not changed:continue
            indices={v[1] for v in changed.values()};old_status={}
            for parent in parents:
                paths=[o['path'] for o in parent['objects']]
                found=sql.execute('SELECT record_index,row_status FROM read_parquet(?,hive_partitioning=false) '
                    'WHERE record_index IN ('+','.join('?' for _ in indices)+')',[paths,*sorted(indices)]).fetchall()
                old_status.update(found)
            if set(old_status)!=indices:raise ValueError('affected parent representatives are missing')
            for key,(content,first,conflict,n) in changed.items():
                adjustments[old_status[first]]-=1
                adjustments['EXACT_DUPLICATE']-=n-1
                adjustments['CONFLICTING_RIDE_ID']+=n
                decision=dict(ride_id_sha256=hashlib.sha256(key.encode()).hexdigest(),
                    first_record_index=first,parent_occurrences=n,previous_outcome=old_status[first])
                affected_count+=1;affected_hash.update(json.dumps(decision,sort_keys=True).encode())
                if len(affected)<20:affected.append(decision)
    finally:
        db.close();sql.close()
    for key,n in adjustments.items():cumulative[key]+=n
    cumulative.update(outcomes)
    if any(n<0 for n in cumulative.values()) or sum(cumulative.values())!=manifest['total_rows']:
        raise ValueError('cumulative outcome reconciliation differs')
    return dict(status='PASS',monthly_rows=count,monthly_outcomes=dict(outcomes),
        cumulative_rows=manifest['total_rows'],cumulative_outcomes=dict(cumulative),
        monthly_endpoint_rows=2*count,cumulative_endpoint_rows=2*manifest['total_rows'],
        member_counts=dict(member_counts),parent_adjustments=dict(adjustments),affected_parent_decisions=affected,
        affected_parent_decision_count=affected_count,affected_parent_decisions_sha256=affected_hash.hexdigest(),
        logical_sha256=logical_hash.hexdigest(),quality=[dict(direction=k[0],identity_status=k[1],
            time_status=k[2],raw_id_time_candidate=k[3],count=n) for k,n in sorted(quality.items())],
        quality_ledger='Manifest-bound read_collection(kind=quality), preserving per-endpoint provenance',
        production_eligible_counts='NULL',historical_station_validity='NOT_VERIFIED',
        calendar_window_complete='NOT_VERIFIED',scope='SOURCE_SNAPSHOT_ONLY')

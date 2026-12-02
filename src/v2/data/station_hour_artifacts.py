"""Publish bounded station-hour snapshots without changing an accepted version."""

import json
import os
from pathlib import Path
import re

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _authenticate, _pin, _safe
from src.v2.data.station_hour import contract_hash, TARGET
from src.v2.data.verification import checkpoint_outputs, reserve_phase


def _artifact_pin(path,guard):
    return guard.pin(path) if hasattr(guard,'pin') else _pin(path,guard.check)


def _artifact_auth(pin,root,guard):
    return guard.authenticate(pin,root) if hasattr(guard,'authenticate') else _authenticate(pin,root,guard.check)


def _work(root, version):
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,99}',version):
        raise ValueError('invalid immutable version')
    return _safe(Path(root)/version,root)


def _table(rows):
    import pyarrow as pa

    table=pa.Table.from_pylist(rows)
    types=[('completed_trip_count',pa.int64()),('quality_reasons',pa.list_(pa.string()))]
    if 'snapshot_recorded_endpoint_count' in table.column_names:
        types.append(('snapshot_recorded_endpoint_count',pa.int64()))
    for name,typ in types:
        table=table.set_column(table.schema.get_field_index(name),name,
            pa.array([row[name] for row in rows],type=typ))
    return table.select(sorted(table.column_names))


def recover_writer_lock(root, version, expected_lock):
    """Preserve an authenticated dead writer; live or foreign locks block recovery."""
    import psutil

    work=_work(root,version)
    path=_authenticate(expected_lock,root,lambda:None)
    if path != work/'writer.lock':
        raise ValueError('writer lock does not belong to snapshot')
    owner=json.loads(path.read_text())
    if set(owner)!={'pid','created','input_key'} or not re.fullmatch('[0-9a-f]{64}',owner['input_key']):
        raise ValueError('unrecognized writer owner')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']:
            raise ValueError('writer is still active')
    except psutil.NoSuchProcess:
        pass
    # Keep recovery names short enough for Windows workspaces; authenticate the full hash above.
    target=work/f"interrupted_writer_{expected_lock['sha256'][:16]}.json"
    if target.exists():raise FileExistsError('preserved writer evidence already exists')
    path.rename(target)


def publish_station_hours(root, version, result, lineage, guard):
    """Resume only descriptor-anchored output; cache hits authenticate every file."""
    import psutil
    import pyarrow.parquet as pq

    root=Path(root).resolve()
    if Path(guard.path).resolve()!=root:
        raise ValueError('resource guard must own publication root')
    work=_work(root,version)
    target=result.get('target_definition_version',TARGET)
    if (result['pending_decisions'] or not result['rows']
            or lineage['data_scope'] not in {'SYNTHETIC_FIXTURE_ONLY','AUTHENTIC_PILOT','AUTHENTIC_FULL_STAGE'}
            or lineage['timestamp_policy']!='NY_WALL_PROVISIONAL_V1'
            or target not in {TARGET,'SOURCE_SNAPSHOT_RECORDED_IDS_V1'}
            or not re.fullmatch('[0-9a-f]{64}',lineage.get('cohort_hash',lineage.get('pilot_selection_hash','')))):
        raise ValueError('unresolved decisions or invalid publication lineage')
    _artifact_auth(lineage['quality_ledger'],root,guard)
    input_key=contract_hash(dict(result=result,lineage=lineage,target=target))
    manifest_path=work/'manifest.json'
    if manifest_path.exists():
        ref=_artifact_pin(manifest_path,guard)
        manifest=json.loads(manifest_path.read_text())
        if manifest['input_key']!=input_key:
            raise ValueError('immutable snapshot input differs')
        if not read_station_hours(root,ref,guard,_candidate=True).equals(_table(result['rows'])):
            raise ValueError('cached projection differs from exact expected values')
        return ref
    work.mkdir(exist_ok=True)
    lock=work/'writer.lock'
    owner=dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=input_key)
    with lock.open('x') as stream:
        json.dump(owner,stream)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        descriptor=work/'output_descriptor.json'
        if descriptor.exists():
            manifest=json.loads(descriptor.read_text())
            if manifest['input_key']!=input_key:
                raise ValueError('checkpoint input differs')
            for pin in manifest['outputs'].values():
                _artifact_auth(pin,root,guard)
        else:
            if any(p.name!='writer.lock' and not p.name.startswith('interrupted_writer_') for p in work.iterdir()):
                raise ValueError('uncheckpointed output requires investigation')
            reserve_phase(guard,output_bytes=65536)
            table=_table(result['rows'])
            reserve_phase(guard,output_bytes=table.nbytes*2+65536)
            parquet=work/'station_hours.parquet'
            pq.write_table(table,parquet,compression='zstd')
            summary=work/'quality_summary.json'
            save_json(summary,json.loads(json.dumps({key:result[key] for key in
                ('denominators','quality_counts','pending_decisions')},default=lambda value:value.isoformat())))
            manifest=dict(input_key=input_key,target=target,lineage=lineage,
                provider_timezone_verified=False,rows=table.num_rows,
                outputs={p.name:_artifact_pin(p,guard) for p in (parquet,summary)})
            checkpoint_outputs(work,manifest,guard.check)
        guard.check()
        if not pq.read_table(manifest['outputs']['station_hours.parquet']['path']).equals(_table(result['rows'])):
            raise ValueError('checkpoint projection differs from exact expected values')
        # Publication is the last write; incomplete directories have no readable manifest.
        save_json(manifest_path,manifest)
        return _artifact_pin(manifest_path,guard)
    finally:
        lock.unlink()


def _read_manifest(root, manifest_ref, guard, *, _candidate=False):
    if (Path(root).resolve()/'retired_snapshot.json').exists():
        raise ValueError('snapshot retired; compact audit evidence is retained')
    path=_artifact_auth(manifest_ref,root,guard)
    if path.name!='manifest.json':
        raise ValueError('uncommitted snapshot')
    manifest=json.loads(path.read_text())
    gate=manifest['lineage'].get('pilot_gate')
    if gate:
        budget_path=_safe(gate['path'],root)
        if budget_path!=Path(root).resolve()/'budget.json' or budget_path.stat().st_size>1024**2:
            raise ValueError('pilot acceptance budget path differs')
        state=json.loads(budget_path.read_text())
        accepted=(state.get('status') in {'PASS_RESEARCH_PILOT_ONLY','PASS_RESEARCH_SCOPE'}
            and state.get('accepted_manifest_sha256')==manifest_ref['sha256'])
        owned_pending=(_candidate and hasattr(guard,'budget') and Path(guard.path).resolve()==Path(root).resolve()
            and guard.budget.get('authorization_sha256')==gate['authorization_sha256']
            and state.get('status') in {'RUNNING_ONE_ATTEMPT','RUNNING_STAGE2_FULL'})
        if ((budget_path.parent/'resource_stop.json').exists()
                or state.get('authorization_sha256')!=gate['authorization_sha256']
                or not (accepted or owned_pending)):
            raise ValueError('pilot acceptance is incomplete, blocked or stopped')
        if accepted:
            receipt=state.get('verification_receipt')
            if not receipt:raise ValueError('pilot acceptance receipt is missing')
            verified=json.loads(_artifact_auth(receipt,root,guard).read_text())
            if (verified.get('status') not in {'PASS_RESEARCH_PILOT_CHECKS','PASS_RESEARCH_SCOPE','PASS_RESEARCH_SCOPE_CHECKS'}
                    or verified.get('output',{}).get('sha256')!=manifest_ref['sha256']):
                raise ValueError('pilot acceptance receipt does not bind this output')
    _artifact_auth(manifest['lineage']['quality_ledger'],root,guard)
    for pin in manifest['outputs'].values():
        _artifact_auth(pin,root,guard)
    return manifest


def iter_station_hours(root, manifest_ref, guard, *, _candidate=False):
    """Use the same accepted-reader gates without materializing the complete panel."""
    import pyarrow.parquet as pq

    manifest=_read_manifest(root,manifest_ref,guard,_candidate=_candidate)
    with pq.ParquetFile(manifest['outputs']['station_hours.parquet']['path']) as source:
        for batch in source.iter_batches(batch_size=65536):
            guard.check()
            yield batch


def read_station_hours(root, manifest_ref, guard, *, _candidate=False):
    import pyarrow as pa

    return pa.Table.from_batches(list(iter_station_hours(root,manifest_ref,guard,_candidate=_candidate)))

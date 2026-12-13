"""Accepted metadata compatibility only; never opens Parquet or identity databases."""

from pathlib import Path
import re

from src.v2.data.collections import _safe

MONTHS=tuple(f'{year}-{month:02}' for year in (2024,2025,2026) for month in range(1,13)
    if '2024-10'<=f'{year}-{month:02}'<='2026-09')


def _object_metadata(ref,root):
    if not isinstance(ref,dict) or not re.fullmatch('[0-9a-f]{64}',ref.get('sha256','')):
        return False
    path=_safe(ref['path'],root)
    return path.is_file() and type(ref.get('bytes')) is int and path.stat().st_size==ref['bytes']


def audit_metadata(final_ref,root,read_json):
    """Compare pins/contracts without promoting metadata matches to replay proof."""
    root=Path(root).resolve();ref=final_ref;seen=set();rows={}
    while ref:
        path=_safe(ref['path'],root)
        if path in seen or len(seen)>=24:raise ValueError('cyclic or oversized metadata chain')
        seen.add(path);manifest=read_json(ref);month=manifest.get('source_month')
        if month not in MONTHS or month in rows:raise ValueError('unknown or duplicate source month')
        accounting=path.parent.parent/'accounting.json'
        anchor=read_json({'path':str(accounting)}) if accounting.exists() else {}
        objects=manifest.get('objects',[]);identity=manifest.get('identity',{})
        proof=read_json(manifest['source_proof']) if manifest.get('source_proof') else {}
        plan=read_json(manifest['logical_reader']) if manifest.get('logical_reader') else {}
        policies=manifest.get('policies',{});issues=[]
        if (manifest.get('format')!='SOURCE_ONCE_COLLECTION_V1'
                or policies.get('schema_version')!='CANONICAL_TRIP_V1'
                or policies.get('timezone_policy_version')!='NY_WALL_PROVISIONAL_V1'):
            issues.append('unsupported format/schema/time policy')
        if anchor.get('status')!='COMPLETE' or anchor.get('accepted_manifest_sha256')!=ref['sha256']:
            issues.append('acceptance metadata missing or different')
        if not objects or any(not _object_metadata(p,root) for p in objects):issues.append('source object metadata differs')
        if not _object_metadata(identity,root):issues.append('identity object metadata differs')
        if proof.get('canonical_inputs')!=objects:issues.append('source proof object bindings differ')
        if (plan.get('format')!='BOUNDED_LOGICAL_ORDINAL_V1' or plan.get('inputs')!=objects
                or plan.get('mode') not in ('ROW_GROUP_RANGES','ORDINAL_WINDOWS')):
            issues.append('reader contract unavailable or unsupported')
        rows[month]=dict(source_month=month,manifest=ref,source_objects=objects,pinned_identity=identity,
            schema_contract=policies.get('schema_version','NOT_VERIFIED'),reader_mode=plan.get('mode','NOT_VERIFIED'),
            compatibility='INCOMPATIBLE_METADATA' if issues else 'COMPATIBLE_METADATA_ONLY',issues=issues,
            acceptance_evidence='REUSED_LOCAL_ACCEPTANCE_METADATA',payload_hash_fresh='NOT_VERIFIED',
            physical_schema_fresh='NOT_VERIFIED',identity_decisions='NOT_VERIFIED',trip_level_quality='NOT_VERIFIED',
            calendar_event_coverage='NOT_VERIFIED',physical_station_identity='NOT_VERIFIED',
            replay_conservation='NOT_VERIFIED',replay_runtime='NOT_VERIFIED',replayed=False)
        ref=manifest.get('parent')
    for month in MONTHS:
        if month not in rows:rows[month]=dict(source_month=month,compatibility='NOT_VERIFIED',
            issues=['month absent from examined accepted metadata chain'],replayed=False,trip_level_quality='NOT_VERIFIED')
    return dict(status='METADATA_AUDIT_COMPLETE_NOT_REPLAY_VERIFICATION',compatibility_scope='24_MONTHS_METADATA_ONLY',
        replay_scope='FEBRUARY_SOURCE_ONLY_PROPOSED_NOT_EXECUTED',months=[rows[m] for m in MONTHS],
        trip_rows_read=0,identity_data_queries=0,payloads_or_footers_opened=0,
        limitation='Recorded pins, filesystem sizes and schema/reader contracts; no new payload, identity-decision or monthly replay verification.')

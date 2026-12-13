import hashlib
import json
from pathlib import Path

import pytest

from src.v2.operations.compatibility import audit_metadata,MONTHS


def collection(tmp_path):
    parent=None
    for month in MONTHS:
        work=tmp_path/month/'accepted';work.mkdir(parents=True)
        blob=work.parent/'source.parquet';blob.write_text('not a real parquet file')
        identity=work.parent/'identity.sqlite';identity.write_text('not a real SQLite database')
        objects=[dict(path=str(blob),bytes=blob.stat().st_size,sha256='0'*64)]
        plan=work.parent/'reader.json';plan.write_text(json.dumps(dict(format='BOUNDED_LOGICAL_ORDINAL_V1',mode='ROW_GROUP_RANGES',inputs=objects)))
        proof=work.parent/'proof.json';proof.write_text(json.dumps(dict(canonical_inputs=objects)))
        def pin(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        manifest=dict(format='SOURCE_ONCE_COLLECTION_V1',root=str(tmp_path),source_month=month,parent=parent,
            objects=objects,identity=dict(path=str(identity),bytes=identity.stat().st_size,sha256='1'*64),
            source_proof=pin(proof),logical_reader=pin(plan),policies=dict(schema_version='CANONICAL_TRIP_V1',timezone_policy_version='NY_WALL_PROVISIONAL_V1'))
        path=work/'manifest.json';path.write_text(json.dumps(manifest));parent=pin(path)
        (work.parent/'accounting.json').write_text(json.dumps(dict(status='COMPLETE',accepted_manifest_sha256=parent['sha256'])))
    return parent


def reader(ref):
    path=Path(ref['path'])
    assert path.suffix=='.json','payload/identity data must never be opened'
    raw=path.read_bytes()
    if ref.get('sha256'):assert hashlib.sha256(raw).hexdigest()==ref['sha256']
    return json.loads(raw)


def test_all_24_metadata_rows_without_payloads_or_replays(tmp_path):
    ref=collection(tmp_path);result=audit_metadata(ref,tmp_path,reader)
    assert len(result['months'])==24
    assert all(r['compatibility']=='COMPATIBLE_METADATA_ONLY' for r in result['months'])
    assert all(r['trip_level_quality']=='NOT_VERIFIED' and not r['replayed'] for r in result['months'])
    assert result['trip_rows_read']==0 and result['identity_data_queries']==0


def test_missing_objects_do_not_invent_compatibility(tmp_path):
    ref=collection(tmp_path);(tmp_path/'2024-10/source.parquet').unlink()
    rows=audit_metadata(ref,tmp_path,reader)['months']
    assert next(r for r in rows if r['source_month']=='2024-10')['compatibility']=='INCOMPATIBLE_METADATA'


def test_cycles_fail_closed(tmp_path):
    ref=collection(tmp_path)
    def cyclic(ref):
        d=reader(ref)
        if d.get('source_month')=='2024-10':d['parent']=ref
        return d
    with pytest.raises(ValueError,match='cyclic'):audit_metadata(ref,tmp_path,cyclic)

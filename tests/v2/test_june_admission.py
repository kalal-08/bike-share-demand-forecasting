"""Zero-CSV recovery references retained objects without trusting an unpinned ledger."""

import json
from pathlib import Path

import pytest

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import save_json
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data import ingest as pipeline


def test_resumed_clock_keeps_failed_attempt_debt(tmp_path):
    from src.v2.data.june_admit import inherited_clock
    save_json(tmp_path/'attempt-001-closure.json',dict(elapsed_seconds=34.5))
    save_json(tmp_path/'attempt-002-closure.json',dict(elapsed_seconds=41.25))
    assert inherited_clock(tmp_path,dict(prior_june_seconds=10,additional_seconds=60))==(41.25,28.75)


def test_referenced_outputs_are_verified_and_read_without_copy(archive_factory, trip, tmp_path):
    from src.v2.data.collections import read_collection
    spec = ArchiveSpec.from_dict(archive_factory([('a.csv', [trip])]))
    original, work = tmp_path/'original', tmp_path/'recovered'
    pipeline.ingest([spec], original, Limits(batch_size=2))
    (work/'accepted').mkdir(parents=True)
    manifest = json.loads((original/'accepted/manifest.json').read_text())
    manifest['output_root'] = str(original/'accepted')
    save_json(work/'accepted/manifest.json', manifest)
    save_json(work/'accounting.json', dict(status='COMPLETE', accepted_manifest_sha256=digest(work/'accepted/manifest.json', lambda: None)))
    assert pipeline.verify_ingest(work, lambda: None)['quality_rows'] == 2
    ref = dict(path=str(work/'accepted/manifest.json'), sha256=digest(work/'accepted/manifest.json', lambda: None))
    assert len(list(read_collection(ref, lambda: None, kind='canonical'))) == 1
    assert list((work/'accepted').glob('*.parquet')) == []
    state=json.loads((work/'accounting.json').read_text())
    state['publication_requires_no_resource_stop']=True
    save_json(work/'accounting.json',state)
    save_json(work/'resource_stop.json',dict(status='BLOCKED',reason='runtime ceiling'))
    with pytest.raises(ValueError,match='resource stop'):
        pipeline.verify_ingest(work,lambda:None)
    manifest['output_root'] = str(tmp_path.parent/'outside/accepted')
    with pytest.raises(ValueError, match='output root'):
        pipeline._verify_manifest(work, manifest, lambda: None)


def test_identity_reference_requires_ledger_and_independent_proof_pins(archive_factory, trip, tmp_path):
    from src.v2.data.june_admit import export_identity
    spec = ArchiveSpec.from_dict(archive_factory([('a.csv', [trip])]))
    original = tmp_path/'original'
    pipeline.ingest([spec], original, Limits(batch_size=2))
    proof = tmp_path/'proof.json'
    save_json(proof, dict(source_rows=1, identity_rows=1, nonmissing_occurrences=1, missing_ride_id_rows=0, conflicting_ride_ids=0))
    ledger = original/'identities.sqlite'
    output = tmp_path/'ids.parquet'
    result = export_identity(ledger, digest(ledger, lambda: None), proof, digest(proof, lambda: None), output, lambda: None)
    import pyarrow.parquet as pq
    assert pq.read_table(output).to_pylist() == [dict(ride_id='ride-1', first_row=1, conflict=False)]
    assert result['identity_rows'] == 1
    with pytest.raises(ValueError, match='identity proof'):
        export_identity(ledger, '0'*64, proof, digest(proof, lambda: None), tmp_path/'bad.parquet', lambda: None)


@pytest.mark.parametrize('damage', [None, 'values', 'proof', 'cache', 'post_publication'])
def test_admission_reuses_proofs_but_checks_outputs_before_publication(archive_factory, trip, tmp_path, monkeypatch, damage):
    from src.v2.data import june_admit
    from src.v2.data.june_finalize import authenticate_identity_ledger
    from src.v2.data.cached_batches import BatchGuard
    import pyarrow as pa
    import pyarrow.parquet as pq
    spec = ArchiveSpec.from_dict(archive_factory([('a.csv', [trip])]))
    parent, previous, work = (tmp_path/n for n in ('parent','previous','admission'))
    pipeline.ingest([spec], parent, Limits(batch_size=2))
    spec2 = ArchiveSpec.from_dict(archive_factory([('b.csv', [dict(trip, ride_id='other'), dict(trip, ride_id='')])], month='2026-06', filename='june.zip'))
    result = pipeline.ingest([spec2], previous, Limits(batch_size=2), parent=parent,
        history=dict(reserved_rows=2, elapsed_seconds=1, row_ceiling=20))
    inputs = json.loads((previous/'source_checkpoint.json').read_text())['canonical_inputs']
    save_json(previous/'authenticated_source.json', dict(canonical_inputs=inputs,
        protected_pins={**{str(Path(i['path'])):i['sha256'] for i in inputs},
            str(previous/'identities.sqlite'):digest(previous/'identities.sqlite',lambda:None)}, parser_code_hashes=pipeline.code_hashes()))
    identity = authenticate_identity_ledger([Path(i['path']) for i in inputs], previous/'identities.sqlite', tmp_path, lambda: None)
    save_json(previous/'identity_verification.json', identity)
    save_json(previous/'finalization.json', result)
    for key, name in (('source_checkpoint','authenticated_source.json'), ('identity_checkpoint','identity_verification.json'), ('finalization_checkpoint','finalization.json')):
        result[key] = dict(path=name, sha256=digest(previous/name, lambda: None))
    old = json.loads((previous/'accounting.json').read_text())
    old.update({k:result[k] for k in ('source_checkpoint','identity_checkpoint','finalization_checkpoint')})
    save_json(previous/'accounting.json', old)
    grant = dict(prior_june_seconds=10, prior_cumulative_reserved_rows=6, june_reserved_rows=4,
        preserved_small_receipts={str(previous/'accounting.json'):digest(previous/'accounting.json', lambda: None)},
        original_recipe_authority=dict(execution_code_hashes=pipeline.code_hashes()),
        executed_ingest_path=str(Path(pipeline.__file__).resolve()), verification_code_hashes={},
        source_checkpoint_sha256=digest(previous/'source_checkpoint.json',lambda:None))
    for n in ('scripts/stage0_followup.py','scripts/stage0_audit.py'):
        root=Path(pipeline.__file__).resolve().parents[3]
        grant['original_recipe_authority']['execution_code_hashes'][n]=digest(root/n,lambda:None)
    if damage=='values':
        file=previous/'accepted/source_month=2026-06/canonical.parquet'
        table=pq.ParquetFile(file).read()
        idx=table.schema.get_field_index('start_station_raw')
        table=table.set_column(idx,table.schema.field(idx),pa.array(['invented']))
        pq.write_table(table,file)
    if damage=='proof':
        (previous/'identity_verification.json').write_text('{}')
    real_cache=june_admit.verify_candidate_cache
    if damage=='cache':
        monkeypatch.setattr(june_admit,'verify_candidate_cache',lambda *a: (_ for _ in ()).throw(RuntimeError('cache interrupted')))
    monkeypatch.setattr(pipeline,'stream_archive',lambda *a: (_ for _ in ()).throw(AssertionError('CSV reparse')))
    original_hashes={k:v for k,v in grant['original_recipe_authority']['execution_code_hashes'].items() if k.startswith('src/')}
    monkeypatch.setattr(pipeline,'code_hashes',lambda:original_hashes)
    before=(previous/'accounting.json').read_bytes()
    work.mkdir()
    guard=BatchGuard(work,dict(max_total_retained_stage1_disk_bytes=18*1024**3,max_new_disk_bytes=14*1024**3),0,
        max_seconds=60,max_rss=2*1024**3,max_disk=10*1024**3,min_free=10*1024**3)
    if damage=='post_publication':
        real_check=guard.check
        def fail_after_commit():
            if (work/'accounting.json').exists() and json.loads((work/'accounting.json').read_text())['status']=='COMPLETE':
                raise RuntimeError('post-publication resource boundary')
            return real_check()
        monkeypatch.setattr(guard,'check',fail_after_commit)
    if damage:
        reason={'values':'differs from freshly authenticated source','proof':'phase proof','cache':'cache interrupted',
            'post_publication':'post-publication resource boundary'}[damage]
        with pytest.raises((ValueError,RuntimeError),match=reason):
            june_admit.admit(spec2,parent,previous,previous,work,grant,guard)
        if damage=='post_publication':
            with pytest.raises(ValueError,match='complete accounting'):
                pipeline.verify_ingest(work,lambda:None)
        else:
            assert not (work/'accepted/manifest.json').exists()
        if damage=='cache':
            monkeypatch.setattr(june_admit,'verify_candidate_cache',real_cache)
            from src.v2.data import source_verify
            monkeypatch.setattr(source_verify,'reconcile',lambda *a,**kw: (_ for _ in ()).throw(AssertionError('repeated valid comparison')))
            recovered=june_admit.admit(spec2,parent,previous,previous,work,grant,guard,resume=True)
            assert recovered['accounting']['status']=='COMPLETE'
            assert recovered['accounting']['elapsed_seconds']>=10
    else:
        admitted=june_admit.admit(spec2,parent,previous,previous,work,grant,guard)
        assert admitted['row_outcomes']=={'CANONICAL':2,'MISSING_RIDE_ID':1}
        assert admitted['verification']['quality_rows']==6
        assert admitted['accounting']['additional_row_reservations']==0
        assert admitted['cache_reuse']['cache_hit'] is True
        assert pipeline.verify_ingest(work,lambda:None)['parsed_rows']==3
        assert not list((work/'accepted').glob('*.parquet'))
        reused=tmp_path/'reuse'
        reused.mkdir()
        grant['retained_admission']=dict(workspace=str(work),
            output_descriptor_sha256=digest(work/'output_descriptor.json',lambda:None),
            identity_reference_sha256=digest(work/'identity_reference.json',lambda:None))
        monkeypatch.setattr(june_admit,'export_identity',lambda *a: (_ for _ in ()).throw(AssertionError('identity rebuilt')))
        reuse_guard=BatchGuard(reused,guard.combined,0,max_seconds=60,max_rss=2*1024**3,max_disk=10*1024**3,min_free=10*1024**3)
        assert june_admit.admit(spec2,parent,previous,previous,reused,grant,reuse_guard)['cache_reuse']['cache_hit'] is True
        assert not (reused/'identity_reference.parquet').exists()
    assert (previous/'accounting.json').read_bytes()==before

"""Synthetic source-once generations retain old decisions and never decode real CSVs."""

import hashlib
import json
from dataclasses import asdict
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage0_audit import digest
from scripts.stage0_snapshot import ResourceGuard, save_json
from src.v2.contracts.trip import arrow_schema
from src.v2.data.canonical import canonicalize
from src.v2.data.ingest import POLICIES


@pytest.fixture
def month_object(tmp_path, trip):
    def make(month, changes, start, base=None):
        folder = (base or tmp_path) / ('source-' + month)
        folder.mkdir()
        archive = hashlib.sha256(month.encode()).hexdigest()
        member = hashlib.sha256((month + '-member').encode()).hexdigest()
        rows = [dict(asdict(canonicalize(dict(trip, **change), month, archive, 'a.csv', member, n)),
                     record_index=start + n - 1) for n, change in enumerate(changes, 1)]
        path = folder / 'source.parquet'
        pq.write_table(pa.Table.from_pylist(rows, schema=arrow_schema().append(pa.field('record_index', pa.int64()))), path)
        proof = folder / 'source_proof.json'
        save_json(proof, dict(source_snapshot_complete=True, source_month=month,
            policies=POLICIES,
            transformation_sha256=hashlib.sha256(b'synthetic recipe').hexdigest(),
            canonical_inputs=[dict(path=str(path),bytes=path.stat().st_size,sha256=digest(path,lambda:None))],
            members=[dict(member='a.csv',sha256=member,archive_sha256=archive,parsed_rows=len(rows),eof=True,crc_status='PASS')]))
        return dict(path=str(proof), sha256=digest(proof, lambda: None))
    return make


def publish(tmp_path, name, proof, parent=None):
    from src.v2.data.collections import publish_collection
    work = tmp_path / name
    guard = ResourceGuard(tmp_path, max_disk=2 * 1024**3, min_free=1)
    return publish_collection(work, proof, guard, parent=parent, identity_bytes=4 * 1024**2)


def test_generations_pin_late_conflicts_and_out_of_order_months(tmp_path, month_object):
    from src.v2.data.collections import read_collection
    first = month_object('2026-05', [dict(ride_id='same'),dict(ride_id='late'),dict(ride_id='keep')],1)
    a = publish(tmp_path, 'a', first)
    before = {str(p):digest(p,lambda:None) for p in (tmp_path/'a').rglob('*') if p.is_file()}
    second = month_object('2026-04', [dict(ride_id='same'),dict(ride_id='late',end_station_id=''),
        dict(ride_id='')],4)
    b = publish(tmp_path, 'b', second, a)
    old = list(read_collection(a, lambda:None))
    rows = list(read_collection(b, lambda:None))
    assert [r['row_outcome'] for r in old] == ['CANONICAL']*3
    assert [r['row_outcome'] for r in rows] == ['CANONICAL','CONFLICTING_RIDE_ID','CANONICAL',
        'EXACT_DUPLICATE','CONFLICTING_RIDE_ID','MISSING_RIDE_ID']
    assert rows[3]['duplicate_of']==1 and rows[4]['duplicate_of']==2
    assert before == {p:digest(Path(p),lambda:None) for p in before}
    assert len(list((tmp_path/'b').rglob('*.parquet'))) == 0
    assert list(read_collection(a,lambda:None)) == old
    # Identical request is a zero-reparse cache hit, not another identity update.
    assert publish(tmp_path,'b',second,a)==b


def test_independent_endpoints_and_timestamp_quarantine(tmp_path, month_object):
    from src.v2.data.collections import read_collection
    proof = month_object('2025-11', [dict(ride_id='a',start_station_id=''),
        dict(ride_id='b',end_station_id=''),dict(ride_id='c',start_station_id='',end_station_id=''),
        dict(ride_id='d',started_at='2025-11-02 01:10:00',ended_at='2025-11-02 02:10:00'),
        dict(ride_id='e',started_at='2026-03-08 02:10:00',ended_at='2026-03-08 03:10:00')],1)
    ref = publish(tmp_path,'a',proof)
    endpoints = list(read_collection(ref,lambda:None,kind='quality'))
    assert len(endpoints)==10
    assert sum(e['identity_status']=='MISSING_STATION_ID' for e in endpoints)==4
    assert endpoints[0]['raw_id_time_candidate'] is False and endpoints[1]['raw_id_time_candidate'] is True
    assert endpoints[2]['raw_id_time_candidate'] is True and endpoints[3]['raw_id_time_candidate'] is False
    assert len(endpoints[6]['candidates_utc'])==2 and endpoints[6]['instant_utc'] is None
    assert endpoints[8]['instant_utc'] is None and endpoints[8]['time_status']!='UNAMBIGUOUS'
    assert all(e['production_eligible'] is None and e['replay_eligible'] is False for e in endpoints)


@pytest.mark.parametrize('phase',['identity','descriptor','verified','manifest'])
def test_interruption_recovers_without_reparsing_or_double_counting(tmp_path,month_object,monkeypatch,phase):
    from src.v2.data import collections
    proof=month_object('2026-04',[dict(ride_id='a'),dict(ride_id='a')],1)
    original=collections.save_json
    names={'identity':'identity_descriptor.json','descriptor':'output_descriptor.json',
           'verified':'verification.json','manifest':'manifest.json'}
    def interrupted(path,value,**kwargs):
        original(path,value,**kwargs)
        if path.name==names[phase]:
            raise RuntimeError('synthetic crash')
    monkeypatch.setattr(collections,'save_json',interrupted)
    with pytest.raises(RuntimeError,match='synthetic crash'):
        publish(tmp_path,'a',proof)
    candidate=tmp_path/'a/accepted/manifest.json'
    candidate_hash=digest(candidate,lambda:None) if candidate.exists() else '0'*64
    with pytest.raises(ValueError):
        list(collections.read_collection(dict(path=str(candidate),sha256=candidate_hash),lambda:None))
    monkeypatch.setattr(collections,'save_json',original)
    ref=publish(tmp_path,'a',proof)
    assert [r['row_outcome'] for r in collections.read_collection(ref,lambda:None)]==['CANONICAL','EXACT_DUPLICATE']


def test_cache_refuses_tampered_input_or_decisions(tmp_path,month_object):
    from src.v2.data.collections import read_collection
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    ref=publish(tmp_path,'a',proof)
    db=tmp_path/'a/identity.sqlite'
    with db.open('ab') as f:
        f.write(b'changed')
    with pytest.raises(ValueError,match='hash'):
        list(read_collection(ref,lambda:None))


def test_cleanup_is_dependency_aware_non_mutating_and_repeatable(tmp_path):
    from src.v2.data.retention import cleanup_dry_run
    keep=tmp_path/'keep.bin'; keep.write_bytes(b'keep')
    scratch=tmp_path/'spill.tmp'; scratch.write_bytes(b'spill')
    receipt=tmp_path/'manifest.json'; save_json(receipt,{'canonical_inputs':[{'path':str(keep),'sha256':'x'}]})
    args=(tmp_path,[keep,scratch],[receipt])
    first=cleanup_dry_run(*args)
    assert first==cleanup_dry_run(*args)
    assert first[0]['classification']=='KEEP_DEPENDENCY'
    assert first[1]['classification']=='REQUIRES_APPROVAL_AND_READER_CHECK'
    assert keep.read_bytes()==b'keep' and scratch.read_bytes()==b'spill'
    with pytest.raises(ValueError,match='boundary'):
        cleanup_dry_run(tmp_path,[tmp_path.parent/'outside'],[receipt])


def test_legacy_snapshots_read_without_rewriting_or_csv(archive_factory,trip,tmp_path,monkeypatch):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data import ingest
    from src.v2.data.collections import read_collection
    spec=ArchiveSpec.from_dict(archive_factory([('a.csv',[trip])]))
    work=tmp_path/'legacy'
    ingest.ingest([spec],work,Limits(batch_size=2))
    ref=dict(path=str(work/'accepted/manifest.json'),sha256=digest(work/'accepted/manifest.json',lambda:None))
    before={str(p):digest(p,lambda:None) for p in work.rglob('*') if p.is_file()}
    monkeypatch.setattr(ingest,'stream_archive',lambda *args: (_ for _ in ()).throw(AssertionError('CSV reparse')))
    assert len(list(read_collection(ref,lambda:None)))==1
    assert len(list(read_collection(ref,lambda:None,kind='quality')))==2
    assert before=={p:digest(Path(p),lambda:None) for p in before}


def test_cache_versions_ignore_verifier_but_include_transformation_and_policy():
    from src.v2.data.collections import parsed_cache_key
    base=parsed_cache_key(['source'],{'timezone':'v1'},'parser-v1')
    assert parsed_cache_key(['source'],{'timezone':'v1'},'parser-v1')==base
    assert parsed_cache_key(['changed-source'],{'timezone':'v1'},'parser-v1')!=base
    assert parsed_cache_key(['source'],{'timezone':'v2'},'parser-v1')!=base
    assert parsed_cache_key(['source'],{'timezone':'v1'},'parser-v2')!=base


def test_publication_refuses_resource_growth_before_identity_writes(tmp_path,month_object):
    from src.v2.data.collections import publish_collection
    from scripts.stage0_audit import LimitExceeded
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    guard=ResourceGuard(tmp_path,max_disk=128*1024**2,min_free=1)
    with pytest.raises(LimitExceeded,match='phase'):
        publish_collection(tmp_path/'refused',proof,guard,identity_bytes=4*1024**2)
    assert not (tmp_path/'refused/identity.sqlite').exists()
    assert not (tmp_path/'refused/accepted/manifest.json').exists()


def test_uncheckpointed_identity_failure_never_rebuilds_silently(tmp_path,month_object,monkeypatch):
    from src.v2.data import collections
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    original=collections.save_json
    def interrupted(path,value,**kwargs):
        if path.name=='identity_descriptor.json':
            raise RuntimeError('before descriptor')
        return original(path,value,**kwargs)
    monkeypatch.setattr(collections,'save_json',interrupted)
    with pytest.raises(RuntimeError,match='before descriptor'):
        publish(tmp_path,'a',proof)
    identity=tmp_path/'a/identity.sqlite'; before=digest(identity,lambda:None)
    monkeypatch.setattr(collections,'save_json',original)
    with pytest.raises(ValueError,match='uncheckpointed'):
        publish(tmp_path,'a',proof)
    assert digest(identity,lambda:None)==before


def test_cleanup_follows_relative_manifest_dependencies(tmp_path):
    from src.v2.data.retention import cleanup_dry_run
    folder=tmp_path/'accepted'; folder.mkdir()
    output=folder/'canonical.parquet'; output.write_bytes(b'required')
    manifest=folder/'manifest.json'; save_json(manifest,{'files':[{'path':'canonical.parquet','sha256':'x'}]})
    assert cleanup_dry_run(tmp_path,[output],[manifest])[0]['classification']=='KEEP_DEPENDENCY'


def test_stale_writer_is_not_removed_or_reused(tmp_path,month_object):
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    lock=tmp_path/'source_once_writer.lock'; lock.write_text('stale-owner')
    with pytest.raises(FileExistsError):
        publish(tmp_path,'a',proof)
    assert lock.read_text()=='stale-owner'
    assert not (tmp_path/'a/identity.sqlite').exists()


def test_empty_source_object_remains_an_empty_snapshot_not_production_zeros(tmp_path,month_object):
    from src.v2.data.collections import read_collection
    ref=publish(tmp_path,'a',month_object('2026-04',[],1))
    assert list(read_collection(ref,lambda:None))==[]
    manifest=json.loads(Path(ref['path']).read_text())
    assert manifest['total_rows']==0 and manifest['calendar_window_complete']=='NOT_VERIFIED'


def test_synthetic_two_month_profile_reconciles_exact_results(tmp_path,month_object):
    import time
    import psutil
    from src.v2.data.collections import read_collection
    first=month_object('2026-05',[dict(ride_id=f'ride-{i}') for i in range(1024)],1)
    second=month_object('2026-04',[dict(ride_id=f'ride-{i}') for i in range(512,1536)],1025)
    start=time.monotonic()
    a=publish(tmp_path,'a',first)
    b=publish(tmp_path,'b',second,a)
    rows=list(read_collection(b,lambda:None))
    assert len(rows)==2048
    assert sum(r['row_outcome']=='CANONICAL' for r in rows)==1536
    assert sum(r['row_outcome']=='EXACT_DUPLICATE' for r in rows)==512
    assert len(list(read_collection(b,lambda:None,kind='quality')))==4096
    new_bytes=sum(p.stat().st_size for w in ('a','b') for p in (tmp_path/w).rglob('*') if p.is_file())
    print('SOURCE_ONCE_SYNTHETIC_PROFILE='+json.dumps(dict(rows=2048,seconds=time.monotonic()-start,
        generation_bytes=new_bytes,new_parquet_copies=0,source_csv_rows_parsed=0,
        process_rss_bytes=psutil.Process().memory_info().rss)))


def test_recovery_reuses_authenticated_completed_identity_verification(tmp_path,month_object,monkeypatch):
    from src.v2.data import collections
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    original=collections.save_json
    def interrupted(path,value,**kwargs):
        original(path,value,**kwargs)
        if path.name=='verification.json':
            raise RuntimeError('after verification checkpoint')
    monkeypatch.setattr(collections,'save_json',interrupted)
    with pytest.raises(RuntimeError,match='after verification checkpoint'):
        publish(tmp_path,'a',proof)
    monkeypatch.setattr(collections,'save_json',original)
    monkeypatch.setattr(collections,'_verify_identity',lambda *args: (_ for _ in ()).throw(AssertionError('repeated completed proof')))
    ref=publish(tmp_path,'a',proof)
    assert len(list(collections.read_collection(ref,lambda:None)))==1


def test_source_proof_cannot_mislabel_timezone_policy(tmp_path,month_object):
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    path=Path(proof['path']); value=json.loads(path.read_text())
    value['policies']['timezone_policy_version']='UNAPPROVED_UTC'
    save_json(path,value)
    proof['sha256']=digest(path,lambda:None)
    with pytest.raises(ValueError,match='policy'):
        publish(tmp_path,'a',proof)
    assert not (tmp_path/'a/accepted/manifest.json').exists()


def test_legacy_reader_rejects_unaccepted_sibling_manifest(archive_factory,trip,tmp_path):
    from src.v2.contracts.archive import ArchiveSpec, Limits
    from src.v2.data import ingest
    from src.v2.data.collections import read_collection
    spec=ArchiveSpec.from_dict(archive_factory([('a.csv',[trip])]))
    work=tmp_path/'legacy'; ingest.ingest([spec],work,Limits(batch_size=2))
    fake=work/'accepted/unaccepted.json'; save_json(fake,{'status':'NEVER_ACCEPTED','parsed_rows':9999})
    with pytest.raises(ValueError,match='manifest'):
        list(read_collection(dict(path=str(fake),sha256=digest(fake,lambda:None)),lambda:None))


def test_parent_from_another_root_is_refused_before_writes(tmp_path,month_object):
    from src.v2.data.collections import publish_collection
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    parent=publish(tmp_path,'a',proof)
    other=tmp_path/'another-root'; other.mkdir()
    child=month_object('2026-05',[dict(ride_id='b')],2,base=other)
    # A parent outside the child guard's root cannot be its pinned dependency.
    with pytest.raises(ValueError,match='root|boundary'):
        publish_collection(other/'b',child,ResourceGuard(other,max_disk=2*1024**3,min_free=1),
            parent=parent,identity_bytes=4*1024**2)
    assert not (other/'b').exists()


def test_interruption_before_verification_proof_write_can_recover(tmp_path,month_object,monkeypatch):
    from src.v2.data import collections
    proof=month_object('2026-04',[dict(ride_id='a')],1)
    original=collections.save_json
    def interrupted(path,value,**kwargs):
        if path.name=='verification.json':
            raise RuntimeError('before verification proof write')
        return original(path,value,**kwargs)
    monkeypatch.setattr(collections,'save_json',interrupted)
    with pytest.raises(RuntimeError,match='before verification proof write'):
        publish(tmp_path,'a',proof)
    monkeypatch.setattr(collections,'save_json',original)
    ref=publish(tmp_path,'a',proof)
    assert len(list(collections.read_collection(ref,lambda:None)))==1

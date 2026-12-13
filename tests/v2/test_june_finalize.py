"""Checkpoint recovery must not decode CSV or trust an unanchored identity ledger."""

import json
import sqlite3
from pathlib import Path

import pytest

from scripts.stage0_audit import digest
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data import ingest as pipeline, reconcile


@pytest.fixture
def stopped_month(archive_factory,trip,tmp_path,monkeypatch):
    parent=tmp_path/'parent'
    spec=ArchiveSpec.from_dict(archive_factory([('a.csv',[dict(trip,ride_id=n) for n in ('same','late','keep')])]))
    pipeline.ingest([spec],parent,Limits(batch_size=2))
    june=ArchiveSpec.from_dict(archive_factory([('j.csv',[
        dict(trip,ride_id='same'),dict(trip,ride_id='late',ended_at='2026-04-15 09:00:00'),
        dict(trip,ride_id='missing-end',end_station_id=''),dict(trip,ride_id='')])],
        month='2026-06',filename='j.zip'))
    failed=tmp_path/'june_initial'
    with monkeypatch.context() as patch:
        patch.setattr(reconcile,'finalize_ledger',lambda *args: (_ for _ in ()).throw(RuntimeError('source checkpoint retained')))
        with pytest.raises(RuntimeError,match='checkpoint retained'):
            pipeline.ingest([june],failed,Limits(batch_size=2),parent=parent,
                history={'reserved_rows':10,'elapsed_seconds':5,'row_ceiling':100})
    return june,parent,failed


@pytest.mark.parametrize('damage',[None,'first','hash','count','conflict','extra'])
def test_identity_ledger_is_proven_from_source_not_existence(stopped_month,tmp_path,damage):
    from src.v2.data.june_finalize import authenticate_identity_ledger
    spec,parent,failed=stopped_month
    ledger=failed/'identities.sqlite'
    if damage:
        db=sqlite3.connect(ledger)
        statements={'first':"UPDATE ids SET first_row=99 WHERE ride_id='keep'",
            'hash':"UPDATE ids SET content_hash=zeroblob(32) WHERE ride_id='keep'",
            'count':"UPDATE ids SET occurrences=99 WHERE ride_id='same'",
            'conflict':"UPDATE ids SET conflict=0 WHERE ride_id='late'",
            'extra':"INSERT INTO ids VALUES('invented',zeroblob(32),99,0,1)"}
        db.execute(statements[damage]); db.commit(); db.close()
    before=digest(ledger,lambda:None)
    inputs=[Path(x['path']) for x in json.loads((failed/'source_checkpoint.json').read_text())['canonical_inputs']]
    work=tmp_path/'ledger-proof'; work.mkdir()
    if damage:
        with pytest.raises(ValueError,match='identity ledger'):
            authenticate_identity_ledger(inputs,ledger,work,lambda:None)
    else:
        result=authenticate_identity_ledger(inputs,ledger,work,lambda:None)
        assert result=={'source_rows':7,'identity_rows':4,'nonmissing_occurrences':6,'missing_ride_id_rows':1,'conflicting_ride_ids':1}
    assert digest(ledger,lambda:None)==before


@pytest.mark.parametrize('failure',[None,'source','cache'])
def test_june_checkpoint_finalization_preserves_failure_and_never_parses_csv(stopped_month,tmp_path,monkeypatch,failure):
    from src.v2.data import june_finalize
    from src.v2.data.cached_batches import BatchGuard
    spec,parent,failed=stopped_month
    old=(failed/'accounting.json').read_bytes()
    protected={str(p):digest(p,lambda:None) for p in [failed/'accounting.json',failed/'source_checkpoint.json',
        *parent.rglob('*.parquet'),*failed.rglob('*.parquet')]}
    source_checkpoint=json.loads((failed/'source_checkpoint.json').read_text())
    executed=tmp_path/'executed_ingest.py'; executed.write_bytes(Path(pipeline.__file__).read_bytes())
    repo=Path(pipeline.__file__).resolve().parents[3]
    code=pipeline.code_hashes()
    original_code=dict(code)
    for n in ('scripts/stage0_followup.py','scripts/stage0_audit.py'):
        code[n]=digest(repo/n,lambda:None)
    authority={'execution_code_hashes':code}
    grant=dict(prior_june_seconds=10,additional_seconds=60,executed_ingest_path=str(executed),
        source_checkpoint_sha256=digest(failed/'source_checkpoint.json',lambda:None),
        preserved_small_receipts={},prior_cumulative_reserved_rows=16)
    def forbidden(*args,**kwargs):
        raise AssertionError('CSV decoding during checkpoint recovery')
    monkeypatch.setattr(pipeline,'stream_archive',forbidden)
    monkeypatch.setattr(pipeline,'code_hashes',lambda:original_code)
    if failure=='source':
        Path(source_checkpoint['canonical_inputs'][-1]['path']).open('ab').write(b'changed')
    if failure=='cache':
        monkeypatch.setattr(june_finalize,'verify_candidate_cache',lambda *args: (_ for _ in ()).throw(RuntimeError('cache interrupted')))
    work=tmp_path/'june_finalize_1'; work.mkdir()
    guard=BatchGuard(work,{'max_total_retained_stage1_disk_bytes':18*1024**3,'max_new_disk_bytes':14*1024**3},0,
        max_seconds=60,max_rss=2*1024**3,max_disk=8*1024**3,min_free=10*1024**3)
    if failure:
        with pytest.raises((RuntimeError,ValueError)):
            june_finalize.finish(spec,parent,failed,work,authority,grant,guard)
        assert not (work/'accepted/manifest.json').exists()
    else:
        result=june_finalize.finish(spec,parent,failed,work,authority,grant,guard)
        assert result['parsed_rows']==7
        assert result['row_outcomes']=={'CANONICAL':3,'CONFLICTING_RIDE_ID':2,'EXACT_DUPLICATE':1,'MISSING_RIDE_ID':1}
        assert result['verification']['quality_rows']==14
        assert result['source_rows_parsed_this_operation']==0
        assert result['accounting']['reserved_rows']==6 and result['accounting']['cumulative_reserved_rows']==16
        assert result['accounting']['elapsed_seconds']>=10
        assert pipeline.verify_ingest(work,lambda:None)['quality_rows']==14
        assert all(digest(Path(p),lambda:None)==h for p,h in protected.items())
    assert (failed/'accounting.json').read_bytes()==old


def test_bulk_finalization_preserves_all_values_and_logical_digest(archive_factory,trip,tmp_path):
    import time
    import pyarrow.parquet as pq

    spec=ArchiveSpec.from_dict(archive_factory([('synthetic.csv',[
        dict(trip,ride_id=f'ride-{i:016x}') for i in range(20000)])]))
    base=tmp_path/'base'
    pipeline.ingest([spec],base,Limits(batch_size=1000))
    results=[]
    for batch_size in (4096,16384):
        accepted=tmp_path/f'batch-{batch_size}'/'accepted'; accepted.mkdir(parents=True)
        start=time.monotonic()
        metrics=reconcile.finalize_ledger([base/'staging/source-000.parquet'],base/'identities.sqlite',
            accepted,lambda:None,batch_size=batch_size)
        result=dict(batch_size=batch_size,seconds=time.monotonic()-start,
            bytes=sum(p.stat().st_size for p in accepted.rglob('*.parquet')))
        print('Synthetic finalization profile:',json.dumps(result))
        results.append((accepted,metrics))
    assert results[0][1]==results[1][1]
    assert results[0][1]['row_outcomes']=={'CANONICAL':20000}
    for path in results[0][0].rglob('*.parquet'):
        other=results[1][0]/path.relative_to(results[0][0])
        assert pq.ParquetFile(path).read().equals(pq.ParquetFile(other).read())

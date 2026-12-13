"""Fresh-source proof must survive a later failure without a second CSV scan."""

import json
from pathlib import Path

import pytest

from scripts.stage0_audit import digest
from src.v2.contracts.archive import ArchiveSpec, Limits
from src.v2.data import ingest as pipeline


@pytest.mark.parametrize('extra_rows',[0,1])
def test_verification_extension_refuses_csv_authority(tmp_path,monkeypatch,extra_rows):
    import sys
    from src.v2.data import may_compare
    area=tmp_path/'artifacts/v2/ingest'
    area.mkdir(parents=True)
    grant=dict(status='OWNER_APPROVED_VERIFICATION_EXTENSION',extension_prior_may_seconds=6408.011147199897,
        extra_verification_seconds=1800,additional_csv_rows=extra_rows,comparison_row_cap=4699000,
        may_row_ceiling=9398000,may_total_seconds=8208.011147199897,
        comparison_seconds=5400.070278599975,prior_may_charged_seconds=2807.9408685999224,
        prior_stage1_reserved_rows=12427000,cumulative_row_ceiling=23626000,
        execution_code_hashes={},preserved_small_receipts={})
    (area/'extension.json').write_text(json.dumps(grant))
    (area/'may_june_authorization.json').write_text('{}')
    (tmp_path/'configs/v2').mkdir(parents=True)
    (tmp_path/'configs/v2/cached_may_june.json').write_text('{}')
    monkeypatch.setattr(may_compare,'ROOT',tmp_path)
    monkeypatch.setattr(sys,'argv',['may_compare','--execute-approved-comparison-and-june',
        '--resume-proof-only','--authorization','extension.json'])
    monkeypatch.setattr(may_compare,'load_admitted_registry',lambda *args:[])
    reached=[]
    monkeypatch.setattr(may_compare,'run',lambda *args,**kwargs:reached.append(kwargs['resume']))
    if extra_rows:
        with pytest.raises(ValueError,match='no source scan'):
            may_compare.main()
        assert not reached
    else:
        may_compare.main()
        assert reached==[True]


def test_resume_uses_later_failure_resource_clock(tmp_path):
    from src.v2.data.continue_cached import comparison_elapsed
    area=tmp_path/'comparison'
    area.mkdir()
    (area/'accounting.json').write_text(json.dumps({'elapsed_seconds':62,'status':'FAILED_CHARGED_NO_CSV_RETRY'}))
    (tmp_path/'acceptance_accounting.json').write_text(json.dumps({'elapsed_seconds':63}))
    (area/'failure-metrics-001.json').write_text(json.dumps({'elapsed_at_run_start':60,'resources':{'runtime_seconds':5}}))
    assert comparison_elapsed(tmp_path,{'prior_may_charged_seconds':60})==65


def test_comparison_uses_inherited_offset(archive_factory,trip,tmp_path):
    from src.v2.data.source_verify import compare_stream
    spec=ArchiveSpec.from_dict(archive_factory([("a.csv",[trip])]))
    parent=tmp_path/"parent"
    pipeline.ingest([spec],parent,Limits(batch_size=2))
    may=ArchiveSpec.from_dict(archive_factory([("m.csv",[dict(trip,ride_id="m")])],month="2026-05",filename="m.zip"))
    work=tmp_path/"may"
    pipeline.ingest([may],work,Limits(batch_size=2),parent=parent)
    reservations=[]
    assert compare_stream(may,work,Limits(batch_size=2),reservations.append,lambda:None,[],{},start_offset=1)==1
    assert reservations==[2]


@pytest.mark.parametrize("interrupt",[False,True,"recipe","pending","published","clock","postauth"])
def test_fresh_may_in_place_source_checkpoint_and_recovery(archive_factory,trip,tmp_path,monkeypatch,interrupt):
    from src.v2.data import continue_cached as continuation, reconcile as finalizer
    from src.v2.data.cached_batches import BatchGuard
    fresh=getattr(continuation,"fresh_compare_may",None)
    assert callable(fresh),"fresh May comparison entry point is missing"
    a=ArchiveSpec.from_dict(archive_factory([("a.csv",[trip])]))
    parent=tmp_path/'data/v2/stage1/april_fresh_verify_1'
    parent.parent.mkdir(parents=True)
    pipeline.ingest([a],parent,Limits(batch_size=2))
    b=ArchiveSpec.from_dict(archive_factory([("m.csv",[dict(trip,ride_id="m"),dict(trip,ride_id="m")])],month="2026-05",filename="m.zip"))
    work=parent.parent/'may_initial'
    real_finalizer=finalizer.finalize_ledger
    with monkeypatch.context() as patch:
        def fail(*args):
            real_finalizer(*args)
            raise RuntimeError("original finalization failure")
        patch.setattr(finalizer,"finalize_ledger",fail)
        with pytest.raises(RuntimeError):
            pipeline.ingest([b],work,Limits(batch_size=2),parent=parent,
                history={"reserved_rows":2,"elapsed_seconds":1,"row_ceiling":100})
    old=(work/"accounting.json").read_bytes()
    pins={str(p):digest(p,lambda:None) for p in work.rglob("*.parquet")}
    original=tmp_path/"original_ingest.py"
    original.write_bytes(Path(pipeline.__file__).read_bytes())
    code=pipeline.code_hashes()
    repo=Path(pipeline.__file__).resolve().parents[3]
    for name in ("scripts/stage0_followup.py","scripts/stage0_audit.py"):
        code[name]=digest(repo/name,lambda:None)
    authority={"execution_code_hashes":code}
    grant={"executed_ingest_path":str(original),"prior_may_charged_seconds":60,
        "comparison_row_cap":4,"may_row_ceiling":8,"prior_stage1_reserved_rows":6,
        "cumulative_row_ceiling":100,"comparison_seconds":60,"may_total_seconds":120}
    guard=BatchGuard(work,{"max_total_retained_stage1_disk_bytes":18*1024**3,"max_new_disk_bytes":14*1024**3},0,
        max_seconds=60,max_rss=2*1024**3,max_disk=6*1024**3,min_free=10*1024**3)
    calls=[]
    real_compare=__import__('src.v2.data.source_verify',fromlist=['compare_stream']).compare_stream
    def observed(*args,**kwargs):
        pre=json.loads((work/'comparison/preflight.json').read_text())
        assert pre['candidate_source_status']=='UNVERIFIED_CANDIDATE_NOT_ORIGINAL_ANCHOR'
        calls.append(True)
        return real_compare(*args,**kwargs)
    monkeypatch.setattr(continuation,'compare_stream',observed,raising=False)
    original_verify = pipeline._verify_manifest
    def verify_with_descriptor(folder, manifest, check):
        if folder==work and 'verification' not in manifest:
            descriptors=list((folder/'comparison').glob('verification-*/output_descriptor.json'))
            assert any(json.loads(p.read_text())==manifest for p in descriptors)
        return original_verify(folder,manifest,check)
    monkeypatch.setattr(pipeline,'_verify_manifest',verify_with_descriptor)
    if interrupt=='recipe':
        authority['execution_code_hashes']['src/v2/data/ingest.py']='0'*64
        with pytest.raises(ValueError,match='authenticated'):
            fresh(b,parent,work,authority,grant,guard)
        assert calls==[]
        return
    if interrupt is True:
        real_reconcile=continuation.reconcile
        def fail_accept(*args,**kwargs):
            receipt=json.loads((work/'comparison/accounting.json').read_text())
            assert receipt['source_proof_sha256']==digest(work/'comparison/source_proof.json',lambda:None)
            raise RuntimeError('injected post-proof verification defect')
        monkeypatch.setattr(continuation,'reconcile',fail_accept)
        with pytest.raises(RuntimeError,match='post-proof'):
            fresh(b,parent,work,authority,grant,guard)
        assert not (work/'accepted/manifest.json').exists()
        monkeypatch.setattr(continuation,'reconcile',real_reconcile)
        def forbidden(*args,**kwargs):
            raise AssertionError('recovery reparsed CSV')
        monkeypatch.setattr(continuation,'compare_stream',forbidden)
    if interrupt in ('pending','published'):
        original_cache=continuation.verify_candidate_cache
        def fail_cache(*args,**kwargs):
            raise RuntimeError('interrupted cache boundary')
        monkeypatch.setattr(continuation,'verify_candidate_cache',fail_cache)
        with pytest.raises(RuntimeError,match='cache boundary'):
            fresh(b,parent,work,authority,grant,guard)
        receipt_path=work/'acceptance_accounting.json'
        receipt=json.loads(receipt_path.read_text())
        receipt['status']='PENDING_CACHE_CHECK'
        receipt_path.write_text(json.dumps(receipt))
        if interrupt=='published':
            (work/'accepted/manifest.json').write_bytes((work/'candidate_manifest.json').read_bytes())
        monkeypatch.setattr(continuation,'verify_candidate_cache',original_cache)
        monkeypatch.setattr(continuation,'compare_stream',lambda *args,**kwargs: (_ for _ in ()).throw(AssertionError('reparsed CSV')))
    if interrupt=='postauth':
        original_digest=continuation.digest
        original_reconcile=continuation.reconcile
        def reconcile_once(*args,**kwargs):
            if list((work/'comparison').glob('verification-*/output_verification.json')):
                raise AssertionError('repeated valid independent comparison')
            return original_reconcile(*args,**kwargs)
        monkeypatch.setattr(continuation,'reconcile',reconcile_once)
        def fail_after_checkpoint(path,check):
            if list((work/'comparison').glob('verification-*/output_verification.json')):
                raise RuntimeError('interrupted preserved-file authentication')
            return original_digest(path,check)
        monkeypatch.setattr(continuation,'digest',fail_after_checkpoint)
        with pytest.raises(RuntimeError,match='preserved-file'):
            fresh(b,parent,work,authority,grant,guard)
        saved=json.loads((work/'acceptance_accounting.json').read_text())
        assert saved.get('output_checkpoint'), 'typed comparison proof was not durably anchored'
        monkeypatch.setattr(continuation,'digest',original_digest)
        monkeypatch.setattr(continuation,'compare_stream',lambda *args,**kwargs: (_ for _ in ()).throw(AssertionError('reparsed CSV')))
    if interrupt=='clock':
        def timeout(*args):
            monkeypatch.setattr(guard,'measurements',lambda: {'runtime_seconds':65})
            raise RuntimeError('runtime ceiling')
        monkeypatch.setattr(continuation,'verify_retained_may',timeout)
        with pytest.raises(RuntimeError):
            fresh(b,parent,work,authority,grant,guard)
        receipt=json.loads((work/'comparison/accounting.json').read_text())
        assert receipt['elapsed_seconds']>=125
        with pytest.raises(RuntimeError,match='clock|exhaust'):
            fresh(b,parent,work,authority,grant,guard,resume=True)
        assert len(calls)==1
        return
    result=fresh(b,parent,work,authority,grant,guard,resume=interrupt in (True,'pending','published','postauth'))
    proof=json.loads((work/'comparison/source_proof.json').read_text())
    assert len(proof['canonical_inputs'])==2
    assert all('/may/accepted/' not in p['path'].replace('\\','/') for p in proof['canonical_inputs'])
    assert len(calls)==1
    assert result['parsed_rows']==3 and result['row_outcomes']=={'CANONICAL':2,'EXACT_DUPLICATE':1}
    assert result['reserved_rows']==8 and result['accounting']['cumulative_reserved_rows']==10
    assert result['accounting']['limits']['max_rows']==8
    assert result['accounting']['limits']['max_seconds']==120
    assert result['cache_reuse']['source_rows_parsed_this_operation']==0
    assert (work/'accounting.json').read_bytes()==old
    assert all(digest(Path(p),lambda:None)==h for p,h in pins.items())
    assert pipeline.verify_ingest(work,lambda:None)['quality_rows']==6
    if interrupt is False:
        from src.v2.data import may_compare,cached_batches
        monkeypatch.setattr(may_compare,'ROOT',tmp_path)
        monkeypatch.setattr(cached_batches,'ROOT',tmp_path)
        (tmp_path/'artifacts/v2/ingest').mkdir(parents=True)
        prior=json.loads((parent/'accounting.json').read_text())
        closed=parent.parent/'may_june_accounting.json'
        closed.write_text(json.dumps({'baseline_disk_bytes':0,'prior_history':{},'status':'FAILED_NO_RETRY'}))
        grant['closed_combined_sha256']=digest(closed,lambda:None)
        authority.update(prior_history=dict(reserved_rows=2,elapsed_seconds=prior['elapsed_seconds'],
            april_manifest_sha256=prior['accepted_manifest_sha256']),preserved_receipts={},
            proposed_combined_limits=dict(max_new_runtime_seconds=7200,max_new_disk_bytes=14*1024**3,
                max_total_retained_stage1_disk_bytes=18*1024**3,max_aggregate_processing_rss_bytes=2*1024**3,
                min_free_disk_bytes=10*1024**3,min_available_ram_runtime_bytes=512*1024**2,cumulative_stage1_row_ceiling=19728000),
            proposed_month_limits=[dict(workspace='data/v2/stage1/may_initial',max_new_runtime_seconds=3600,max_new_row_reservations=5500000,max_new_disk_bytes=6*1024**3),
                dict(workspace='data/v2/stage1/june_initial',max_new_runtime_seconds=3600,max_new_row_reservations=6500000,max_new_disk_bytes=8*1024**3)])
        june=ArchiveSpec.from_dict(archive_factory([('j.csv',[dict(trip,ride_id='j')])],month='2026-06',filename='j.zip'))
        result=may_compare.run(authority,grant,[b,june],resume=True)
        assert result['status']=='COMPLETE_MAY_JUNE_INITIAL_BATCHES_PASS'
        assert result['new_reserved_rows']==1008 and result['cumulative_reserved_rows']==1010
        assert result['limits']['cumulative_stage1_row_ceiling']==23626000
        june_debt=json.loads((parent.parent/'june_initial/accounting.json').read_text())
        assert june_debt['limits']['max_rows']==6500000 and june_debt['prior_history']['reserved_rows']==10

from datetime import datetime, timedelta, timezone
import hashlib
import json
import time
from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from scripts.stage7_zone_profile import LIMITS, EXECUTION_FILES, project_candidates, validate_authority, run
from scripts.stage0_snapshot import save_json
from src.v2.data.station_hour import contract_hash
from src.v2.operations.extraction import FIELDS


ORIGIN = datetime(2026,7,15,4,tzinfo=timezone.utc)


class Meter:
    def __init__(self, path, limits=None, fail=False):
        self.counts={}
        self.limits=limits or LIMITS
        self.guard=SimpleNamespace(check=self.check,path=path,extra_files=(),max_disk=2*1024**3,min_free=0)
        self.fail=fail

    def check(self):
        if self.fail: raise RuntimeError('interrupted')

    def reserve(self, name, count):
        if self.counts.get(name,0)+count>self.limits[name]:raise RuntimeError(name+' ceiling')
        self.counts[name]=self.counts.get(name,0)+count


def row(index, start='001', end='002', instant=ORIGIN, status='UNAMBIGUOUS'):
    value={k:'' for k in FIELDS}
    value.update(record_index=index,source_row_number=index,source_month='2026-07',
        start_station_raw=start,end_station_raw=end,started_at_utc=instant,
        ended_at_utc=instant+timedelta(hours=1) if instant else None,
        start_time_status=status,end_time_status=status,
        start_identity_status='HISTORICAL_VALIDITY_UNVERIFIED',
        end_identity_status='HISTORICAL_VALIDITY_UNVERIFIED',reason_codes=[])
    return value


def fixture(path, rows):
    table=pa.Table.from_pylist(rows)
    # Fixtures with all-null event times still carry the accepted timestamp type.
    for field in ('started_at_utc','ended_at_utc'):
        index=table.schema.get_field_index(field)
        table=table.set_column(index,field,table[field].cast(pa.timestamp('us',tz='UTC')))
    pq.write_table(table,path)


def test_candidates_preserve_uncertainty_and_independent_endpoints(tmp_path):
    source=tmp_path/'source.parquet'
    rows=[row(1),row(2,start='outside',end='001'),row(3,start='001',instant=None),
          row(4,start='001',instant=ORIGIN-timedelta(days=3),status='AMBIGUOUS'),
          row(5,instant=ORIGIN-timedelta(days=3)),row(6,start='outside',end='outside')]
    fixture(source,rows)
    meter=Meter(tmp_path)
    result=project_candidates(source,tmp_path/'candidate.parquet',['001','002'],ORIGIN,6,meter)
    assert pq.read_table(tmp_path/'candidate.parquet')['record_index'].to_pylist()==[1,2,3,4]
    assert result['counts']['source_rows']==6
    assert result['counts']['outside_scope']==2
    assert result['counts']['internal_candidates']==3
    assert result['admitted_trips'] is None
    assert meter.counts['endpoint_checks']==12
    with pytest.raises(ValueError,match='retry'):
        project_candidates(source,tmp_path/'candidate.parquet',['001'],ORIGIN,6,meter)
    assert meter.counts['extraction_attempts']==1


def test_disk_projection_can_exceed_admission_input_cap_without_admitting(tmp_path):
    source=tmp_path/'source.parquet'
    fixture(source,[row(i) for i in range(1,20002)])
    result=project_candidates(source,tmp_path/'candidate.parquet',['001'],ORIGIN,20001,Meter(tmp_path))
    assert result['counts']['scoped_candidates']==20001
    assert result['fits_current_input_cap'] is False
    assert result['admitted_trips'] is None


def test_failed_attempt_keeps_charges_and_cannot_silently_retry(tmp_path):
    source=tmp_path/'source.parquet'
    fixture(source,[row(1)])
    meter=Meter(tmp_path,fail=True)
    with pytest.raises(RuntimeError,match='interrupted'):
        project_candidates(source,tmp_path/'candidate.parquet',['001'],ORIGIN,1,meter)
    assert meter.counts['source_rows']==1
    meter.fail=False
    with pytest.raises(RuntimeError,match='extraction_attempts'):
        project_candidates(source,tmp_path/'candidate.parquet',['001'],ORIGIN,1,meter)


@pytest.mark.parametrize('rows',[ [row(2),row(1)], [row(1),row(1)] ])
def test_occurrence_order_or_duplicates_fail_closed(tmp_path,rows):
    source=tmp_path/'source.parquet'
    fixture(source,rows)
    with pytest.raises(ValueError,match='ordering'):
        project_candidates(source,tmp_path/'candidate.parquet',['001'],ORIGIN,2,Meter(tmp_path))


def test_source_reservation_refuses_before_decode(tmp_path):
    source=tmp_path/'source.parquet'
    fixture(source,[row(1)])
    meter=Meter(tmp_path,{**LIMITS,'source_rows':0})
    with pytest.raises(RuntimeError,match='source_rows'):
        project_candidates(source,tmp_path/'candidate.parquet',['001'],ORIGIN,1,meter)
    assert not (tmp_path/'candidate.parquet').exists()


def test_exact_fresh_authority_required():
    spec={'nodes':['001']}
    grant=dict(status='OWNER_APPROVED_PHASE_A',scope='PROFILE_ONLY_NO_ADMISSION_IDENTITY_SOLVE_REPLAY',
        spec_sha256=contract_hash(spec),limits=LIMITS,max_seconds=1800,activated_epoch=time.time())
    validate_authority(grant,spec)
    for change in ({'status':'PROPOSED'},{'limits':{**LIMITS,'source_rows':999999999}},
                   {'spec_sha256':'0'*64},{'activated_epoch':time.time()-1801}):
        with pytest.raises(ValueError,match='grant'):
            validate_authority({**grant,**change},spec)


def test_end_to_end_synthetic_profile_and_fail_closed_restart(tmp_path,monkeypatch):
    import pandas as pd
    import scripts.stage7_zone_profile as module
    root=tmp_path
    work=root/'data/v2/stage7/profile_fixture'
    work.mkdir(parents=True)
    def pin(path):
        return dict(path=str(path),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    def document(name,value):
        path=root/name
        save_json(path,value)
        return pin(path)
    source=root/'source.parquet'
    fixture(source,[row(1)])
    code={}
    for name in EXECUTION_FILES:
        path=root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text('# synthetic executed-code fixture\n')
        code[name]=pin(path)['sha256']
    summary=document('summary.json',dict(window=[ORIGIN.isoformat(),ORIGIN.isoformat()]))
    calibration=document('calibration.json',dict(payload=dict(calibration=summary)))
    predictor=document('predictor.json',dict(payload=dict(fit_cutoff=ORIGIN.isoformat(),
        models={d:dict(sha256='0'*64) for d in ('departures','arrivals')})))
    bundle=document('bundle.json',dict(lineage=dict(decisions=dict(predictor=predictor,calibration=calibration))))
    producer_budget=document('budget.json',{})
    spec=dict(origin=ORIGIN.isoformat(),nodes=['001'],source=pin(source),source_rows=1,
        metadata_inputs=[],input_root=str(root),producer_budget_bytes=producer_budget['bytes'],
        bundle=bundle,bundle_members=['test_fixture.parquet'],code_sha256=code)
    spec_path=root/'spec.json'
    save_json(spec_path,spec)
    auth=dict(status='OWNER_APPROVED_PHASE_A',scope='PROFILE_ONLY_NO_ADMISSION_IDENTITY_SOLVE_REPLAY',
        spec_sha256=contract_hash(spec),limits=LIMITS,max_seconds=1800,activated_epoch=time.time(),code_sha256=code)
    save_json(work/'authorization.json',auth)
    save_json(work/'budget.json',dict(authorization_sha256=pin(work/'authorization.json')['sha256'],reservations={},phases={}))
    planning=[]
    for d in ('departures','arrivals'):
        for h in range(1,25):
            planning.append(dict(source_station_id='001',direction=d,origin_utc=ORIGIN,lead=h,
                target_start=ORIGIN+timedelta(hours=h-1),target_end=ORIGIN+timedelta(hours=h),point=1,
                status='AVAILABLE',fit_cutoff_utc=ORIGIN,feature_eligible=True,max_feature_bucket_end=ORIGIN,
                lower=0,upper=2,calibration_n=1000,nominal_coverage=.8,model_hash='0'*64))
    def reader(*args,**kwargs):
        assert 'observed' not in kwargs['columns']
        yield pd.DataFrame(planning)
    monkeypatch.setattr(module,'read_accepted_trajectories',reader)
    monkeypatch.setattr(module.SampledResourceGuard,'start',lambda self:None)
    run(root,work,spec_path)
    result=json.loads((work/'profile_manifest.json').read_text())
    assert result['result']['counts']['scoped_candidates']==1
    assert result['identity_queries']==result['solver_calls']==result['replays']==0
    assert (work/'completed_owner.json').exists()
    assert len(list((work/'executed_code').rglob('*.py')))==len(EXECUTION_FILES)
    before=json.loads((work/'budget.json').read_text())
    with pytest.raises(ValueError,match='existing attempt'):
        run(root,work,spec_path)
    assert json.loads((work/'budget.json').read_text())==before

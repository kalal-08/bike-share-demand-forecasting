from dataclasses import asdict
from datetime import timedelta

import pytest

from src.v2.data.research import ResearchHours, source_scope, in_pilot_scope, freeze_training_cohort
from src.v2.data.canonical import canonicalize
from src.v2.data.reconcile import endpoint_rows
from test_station_hour import T, HASH


def raw(trip, number=1, **change):
    row=asdict(canonicalize(dict(trip,**change),'2026-01',HASH,'fixture.csv',HASH,number))
    row.update(record_index=number,row_outcome=row['row_status'])
    return row


def scope(vintage=HASH):
    return source_scope(vintage,[dict(source_month='2026-04',sha256=HASH)],[(T,T+timedelta(hours=2))])


def aggregate(rows,complete=True):
    ledger=[]
    hours=ResearchHours(scope(),['A.01','B.02'],[(T,T+timedelta(hours=2))],ledger.append,max_cells=16)
    for row in rows:
        for event in endpoint_rows(row):hours.consume(event)
    return hours.finish(complete),ledger


def test_independent_quarantined_counterpart_and_invalid_duration(trip):
    row=raw(trip,started_at='bad',ended_at='2026-04-15 00:10:00')
    result,ledger=aggregate([row])
    assert [event['research_outcome'] for event in ledger]==['TEMPORAL_UNCERTAINTY','COUNTED']
    assert next(r for r in result['rows'] if r['source_station_id']=='B.02' and r['direction']=='arrivals' and r['bucket_start_utc']==T)['snapshot_recorded_endpoint_count']==1
    assert all(r['snapshot_recorded_endpoint_count'] is None for r in result['rows'] if r['source_station_id']=='A.01' and r['direction']=='departures')
    invalid=raw(trip,started_at='2026-04-15 00:10:00',ended_at='2026-04-15 00:00:00')
    assert [e['research_outcome'] for e in aggregate([invalid])[1]]==['INVALID_DURATION','INVALID_DURATION']


def test_missing_id_coordinates_and_scope_null_zero(trip):
    row=raw(trip,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00',start_station_id='',end_lat='bad')
    result,ledger=aggregate([row])
    assert [e['research_outcome'] for e in ledger]==['MISSING_STATION_ID','COUNTED']
    assert sum(r['snapshot_recorded_endpoint_count'] for r in result['rows'])==1
    assert all(r['completed_trip_count'] is None for r in result['rows'])
    assert all(r['snapshot_recorded_endpoint_count'] is None for r in aggregate([row],False)[0]['rows'])


def test_invalid_identity_reason_is_not_lost_when_canonical_raw_value_is_null(trip):
    row=raw(trip,start_station_id=123,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')
    _,ledger=aggregate([row])
    assert ledger[0]['research_outcome']=='INVALID_STATION_ID'
    assert ledger[1]['research_outcome']=='COUNTED'


def test_duplicates_conflicts_and_ambiguity_reconcile(trip):
    first=raw(trip,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')
    duplicate=dict(first,record_index=2,row_outcome='EXACT_DUPLICATE')
    conflict=dict(first,record_index=3,row_outcome='CONFLICTING_RIDE_ID')
    result,ledger=aggregate([first,duplicate,conflict])
    assert len(ledger)==6 and result['denominators']=={'departures':3,'arrivals':3}
    assert all(r['snapshot_recorded_endpoint_count'] is None for r in result['rows'] if r['bucket_start_utc']==T and (r['source_station_id'],r['direction']) in [('A.01','departures'),('B.02','arrivals')])
    ambiguous=dict(first,record_index=4,started_at_utc=None,start_candidates_utc=[T,T+timedelta(hours=1)],start_time_status='AMBIGUOUS_LOCAL_DST',reason_codes=['START_AMBIGUOUS_LOCAL_DST'],row_outcome='QUARANTINED')
    assert all(r['snapshot_recorded_endpoint_count'] is None for r in aggregate([ambiguous])[0]['rows'] if r['source_station_id']=='A.01' and r['direction']=='departures')


def test_filter_retains_target_unknown_time_and_unassigned_unknown_time(trip):
    window=[(T,T+timedelta(hours=1))]
    assert in_pilot_scope(raw(trip,started_at='bad'),{'A.01'},window)
    assert in_pilot_scope(raw(trip,start_station_id='',started_at='bad'),{'A.01'},window)
    assert not in_pilot_scope(raw(trip,started_at='2026-04-20 00:00:00',ended_at='2026-04-20 00:10:00'),{'A.01'},window)
    assert scope()['source_scope_hash']!=scope('b'*64)['source_scope_hash']


def test_training_projection_precedes_dedup_and_ignores_final_vintage(trip):
    train=raw(trip,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')
    reverse=raw(trip,2,ride_id='reverse',start_station_id='B.02',end_station_id='A.01',started_at='2026-04-15 00:20:00',ended_at='2026-04-15 00:30:00')
    future=raw(trip,3,ride_id=trip['ride_id'],started_at='2026-04-16 00:00:00',ended_at='2026-04-16 00:10:00',start_station_id='FUTURE')
    options=dict(training_months={'2026-01'},start=T,cutoff=T+timedelta(hours=2),training_scope_hash=HASH,min_activity=1,min_coverage=1,max_rows=100)
    before=freeze_training_cohort([train,reverse],**options)
    # The conflicting final-vintage flag is deliberately not a cohort input.
    after=freeze_training_cohort([dict(train,row_outcome='CONFLICTING_RIDE_ID'),reverse,future],**options)
    assert before==after and before['source_station_ids']==['A.01','B.02']
    assert 'FUTURE' not in after['source_station_ids']
    late_correction=dict(train,source_month='2026-05',record_index=4,start_station_raw='LATE_CORRECTION')
    assert freeze_training_cohort([train,reverse,late_correction],**options)==before


def test_unknown_reason_and_resource_refusal(trip):
    row=raw(trip,started_at='2026-04-15 00:00:00',ended_at='2026-04-15 00:10:00')
    row['reason_codes']=['UNSUPPORTED_REASON'];row['row_outcome']='QUARANTINED'
    assert all(r['snapshot_recorded_endpoint_count'] is None for r in aggregate([row])[0]['rows'] if r['bucket_start_utc']==T and (r['source_station_id'],r['direction']) in [('A.01','departures'),('B.02','arrivals')])
    with pytest.raises(ValueError,match='cell'):
        ResearchHours(scope(),['A.01'],[(T,T+timedelta(hours=2))],lambda e:None,max_cells=1)


@pytest.mark.parametrize('start,end,hours',[
    ('2026-03-08 00:00:00','2026-03-09 00:00:00',23),
    ('2025-11-02 00:00:00','2025-11-03 00:00:00',25)])
def test_research_dst_uses_physical_utc_hours(trip,start,end,hours):
    row=raw(trip,started_at=start,ended_at=end)
    windows=[(row['started_at_utc'],row['ended_at_utc'])]
    agg=ResearchHours(source_scope(HASH,[dict(sha256=HASH)],windows),['A.01'],windows,
        lambda event:None,max_cells=50)
    assert len(agg.finish(True)['rows'])==2*hours

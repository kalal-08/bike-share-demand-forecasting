from datetime import datetime, timedelta, timezone

import pytest

from src.v2.data.station_history import StationVersion, resolve_identity
from src.v2.data.station_hour import Coverage, aggregate_station_hours

T = datetime(2026, 4, 15, 4, tzinfo=timezone.utc)
HASH = 'a' * 64


def version(name='A', raw='001.04', start=T, end=T + timedelta(hours=2)):
    return StationVersion(name, name, (raw,), start, end, HASH)


def endpoint(index=1, direction='departures', raw='001.04', instant=T,
             outcome='CANONICAL', candidates=(), reasons=()):
    return dict(record_index=index, source_manifest_id=HASH, source_member='fixture.csv',
        source_row_number=index, direction=direction, raw_station_id=raw,
        instant_utc=instant, candidates_utc=list(candidates), row_outcome=outcome,
        identity_status='HISTORICAL_VALIDITY_UNVERIFIED', reason_codes=list(reasons))


def run(events=(), *, versions=None, coverage=None, cohort=None, end=None, **limits):
    ledger = []
    result = aggregate_station_hours(events, versions=versions or [version()],
        coverage=[Coverage('departures', T, T + timedelta(hours=2), 'COMPLETE', HASH),
                  Coverage('arrivals', T, T + timedelta(hours=2), 'COMPLETE', HASH)]
                  if coverage is None else coverage,
        cohort={'A'} if cohort is None else cohort, start=T,
        end=end or T + timedelta(hours=2), source_collection_hash=HASH,
        ledger_sink=ledger.append, max_endpoints=limits.get('max_endpoints', 100),
        max_cells=limits.get('max_cells', 100))
    return result, ledger


def test_independent_endpoints_and_complete_zero():
    result, ledger = run([endpoint(), endpoint(direction='arrivals', raw=None)])
    assert [r['completed_trip_count'] for r in result['rows']] == [0, 0, 1, 0]
    assert [r['outcome'] for r in ledger] == ['COUNTED', 'MISSING_STATION_ID']
    assert result['denominators'] == {'departures': 1, 'arrivals': 1}
    assert ledger[1]['source_member'] == 'fixture.csv'
    assert all(r['station_service_state'] == 'STATION_SERVICE_UNKNOWN' for r in result['rows'])


def test_missing_start_does_not_erase_arrival_and_unknown_ids_do_not_taint_others():
    result, ledger = run([endpoint(raw=None), endpoint(direction='arrivals'),
        endpoint(2, raw='unresolved'), endpoint(2, direction='arrivals', raw=42)])
    assert sum(r['completed_trip_count'] for r in result['rows']) == 1
    assert [r['outcome'] for r in ledger] == ['MISSING_STATION_ID','COUNTED',
        'HISTORICAL_VALIDITY_UNRESOLVED','INVALID_STATION_ID']


def test_incomplete_coverage_preserves_diagnostic_count_but_target_null():
    result, _ = run([endpoint()], coverage=[])
    row = next(r for r in result['rows'] if r['direction'] == 'departures' and r['bucket_start_utc'] == T)
    assert row['diagnostic_known_count'] == 1 and row['completed_trip_count'] is None
    assert row['source_completeness'] == 'NOT_VERIFIED'
    assert not row['production_eligible']


def test_ambiguity_masks_both_hours_and_missing_id_does_not_mask():
    result, ledger = run([endpoint(instant=None, candidates=[T,T+timedelta(hours=1)]),
        endpoint(direction='arrivals', raw=None, instant=None, candidates=[T])])
    assert all(r['completed_trip_count'] is None for r in result['rows'] if r['direction']=='departures')
    assert all(r['completed_trip_count'] == 0 for r in result['rows'] if r['direction']=='arrivals')
    assert ledger[0]['outcome'] == 'TEMPORAL_UNCERTAINTY'
    assert ledger[1]['unknown_time']
    assert ledger[1]['identity_resolution']=='MISSING_STATION_ID'


def test_duplicates_conflicts_and_unapproved_quarantine_treatment():
    result, ledger = run([endpoint(1), endpoint(2,outcome='EXACT_DUPLICATE'),
        endpoint(3,outcome='CONFLICTING_RIDE_ID'), endpoint(4,outcome='QUARANTINED')])
    row = next(r for r in result['rows'] if r['direction']=='departures' and r['bucket_start_utc']==T)
    assert row['diagnostic_known_count'] == 1 and row['completed_trip_count'] is None
    assert [r['outcome'] for r in ledger] == ['COUNTED','EXACT_DUPLICATE',
        'CONFLICTING_RIDE_ID','ROW_POLICY_UNRESOLVED']
    assert 'QUARANTINED_ENDPOINT_RULE' in result['pending_decisions']


def test_out_of_cohort_is_valid_and_not_unassigned():
    result, ledger = run([endpoint(raw='B')], versions=[version(),version('B','B')])
    assert ledger[0]['outcome'] == 'VALID_OUT_OF_COHORT'
    assert all(r['completed_trip_count']==0 for r in result['rows'])


def test_identity_boundaries_reused_aliases_and_partial_hour_policy_pending():
    first = version(end=T+timedelta(minutes=30))
    second = version('B',start=T+timedelta(minutes=30))
    assert resolve_identity([first,second], '001.04', T+timedelta(minutes=30))[1][0].station_version=='B'
    result, _ = run([endpoint(instant=T+timedelta(minutes=10))], versions=[first,second],cohort={'A','B'})
    assert 'PARTIAL_HOUR_IDENTITY_RULE' in result['pending_decisions']
    assert all(not r['production_eligible'] for r in result['rows'] if r['bucket_start_utc']==T)


def test_overlap_conflict_and_unknown_time_scope():
    result, ledger = run([endpoint(instant=None)], versions=[version(),version('B')],cohort={'A','B'})
    assert all(r['completed_trip_count'] is None for r in result['rows'] if r['direction']=='departures')
    assert ledger[0]['outcome']=='TEMPORAL_UNCERTAINTY'
    assert resolve_identity([version(),version('B')], '001.04', T)[0]=='CONFLICTING_MAPPING'


def test_conflicting_mapping_blocks_zero_even_without_observed_endpoints():
    result,_=run(versions=[version(),version('B',end=T+timedelta(hours=1))],cohort={'A','B'})
    conflicting=[row for row in result['rows'] if row['bucket_start_utc']==T]
    assert all(row['completed_trip_count'] is None and not row['production_eligible'] for row in conflicting)
    assert all('CONFLICTING_MAPPING' in row['quality_reasons'] for row in conflicting)
    assert all(row['completed_trip_count']==0 for row in result['rows'] if row['bucket_start_utc']>T)


@pytest.mark.parametrize('limits', [dict(max_endpoints=0),dict(max_cells=1)])
def test_resource_bounds_refuse(limits):
    with pytest.raises((ValueError, RuntimeError)):
        run([endpoint()],**limits)


def test_repeated_or_reordered_occurrences_refuse_double_counting():
    with pytest.raises(ValueError,match='order'):
        run([endpoint(),endpoint()])


def test_cross_month_events_use_own_instants_and_directions_may_differ():
    result, ledger = run([endpoint(instant=T-timedelta(hours=1)),endpoint(direction='arrivals',instant=T)])
    assert [r['outcome'] for r in ledger]==['OUTSIDE_WINDOW','COUNTED']
    assert sum(r['completed_trip_count'] for r in result['rows'] if r['direction']=='departures')==0
    assert sum(r['completed_trip_count'] for r in result['rows'] if r['direction']=='arrivals')==1


@pytest.mark.parametrize('local_start,local_end,hours', [
    ('2026-03-08 00:00:00','2026-03-09 00:00:00',23),
    ('2025-11-02 00:00:00','2025-11-03 00:00:00',25)])
def test_dst_physical_hour_grid_uses_existing_timestamp_conversion(trip,local_start,local_end,hours):
    from src.v2.data.canonical import canonicalize

    converted=canonicalize(dict(trip,started_at=local_start,ended_at=local_end),
        '2026-04',HASH,'fixture.csv',HASH,1)
    start,end=converted.started_at_utc,converted.ended_at_utc
    result=aggregate_station_hours([],versions=[version(start=start,end=end)],
        coverage=[Coverage(d,start,end,'COMPLETE',HASH) for d in ('departures','arrivals')],
        cohort={'A'},start=start,end=end,source_collection_hash=HASH,ledger_sink=lambda event:None,
        max_endpoints=0,max_cells=50)
    assert len(result['rows'])==2*hours
    assert all(row['completed_trip_count']==0 for row in result['rows'])


def test_history_gap_strings_and_naive_instants():
    assert resolve_identity([version()], '001.04',T-timedelta(seconds=1))[0]=='HISTORICAL_VALIDITY_UNRESOLVED'
    assert resolve_identity([version()], '1.04',T)[0]=='HISTORICAL_VALIDITY_UNRESOLVED'
    assert resolve_identity([version('ABC','ABC')], 'ABC',T)[0]=='HISTORICALLY_VALID'
    with pytest.raises(ValueError,match='UTC'):
        resolve_identity([version()], '001.04',T.replace(tzinfo=None))

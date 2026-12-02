from copy import deepcopy
from datetime import timedelta

import pytest

from src.v2.data.cohort import CohortConfig, freeze_cohort
from test_station_hour import T, HASH, run


def config():
    return CohortConfig(T, T+timedelta(hours=2), 2, 0, 1.0, 1, HASH)


def test_future_activity_cannot_select_station_or_change_frozen_hash():
    result, _ = run()
    future = deepcopy(result['rows'])
    for row in future:
        row.update(station_version='FUTURE', canonical_station_id='FUTURE',
            bucket_start_utc=row['bucket_start_utc']+timedelta(days=60),
            bucket_end_utc=row['bucket_end_utc']+timedelta(days=60), completed_trip_count=9999)
    first = freeze_cohort(result['rows'], config(), max_rows=100)
    second = freeze_cohort(result['rows']+future, config(), max_rows=100)
    assert first==second and first['canonical_station_ids']==['A']


def test_incomplete_training_hours_do_not_pass_full_coverage():
    result, _ = run(coverage=[])
    assert freeze_cohort(result['rows'], config(), max_rows=100)['canonical_station_ids']==[]


def test_invalid_thresholds_and_duplicate_rows_refuse():
    with pytest.raises(ValueError):
        CohortConfig(T, T+timedelta(hours=2), 1, 1, 1.1, 1, HASH)
    rows = run()[0]['rows']
    with pytest.raises(ValueError, match='duplicate'):
        freeze_cohort(rows+rows, config(), max_rows=100)
    with pytest.raises(ValueError, match='reservation'):
        freeze_cohort(rows, config(), max_rows=1)


def test_omitted_hours_cannot_inflate_coverage_denominator():
    cfg=CohortConfig(T,T+timedelta(hours=2),1,0,1.0,1,HASH)
    rows=[row for row in run()[0]['rows'] if row['bucket_start_utc']==T]
    assert freeze_cohort(rows,cfg,max_rows=10)['canonical_station_ids']==[]

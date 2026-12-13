"""Freeze cohort membership from explicit, approved training-only thresholds."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
import re

from src.v2.data.station_history import utc_instant
from src.v2.data.station_hour import contract_hash, DIRECTIONS


@dataclass(frozen=True)
class CohortConfig:
    training_start_utc: datetime
    training_cutoff_utc: datetime
    min_complete_hours_per_direction: int
    min_activity_per_direction: int
    min_coverage_fraction: float
    max_versions_per_station: int
    policy_approval_hash: str

    def __post_init__(self):
        utc_instant(self.training_cutoff_utc)
        utc_instant(self.training_start_utc)
        if (self.training_start_utc>=self.training_cutoff_utc
                or any(t.minute or t.second or t.microsecond for t in
                    (self.training_start_utc,self.training_cutoff_utc))
                or type(self.min_complete_hours_per_direction) is not int or self.min_complete_hours_per_direction<1
                or type(self.min_activity_per_direction) is not int or self.min_activity_per_direction<0
                or not 0<=self.min_coverage_fraction<=1
                or type(self.max_versions_per_station) is not int or self.max_versions_per_station<1
                or not re.fullmatch('[0-9a-f]{64}',self.policy_approval_hash)):
            raise ValueError('invalid or unapproved cohort thresholds')


def freeze_cohort(rows, config, *, max_rows):
    """Future rows cannot contribute activity, completeness, stability or membership."""
    stats=defaultdict(lambda: dict(versions=set(), directions={d:[0,0,0] for d in DIRECTIONS}))
    seen=set()
    expected_hours=int((config.training_cutoff_utc-config.training_start_utc)/timedelta(hours=1))
    for index,row in enumerate(rows,1):
        if index>max_rows:
            raise ValueError('cohort row reservation exceeded')
        start,end=utc_instant(row['bucket_start_utc']),utc_instant(row['bucket_end_utc'])
        if end>config.training_cutoff_utc or start<config.training_start_utc:
            continue
        if end-start!=timedelta(hours=1) or start.minute or start.second or start.microsecond:
            raise ValueError('training rows must be UTC hourly buckets')
        key=(row['canonical_station_id'],row['direction'],start)
        if key in seen:
            raise ValueError('duplicate training station-hour')
        seen.add(key)
        stat=stats[row['canonical_station_id']]
        stat['versions'].add(row['station_version'])
        values=stat['directions'][row['direction']]
        values[0]+=1
        if row['production_eligible']:
            count=row['completed_trip_count']
            if type(count) is not int or count<0:
                raise ValueError('eligible training count must be a nonnegative integer')
            values[1]+=1
            values[2]+=count
    summaries={station:dict(versions=sorted(stat['versions']),directions=stat['directions'])
        for station,stat in sorted(stats.items())}
    chosen=[station for station,stat in summaries.items()
        if len(stat['versions'])<=config.max_versions_per_station and all(
            complete>=config.min_complete_hours_per_direction and activity>=config.min_activity_per_direction
            and complete/expected_hours>=config.min_coverage_fraction
            for total,complete,activity in stat['directions'].values() if total)
        and all(stat['directions'][direction][0] for direction in DIRECTIONS)]
    result=dict(canonical_station_ids=chosen,training_summary=summaries,config=config)
    return dict(result,cohort_hash=contract_hash(result))

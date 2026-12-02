"""Compute observed history once per origin, shared by all 24 target leads."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FeaturePolicy:
    lags: tuple
    windows: tuple
    recent_window: int

    def __post_init__(self):
        if (not self.lags or not self.windows or len(set(self.lags))!=len(self.lags)
                or len(set(self.windows))!=len(self.windows)
                or any(type(x) is not int or x<=0 for x in (*self.lags,*self.windows,self.recent_window))):
            raise ValueError('feature history must use distinct positive integer hours')


def create_features(db, policy):
    windows=sorted(set((*policy.windows,policy.recent_window)))
    lags=sorted(set((*policy.lags,1)))
    aggregates=[]
    for w in windows:
        frame=f"PARTITION BY source_station_id,direction ORDER BY bucket RANGE BETWEEN INTERVAL '{w} hours' PRECEDING AND INTERVAL 1 HOUR PRECEDING"
        aggregates.extend([f'count(demand_value) OVER({frame}) n_{w}',f'count(*) FILTER(WHERE observed) OVER({frame}) observed_{w}',f'avg(demand_value) OVER({frame}) mean_{w}',f'max(bucket+INTERVAL 1 HOUR) FILTER(WHERE demand_value IS NOT NULL) OVER({frame}) last_{w}'])
    joins=' '.join(f"LEFT JOIN panel p{k} ON p{k}.source_station_id=o.source_station_id AND p{k}.direction=o.direction AND p{k}.bucket_start_utc=o.origin_utc-INTERVAL '{k} hours'" for k in lags)
    columns=[f'CASE WHEN p{k}.research_eligible THEN p{k}.snapshot_recorded_endpoint_count ELSE NULL END lag_{k}' for k in lags]
    columns += [f'p{k}.quality_reasons lag_{k}_source_reasons' for k in policy.lags]
    columns += [f'CASE WHEN w.n_{k}={k} THEN w.mean_{k} ELSE NULL END rolling_mean_{k}' for k in policy.windows]
    columns += [f'{k}-w.observed_{k} rolling_missing_hours_{k}' for k in policy.windows]
    columns += [f'w.observed_{k}-w.n_{k} rolling_masked_hours_{k}' for k in policy.windows]
    columns += [f'CASE WHEN w.n_{policy.recent_window}={policy.recent_window} THEN w.mean_{policy.recent_window} ELSE NULL END recent_average']
    reasons=[f"CASE WHEN p{k}.snapshot_recorded_endpoint_count IS NULL OR NOT p{k}.research_eligible THEN 'LAG_{k}_UNAVAILABLE' END" for k in policy.lags]
    reasons += [f"CASE WHEN w.n_{k}!={k} THEN 'ROLLING_{k}_INCOMPLETE' END" for k in policy.windows]
    ends=[f'CASE WHEN p{k}.research_eligible THEN p{k}.bucket_end_utc END' for k in policy.lags]+[f'w.last_{k}' for k in policy.windows]
    db.execute(f"""CREATE OR REPLACE TEMP TABLE features AS WITH timeline AS (
      SELECT coalesce(p.source_station_id,o.source_station_id) source_station_id,
       coalesce(p.direction,o.direction) direction,coalesce(p.bucket_start_utc,o.origin_utc) bucket,
       p.bucket_start_utc IS NOT NULL observed,
       CASE WHEN p.research_eligible THEN p.snapshot_recorded_endpoint_count END AS demand_value
      FROM panel p FULL OUTER JOIN origins o ON p.source_station_id=o.source_station_id
       AND p.direction=o.direction AND p.bucket_start_utc=o.origin_utc),
      history AS (SELECT *,{','.join(aggregates)} FROM timeline),
      values_at_origin AS (SELECT o.*,{','.join(columns)},greatest({','.join(ends)}) max_feature_bucket_end,
       list_filter([{','.join(reasons)}],x->x IS NOT NULL) feature_reasons
       FROM origins o JOIN history w ON w.source_station_id=o.source_station_id
        AND w.direction=o.direction AND w.bucket=o.origin_utc {joins})
      SELECT *,len(feature_reasons)=0 feature_eligible,
       'SOURCE_SNAPSHOT_RECORDED_IDS_V1' target_definition_version,
       'RETROSPECTIVE_HISTORICAL_OBSERVATIONS' source_availability_basis,
       'NY_WALL_PROVISIONAL_V1' timestamp_policy,
       'OWNER_APPROVED_PROVISIONAL' timezone_basis FROM values_at_origin""")
    if db.execute('SELECT count(*) FROM features WHERE max_feature_bucket_end>origin_utc').fetchone()[0]:
        raise ValueError('feature cutoff violation')

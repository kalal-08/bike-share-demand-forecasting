"""Deterministic UTC comparators and pooled metrics on declared populations."""

from src.v2.forecasting.folds import fold_sql, literal, role_sql

BASELINES=('persistence','utc_day','utc_week','recent_average')


def verify_pilot_population(db, *, minimum):
    if type(minimum) is not int or minimum<=0:
        raise ValueError('positive predeclared pilot minimum required')
    common=' AND '.join(f'{name} IS NOT NULL' for name in BASELINES)
    count=db.execute(f"""SELECT count(*) FROM (SELECT source_station_id,origin_utc FROM leads
      WHERE role='validation' GROUP BY source_station_id,origin_utc
      HAVING count(*)=48 AND count(DISTINCT(direction,lead))=48
       AND min(lead)=1 AND max(lead)=24
       AND bool_and(feature_eligible AND label IS NOT NULL AND {common}))""").fetchone()[0]
    if count<minimum:
        raise ValueError('no sufficient complete common eligible pilot origins')
    return count


def trajectory_summary(db):
    results=[]
    for name in BASELINES:
        cursor=db.execute(f"""SELECT source_station_id,direction,epoch(origin_utc) origin_epoch,
          count(DISTINCT lead) scheduled_leads,count(*) FILTER(WHERE {name} IS NOT NULL) prediction_leads,
          count(*) FILTER(WHERE {name} IS NOT NULL AND label IS NOT NULL) evaluation_leads
          FROM leads GROUP BY source_station_id,direction,origin_utc ORDER BY ALL""")
        keys=[column[0] for column in cursor.description]
        for row in cursor.fetchall():
            item=dict(zip(keys,row),baseline=name)
            item['prediction_status']='COMPLETE' if item['scheduled_leads']==item['prediction_leads']==24 else 'TRAJECTORY_INCOMPLETE'
            item['evaluation_status']='COMPLETE' if item['scheduled_leads']==item['evaluation_leads']==24 else 'TRAJECTORY_INCOMPLETE'
            results.append(item)
    return results


def create_leads(db, policy, plan):
    db.execute(f"CREATE OR REPLACE TEMP TABLE split_features AS SELECT *,{role_sql(plan)} AS role,{fold_sql(plan)} fold_id FROM features")
    if db.execute("SELECT count(*) FROM split_features WHERE role='OUTSIDE_SCOPE'").fetchone()[0]:
        raise ValueError('scheduled origins fall outside the fixed splits')
    limit=literal(plan.blocks[1].end.isoformat())+'::TIMESTAMPTZ'
    db.execute(f"""CREATE OR REPLACE TEMP TABLE leads AS WITH targets AS (
      SELECT f.source_station_id,f.direction,f.origin_utc,f.role,f.fold_id,
       f.target_definition_version,f.source_availability_basis,f.timestamp_policy,f.timezone_basis,
       f.feature_eligible,f.lag_1,f.recent_average,h lead,origin_utc+(h-1)*INTERVAL 1 HOUR target_start,
       origin_utc+h*INTERVAL 1 HOUR target_end FROM split_features f CROSS JOIN range(1,25) n(h)),
      predictions AS (SELECT t.* EXCLUDE(recent_average),t.recent_average,
       t.lag_1::DOUBLE persistence,
       CASE WHEN d.research_eligible AND d.bucket_end_utc<=t.origin_utc THEN d.snapshot_recorded_endpoint_count::DOUBLE END utc_day,
       CASE WHEN w.research_eligible AND w.bucket_end_utc<=t.origin_utc THEN w.snapshot_recorded_endpoint_count::DOUBLE END utc_week,
       d.bucket_end_utc day_source_end,w.bucket_end_utc week_source_end,
       d.quality_reasons day_source_reasons,w.quality_reasons week_source_reasons,
       y.quality_reasons target_quality_reasons,
       CASE WHEN t.role NOT IN ('train','validation') THEN 'WITHHELD_ROLE'
        WHEN t.target_end>{limit} THEN 'WITHHELD_WINDOW'
        WHEN y.bucket_start_utc IS NULL THEN 'TARGET_MISSING'
        WHEN NOT y.research_eligible THEN 'TARGET_INELIGIBLE' ELSE 'AVAILABLE' END label_status,
       CASE WHEN t.role IN ('train','validation') AND t.target_end<={limit}
        AND y.research_eligible THEN y.snapshot_recorded_endpoint_count ELSE NULL END AS label,
       hour(timezone('America/New_York',t.target_start)) target_local_hour,
       isodow(timezone('America/New_York',t.target_start)) target_local_weekday,
       epoch(timezone('America/New_York',t.target_start))-epoch(timezone('UTC',t.target_start)) target_utc_offset_seconds
      FROM targets t LEFT JOIN panel d ON d.source_station_id=t.source_station_id AND d.direction=t.direction
       AND d.bucket_start_utc=t.target_start-INTERVAL 24 HOURS
      LEFT JOIN panel w ON w.source_station_id=t.source_station_id AND w.direction=t.direction
       AND w.bucket_start_utc=t.target_start-INTERVAL 168 HOURS
      LEFT JOIN panel y ON y.source_station_id=t.source_station_id AND y.direction=t.direction
       AND y.bucket_start_utc=t.target_start AND t.role IN ('train','validation') AND t.target_end<={limit})
      SELECT *,label_status='AVAILABLE' label_eligible FROM predictions""")


def metrics(db):
    """Baseline-only comparison; Stage 4 must separately match model eligibility."""
    common=' AND '.join(f'{name} IS NOT NULL' for name in BASELINES)
    results=[]
    for name in BASELINES:
        for population,required in [('NATIVE',f'{name} IS NOT NULL'),('COMMON',common)]:
            query=f"""WITH population AS (SELECT *,label IS NOT NULL AND ({required}) selected
              FROM leads WHERE role='validation'), totals AS (
              SELECT fold_id,direction,lead,count(*) scheduled,
               count(*) FILTER(WHERE label IS NOT NULL) label_eligible,
               count(*) FILTER(WHERE {name} IS NOT NULL) prediction_eligible,
               count(*) FILTER(WHERE selected) n,
               coalesce(sum(label) FILTER(WHERE selected),0) sum_actual,
               coalesce(sum(abs({name}-label)) FILTER(WHERE selected),0) absolute_error_sum,
               coalesce(sum(pow({name}-label,2)) FILTER(WHERE selected),0) squared_error_sum
              FROM population GROUP BY GROUPING SETS ((fold_id,direction,lead),(direction,lead),(direction)))
              SELECT *,scheduled-n excluded,
               CASE WHEN n>0 THEN absolute_error_sum/n END mae,
               CASE WHEN n>0 THEN sqrt(squared_error_sum/n) END rmse,
               CASE WHEN sum_actual>0 THEN 100.0*absolute_error_sum/sum_actual END wape_percent,
               CASE WHEN n=0 THEN 'NO_ELIGIBLE_ROWS' WHEN sum_actual=0 THEN 'N/A_ZERO_DENOM' ELSE 'AVAILABLE' END wape_status
              FROM totals ORDER BY direction,lead NULLS LAST,fold_id NULLS LAST"""
            cursor=db.execute(query);keys=[column[0] for column in cursor.description]
            results.extend(dict(zip(keys,row),baseline=name,population=population) for row in cursor.fetchall())
    return results

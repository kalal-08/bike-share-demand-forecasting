"""Separate evaluation-only labels from frozen origin-time predictors."""

import re

from src.v2.forecasting.folds import literal


def build_holdout_leads(db, block, frozen):
    """Reuse frozen features; calendar values are computed once per distinct target hour."""
    db.execute('''CREATE OR REPLACE TEMP TABLE holdout_predictors AS
      WITH targets AS (SELECT f.*,h lead,origin_utc+(h-1)*INTERVAL 1 HOUR target_start,
        origin_utc+h*INTERVAL 1 HOUR target_end FROM features f CROSS JOIN range(1,25) n(h)),
      calendar AS (SELECT target_start,hour(timezone('America/New_York',target_start)) target_local_hour,
        isodow(timezone('America/New_York',target_start)) target_local_weekday,
        epoch(timezone('America/New_York',target_start))-epoch(timezone('UTC',target_start)) target_utc_offset_seconds
        FROM (SELECT DISTINCT target_start FROM targets))
      SELECT t.*,t.lag_1::DOUBLE persistence,
        CASE WHEN d.research_eligible AND d.bucket_end_utc<=t.origin_utc
          THEN d.snapshot_recorded_endpoint_count::DOUBLE END utc_day,
        CASE WHEN w.research_eligible AND w.bucket_end_utc<=t.origin_utc
          THEN w.snapshot_recorded_endpoint_count::DOUBLE END utc_week,
        c.target_local_hour,c.target_local_weekday,c.target_utc_offset_seconds
      FROM targets t JOIN calendar c USING(target_start)
      LEFT JOIN panel d ON d.source_station_id=t.source_station_id AND d.direction=t.direction
        AND d.bucket_start_utc=t.target_start-INTERVAL 24 HOURS
      LEFT JOIN panel w ON w.source_station_id=t.source_station_id AND w.direction=t.direction
        AND w.bucket_start_utc=t.target_start-INTERVAL 168 HOURS''')
    db.execute('CREATE OR REPLACE TEMP VIEW forecast_keys AS SELECT source_station_id,direction,origin_utc,lead,target_start,target_end FROM holdout_predictors')
    create_evaluation_labels(db,block,frozen)
    db.execute('''CREATE OR REPLACE TEMP TABLE holdout_leads AS SELECT p.*,y.label,y.label_status
      FROM holdout_predictors p JOIN evaluation_labels y
      USING(source_station_id,direction,origin_utc,lead,target_start,target_end)''')


def create_evaluation_labels(db, block, frozen):
    """Controller must authenticate these decision hashes before admitting panel data."""
    required=('selection','predictor') if block.role=='calibration' else ('selection','predictor','calibration','test_intent')
    if block.role not in {'calibration','test'} or any(
            not isinstance(frozen.get(k),str) or not re.fullmatch('[0-9a-f]{64}',frozen[k]) for k in required):
        raise ValueError('frozen phase-specific decisions required')
    start=literal(block.start.isoformat())+'::TIMESTAMPTZ'
    end=literal(block.end.isoformat())+'::TIMESTAMPTZ'
    if db.execute(f'SELECT count(*) FROM forecast_keys WHERE origin_utc<{start} OR origin_utc>={end}').fetchone()[0]:
        raise ValueError('origin schedule is outside its frozen holdout block')
    db.execute(f"""CREATE OR REPLACE TEMP TABLE evaluation_labels AS
      SELECT k.source_station_id,k.direction,k.origin_utc,k.lead,k.target_start,k.target_end,
        CASE WHEN k.target_end>{end} THEN 'WITHHELD_WINDOW'
          WHEN y.bucket_start_utc IS NULL THEN 'TARGET_MISSING'
          WHEN y.research_eligible IS DISTINCT FROM TRUE OR y.snapshot_recorded_endpoint_count IS NULL
            THEN 'TARGET_INELIGIBLE' ELSE 'AVAILABLE' END label_status,
        CASE WHEN k.target_end<={end} AND y.research_eligible
          THEN y.snapshot_recorded_endpoint_count ELSE NULL END AS label
      FROM forecast_keys k LEFT JOIN panel y ON y.source_station_id=k.source_station_id
        AND y.direction=k.direction AND y.bucket_start_utc=k.target_start AND k.target_end<={end}""")
    if db.execute('SELECT (SELECT count(*) FROM evaluation_labels)-(SELECT count(*) FROM forecast_keys)').fetchone()[0]:
        raise ValueError('holdout source join is not one-to-one')

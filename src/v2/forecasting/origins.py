"""Predeclare UTC origins independently of observed values or future labels."""

from src.v2.forecasting.folds import hour

TARGET='SOURCE_SNAPSHOT_RECORDED_IDS_V1'


def validate_panel(db):
    """Diagnostics and unsupported original counts are never forecast targets."""
    invalid=db.execute("""SELECT count(*) FROM panel WHERE source_station_id IS NULL OR source_station_id=''
      OR direction NOT IN ('departures','arrivals') OR direction IS NULL
      OR bucket_start_utc IS NULL OR bucket_start_utc!=date_trunc('hour',bucket_start_utc)
      OR bucket_end_utc IS DISTINCT FROM bucket_start_utc+INTERVAL 1 HOUR
      OR target_definition_version IS DISTINCT FROM ? OR research_eligible IS NULL
      OR (research_eligible AND (snapshot_recorded_endpoint_count IS NULL OR snapshot_recorded_endpoint_count<0
          OR snapshot_recorded_endpoint_count!=floor(snapshot_recorded_endpoint_count)))
      OR (NOT research_eligible AND snapshot_recorded_endpoint_count IS NOT NULL)""",[TARGET]).fetchone()[0]
    duplicate=db.execute('SELECT count(*)-count(DISTINCT(source_station_id,direction,bucket_start_utc)) FROM panel').fetchone()[0]
    if invalid or duplicate:
        raise ValueError('invalid research panel values or duplicate keys')


def origin_population(stations, start, end, *, max_origins, step_hours=1):
    hour(start);hour(end)
    if (not stations or any(not isinstance(s,str) or not s for s in stations)
            or len(stations)!=len(set(stations))):
        raise ValueError('missing or duplicate source IDs')
    if (start>=end or type(step_hours) is not int or step_hours<=0
            or type(max_origins) is not int or max_origins<=0):
        raise ValueError('invalid origin schedule or budget')
    hours=int((end-start).total_seconds()//3600)
    count=len(stations)*2*((hours+step_hours-1)//step_hours)
    if count>max_origins:
        raise ValueError('origin budget exceeded before allocation')
    return count


def create_origins(db, stations, start, end, *, max_origins, step_hours=1):
    count=origin_population(stations,start,end,max_origins=max_origins,step_hours=step_hours)
    db.execute('CREATE OR REPLACE TEMP TABLE origin_ids(source_station_id VARCHAR)')
    db.executemany('INSERT INTO origin_ids VALUES(?)',[(s,) for s in stations])
    db.execute(f"""CREATE OR REPLACE TEMP TABLE origins AS SELECT source_station_id,direction,origin_utc
      FROM origin_ids CROSS JOIN (VALUES ('departures'),('arrivals')) d(direction)
      CROSS JOIN range(?::TIMESTAMPTZ,?::TIMESTAMPTZ,INTERVAL '{step_hours} hours') h(origin_utc)""",[start,end])
    return count

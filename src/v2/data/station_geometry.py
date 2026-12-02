"""Derive month-scoped source-reported points for the local Explore map."""
from datetime import datetime, timezone

from scripts.stage2_native_benchmark import outcomes, project

MIN_OCCURRENCES = 3
MIN_DATES = 2
MAX_RADIUS_METRES = 75


def coordinate_endpoints():
    """Classify a bounded raw batch using the accepted Stage 2 exception map."""
    decided = f"""SELECT p.*, CASE
        WHEN p.ride IS NULL THEN 'MISSING_RIDE_ID'
        WHEN i.conflict THEN 'CONFLICTING_RIDE_ID'
        WHEN i.ride IS NOT NULL AND p.record_index<>i.first_row THEN 'EXACT_DUPLICATE'
        ELSE p.row_status END AS row_outcome
        FROM ({project('raw')}) p LEFT JOIN exceptional_identity i USING(ride)"""
    return f"""WITH decisions AS ({decided}), paired AS (
        SELECT e.station,e.instant,e.record_index,e.direction,e.outcome,
          CASE WHEN e.direction='departures' THEN r.start_lat ELSE r.end_lat END AS latitude,
          CASE WHEN e.direction='departures' THEN r.start_lng ELSE r.end_lng END AS longitude
        FROM ({outcomes('decisions')}) e
        JOIN raw r USING(record_index)
      )
      SELECT *, CASE
        WHEN outcome<>'COUNTED' THEN outcome
        WHEN latitude IS NULL OR longitude IS NULL THEN 'MISSING_COORDINATE_PAIR'
        WHEN NOT isfinite(latitude) OR NOT isfinite(longitude)
             OR abs(latitude)>90 OR abs(longitude)>180 THEN 'INVALID_COORDINATE_PAIR'
        ELSE 'QUALIFYING' END AS geometry_status
      FROM paired"""


def _distance(lat1, lng1, lat2, lng2):
    return f"""12742017.6 * asin(sqrt(least(1.0,
        pow(sin(radians({lat2}-{lat1})/2),2) +
        cos(radians({lat1}))*cos(radians({lat2}))*pow(sin(radians({lng2}-{lng1})/2),2))))"""


def month_locations(*, bounded=False):
    """Summarize qualifying observations from a bounded UTC month or shard."""
    center_distance = _distance("latitude", "longitude", "median_lat", "median_lng")
    selected_distance = _distance("p.latitude", "p.longitude", "r.point.latitude", "r.point.longitude")
    window = "AND instant >= ? AND instant < ?" if bounded else ""
    return f"""WITH points AS (
        SELECT station,date_trunc('month',instant)::DATE AS event_month,
            instant,record_index,direction,latitude,longitude
        FROM coordinate_observations WHERE geometry_status='QUALIFYING' {window}
      ), support AS (
        SELECT station,event_month,count(*) AS observations,
            count(DISTINCT record_index) AS occurrences,count(DISTINCT instant::DATE) AS days,
            median(latitude) AS median_lat,median(longitude) AS median_lng
        FROM points GROUP BY station,event_month
      ), representatives AS (
        SELECT station,event_month,arg_min(
            struct_pack(latitude:=latitude,longitude:=longitude,record_index:=record_index,
                        direction:=direction,instant:=instant),
            struct_pack(distance:={center_distance},record_index:=record_index,direction:=direction)
          ) AS point
        FROM points JOIN support USING(station,event_month)
        GROUP BY station,event_month
      ), spread AS (
        SELECT r.station,r.event_month,max({selected_distance}) AS radius_metres
        FROM representatives r JOIN points p USING(station,event_month)
        GROUP BY r.station,r.event_month
      )
      SELECT station,event_month,observations,occurrences,days,radius_metres,
        CASE WHEN occurrences<{MIN_OCCURRENCES} OR days<{MIN_DATES} THEN 'INSUFFICIENT_SUPPORT'
             WHEN radius_metres>{MAX_RADIUS_METRES} THEN 'AMBIGUOUS'
             ELSE 'SOURCE_REPORTED_LOCAL_PREVIEW' END AS status,
        CASE WHEN occurrences>={MIN_OCCURRENCES} AND days>={MIN_DATES}
                  AND radius_metres<={MAX_RADIUS_METRES} THEN point END AS point
      FROM support JOIN representatives USING(station,event_month)
                   JOIN spread USING(station,event_month)
      ORDER BY station,event_month"""


def merge_location_shard(db, paths, month):
    """Reduce one UTC event month across all contributing source shards."""
    if not paths:
        return []
    start = datetime(month.year, month.month, 1, tzinfo=timezone.utc)
    end = datetime(month.year + (month.month == 12), month.month % 12 + 1, 1, tzinfo=timezone.utc)
    db.read_parquet([str(path) for path in paths]).create_view("coordinate_observations", replace=False)
    try:
        return db.execute(month_locations(bounded=True), [start, end]).to_arrow_table().to_pylist()
    finally:
        db.execute("DROP VIEW coordinate_observations")


def browser_location_month(station_ids, month, locations, without_pair):
    """Project one event month into a sparse public-facing shape for local review."""
    from collections import Counter

    entries = {}
    mapped = "SOURCE_REPORTED_LOCAL_PREVIEW"
    for location in locations:
        station = location["station"]
        if location["event_month"] != month:
            raise ValueError("location belongs to a different UTC event month")
        if station in entries:
            raise ValueError("duplicate station in UTC event month")
        if station not in station_ids:
            raise ValueError("location station absent from the accepted catalog")
        entry = {key: location[key] for key in ("status", "observations", "occurrences", "days", "radius_metres")}
        point = location["point"]
        if entry["status"] == mapped and point is not None:
            entry["point"] = [point["latitude"], point["longitude"]]
        elif entry["status"] not in {"AMBIGUOUS", "INSUFFICIENT_SUPPORT"} or point is not None:
            raise ValueError("location status and representative point disagree")
        entries[station] = entry

    if not without_pair <= station_ids:
        raise ValueError("unpaired station absent from the accepted catalog")
    for station in without_pair - entries.keys():
        entries[station] = {"status": "NO_USABLE_PAIR"}
    coverage = Counter(entry["status"] for entry in entries.values())
    coverage["NO_OBSERVATION"] = len(station_ids) - len(entries)
    return dict(month=month.strftime("%Y-%m"), default_status="NO_OBSERVATION",
                coverage=dict(sorted(coverage.items())), stations=dict(sorted(entries.items())))

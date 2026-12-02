"""Independent endpoint candidates, with production identity deliberately unresolved."""

import hashlib
import json
import math
from datetime import datetime

from scripts.stage0_followup import POLICY_BASIS, TIMESTAMP_POLICY, timestamp_endpoint
from src.v2.contracts.trip import CanonicalTrip


def canonicalize(row, month, archive_hash, member, member_hash, ordinal):
    raw_json = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    endpoints, reasons = [], []
    for side, time_field in (("start", "started_at"), ("end", "ended_at")):
        timestamp = timestamp_endpoint(row.get(time_field, ""), TIMESTAMP_POLICY)
        instant = datetime.fromisoformat(timestamp["utc"]) if timestamp["utc"] else None
        station = row.get(f"{side}_station_id")
        identity = ("MISSING_STATION_ID" if station is None or isinstance(station, str) and not station.strip()
                    else "INVALID_STATION_ID" if not isinstance(station, str) or any(ord(c) < 32 for c in station)
                    else "HISTORICAL_VALIDITY_UNVERIFIED")
        coords = []
        for field, bound in (("lat", 90), ("lng", 180)):
            try:
                number = float(row.get(f"{side}_{field}", ""))
                coords.append(number if math.isfinite(number) and abs(number) <= bound else None)
            except (TypeError, ValueError):
                coords.append(None)
        if None in coords:
            reasons.append(f"BAD_{side.upper()}_COORDINATES")
        if identity != "HISTORICAL_VALIDITY_UNVERIFIED":
            reasons.append(f"{side.upper()}_{identity}")
        if instant is None:
            reasons.append(f"{side.upper()}_{timestamp['status']}")
        endpoints.append((timestamp, instant, station if isinstance(station, str) and station.strip() else None, identity, coords))
    start, end = endpoints
    duration = (end[1] - start[1]).total_seconds() if start[1] and end[1] else None
    invalid_duration = duration is not None and duration <= 0
    if invalid_duration:
        reasons.append("INVALID_DURATION")
    row_status = "QUARANTINED" if invalid_duration or start[1] is None or end[1] is None else "CANONICAL"
    ride_id = row.get("ride_id")
    ride_key = ride_id if isinstance(ride_id, str) and ride_id.strip() else None
    # Identity remains a separate gate: these booleans describe raw-ID/time candidates only.
    candidates = [e[1] is not None and e[3] == "HISTORICAL_VALIDITY_UNVERIFIED" and not invalid_duration for e in endpoints]
    return CanonicalTrip(
        month, archive_hash, archive_hash, member, member_hash, ordinal,
        ride_id, ride_key, hashlib.sha256(raw_json.encode()).hexdigest(), raw_json,
        row.get("started_at", ""), row.get("ended_at", ""), start[1], end[1],
        [datetime.fromisoformat(x) for x in start[0]["candidates_utc"]],
        [datetime.fromisoformat(x) for x in end[0]["candidates_utc"]],
        start[0]["status"], end[0]["status"], start[2], end[2], None, None,
        start[3], end[3], *start[4], *end[4], duration, *candidates, None, None,
        False, row_status, reasons, TIMESTAMP_POLICY, POLICY_BASIS, False)

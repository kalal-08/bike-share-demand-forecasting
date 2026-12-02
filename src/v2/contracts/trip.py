"""Canonical structure is not proof of historical station or forecasting eligibility."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class RowStatus(str, Enum):
    CANONICAL = "CANONICAL"
    QUARANTINED = "QUARANTINED"
    MISSING_RIDE_ID = "MISSING_RIDE_ID"
    CONFLICTING_RIDE_ID = "CONFLICTING_RIDE_ID"
    EXACT_DUPLICATE = "EXACT_DUPLICATE"


@dataclass
class CanonicalTrip:
    source_month: str
    source_manifest_id: str
    source_zip_sha256: str
    source_member: str
    source_member_sha256: str
    source_row_number: int
    ride_id_raw: str | None
    ride_id_dedup_key: str | None
    content_sha256: str
    raw_record_json: str
    started_at_raw: str
    ended_at_raw: str
    started_at_utc: datetime | None
    ended_at_utc: datetime | None
    start_candidates_utc: list[datetime]
    end_candidates_utc: list[datetime]
    start_time_status: str
    end_time_status: str
    start_station_raw: str | None
    end_station_raw: str | None
    start_station_version: str | None
    end_station_version: str | None
    start_identity_status: str
    end_identity_status: str
    start_lat: float | None
    start_lng: float | None
    end_lat: float | None
    end_lng: float | None
    duration_seconds: float | None
    departure_candidate: bool
    arrival_candidate: bool
    production_departure_eligible: bool | None
    production_arrival_eligible: bool | None
    replay_eligible: bool
    row_status: str
    reason_codes: list[str]
    source_time_policy_version: str
    policy_basis: str
    provider_timezone_verified: bool


def arrow_schema():
    import pyarrow as pa

    times = {"started_at_utc", "ended_at_utc"}
    candidates = {"start_candidates_utc", "end_candidates_utc"}
    booleans = {"departure_candidate", "arrival_candidate", "production_departure_eligible",
                "production_arrival_eligible", "replay_eligible", "provider_timezone_verified"}
    numeric = {"start_lat", "start_lng", "end_lat", "end_lng", "duration_seconds"}
    definitions = []
    for name in CanonicalTrip.__dataclass_fields__:
        kind = (pa.timestamp("us", tz="UTC") if name in times else
                pa.list_(pa.timestamp("us", tz="UTC")) if name in candidates else
                pa.bool_() if name in booleans else pa.float64() if name in numeric else
                pa.int64() if name == "source_row_number" else
                pa.list_(pa.string()) if name == "reason_codes" else pa.string())
        definitions.append(pa.field(name, kind))
    return pa.schema(definitions)

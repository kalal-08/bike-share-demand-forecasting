"""Resolve explicitly evidenced station versions without inferring identity."""

from dataclasses import dataclass
from datetime import datetime, timedelta
import re


def utc_instant(value):
    if not isinstance(value, datetime) or value.utcoffset() != timedelta(0):
        raise ValueError('an aware UTC instant is required')
    return value


@dataclass(frozen=True)
class StationVersion:
    station_version: str
    canonical_station_id: str
    raw_ids: tuple[str, ...]
    valid_from_utc: datetime
    valid_to_utc: datetime
    evidence_hash: str
    evidence_available_at_utc: datetime | None = None
    station_service_state: str = 'STATION_SERVICE_UNKNOWN'

    def __post_init__(self):
        utc_instant(self.valid_from_utc)
        utc_instant(self.valid_to_utc)
        if self.evidence_available_at_utc is not None:
            utc_instant(self.evidence_available_at_utc)
        if (self.valid_from_utc >= self.valid_to_utc or not self.station_version
                or not self.canonical_station_id or not self.raw_ids
                or any(not isinstance(s, str) or not s.strip() for s in self.raw_ids)
                or len(set(self.raw_ids)) != len(self.raw_ids)
                or not re.fullmatch('[0-9a-f]{64}', self.evidence_hash)):
            raise ValueError('invalid station version or evidence descriptor')
        if self.station_service_state not in {'STATION_SERVICE_UNKNOWN', 'VERIFIED_OUT_OF_SERVICE'}:
            raise ValueError('unsupported evidenced service state')


def resolve_identity(versions, raw_id, instant):
    """Use [valid_from, valid_to); gaps and overlaps never become guessed mappings."""
    utc_instant(instant)
    if raw_id is None or isinstance(raw_id, str) and not raw_id.strip():
        return 'MISSING_STATION_ID', ()
    if not isinstance(raw_id, str) or any(ord(c) < 32 for c in raw_id):
        return 'INVALID_STATION_ID', ()
    matches = tuple(v for v in versions if raw_id in v.raw_ids
        and v.valid_from_utc <= instant < v.valid_to_utc)
    return ('HISTORICALLY_VALID' if len(matches) == 1 else
            'CONFLICTING_MAPPING' if matches else 'HISTORICAL_VALIDITY_UNRESOLVED'), matches

"""Bounded endpoint aggregation with separate quality and production eligibility."""

from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
import hashlib
import json
import re

from src.v2.data.station_history import resolve_identity, utc_instant

TARGET = 'KNOWN_ID_RECORDED_ENDPOINTS_V1'
DIRECTIONS = ('departures', 'arrivals')
HOUR = timedelta(hours=1)


def contract_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
        default=lambda x: x.isoformat() if isinstance(x, datetime) else asdict(x),
        separators=(',', ':')).encode()).hexdigest()


@dataclass(frozen=True)
class Coverage:
    direction: str
    start_utc: datetime
    end_utc: datetime
    state: str
    evidence_hash: str | None = None

    def __post_init__(self):
        utc_instant(self.start_utc)
        utc_instant(self.end_utc)
        if (self.direction not in DIRECTIONS or self.start_utc >= self.end_utc
                or self.state not in {'COMPLETE','PARTIAL_SOURCE','SOURCE_MISSING','NOT_VERIFIED'}
                or self.state == 'COMPLETE' and not re.fullmatch('[0-9a-f]{64}', self.evidence_hash or '')):
            raise ValueError('invalid coverage evidence')


def coverage_state(coverage, direction, start):
    spans = sorted((c for c in coverage if c.direction == direction
        and c.start_utc < start + HOUR and start < c.end_utc), key=lambda c: c.start_utc)
    if not spans:
        return 'NOT_VERIFIED'
    uncertain = [c.state for c in spans if c.state != 'COMPLETE']
    if uncertain:
        return 'SOURCE_MISSING' if set(uncertain) == {'SOURCE_MISSING'} else 'PARTIAL_SOURCE'
    cursor = start
    for span in spans:
        if span.start_utc > cursor:
            return 'PARTIAL_SOURCE'
        cursor = max(cursor, span.end_utc)
    return 'COMPLETE' if cursor >= start + HOUR else 'PARTIAL_SOURCE'


def aggregate_station_hours(endpoints, *, versions, coverage, cohort, start, end,
                            source_collection_hash, ledger_sink, max_endpoints, max_cells,
                            check=lambda: None):
    """Consume ordered endpoint occurrences; never open authentic data implicitly.

    The caller supplies evidenced identity/coverage and a provenance ledger sink.
    Unsupported partial-hour and quarantine rules stay diagnostic, not targets.
    """
    utc_instant(start)
    utc_instant(end)
    if (start >= end or start.minute or start.second or start.microsecond
            or end.minute or end.second or end.microsecond
            or type(max_endpoints) is not int or max_endpoints < 0
            or type(max_cells) is not int or max_cells <= 0
            or not re.fullmatch('[0-9a-f]{64}', source_collection_hash)):
        raise ValueError('invalid aggregation window, limits or collection reference')
    versions, coverage, cohort = tuple(versions), tuple(coverage), frozenset(cohort)
    names = [v.station_version for v in versions]
    if len(names) != len(set(names)) or not cohort <= set(names):
        raise ValueError('duplicate or unknown cohort station version')
    hours = int((end - start) / HOUR)
    if hours * len(cohort) * 2 > max_cells:
        raise ValueError('station-hour cell reservation exceeded')
    cells = {}
    for v in versions:
        if v.station_version not in cohort:
            continue
        for i in range(hours):
            bucket = start + i * HOUR
            if v.valid_from_utc < bucket + HOUR and bucket < v.valid_to_utc:
                # Conflicting evidence makes zero attribution uncertain even when no trip exposes it.
                overlap = any(other.station_version != v.station_version
                    and set(v.raw_ids).intersection(other.raw_ids)
                    and max(bucket,v.valid_from_utc,other.valid_from_utc)
                        < min(bucket+HOUR,v.valid_to_utc,other.valid_to_utc) for other in versions)
                for direction in DIRECTIONS:
                    cells[v.station_version, direction, bucket] = [0, {'CONFLICTING_MAPPING'} if overlap else set()]
    pending, counts, denominators, previous = set(), Counter(), Counter(), None

    def mask(raw, instants, reason):
        candidates = [v for v in versions if isinstance(raw, str) and raw in v.raw_ids
            and v.station_version in cohort]
        buckets = {t.replace(minute=0, second=0, microsecond=0) for t in instants}
        for key, (_, reasons) in cells.items():
            if key[1] == direction and any(v.station_version == key[0] for v in candidates):
                if not buckets or key[2] in buckets:
                    reasons.add(reason)

    for number, event in enumerate(endpoints, 1):
        check()
        if number > max_endpoints:
            raise ValueError('endpoint reservation exceeded')
        direction = event['direction']
        if direction not in DIRECTIONS or type(event['record_index']) is not int or event['record_index'] <= 0:
            raise ValueError('invalid endpoint direction/provenance')
        for key in ('source_manifest_id','source_member','source_row_number'):
            if not event.get(key):
                raise ValueError('missing endpoint provenance')
        order = (event['record_index'], DIRECTIONS.index(direction))
        if previous is not None and order <= previous:
            raise ValueError('endpoint occurrence order repeated or reversed')
        previous = order
        denominators[direction] += 1
        raw, instant = event['raw_station_id'], event['instant_utc']
        times = tuple(utc_instant(t) for t in event.get('candidates_utc', ()))
        if instant is not None:
            utc_instant(instant)
            resolution, mapped = resolve_identity(versions, raw, instant)
        else:
            resolution, mapped = resolve_identity((), raw, start)
            if resolution == 'HISTORICAL_VALIDITY_UNRESOLVED':
                resolution = 'TIME_UNRESOLVED'
        outcome = event['row_outcome']
        if outcome == 'EXACT_DUPLICATE':
            pass
        elif outcome == 'CONFLICTING_RIDE_ID':
            mask(raw, (instant,) if instant else times, outcome)
        elif outcome != 'CANONICAL':
            pending.add('QUARANTINED_ENDPOINT_RULE')
            outcome = 'ROW_POLICY_UNRESOLVED'
            mask(raw, (instant,) if instant else times, outcome)
        elif instant is None:
            outcome = 'TEMPORAL_UNCERTAINTY'
            mask(raw, times, outcome)
        elif not start <= instant < end:
            outcome = 'OUTSIDE_WINDOW'
        elif resolution != 'HISTORICALLY_VALID':
            outcome = resolution
            if resolution == 'CONFLICTING_MAPPING':
                mask(raw, (instant,), outcome)
        elif mapped[0].station_version not in cohort:
            outcome = 'VALID_OUT_OF_COHORT'
        else:
            outcome = 'COUNTED'
            cells[mapped[0].station_version, direction,
                  instant.replace(minute=0, second=0, microsecond=0)][0] += 1
        bucket = instant.replace(minute=0, second=0, microsecond=0) if instant else None
        counts[direction, outcome, bucket] += 1
        ledger_sink(dict(event, outcome=outcome, identity_resolution=resolution,
            unknown_time=instant is None, time_bucket_utc=bucket,
            denominator_scope='ALL_INPUT_ENDPOINT_OCCURRENCES', replay_eligible=False))
    rows = []
    mapping_hash, coverage_hash = contract_hash(versions), contract_hash(coverage)
    for (name, direction, bucket), (count, reasons) in sorted(cells.items()):
        v = next(v for v in versions if v.station_version == name)
        full_identity = v.valid_from_utc <= bucket and bucket + HOUR <= v.valid_to_utc
        if not full_identity:
            pending.add('PARTIAL_HOUR_IDENTITY_RULE')
            reasons.add('PARTIAL_HOUR_IDENTITY_RULE_UNAPPROVED')
        source = coverage_state(coverage, direction, bucket)
        eligible = source == 'COMPLETE' and not reasons
        rows.append(dict(station_version=name, canonical_station_id=v.canonical_station_id,
            direction=direction, bucket_start_utc=bucket, bucket_end_utc=bucket + HOUR,
            completed_trip_count=count if eligible else None, diagnostic_known_count=count,
            target_definition_version=TARGET, observation_state=(
                'OBSERVED_COUNT' if count else 'ZERO_COMPLETED_RIDES_WITH_COMPLETE_SOURCE') if eligible
                else 'SOURCE_MISSING' if source == 'SOURCE_MISSING' else 'PARTIAL_SOURCE',
            source_completeness=source, station_service_state=v.station_service_state,
            source_manifest_id=source_collection_hash, mapping_hash=mapping_hash,
            coverage_hash=coverage_hash, quality_reasons=sorted(reasons), production_eligible=eligible))
    return dict(rows=rows, denominators=dict(denominators), quality_counts=[
        dict(direction=d, outcome=o, time_bucket_utc=b, count=n,
             denominator_scope='ALL_INPUT_ENDPOINT_OCCURRENCES')
        for (d,o,b),n in counts.items()], pending_decisions=sorted(pending),
        mapping_hash=mapping_hash, coverage_hash=coverage_hash, source_collection_hash=source_collection_hash)

# Stage 3 fixed-origin human review

Status: AWAITING_OWNER_REVIEW. Automated checks do not substitute for this review.

Target: SOURCE_SNAPSHOT_RECORDED_IDS_V1. All values are retrospective snapshot-recorded activity, not verified physical demand.

## Origin history

| Origin UTC | Direction | Lag 1 | Lag 24 | Lag 168 | Mean 24 | Mean 168 | Latest consumed bucket end | Eligible |
|---|---|---:|---:|---:|---:|---:|---|---|
| 2026-02-15 05:00:00+00:00 | arrivals | 0 | 1 | 0 | 4.083333333333333 | 4.178571428571429 | 2026-02-15 05:00:00+00:00 | True |
| 2026-02-16 05:00:00+00:00 | arrivals | 0 | 1 | 0 | 3.7083333333333335 | 4.5476190476190474 | 2026-02-16 05:00:00+00:00 | True |
| 2026-02-15 05:00:00+00:00 | departures | 4 | 0 | 0 | 4.208333333333333 | 4.196428571428571 | 2026-02-15 05:00:00+00:00 | True |
| 2026-02-16 05:00:00+00:00 | departures | 0 | 2 | 0 | 3.25 | 4.476190476190476 | 2026-02-16 05:00:00+00:00 | True |

Lag k reads [O-k hours,O-(k-1) hours). Rolling means use the strict preceding 24/168 physical UTC buckets. Every consumed bucket ends at or before O.

## Lead endpoints and baseline values

| Origin | Direction | Lead | Target start | Target end | Persistence | UTC day | UTC week | Recent mean | Actual | Label state |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---|
| 2026-02-15 05:00:00+00:00 | arrivals | 24 | 2026-02-16 04:00:00+00:00 | 2026-02-16 05:00:00+00:00 | 0.0 | 0.0 | 0.0 | 4.083333333333333 | 0 | AVAILABLE |
| 2026-02-15 05:00:00+00:00 | arrivals | 1 | 2026-02-15 05:00:00+00:00 | 2026-02-15 06:00:00+00:00 | 0.0 | 1.0 | 0.0 | 4.083333333333333 | 1 | AVAILABLE |
| 2026-02-16 05:00:00+00:00 | arrivals | 24 | 2026-02-17 04:00:00+00:00 | 2026-02-17 05:00:00+00:00 | 0.0 | 0.0 | 0.0 | 3.7083333333333335 | 0 | AVAILABLE |
| 2026-02-16 05:00:00+00:00 | arrivals | 1 | 2026-02-16 05:00:00+00:00 | 2026-02-16 06:00:00+00:00 | 0.0 | 1.0 | 0.0 | 3.7083333333333335 | 0 | AVAILABLE |
| 2026-02-15 05:00:00+00:00 | departures | 24 | 2026-02-16 04:00:00+00:00 | 2026-02-16 05:00:00+00:00 | 4.0 | 4.0 | 1.0 | 4.208333333333333 | 0 | AVAILABLE |
| 2026-02-15 05:00:00+00:00 | departures | 1 | 2026-02-15 05:00:00+00:00 | 2026-02-15 06:00:00+00:00 | 4.0 | 0.0 | 0.0 | 4.208333333333333 | 2 | AVAILABLE |
| 2026-02-16 05:00:00+00:00 | departures | 24 | 2026-02-17 04:00:00+00:00 | 2026-02-17 05:00:00+00:00 | 0.0 | 0.0 | 1.0 | 3.25 | 2 | AVAILABLE |
| 2026-02-16 05:00:00+00:00 | departures | 1 | 2026-02-16 05:00:00+00:00 | 2026-02-16 06:00:00+00:00 | 0.0 | 2.0 | 0.0 | 3.25 | 0 | AVAILABLE |

All leads of each origin remain in validation_february. The model-fit cutoff is 2026-02-01T05:00Z; these validation labels do not enter that fit. UTC-day/week sources are target_start minus 24/168 hours; their bucket ends cannot exceed O.

Review both directions, history cutoffs, lead endpoints, independent availability and baseline values. Full 24-lead records remain in the authenticated pilot Parquet referenced by pilot_report.json. Full Stage 3 acceptance remains pending.

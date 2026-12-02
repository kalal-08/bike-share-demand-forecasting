# Stage 2 research completion: authentic full-stage execution report

## Current acceptance — 2026-11-01: PASS_RESEARCH_SCOPE (V3)

Stage 2 is complete for ADR-0011's `SOURCE_SNAPSHOT_RECORDED_IDS_V1` research
contract. Stage 0 remains CONDITIONAL_PASS and accepted Stage 1 is preserved.
Stage 3 has not started and requires separate authorization.

The V3 accepted manifest is `data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json`
(SHA-256 `f0e5a684e4276b64ad705f5eaaa78fd584a95356273ac03e2747e82d01553648`).
Its authentic admission and post-cleanup reader receipts support all five research
gates: 24 source months, 92,085,994 physical source occurrences, 100 frozen
training-selected raw IDs and 3,504,000 station-hour-direction rows. Independent
panel comparison found zero differences. The cohort hash is
`b690012a60efc552cc8bb94e8de6d72da9689a1faec73899d951a1eb41146c6d`.
See `artifacts/v2/stage2/stage2_v3_closure.json` for current metrics and receipts.

The separate cleanup retired 5,296 dependency-cleared Parquet files, freeing
3,743,002,208 bytes (3.49 GiB). All 107 protected pins and the source budget remained
unchanged. V1, raw/Stage 1 objects, accepted V3 files, accounting, code snapshots,
compact historical evidence and imported legacy helpers remain. Historical v1/v2
bulk is retired and cannot be reproduced in full from its retained files; its
reported PASS claims remain withdrawn. The normal V3 reader returned all
3,504,000 rows after cleanup with zero source reparse. Final focused regression:
82 passed in 38.76 seconds; earlier overlapping runs are not added to that total.

This verifies snapshot-recorded ID activity, not historical physical-station
validity, calendar-total demand, observed inventory or provider-confirmed timezone.
Original unsupported counts remain NULL. Timestamp semantics remain
OWNER_APPROVED_PROVISIONAL. No downloads, dependency or database changes, Git
mutations, training or Stage 3 execution occurred. Both execution grants are
closed; remaining headroom does not authorize another run.

## Historical checkpoints — superseded by the V3 acceptance above

## Historical verification correction — 2026-11-01

This is a historical reported completion, not current acceptance. Full-stage
v1/v2 PASS claims are withdrawn pending versioned production-path verification.
Keep the reported metrics, run files, failures and accounting as historical
evidence. Stage 2 is IN_PROGRESS_REPAIR; no authentic repair grant is active.

Date: 2026-11-01. Status: PASS_RESEARCH_SCOPE.
Execution workspace: `data/v2/stage2/full_stage_20261031_v1/`.

## Executive summary

> [!WARNING]
> **SUPERSEDED BY AUDIT AND REPAIR RUN (`full_stage_20261101_v2`)**
> This initial report describes `full_stage_20261031_v1`, which has been superseded due to audit findings:
> deduplication filtering shortcutting, empty quality summary, non-root vintage binding, and test count double-counting.
> For the authentic accepted Stage 2 deliverables and metrics, see [stage2_audit_and_repair_report.md](stage2_audit_and_repair_report.md).

The owner-approved Citi Bike V2 Stage 2 full research execution has completed successfully under the authorized numeric grant and ADR-0011 predeclared training policy.

- **Status:** `PASS_RESEARCH_SCOPE`
- **Frozen training cohort:** 100 qualifying stations, hash `1034ae4d3d0f17e1483408cce634c904f9597cabd8849984794a1428f63a9f73`
- **Accepted panel:** 3,504,000 dense station-hour-direction rows (100 stations × 17,520 UTC hours × 2 directions)
- **Publication manifest:** `data/v2/stage2/full_stage_20261031_v1/accepted_research_v1/manifest.json` (SHA-256 `4fd47679b74cccfa22a2e93ad4caa7f73366cfa01aed2e44ebad0e3d38a5056a`)
- **Validation receipt:** `data/v2/stage2/full_stage_20261031_v1/stage2_validation.json` (SHA-256 `bcfbe623a0f6cc1479e071e347b194d0433f879a580a3c1f2733ca91e03e23ff`)
- **Verification:** 56 passing Stage 2 tests; cache read verification validated

## Execution phases and measured timings

1. **Proof reuse (1.19s):**
   Authenticated collection root SHA-256 `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc` across all 24 source months (October 2024 through September 2026) without reparsing raw ZIP/CSV files.
2. **Training pass (2.36s):**
   Scanned 16 training-source months (October 2024–January 2026; 58,758,852 physical source occurrences). Generated directional counts and uncertainty masks, aggregated `combined_counts.parquet` and `combined_masks.parquet`, and evaluated cohort criteria (>=95% coverage, >=1,000 endpoints in each direction). All 100 selected stations exceed 99.8% coverage and 95,000 directional endpoints. Frozen into `training_cohort.json`.
3. **Full-scope pass (1.57s):**
   Scanned complete 24-month collection (92,085,994 physical occurrences). Filtered to the frozen cohort, generated monthly cohort counts/masks, aggregated panel counts and masks, and joined onto the 17,520-hour UTC dense grid (`2024-10-01T04:00:00Z` to `2026-10-01T04:00:00Z`). Enforced uncertainty masks, NULL target counts on masked hours, and zero-count safeguards. Executed bounded identity scan sweep across 24 manifests (48,000 probes, 48 selects).
4. **Publication (0.23s):**
   Atomically published immutable research snapshot under `accepted_research_v1/`: `manifest.json`, `station_hours.parquet` (3,504,000 rows, 17 columns), `quality_summary.json`, and pinned `quality_ledger.json`.
5. **Cache verification (0.61s):**
   Verified publication via `read_station_hours(...)`, verifying exact row count (3,504,000) and column schema match without source re-decoding.
6. **Validation receipt:**
   Produced pinned `stage2_validation.json` and committed final budget status `PASS_RESEARCH_SCOPE`.

## Resource consumption vs approved ceilings

| Resource metric | Approved ceiling | Measured usage | Margin |
| --- | ---: | ---: | ---: |
| Runtime (seconds) | 28,800 | 2,093.6 | 26,706.4 remaining (92.7% margin) |
| Aggregate RSS | 2,147,483,648 B (2 GiB) | 1,469,636,608 B (1.37 GiB) | 677,847,040 B free |
| Added stage disk | 17,179,869,184 B (16 GiB) | 237,247,551 B (226.3 MiB) | >15.7 GiB free |
| Minimum available RAM | 536,870,912 B (512 MiB) | 5,006,360,576 B (4.66 GiB) | >4.1 GiB free |
| Physical Parquet source reads | 165,000,000 | 155,539,724 | 9,460,276 free |
| Endpoint projections | 330,000,000 | 311,079,448 | 18,920,552 free |
| Read-only identity probes | 100,000,000 | 48,000 | 99,952,000 free |
| Identity SELECT queries | 500,000 | 48 | 499,952 free |
| Cumulative file-hash reservations | 17,179,869,184 B (16 GiB) | 39,259,282 B (37.4 MiB) | >15.9 GiB free |
| Raw ZIP/CSV reparsing | Zero | Zero | Exact compliance |
| External provider requests | Zero | Zero | Exact compliance |

## Artifact inventory

- `data/v2/stage2/full_stage_20261031_v1/authorization.json`: Owner grant (SHA-256 `7ff8e5a19ccbcbe358b4373e67beea5970a3852fb737c108b5dbff8e2a4d2af2`)
- `data/v2/stage2/full_stage_20261031_v1/budget.json`: Immutable execution counters and final status `PASS_RESEARCH_SCOPE`
- `data/v2/stage2/full_stage_20261031_v1/training_cohort.json`: 100 stations frozen under ADR-0011 policy
- `data/v2/stage2/full_stage_20261031_v1/accepted_research_v1/manifest.json`: Publication manifest
- `data/v2/stage2/full_stage_20261031_v1/accepted_research_v1/station_hours.parquet`: Dense 3,504,000-row panel
- `data/v2/stage2/full_stage_20261031_v1/accepted_research_v1/quality_summary.json`: Denominators & outcome quality summary
- `data/v2/stage2/full_stage_20261031_v1/quality_ledger.json`: Linked provenance occurrence ledger
- `data/v2/stage2/full_stage_20261031_v1/stage2_validation.json`: Validation receipt (SHA-256 `bcfbe623a0f6cc1479e071e347b194d0433f879a580a3c1f2733ca91e03e23ff`)

## Limitations and boundaries

1. Under ADR-0011, original physical-station identity and calendar-window completeness remain explicitly `NOT_VERIFIED`.
2. Target definition is strictly `SOURCE_SNAPSHOT_RECORDED_IDS_V1`. Counts represent recorded endpoint activity within the source snapshot, not unobserved rider demand.
3. Stage 2 research scope is fully closed. No further source passes or reparsing are permitted.
4. Stage 3 modeling work requires separate owner authorization and has not started.


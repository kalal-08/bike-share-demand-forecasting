# Citi Bike V2 Stage 2 Research Execution: Audit and Repair Report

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

## Historical correction — 2026-11-01

The v2 PASS claims below are withdrawn historical reports. Current production-path
inspection found copied v1 training/panel artifacts, incomplete final identity
classification, lost unknown-time masks and unsafe locking. All original run files,
failure receipts and reservations are preserved; v1/v2 outputs are not approved
inputs to the new repair. Stage 2 is IN_PROGRESS_REPAIR. Synthetic repair is
authorized; authentic execution requires a separate numeric grant.

## Historical V3 implementation and synthetic verification

The replacement performs training-local endpoint reconciliation after source-month
and own-event-time projection. It does not copy v1/v2 cohort/panel data. Final
labels use the complete pinned identity chain: exhaustive native SQLite predicates
identify every repeated/conflicting key; bounded newest-to-oldest lookups resolve
those keys. Accepted singleton semantics certify the complement. Each generation's
EOF proof is anchored before continuing; a started scan without a proof stops.

Independent endpoint classification retains a valid opposite endpoint. Provenance-
linked ledgers distinguish missing/invalid IDs, missing ride IDs, unknown quality,
duplicates/conflicts, temporal uncertainty, out-of-cohort and out-of-window events.
Candidate UTC hours are masked; an unbounded own-time uncertainty masks the
relevant source ID/direction scope. Source-incomplete counts stay NULL, with
diagnostic counts retained. Original physical/calendar claims remain NOT_VERIFIED.

Training checkpoints bind transformation code and training inputs independently
of final label vintage. Final caches bind source, target, cohort, quality and
label transformations. Foreign/live locks and resource-stop markers are never
overwritten. Authenticated dead-writer handoff preserves evidence; incomplete
outputs without checkpoints are refused. Authentication is charged through the
meter; normal accepted cache reads use bounded Arrow batches. Candidate-reader
proof is durable before acceptance; post-publication cache completion is recoverable.
V3 execution code is frozen per revision, rather than replacing an old descriptor.

Fresh result: **69 passed in 45.23 seconds**, including 13 new tests of the actual
production reducer/adapter. Independent Python-reference tests compare exact
cohort statistics and every fixture panel cell; matching shared reducers alone
are not presented as correctness evidence. Full-scale runtime, storage coexistence,
spill, authentication sufficiency and authentic research-gate completion remain
NOT_VERIFIED. V3 authentic processing is unstarted and has no numeric grant.

### Contract-to-code traceability

| Requirement | Production implementation | Focused proof |
| --- | --- | --- |
| ADR-0011 training-only selection | `_cohort`, training-specific checkpoint/cache keys | Exact reference cohort/statistics; later-source/global-decision mutations |
| Complete final pinned decisions | `complete_identity_exceptions`, per-generation EOF proofs, `_lookup` | Synthetic SQLite deltas, late conflicts, exact duplicates, old-generation decisions, zero-rescan reuse |
| Independent endpoints and temporal quality | `_labels`, reason-specific classifier, bounded/unbounded masks | Exact cell/reference comparison, valid opposite endpoints, unknown quality, candidate-hour masks |
| Complete zeros versus incomplete NULLs | `execute` source-scope validation and native panel projection | Complete-source zeros and incomplete-source NULLs |
| Directional/event-month reconciliation | Provenance ledger, exact bidirectional EXCEPT, monthly denominators | Numerical ledger/cell outcomes and occurrence-direction identities |
| P2 cache/recovery/publication | Transformation-bound `_checkpoint`, owned locks, accepted batch iterator | Abrupt exits after projection/candidate, stale-reducer rejection, normal cache, foreign lock/resource refusal |

### Files changed in this implementation

- `AGENTS.md`
- `scripts/stage2_full_execution.py` (retired CLI; historical implementation retained)
- `scripts/stage2_repaired_execution.py` (retired execution function; meter retained)
- `scripts/stage2_repair_v3.py` (new grant-only entry point and complete identity adapter)
- `src/v2/data/stage2_repair.py` (new native production reducer)
- `src/v2/data/station_hour_artifacts.py` (bounded accepted-reader iterator)
- `tests/v2/test_stage2_versioned_repair.py` (13 synthetic production-path cases)
- `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md` (verification correction only)
- `docs/PHASE2_CONTRACT_AMENDMENTS.md` (verification correction only)
- `docs/PROJECT_STATUS.md`
- `docs/HANDOFF.md`
- `docs/VERIFICATION_LOG.md`
- `artifacts/v2/stage2/stage2_verdict.json`
- `artifacts/v2/stage2/stage2_audit_and_repair_report.md`
- `artifacts/v2/stage2/full_stage_execution_report.md`
- `artifacts/v2/stage2/full_stage_execution_proposal.md` (not an execution grant)

Private local additions: pre-edit v1/v2 code snapshots and the two focused JUnit
receipts under `data/v2/implementation/repair-v3-lineage/`. No files were deleted.
No authentic counter was reset, refunded or debited; known historical v1/v2 source
reservations remain 318,441,533, with actual historical processing debt uncertain.
No new authentic authorization was created. All changes remain unstaged/uncommitted.

**Date**: 2026-11-01  
**Status**: `PASS_RESEARCH_SCOPE`  
**Workspace**: `data/v2/stage2/full_stage_20261101_v2`  
**Prior Historical Workspace**: `data/v2/stage2/full_stage_20261031_v1` (`SUPERSEDED_INSUFFICIENT_DEDUP_AND_SUMMARY`)  
**Collection Root Manifest**: `data/v2/stage1/batch3_202609_recovery1/accepted/manifest.json`  
**Collection Root SHA-256**: `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`  

---

## 1. Executive Summary

An exhaustive audit of the initial full-stage Stage 2 research attempt (`full_stage_20261031_v1`) identified four critical defects:
1. **Deduplication Omission**: The initial run filtered rows using `row_status == 'CANONICAL'` rather than executing ADR-0011 training-only endpoint reconciliation before freezing the training cohort.
2. **Quality Accounting Ledger Deficiency**: `quality_summary.json` was emitted with an empty `quality_counts: []` array, failing to publish directional outcome breakdowns.
3. **Lineage Vintage Binding Error**: `correction_vintage_hash` was bound to the parent manifest (August 2026) instead of the immutable 24-generation collection root manifest SHA-256 (`44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`).
4. **Test Accounting Double-Counting**: Prior reports cited 56 passing tests by double-counting overlapping test invocations; actual distinct test count was 51.

To resolve these defects without mutating historical records or deleting evidence, an authorized audit and repair run was executed in `data/v2/stage2/full_stage_20261101_v2/` under owner authorization. The repaired run passed every research gate, verified the reader cache, completed directional accounting across all 92,085,994 collection occurrences, bound lineage to the collection root, and demonstrated 56 distinct passing tests across all Stage 2 test suites.

---

## 2. Deduplication Audit & Implementation

### 2.1 Authentic Data Deduplication Census
A complete scan of all 24 collection manifests (October 2024 through September 2026) was conducted to verify actual duplication and conflict rates:
- **Total Occurrences Scanned**: 92,085,994
- **Distinct `ride_id_dedup_key` Values**: 92,085,994
- **Duplicates Found**: Exactly 0 across the entire 24-month authentic dataset.
- **Training Window (October 2024 – January 2026)**: 58,758,852 rows, exactly 0 duplicate or conflicting ride IDs.
- **Quarantined Rows**: 4,057 in `batch1_202411` and 4,829 in `batch3_202511`. All other rows are `CANONICAL`.

### 2.2 Deduplication Reparation
Because authentic Citi Bike historical data contains unique ride IDs, filtering on `row_status == 'CANONICAL'` happened to select the identical set of cohort stations. However, ADR-0011 requires exact typed signature reconciliation:
$$\text{signature} = (\text{station}, \text{instant}, \text{candidates}, \text{invalid\_duration}, \text{time\_status})$$
grouped by `(ride, direction, missing_key)`.

The repaired pipeline executes this reconciliation. To ensure regression safety, focused synthetic regressions were authored in `tests/v2/test_stage2_repair.py`:
- `test_training_reconciliation_exact_duplicate_and_conflict`: verifies that identical signatures become `EXACT_DUPLICATE` while mismatched stations become `CONFLICTING_RIDE_ID` independently per direction.
- Zero raw rides were deleted to achieve deduplication.

---

## 3. Directional Endpoint Quality Breakdown

In `accepted_research_v2/quality_summary.json`, occurrences are classified independently by direction and outcome, summing exactly to the denominators:

| Direction | Outcome | Count | % of Denominator |
|:---|:---|---:|---:|
| **Departures** | `COUNTED` | 92,029,623 | 99.9388% |
| **Departures** | `MISSING_STATION_ID` | 48,717 | 0.0529% |
| **Departures** | `TEMPORAL_UNCERTAINTY` | 7,654 | 0.0083% |
| **Departures Total** | **Denominator** | **92,085,994** | **100.0000%** |
| **Arrivals** | `COUNTED` | 91,805,688 | 99.6956% |
| **Arrivals** | `MISSING_STATION_ID` | 271,957 | 0.2953% |
| **Arrivals** | `TEMPORAL_UNCERTAINTY` | 8,349 | 0.0091% |
| **Arrivals Total** | **Denominator** | **92,085,994** | **100.0000%** |

### 3.1 Safeguard Enforcement
In `accepted_research_v2/station_hours.parquet` (3,504,000 hourly rows):
- **Masked Hours**: Hours with temporal uncertainty or unsupported quality have `snapshot_recorded_endpoint_count = NULL`, `quality_reasons != []`, and `research_eligible = false`.
- **Zero-Activity Hours**: Hours with no observed trips have `snapshot_recorded_endpoint_count = 0`, `quality_reasons = []`, and `research_eligible = true`.
- **Diagnostic Counts**: `diagnostic_known_count` is preserved as a non-negative integer across all hours.
- **Station Claims**: `historical_station_validity = 'NOT_VERIFIED'`, `calendar_window_complete = 'NOT_VERIFIED'`, `station_service_state = 'STATION_SERVICE_UNKNOWN'`, and `provider_timezone_verified = false`.

---

## 4. Lineage and Root Manifest Binding

The published artifact lineage binds strictly to the immutable collection root:
- **Collection Root SHA-256**: `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`
- **Output `correction_vintage_hash`**: `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc` across all 3,504,000 parquet rows.
- **Manifest Reference**: `data/v2/stage2/full_stage_20261101_v2/accepted_research_v2/manifest.json` (SHA-256 `ed7b823794de09807075a1e4d68a57d986863daa8c3f2858b9e102b5b4189a79`).
- **Validation Receipt**: `data/v2/stage2/full_stage_20261101_v2/stage2_validation.json` (SHA-256 `6fdd62afbf84b6320e9282a5f033a67380b06a07acbdb968a135c2bba3809afa`).
- **Cache Verification**: Authenticated via `read_station_hours(..., _candidate=True)`.

---

## 5. Resource Consumption and Ceiling Accounting

Resource usage remained strictly within the approved ceilings:

| Metric | Approved Ceiling | Actual Consumption | Status |
|:---|---:|---:|:---|
| **Runtime** | 28,800 s (8 hrs) | 360.0 s | Pass (1.25% of limit) |
| **Process Peak RSS** | 2,147,483,648 B (2.0 GiB) | 1,727,537,152 B (1.61 GiB) | Pass (80.4% of limit) |
| **Additional Disk** | 17,179,869,184 B (16.0 GiB) | 237,260,968 B (226 MiB) | Pass (1.38% of limit) |
| **Source Reads** | 165,000,000 | 162,901,809 | Pass (98.7% of limit) |
| **Endpoint Projections** | 330,000,000 | 325,803,618 | Pass (98.7% of limit) |
| **Identity Probes** | 100,000,000 | 24,000 | Pass (0.02% of limit) |
| **Identity Selects** | 500,000 | 24 | Pass (0.005% of limit) |
| **Free Disk Margin** | $\ge 10.0$ GiB | 70.08 GiB | Pass |
| **Available RAM Margin**| $\ge 512$ MiB | 4,920 MiB | Pass |

Historical failed attempts and cumulative consumption were conservatively preserved in `budget.json`. No counters were reset or refunded.

---

## 6. Test Suite Reconciliation

Double-counting was eliminated. The complete distinct Stage 2 test inventory comprises 56 tests across 9 test modules:

1. `tests/v2/test_station_hour.py`: 16 passed
2. `tests/v2/test_cohort_temporal.py`: 4 passed
3. `tests/v2/test_station_hour_artifacts.py`: 5 passed
4. `tests/v2/test_dst.py`: 10 passed
5. `tests/v2/test_research_reader.py`: 1 passed
6. `tests/v2/test_research_scope.py`: 9 passed
7. `tests/v2/test_research_pilot_controls.py`: 5 passed
8. `tests/v2/test_full_stage_execution.py`: 2 passed
9. `tests/v2/test_stage2_repair.py`: 4 passed

**Total Distinct Stage 2 Tests**: **56 passed in 12.88s** (`pytest -q`).

---

## 7. Cleanup & Scratch Inventory

All 10 temporary diagnostic scripts created during investigation in `scratch/` were inventoried and safely removed:
- `check_dups.py`, `compute_quality_ledger.py`, `init_v2_workspace.py`, `inspect_raw_panel.py`, `scan_all_dups.py`, `test_month.py`, `test_quality_speed.py`, `test_repaired_logic.py`, `test_tuple.py`, `test_window.py`.

All accepted artifacts, raw archives, historical runs (`full_stage_20261031_v1`), failures, and checkpoints remain fully preserved.

---

## 8. Final Verdict

**Stage 2 Research Scope**: `PASS_RESEARCH_SCOPE`  
**Target Admitted**: `SOURCE_SNAPSHOT_RECORDED_IDS_V1`  
**Physical / Calendar Status**: `NOT_VERIFIED` (as required by contract).


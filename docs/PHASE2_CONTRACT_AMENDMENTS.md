# Phase 2 contract amendments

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

The dated execution notices below are historical; the approved architecture,
contracts and Stages 0–8 remain canonical. No scientific acceptance gate changed.

## Historical verification correction — 2026-11-01

ADR-0011 remains the approved research contract. Reported full-stage v1/v2
completion below is historical and withdrawn pending production-path repair.
Neither panel is evidence that its research gate passed. Stage 2 is
IN_PROGRESS_REPAIR; only synthetic repair is authorized, with no new scientific
definition or gate change. Authentic execution needs a separate numeric grant.


## Historical withdrawn Stage 2 completion claim — 2026-11-01

Stage 2 research scope is complete with verdict PASS_RESEARCH_SCOPE.
The owner-authorized full-stage numeric grant was executed using bounded two-pass
native aggregation under data/v2/stage2/full_stage_20261031_v1/.
See artifacts/v2/stage2/full_stage_execution_report.md for full metrics.
- Frozen training cohort: 100 stations, hash 1034ae4d3d0f17e1483408cce634c904f9597cabd8849984794a1428f63a9f73
- Accepted panel: 3,504,000 station-hour-direction rows under accepted_research_v1/station_hours.parquet
- Publication manifest: accepted_research_v1/manifest.json (SHA-256 4fd47679b74cccfa22a2e93ad4caa7f73366cfa01aed2e44ebad0e3d38a5056a)
- Validation receipt: stage2_validation.json (SHA-256 bcfbe623a0f6cc1479e071e347b194d0433f879a580a3c1f2733ca91e03e23ff)
- Tests: 56 Stage 2 tests passing. Reader cache verified.


## Approved research branch and historical conditional pilot — 2026-10-28

The owner approved ADR-0011's research direction and one April/May pilot after
contract reconciliation and focused synthetic gates. The active branch uses
`SOURCE_SNAPSHOT_RECORDED_IDS_V1`, selected source membership and final label
correction vintage. Training selection has its own projected training-only
vintage; later activity/global outcomes cannot select or refreeze membership.
The proposed training thresholds remain provisional; no real freeze or expansion.
Original C4/ADR-0007 physical identity/calendar conditions are preserved for the
old target, not prerequisites for research-pilot counts. Its unsupported counts
remain NULL. ADR-0011 explicitly scopes C5/C6 metrics, C7/C8 source-graph claims,
Stage 7 labels and the full research gate. All leakage/DST/replay/rights rules
remain. This pilot is not full Stage 2 PASS or verification of the original gate.

## Current execution clarification — 2026-10-28

Stage 1's canonical-source ingestion gate is PASS; the closure report and machine
verdict contain the evidence matrix. This records execution under existing
Section F, C1–C4, P2 and ADR-0010, not a new quality-gate amendment. Data remains
SOURCE_SNAPSHOT_ONLY. Stage 0 stays CONDITIONAL_PASS and production identity,
event-window coverage and baseline requirements remain in force before affected
Stage 3/4 admission; Stage 2 mapping/quality work has not started.

Phase 2's local-columnar and finite-static directions were accepted through
ADR-0009. Monthly Parquet and pinned SQLite identity generations remain local;
PostgreSQL is unchanged for V1 and optional for useful V2 derived serving. No full
trip-table duplication or always-on public DB/API is required. Public export
rights and release gates remain unchanged. No original ADR or reference PDF was
rewritten. The authority/budget paragraph below is a historical Stage 0 record,
not current permission to rerun its closed experiment.

Authority: owner-approved ADR-0005 through ADR-0009. The separately authorized post-WinZip memory-recovery scan completed all four members and seven positive snapshot origins. Current Stage 0 decision is CONDITIONAL_PASS under ADR-0008, not full production PASS. Counters remain cumulative: 7,931,001 reserved rows under8,000,000; 2,354.014568 accounted seconds under3,600 including independent verification. Production historical identity/calendar coverage/baseline and later-stage gates remain. No additional source attempt, Stage 1 or Git mutation is authorized.

Source reference: Bike_V2_Phase2_Reference.pdf, edition 2026-10-18, pages 62-65 (contracts), 68-69 (gates), 75-78 (proposed ADRs).

- BIKE-DG-01 / FR-002: representative source admission at Stage 0; exhaustive admitted archive/member integrity at Stage 1 before modeling. Unexamined objects never receive integrity PASS.
- Stage 0 conditional admission only (ADR-0008): a positive `SOURCE_SNAPSHOT_ONLY` diagnostic may support CONDITIONAL_PASS after all other applicable Stage 0 requirements/owner decisions are satisfied. `SOURCE_SNAPSHOT_COMPLETE` requires full member EOF/integrity and reconciled row/endpoint accounting; it does not establish `CALENDAR_WINDOW_COMPLETE` or historical validity. Raw-ID grouping is diagnostic only, without invented identity intervals or bypass of production guards. Snapshot zeros/labels cannot replace production NULLs/ineligibility. Full PASS retains the original production complete-window baseline. Historical identity, contributing-source coverage and target eligibility must be resolved before admitting affected Stage 3 forecasting/evaluation artifacts or Stage 4 modeling. The nine stages, production C2–C6 and time/leakage/replay/rights safeguards remain unchanged. The initial experiment and separately authorized final retry share the 5,000,000 cumulative-row ceiling. Upward-only closure after the retry leaves 1,906,001 reserved, including a failed 1,000-row replacement candidate. The general limit remains 500,000. Those historical attempts are closed; ADR-0009 separately authorizes the bounded final check without resetting debt. See `adr/0008-stage0-source-snapshot-admission.md` and `adr/0009-stage0-final-verification-authorization.md`.
- BIKE-DG-02/03 / T23/T26: source/target-affecting timestamp uncertainty still propagates into incomplete buckets, feature eligibility and evaluation exclusions. Under ADR-0007, missing station assignment alone is retained in a separate directional ledger, not propagated as blanket incompleteness of all known-ID station counts. Station service state stays independent.
- FR-003/005/006/007/008: primary target `KNOWN_ID_RECORDED_ENDPOINTS_V1`; count departures and arrivals independently using valid, time-appropriate station IDs. Preserve the valid opposite endpoint when one ID is missing. Identity recovery requires independent, approved, time-valid evidence, never guessed names/coordinates. Retain every unassigned endpoint with provenance; counts/rates state direction, time or unknown-time category, supported dimensions, denominators and duplicate/reject basis. Source-complete zero means zero qualifying known-ID endpoints; partial source remains NULL. Training-only cohort and 1..24-hour origin/label safeguards are unchanged.
- FR-009/010/015 and run/model/public-pack contracts: carry target-definition version and quality-summary lineage. Forecast metrics, intervals and dashboard/model language concern recorded completed-trip activity with known station IDs, not total/attempted demand. Omitted endpoints may bias station counts; overall missingness rates do not justify random-missingness or comparability claims. Historical strict-target/V1 evidence retains its original meaning.
- FR-004 / BIKE-DG-02 / T26: accept `NY_WALL_PROVISIONAL_V1` with basis `OWNER_APPROVED_PROVISIONAL`, not provider verification. Preserve raw strings/provenance, convert unambiguous times only, quarantine fall-back endpoints and taint both candidate hours. Missing/unbounded times taint the affected partition; normal spring 02:00 absence is not source loss. Physical UTC days have 23/25 hours. ADR-0006 amends only the Stage 0 provider-confirmation dependency; positive data-path, completeness and leakage gates remain.
- FR-013/014 / T25: exclude started_at < origin < ended_at rides in MVP evaluation; report excluded in-window arrivals and affected percentage after plan freezing.
- FR-011/012/013/014: solver forecasts are known-ID activity proxies; replay eligibility remains conservation-safe and separate from directional forecast eligibility. Unknown endpoints never become synthetic external flows. Exclude unresolved linked trips with directional exclusion accounting, declare forecast/replay populations separately and keep evaluation-only filtering behind the decision firewall.
- FR-019/020: artifact-specific rights assessment; MIT code license does not cover third-party datasets. Raw archives are never published.
- FR-011/012: stock/capacity/budget feasibility is under instantaneous-transfer abstraction; surrogate slacks are not replay or observed failures.
- FR-009/024 / T24: finite-sample 80% rank is ceil((n+1)*0.8), never capped; return INSUFFICIENT_CALIBRATION when unavailable or below minimum n.
- FR-001: existing clean V1 checkout is preserved; no redundant clone.
- BIKE-DG-05: bounded resource evidence is not dataset adequacy; hard Stage 0 limits are in ADR-0005.

ADR-0009 records owner reaffirmation of the exact ADR-0001–0004 directions: origin-safe full trajectories, synthetic inventory/disclosure, conditional local columnar processing and finite zero-recurring-cost static interaction. Benchmarks, data eligibility, public rights and release checks remain independently required; acceptance does not mean unexecuted tests passed.

ADR-0007 supersedes only the earlier primary target and blanket missing-station attribution rule in C2-C6 and ADR-0005/0006. It did not waive timestamp quarantine, provisional timezone lineage, production source completeness, replay conservation, rights or the Stage 0 positive-baseline gate. ADR-0008 supplies only the conditional-admission exception above; full PASS retains the original proof. The ADR-0007 production probe remains unchanged; `scripts/stage0_snapshot.py` is the isolated diagnostic. `known_id_implementation_validation.json` remains synthetic evidence, while `snapshot_validation.json` records both new fixtures and the incomplete source attempt. Archived April/November artifacts and `stage0_verdict-before-snapshot.json` retain their original policy scope. The current machine verdict is CONDITIONAL_PASS after the completed source-snapshot check; full production PASS remains unsupported. `final_verification_validation.json` preserves the second source failure and its then-unresolved decisions; ADR-0009 subsequently records the exact owner acceptance and new exception. No historical evidence is relabelled or general budget raised. PROJECT_STATUS, HANDOFF and VERIFICATION_LOG distinguish current execution from closed historical attempts.

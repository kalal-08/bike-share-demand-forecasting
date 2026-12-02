# Stage 3 audited implementation and verification plan

## Approved audit corrections incorporated into execution

1. Read snapshot_recorded_endpoint_count with research_eligible. Diagnostics and
   unsupported completed_trip_count are never label or feature fallbacks.
2. Distinguish the cohort semantic hash from the separately pinned JSON file hash.
3. Validation/calibration/test origins cannot precede 2026-02-01T05Z, the frozen
   cohort cutoff. Earlier origins are training/diagnostic only.
4. Stage 3 owns a fresh resource guard and durable accounting; upstream acceptance
   and proof anchors stay read-only. Never reopen a Stage 2 execution meter.
5. Freeze explicit lag offsets, rolling windows and recent-average policy before
   authentic work. Proposed choices/fold dates are consolidated with the pilot
   grant under artifacts/v2/stage3/; they are not implicitly approved by tests.
6. WAPE_percent = 100 * pooled_absolute_error / pooled_actual_count. Return
   N/A_ZERO_DENOM for a positive eligible sample with zero actual denominator.
   RMSE pools squared errors and n, not station-level RMSEs.
7. The full hourly panel could schedule 84,096,000 candidate lead rows before
   exclusions. Store origin features once; use fold selectors and shared baseline
   columns rather than whole-history/fold/baseline copies.
8. Full Stage 3 acceptance retains the canonical human review of two origin
   examples. Synthetic or pilot acceptance cannot waive it or imply full PASS.

Current execution authority (2026-11-02): implement and verify synthetic paths.
Authentic decoding/hashing requires the separate proposed numeric/policy grant.
No full-stage expansion follows automatically from a successful pilot.

# CITI BIKE V2 — STAGE 3 IMPLEMENTATION KICKOFF
# Origin-Safe Features, Chronological Folds and Deterministic Baselines

Repository:
C:\Users\BIT\Documents\Repo\bike-share-project\bike-share-demand-forecasting

## AUTHORIZATION AND BOUNDARY

When submitted for execution, authorize Stage 3 implementation, focused
synthetic tests and necessary documentation updates.

Authentic-data processing requires a new explicit numeric grant.
All Stage 0–2 allowances are closed. Do not reset or reuse them.

No downloads, ZIP/CSV reparsing, Stage 1/2 rebuilds, cohort reselection,
dependency changes, PostgreSQL writes, cleanup, Git mutations or Stage 4.

Do not fit forecasting models, calibrate intervals, implement simulation,
optimization or frontend features.

## 1. VERIFY AND PRESERVE

Verify current Git state, workers, locks, available resources, HANDOFF and
PROJECT_STATUS. Preserve all existing local work. Remain on the current branch.

Read the relevant sections of:
- AGENTS.md
- docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md: Section H, C2–C6 and P2
- docs/PHASE2_CONTRACT_AMENDMENTS.md
- docs/adr/0011-snapshot-scoped-recorded-id-research-target.md
- artifacts/v2/stage2/stage2_v3_closure.json
- artifacts/v2/stage2/stage2_verdict.json
- Accepted V3 manifest, cohort/configuration and reader implementation

Requirements come from current owner instructions and approved contracts,
including explicit ADR supersession. Repository evidence establishes
verification claims; it cannot silently redefine requirements.

Do not restart broad research or rerun accepted Stage 2 verification.

## 2. ADMIT ONLY ACCEPTED V3 INPUTS

Stage 2 status: PASS_RESEARCH_SCOPE.

Accepted manifest:
data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json

Expected manifest SHA-256:
f0e5a684e4276b64ad705f5eaaa78fd584a95356273ac03e2747e82d01553648

Frozen cohort semantic contract hash (not the JSON file checksum):
b690012a60efc552cc8bb94e8de6d72da9689a1faec73899d951a1eb41146c6d

Frozen cohort JSON file SHA-256:
d0b213c4cd53f8e89da2e1bb727a147aa05af35b08340d0859fa2caf5513acfb

Stage 1 collection root SHA-256:
44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc

Use the accepted manifest-bound V3 reader and supported bounded access path.
Reject superseded v1/v2 outputs and unpinned “latest” discovery.

Reuse valid authentication proofs with verified input continuity.
Do not describe reused proofs as fresh byte authentication.
Metadata inspection is allowed before a grant; panel decoding, payload hashing
and authentic pilot processing must be included in the new grant.

Accepted panel:
- 100 frozen source-reported IDs
- Two directions
- 17,520 UTC hours
- 3,504,000 station-hour-direction rows
- Window: 2024-10-01T04:00:00Z through exclusive 2026-10-01T04:00:00Z

Preserve:
SOURCE_SNAPSHOT_RECORDED_IDS_V1
NY_WALL_PROVISIONAL_V1
OWNER_APPROVED_PROVISIONAL
RETROSPECTIVE_HISTORICAL_OBSERVATIONS

Physical-station validity, calendar-total completeness and provider-confirmed
timezone remain unverified. Original unsupported counts remain NULL.
Do not claim historical operational data availability.

## 3. FREEZE THE STAGE 3 CONTRACT

Before authentic comparisons, record:
- Origin schedule and scope
- Feature definitions and required history
- Baseline definitions
- Chronological folds and fit cutoffs
- Eligibility and exclusion policies
- Metric definitions and comparison population

Use existing approved definitions. If exact fold dates or other material
scientific choices remain unresolved, consolidate them into one decision
with the numeric pilot proposal. Do not invent approval.

Do not change the frozen Stage 2 cohort or its selection vintage.

## 4. FORECAST ORIGINS AND LEADS

For origin O and lead h in 1..24:

target_start = O + (h - 1) hours
target_end   = O + h hours

Thus h1 predicts [O, O+1h), and h24 predicts [O+23h, O+24h).

Keep exact UTC timestamps and unique:
(source_id, direction, origin_utc, lead)

Predeclare origins independently of future observed outcomes.
Distinguish:
- Issuable forecast origin
- Feature eligibility
- Baseline-specific eligibility
- Target-label eligibility
- Evaluation eligibility
- Complete 24-lead trajectory eligibility

Unavailable future labels exclude evaluation rows; they must not silently
remove the scheduled origin or change the issued prediction.

Keep exact reasons and denominators. Do not invent missing trajectories.

## 5. ORIGIN-SAFE FEATURES

Reuse existing modules where appropriate; implement only Section H requirements.

Every observed-data feature at O must use eligible buckets with:
bucket_end <= O

Keep origin-frozen historical features shared across all 24 leads.
Known future calendar covariates may vary by target lead, with explicit
availability semantics.

Record max_feature_bucket_end and required-history quality.

Do not:
- Substitute actual future observations into later-lead lag features
- Use centered rolling windows or future interpolation
- Fill unknown counts with zero
- Mix station/direction histories
- Fit preprocessing on holdout data
- Use physical-station versions that the research contract does not establish

Require only the historical buckets actually consumed by each feature.
Do not impose 168 consecutive hours merely to calculate a weekly baseline.

Retrospective final-vintage corrections remain disclosed; feature event-time
safety does not establish real historical publication-time availability.

## 6. FOLDS AND LABEL MATURITY

Freeze chronological origin membership before outcome-sensitive comparisons.
All leads of one origin share its temporal split.

For labels eligible at fit cutoff C:
target_end <= C

Apply maturity separately from origin membership. Retain excluded rows/reasons.

Keep tuning, calibration and untouched test responsibilities distinct.
Stage 3 may define calibration/test schedules for later stages; it must not
calibrate intervals or tune policies using their outcomes.

Report baseline metrics on approved development/validation populations.
Do not inspect final test outcomes unless explicitly authorized by the
approved evaluation contract.

## 7. DETERMINISTIC BASELINES AND METRICS

Implement the comparators required by Section H:
- Last completed-hour persistence
- Previous-day seasonal comparator
- Previous-week seasonal comparator
- Approved recent-history average

Use explicitly named UTC variants where allowed; do not add a local-clock
variant unless required.

For UTC-week baseline at target_start T:
prediction = eligible observed count at T - 168 hours

For UTC-day baseline:
prediction = eligible observed count at T - 24 hours

In every case, verify the source bucket ends no later than O.
Persistence uses the latest eligible completed bucket required by its policy;
do not search backwards arbitrarily unless that fallback is approved.

Missing required history means unavailable prediction, not zero.

Preserve individual baseline eligibility. Compare baselines on a declared
common eligible population, and separately report native coverage/exclusions.
Do not let different denominators create a misleading ranking.

Implement approved metrics with exact fixtures:
- MAE
- RMSE
- WAPE using pooled absolute-error / pooled observed-count sums
- Undefined WAPE when the observed-count denominator is zero

Report by direction and all 24 leads, plus declared pooled summaries.
Preserve V1 metrics as separate historical results unless populations match.

## 8. BOUNDED IMPLEMENTATION AND ARTIFACTS

Reuse installed DuckDB/Polars/Parquet tools and repository helpers.
Avoid Python per-row/per-ID rescans and unnecessary frameworks.

Store origin-level features once where practical. Generate/join lead rows in
bounded partitions rather than duplicating all features 24 times unnecessarily.

Before materialization, estimate:
- Scheduled origin count
- Candidate and eligible lead rows
- Expanded rows across folds/baselines
- Retained outputs and peak scratch coexistence

Do not use future-label filtering to understate the candidate workload.

Bind artifacts to source, V3 manifest, cohort, target, timestamp policy,
availability basis, feature contract, origin schedule, folds, baseline policy
and executed code/configuration hashes.

Use durable descriptors/checkpoints, dependency-specific cache invalidation,
authenticated recovery and atomic final acceptance.
No accepted marker for partial or failed output.

## 9. SYNTHETIC VALIDATION FIRST

Use small fixtures through the actual production functions, not disconnected
mock implementations.

Prove exact outcomes for:
- h1/h24 mapping and panel boundaries
- Both directions and unique origin/lead keys
- Future-demand mutation leaving features and issued predictions unchanged
- Separate label-maturity cutoffs
- Station/direction isolation
- Missing history versus eligible zero
- UTC daily/weekly source-bucket selection
- 23/25-hour DST days and uncertainty masks
- Partial versus complete trajectories
- Baseline-specific and matched-population denominators
- Metric arithmetic and zero-denominator WAPE
- Fold boundaries and unchanged frozen cohort
- Cache invalidation and interrupted publication/recovery

Run focused relevant regressions. Reuse valid prior results; do not repeatedly
rerun the entire repository suite.

## 10. ONE CONSOLIDATED AUTHENTIC-PILOT PROPOSAL

Before authentic execution, propose exact new ceilings for:
- Runtime, including authentication, reconciliation and publication
- Aggregate RSS and available-RAM reserves
- Incremental disk, spill and free-space reserve
- Panel rows/bytes decoded and hashed
- Candidate origin/lead rows and derived reads
- Attempts, failed reservations and recovery headroom

Do not borrow Stage 2 allowances.

Use one fixed representative pilot with both directions, all 24 leads,
sufficient declared history and expected label coverage.
Choose scope without examining outcomes. Do not substitute a convenient
station/window after failure.

Demonstrate ineligible cases synthetically; report authentic exclusions
honestly rather than requiring the sample to contain a particular defect.

After explicit approval, execute only that pilot under durable accounting.
A pilot PASS is not full Stage 3 PASS or automatic expansion authority.

## 11. ACCEPTANCE AND HANDOFF

Full Stage 3 PASS requires the complete approved scope and evidence for:
- Reproducible origin/features/labels
- All 24 lead definitions
- Frozen chronological folds and maturity rules
- Correct deterministic baselines
- Exact eligibility/exclusion reconciliation
- Leakage, DST, cache and recovery tests
- Accepted V3/cohort lineage
- Resource compliance and immutable outputs

Use distinct readiness, synthetic, pilot and full-stage statuses.
Do not produce an unconditional success message.

Update existing verdict/evidence, PROJECT_STATUS, HANDOFF and VERIFICATION_LOG.
Report exact commands/results, changed files, baseline coverage/metrics,
resource accounting, unresolved decisions and current Git/worker state.

Stop at the authorized boundary. No Stage 4, model fitting, calibration,
cleanup, downloads, dependencies, PostgreSQL writes or Git mutations.
# Stage 4 remaining execution proposal

Execution status: HISTORICAL_CLOSED. Stage 4 is PASS_RESEARCH_SCOPE; see completion_report.md and stage4_verdict.json. Original proposed/approved details below are preserved as history and grant no new authority.

Status: OWNER_APPROVED_CONDITIONAL, 2026-11-02. The owner approved the amended policies and numeric limits, conditional on successful synthetic controller/holdout integration and preflight. Grant A stays closed. Authoritative new grant: data/v2/stage4/full_stage_20261102_v1/authorization.json. The four-hour clock has started and includes remaining integration/tests, execution, recovery, finalization and cleanup. Historical proposal wording follows.

## Observed evidence

Grant A read exactly 240,000 source rows (1,414,827 reserved source bytes), fitted two direction-specific Poisson histogram-gradient-boosting models on 40,000 samples, and issued 115,200 forecasts. Each direction has 57,600 matched evaluation cells. Model MAE was 1.8205 arrivals / 1.8730 departures; UTC-day baseline MAE was 2.2226 / 2.2485 on those same cells. These are one-day pilot results, not model-selection or final-test evidence.

The resumed successful processing took 4.11 seconds: cached projection 0.145s, arrivals fit/predict 1.547s and departures 1.444s, with the remainder in verification/publication. This excludes the failed initial attempt and intervening fix/test wall time; the original grant clock never reset. Main-run measured peak aggregate RSS was 407,945,216 bytes and peak owned disk 2,190,467 bytes. Standalone verification telemetry is sampled separately and does not prove a continuously monitored combined peak.

One production-path defect was fixed: baseline and feature projections both supplied recent_average. The original cached joined data is preserved; exact equal/null equality permits normalization in memory. Original and corrected executed revisions, the initial failure and every reservation remain. A standalone verification attempt also initially omitted normalization; its charged local reread is recorded. Final derived reservations are 1,507,200, with source reservations unchanged. Cache reuse performed no source reparse or refit.

## Proposed full-stage scientific/execution policy

- Retain one family and one configuration: per-direction histogram gradient boosting, Poisson loss, 50 iterations, 15 leaves, seed 42, early stopping disabled; native thread pools limited to two. No broad tuning or extra model families.
- Approve a larger, explicitly sampled fitting population: at most 200,000 eligible mature training cells per direction per fit, selected by the existing deterministic training-key hash over the full admitted training window. This is a proposed change from the 20,000-cell resource pilot and requires approval. Labels and validation errors do not rank samples. Freeze source IDs and use all scheduled validation/holdout origins for evaluation; sampling affects fitting only and is disclosed.
- Nominal workload: three accepted rolling folds x two directions, plus one final fit per direction: eight fits and 1,600,000 training samples. Select a winner separately for arrivals and departures using common-cell MAE pooled across the three validation folds and all leads, one weight per eligible cell. Each fold uses origin < its own fit cutoff AND target_end <= that cutoff; later-fold mature validation history may enter an expanding fit. Ties use the predeclared priority UTC-day, UTC-week, persistence, recent-average, then fitted model. A baseline win is valid; calibrate the predictor selected for each direction.
- Freeze the final predictor before calibration. For a fitted winner, final fit cutoff is 2026-05-01T04Z. Reuse this predictor through calibration and test; do not refit with calibration labels.
- Use direction/lead absolute-residual intervals and exact rank ceil(0.8*(n+1)), with no pooled fallback. Four pairs are only the mathematical finite-rank minimum. Practical support requirements proposed for approval are at least 1,000 eligible pairs, 168 distinct hourly origins, 14 distinct UTC origin dates and 10 source IDs in EACH of the 48 direction/lead groups. These are explicit research adequacy rules, not guarantees of coverage or independence. Report eligible/excluded counts and reasons, zero-activity fraction, distinct support, interval width and temporal/day/volume diagnostics. Missing groups, failed support thresholds, unavailable/nonfinite quantiles, invalid geometry, leakage or missing frozen lineage prevent full Stage 4 PASS. An empirical final-test coverage miss is reported honestly and does not itself trigger retuning or an automatic protocol failure. Do not change these thresholds after examining calibration outcomes; any amendment needs approval.
- Persist the selection, fitting policy, calibration policy, sources and frozen holdout schedule before opening the corresponding outcomes. Construct calibration/test features and labels in separate Stage 4 outputs. Existing Stage 3 code/artifacts stay immutable.

## Data flow and avoidance of repeated work

1. Stream the accepted development features/leads once with column projection; maintain bounded training-key samples for each fold/final cutoff. Preserve compact samples rather than copying full development tables per fit.
2. Fit at most eight models, checkpoint each model and selected-key lineage immediately.
3. During the authorized initial development read, retain compact, versioned validation scoring projections. Later fits/predictions use those retained projections rather than automatically rereading original accepted objects. Charge each original features/leads object read to source-row/source-byte counters; charge local projection reads, sample reconciliation and model/operator passes to derived-work counters using a predeclared map, and every required hash to authentication. A cache hit skips only work actually proved reusable. If a retained projection is unavailable, source rereading needs explicit remaining source-attempt authority and fresh reservations; it is not free because the content is accepted. Persist per-phase read counts and projected rows/bytes so the nominal one-pass claim is auditable.
4. After selection is frozen, build only the missing calibration/test origin artifacts from accepted Stage 2. Reuse origin-safe formulas and implement an explicit holdout-label policy rather than mutating the development withholding rule. Capture label-boundary exclusions through the test-window end.
5. Freeze calibration, evaluate the final test, authenticate accepted outputs, prove independent consumer/cache behavior, and perform only dependency-checked owned Stage 4 scratch cleanup.

No raw archive reads, Stage 1/2 rebuilds or Stage 3 rebuilds. The 24-month source scope remains unchanged.

## Proposed consolidated remaining-stage ceilings

These are proposed ceilings, not demonstrated sufficiency. Implementation/preflight must refuse incompatible accounting or worst-case coexistence before launch.

| Resource | Proposed total ceiling |
|---|---:|
| End-to-end runtime, including tests/finalization/recovery/cleanup | 14,400 seconds |
| Aggregate RSS including children | 2 GiB |
| New disk, including failed output and scratch | 12 GiB |
| Minimum free disk | 10 GiB |
| Available RAM before / during | 1 GiB / 512 MiB |
| Native memory / spill | 512 MiB / 1 GiB |
| Source-row reservations | 700,000,000 |
| Source-byte reservations | 16 GiB |
| Authentication bytes | 16 GiB |
| Derived-operator reservations | 3,500,000,000 |
| Fits including failures | 10 (8 nominal + 2 exact replacement attempts) |
| Cumulative admitted training samples | 2,000,000 (1,600,000 nominal + 400,000 recovery) |
| Point-prediction cells | 33,448,320 (27,873,600 nominal + 5,574,720 recovery) |

Nominal predictions: 10,248,000 validation + 7,027,200 calibration + 10,598,400 test cells before exclusions. Calibration has 1,464 hourly origins and test 2,208, each expanded over 100 IDs x two directions x 24 leads. Later-target labels crossing the relevant outcome boundary remain unavailable; forecasts can still be issued for those scheduled cells.

Recovery first authenticates completed model/prediction checkpoints and reuses them with zero refits where possible. The proposed extra numeric headroom permits at most two replacement fits using the exact same approved configuration, seed, cutoff and selected training keys; it does not permit new tuning. All failed/reserved attempts stay charged. Prediction recovery is separately bounded by its extra 5,574,720 cells and must use retained inputs. Runtime, RAM/disk, source-read, authentication and derived-work ceilings stay unchanged; numeric headroom in one counter never waives another. If an uncheckpointed failure cannot fit the remaining authority, stop and request the smallest amendment. This recovery allowance is proposed, not already approved.

Source-row rationale: 69,240,000 accepted development feature/lead rows; if the existing conservative whole-panel reservation is used once for each of 153 missing holdout days, another 536,112,000 rows are reserved. The 700-million ceiling includes bounded headroom; it does not authorize repeated source passes or redefine reservations as measured decoder visits. The implementation must map each operator to the established convention before approval/launch.

The 200,000-row fitting cap gives an approximate dense encoded matrix of 176 MB per fit with 100 ID columns and 10 numeric columns, before preprocessing copies and estimator allocations. This is an estimate, not measured peak memory; fit one direction at a time and reserve transient space conservatively.

Four hours is an unproven total execution ceiling, not a demonstrated completion estimate. No reliable full-stage duration follows from the 4.11-second recovery: that recovery reused completed source extraction and checkpoints. Fresh full-history selection, holdout construction, authentication, scoring and finalization remain unmeasured at scale. If the ceiling proves insufficient, stop rather than reset it. Bound all expensive phases and persist resumable checkpoints.

## Approval and stopping conditions

Approve the fitting-sampling policy and exact consolidated limits before authentic expansion. First implement/test and preflight the full-stage controller and holdout path synthetically. If its reservation model, implementation or worst-case disk footprint does not fit these ceilings, return the precise amendment before launching.

No automatic expansion is authorized by the completed pilot. Preserve all Grant A receipts/counters and accepted source artifacts. No calibration/test lookahead, dependency changes, PostgreSQL writes, Git mutation or Stage 5. Cleanup only after authentic Stage 4 acceptance, with exact paths and retained dependencies verified.

# Stage 4 consolidated execution proposal

Status: OWNER_APPROVED_GRANT_A_EXECUTED_CLOSED. The owner approved Grant A and its pilot policies on 2026-11-02. The resource pilot passed; see pilot_report.json. The historical proposal follows. Full Stage 4 expansion remains unapproved.

## Established foundation

The consumer uses its own Stage 4 authorization, durable reservations, authentication cache and exclusive read lease. It reuses the existing accepted member reader without reopening producer execution authority. The approved collection pin and explicit member allowlist constrain consumption. Original Stage 3 code and artifacts are unchanged.

Eight focused synthetic checks passed across the new consumer and existing collection-reader test. These cover producer preservation, expired consumer refusal, output tampering, missing acceptance, unknown locks, budget refusal, member refusal and proof authentication. This is consumer-foundation evidence only.

## Proposed scientific choices requiring approval

- Begin with one fitted family: installed scikit-learn histogram gradient boosting, separately by direction, Poisson loss, documented nonnegative predictions. Do not install boosting packages. The bounded pilot uses at most 50 iterations and 15 leaves. If eligible training targets have zero total, report an unusable Poisson fit and retain a baseline; do not manufacture positive targets.
- Select using pooled MAE over common eligible validation cells, with each cell equally weighted. Report direction, lead and station/volume diagnostics. Prefer the simpler baseline on an exact tie. Freeze the finite candidate/configuration registry before candidate results.
- Final fitting cutoff: 2026-05-01T04:00Z. Include only pre-cutoff origins with mature eligible labels; training and validation history may enter the final fit after selection. Freeze the resulting predictor through calibration and test.
- Calibration: absolute residuals grouped by direction and lead; no pooled fallback initially. Use the approved finite-sample rank, returning INSUFFICIENT_CALIBRATION if unavailable. The time-series dependence caveat remains explicit. Finalize the minimum-sample policy before calibration execution.

These are proposals, not replacements for canonical contracts or proof of full-scale feasibility.

## Grant A: one authentic resource pilot

Authorize only accepted Stage 3 members part_0487 (2026-01-31T04Z to February 1T04Z, fitting data) and part_0502 (February 15T04Z to February 16T04Z, validation scoring). Keep the original collection SHA pinned. No Stage 2 payload, calibration or test data is needed.

| Limit | Proposed ceiling |
|---|---:|
| End-to-end runtime including verification/recovery | 1,800 seconds |
| Cumulative source-row reservations | 240,000 |
| Cumulative source-file byte reservations | 64 MiB |
| Cumulative authentication bytes | 64 MiB |
| Derived-row reservations | 2,000,000 |
| Aggregate RSS including children | 2 GiB |
| Additional disk including scratch/failures | 1 GiB |
| Native memory / spill | 512 MiB / 512 MiB |
| Minimum free disk | 10 GiB |
| Available RAM before / during | 1 GiB / 512 MiB |
| Fits, including failures | 2 total, one per direction |
| Training samples | 20,000 per direction maximum |
| Validation prediction cells | 115,200 maximum |
| Authentic attempts | One; no automatic second source pass |

The source reservation is 2 x (4,800 feature rows + 115,200 lead rows). Validate actual pinned member metadata against this ceiling before decoding. A mismatch stops the pilot rather than increasing limits.

Use all 100 frozen IDs and all 24 leads. Restrict fitting labels to target_end <= 2026-02-01T05Z. Sampling is training-only: deterministically rank eligible cell keys using a declared hash and retain at most 20,000 per direction. This intentionally small fitting population measures resources and correctness; its scores cannot establish full-development model superiority.

Read each selected feature/lead object once, retaining a compact local training/scoring projection if needed. Source rereads are not implicitly authorized by remaining time. Preserve failed reservations. Persist intermediate descriptors and checkpoints; verify exact selected keys, predictions, exclusion ledgers and same-cell baselines.

Preflight observed approximately 7.8 GB available RAM and 64.6 GB free disk; these values are transient, not reservations. No authentic matrix-size, model-fit or full-scale runtime measurement exists yet.

## Conditional development and final-evaluation grants

Do not invent full-stage numeric limits from the pilot's scheduled row count. After Grant A, propose one consolidated remaining-stage grant grounded in measured fit/predict costs, eligible counts, matrix memory, holdout construction, output coexistence, authentication, verification and recovery headroom. It must cover all approved rolling folds, final fit, calibration, frozen test evaluation and scoped cleanup.

That later grant is not approved by Grant A. Continue routine phases automatically once their exact limits and scientific policies are approved. Preserve the final test and stop before Stage 5.

## Remaining implementation

1. Synthetic model wrapper and calibration helper now pass focused fixtures; complete publication, matched comparison and recovery integration before authentic launch.
2. Immutable Stage 4 model/prediction publication and cache/recovery.
3. Approved authentic pilot, then measured remaining-stage proposal.
4. Authorized development, calibration/test materialization, evaluation and acceptance.
5. Only after acceptance, exact-path cleanup of owned disposable Stage 4 scratch and handoff.

## Synthetic foundation continuation

The model adapter now filters mature labels, fits station-category preprocessing on training rows only, enforces origin-frozen historical features and complete horizons, and clips predictions nonnegative. Calibration uses exact 80% order-statistic arithmetic and explicit insufficiency. Final combined focused verification: 21 passed in 14.11 seconds. These fixtures use a trivial estimator and do not establish histogram-gradient-boosting resource feasibility, final calibration grouping validity or authentic performance.

## Publication and comparison foundation

Matched metrics now use common eligible cells and preserve excluded denominators, with V1 metric functions reused. Owned-output publication records durable descriptors and pins; bundle acceptance explicitly does not imply scientific Stage 4 PASS. Unknown locks refuse execution; an abrupt process-exit test proves checkpoint recovery preserves previous charges. A new consumer grant can authenticate and read a bundle without reopening producer authority.

The final focused suite passed 30 checks in 18.73 seconds; a separate integrated synthetic fit/calibration/metric/publication/reload check passed in 4.20 seconds (31 distinct checks). No new authentic reads or fits occurred. Before Grant A launch, finish the pilot runner, freeze its code/runtime and policies, and verify admission/resource preflight. No full-scale resource prediction is established by these tiny fixtures.

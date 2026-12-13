# ADR 0005: Bounded source admission and corrected V2 contracts

Status: Accepted by owner on 2026-10-20 for Stage 0 only.

Execution statements below preserve historical checkpoints. Current Stage 0
CONDITIONAL_PASS and the closed successful memory-recovery experiment are recorded
in ADR-0009 and PROJECT_STATUS/HANDOFF. Earlier BLOCKED/no-retry statements are not
the current verdict; none of these records authorizes Stage 1 or full production PASS.

Later scoped supersession: [ADR-0008](0008-stage0-source-snapshot-admission.md) permits a separately labelled positive source-snapshot diagnostic for CONDITIONAL_PASS only, without first proving historical identity or calendar-window coverage. References below to the original positive production baseline remain full-PASS requirements. Production source/identity eligibility, all other safeguards and active budgets are unchanged. ADR-0008 contract approval alone grants no execution. Separate owner instructions later authorized two stopped cached-April attempts; current evidence is in `../../artifacts/v2/stage0/final_verification_validation.json`. Stage 0 remains BLOCKED; no further source execution or subsequent stage is authorized.

The owner accepted the initial readiness audit and explicitly authorized the ten corrections. The original master plan remains canonical at `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`. Historical PDFs are retained outside the repository and are not rewritten.

1. Stage 0 verifies representative archives; Stage 1 exhaustively verifies every admitted byte/member before modeling. Availability and integrity are separate states. This deliberately amends BIKE-DG-01 timing, not its final requirement.
2. Ambiguous event times affecting the forecast target taint candidate buckets; unbounded target-affecting events taint the partition. ADR-0007 subsequently defines the primary target as known-ID recorded endpoints: missing station attribution alone enters the unassigned ledger rather than tainting every known-ID station count. Preserve independently valid opposite endpoints. Unknown endpoints never become EXTERNAL; a complete-source zero is zero qualifying known-ID activity, never zero unknown total activity. Incomplete required histories and labels remain excluded with denominator accounting.
3. Evaluation excludes pre-origin rides still underway. Report excluded within-horizon arrivals and percentage; compute only after decision freezing.
4. Review each public artifact's rights. MIT code licensing does not relicense third-party source data. Do not publish raw data.
5. Reuse the existing clean checkout and dedicated branch; cold clone is deferred to reproduction.
6. Optimization feasibility uses instantaneous transfers, not vehicle schedules or routing.
7. Optimizer slacks are surrogate terms. Replay failures are separate outputs.
8. Calibration uses uncapped ceil((n+1)*0.8); unavailable order statistic or insufficient n returns INSUFFICIENT_CALIBRATION.
9. Initial source download <=2 GiB, <=2 complete new monthly archives, <=500,000 parsed rows, <=20 stations, <=336 hours, <=30 minutes per bounded acquisition/processing run. Maintain >=10 GiB free disk and log limits, cumulative bytes and runtime. Stage 0 work may stop BLOCKED when limits prevent proof.
10. No speculative module tree or extra CI workflows.

Rulings: use existing checkout as expressly requested; no worktree or redundant clone. Keep raw/evidence-body caches ignored. Representative DST sample coverage does not prove full-month completeness. No local database writes are authorized or required by the inspection task. Installation is limited to an isolated repository-local V2 environment; no global tools are changed.

Stage 0 may issue PASS, CONDITIONAL PASS, BLOCKED or FAIL. CONDITIONAL PASS may permit bounded Stage 1 tooling only when source/time restrictions are explicit; no modeling until all exhaustive source and temporal gates pass. The owner still authorizes the next stage separately.

## Owner-authorized follow-up clarification

The owner approved a minimal Stage 0 follow-up: at most two additional probes per archive, persistent prior byte/row budgets, pinned source identity and preservation of failures. Source access may use small authenticated ranges for genuine DST examples; these do not replace later complete integrity checks. No old partial bytes are joined without source identity proof.

The Stage 0 data-path spike is explicitly no-training: admitted source-time conversion, quality-aware station-hours and origin-safe deterministic seasonal baseline, not fitted models, production ingestion or optimizer implementation. This supersedes the earlier tiny-spike optimizer requirement for Stage 0 only; all Stage 5/6 solver/replay requirements remain. A negative fail-closed raw path is evidence of safety, not a passing UTC spike.

Training sample feasibility does not freeze the full-history cohort. Exhaustive integrity is required before modeling; hosting-account/tile access before Stage 7 deployment. With no existing Linux runtime, wheel resolution is a preliminary check only; actual Linux execution remains required before runtime portability/CI claims. These later-stage gates alone do not block representative Stage 0 admission. Source timestamp semantics and the positive UTC data path still must pass.

The owner subsequently accepted ADR-0006, `NY_WALL_PROVISIONAL_V1`, with basis `OWNER_APPROVED_PROVISIONAL`. This explicitly supersedes the provider-confirmation-only dependency above; it does not waive the positive eligible real-source baseline or any source-integrity/quality gate. Provider confirmation remains unverified and is a follow-up, not the sole admission blocker.

Latest owner instruction: leave follow-up changes uncommitted; no push, merge or Stage 1 execution. This supersedes the earlier Stage 0 commit instruction for this follow-up.

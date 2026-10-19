# ADR 0005: Bounded source admission and corrected V2 contracts

Status: Accepted by owner on 2026-10-20 for Stage 0 only.

The owner accepted the initial readiness audit and explicitly authorized the ten corrections. The original master plan remains canonical at `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`. Historical PDFs are retained outside the repository and are not rewritten.

1. Stage 0 verifies representative archives; Stage 1 exhaustively verifies every admitted byte/member before modeling. Availability and integrity are separate states. This deliberately amends BIKE-DG-01 timing, not its final requirement.
2. Ambiguous event times taint candidate buckets; unbounded events taint the partition. Missing endpoints preserve independently valid directional observations but cannot silently become EXTERNAL or zero. Partial historical windows and labels are excluded with denominator accounting.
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

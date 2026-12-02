# Phase D.2 — Deterministic Order-Aware Rebalancing Implementation

Execution update, 2026-11-27: the owner subsequently activated this exact synthetic-only package with “go with it.” D.2 implementation and focused verification are recorded in [phase_d2_report.md](phase_d2_report.md), with the fresh immutable grant/accounting under `data/v2/stage7/lower_manhattan_phase_d2_20261127_v1/`. Use its final closure rather than treating this kickoff as ongoing authority. D.3 remains separately proposed and unstarted.

Historical audit status: the preceding prompt-amendment turn was documentation only and did not activate execution. The later execution instruction supersedes that earlier unstarted checkpoint; it does not renew or alter any older grant.

Use the exact methodological specification and numerical resource grant documented in:

`artifacts/v2/stage7/phase_d1b_temporal_diagnosis.md`

Follow the existing diagnostic, scientific and execution boundaries in:

`artifacts/v2/stage7/phase_d_kickoff.md`

## 1. Approved methodological amendment

Implement the new versioned policy:

`ZONE_ORDERED_HOURLY_V2`

Approve the proposed deterministic departures-first and arrivals-first hourly service recurrences, finite allowed-inventory assignment tables and exact analytical NO_MOVE reference contract.

Use reference provenance:

`EXACT_ANALYTIC_REFERENCE_V2`

This is an explicit scientific-policy amendment, not a correction to a software implementation defect.

Preserve `ZONE_C7_STATION_TOTALS_V1`, its OPTIMAL baseline requirement, legacy heuristic behavior and all previous accepted research results.

## 2. Exact planning formulation

For every integer post-transfer stock from zero through station capacity, compute deterministic 24-hour shortage and overflow totals under both declared orders.

Use the same existing forecast rounding, integer stock, transfer feasibility, allowed arcs and conservation contracts.

For every participating station and both ordering scenarios, require:

- Predicted shortage no greater than its matching analytical NO_MOVE reference.
- Predicted overflow no greater than its matching analytical NO_MOVE reference.

Retain only permitted inventory states in the allowed-assignment table.

NO_MOVE must remain feasible for every valid input, including initially empty, full or demand-imbalanced stations.

Use the exact objective:

`10,001 × sum of shortage and overflow across both orders and all participating stations + integer movement-meter cost`

Scenario weights are exactly one. Movement cost is counted once.

Independently verify objective dominance under the ten-bike and 1,000-meter bounds, including the complete two-scenario native integer domain.

Do not introduce arbitrary reserve percentages, extra objectives, stochastic assumptions or additional tie-breaking solves.

## 3. Additional correctness safeguards

Independently reconstruct and verify the selected inventory states and both deterministic service trajectories.

Do not use the production lookup-table builder as the independent validation oracle.

Check:

- Every service transition.
- Unique deterministic paths for fixed inputs and order.
- Full-window shortage and overflow arithmetic.
- Analytical baseline correctness.
- Allowed inventory-state completeness.
- Physical transfer constraints.
- Exact weighted objective.
- Native integer safety.

For an OPTIMAL result, positive movement costs must ensure that zero transfers are preferred when no primary-score improvement exists.

For a FEASIBLE incumbent, do not accept nonzero movement as beneficial unless independent evaluation confirms a strict primary-score improvement over NO_MOVE.

If an incumbent fails this check, retain it as an unresolved or nonqualifying result. Do not fabricate optimality, automatically retry or silently substitute another plan.

Do not claim unique mathematical transfer solutions when equivalent assignments exist.

## 4. Scientific limitations

Treat departures-first and arrivals-first as two fixed deterministic sensitivities.

Do not claim that they:

- Bound every possible within-hour event interleaving.
- Represent a jointly calibrated forecast uncertainty model.
- Capture linked-trip dependencies.
- Guarantee retrospective service protection.
- Establish actual rider demand or operational availability.

Evaluate whether enforcing protection under both orders substantially restricts permissible inventory states.

Include synthetic fixtures where useful transfers remain possible and where zero movement is the only supported outcome.

Do not weaken the constraints merely to produce nonzero movement.

## 5. Synthetic verification

Implement the focused tests specified in the D.1b report.

Use generated fixtures and independent hand-calculated or enumerated references.

Cover:

- Empty donor with equal same-hour pickups and returns.
- Full receiver with returns preceding pickups.
- Deterministic inventory evolution.
- Prevention of discretionary shortage and overflow allocation.
- Both ordering scenarios.
- Complete NO_MOVE feasibility.
- Useful permitted transfers and zero-movement outcomes.
- Shared donor constraints.
- Capacity and conservation.
- Objective dominance.
- Invalid or missing input handling.
- Native solver status and failure accounting.
- Linked-trip and ghost-return behavior.
- Unchanged retrospective acceptance criteria.
- Legacy policy compatibility.

Report the number and range of allowed inventory states in representative synthetic fixtures to assess unnecessary conservatism.

Run only affected regressions. Reuse compatible earlier verification evidence.

## 6. Exact D.2 resource package for execution activation

Approve all numerical ceilings in Section 10 of the D.1b report, including:

- 1,800 seconds continuous elapsed time covering implementation, tests, verification and handoff.
- One processing worker and one solver worker.
- 60 synthetic native solves, maximum five seconds each.
- 300,000 reserved native milliseconds.
- 100,000 synthetic forecast-cell reservations.
- 20 million derived-work reservations.
- At least two derived units charged per ordered service substep.
- 20 synthetic admissions and 20 synthetic replays.
- 100,000 cumulative admission-input records, maximum 20,000 per call.
- 200,000 cumulative synthetic replay-event outcomes.
- Maximum 100 nodes, capacity 20 and horizon 24 hours per fixture.
- 64 MiB metadata/proof reads.
- 2 GiB aggregate RSS.
- 128 MiB additional disk.
- Existing free-disk and available-RAM reserves.

Create a fresh versioned authorization and accounting namespace.

Demonstrate enforceable accounting for native calls, indirect helper calls, table evaluations, independent verification and failed work before activating those operations.

No automatic retries, refunds, clock resets or reuse of closed allowances.

Stop if any required operation cannot fit within the approved authority.

## 7. Strict synthetic-only boundary

Do not decode authentic forecast projections, candidate trips or event ledgers, including those examined during D.1b.

Do not evaluate the proposed V2 policy on the actual July forecast trajectory during D.2.

Do not execute authentic identity queries, admission, solves or replay.

Do not rescan original source collections.

Do not retrain models, expand forecasting, modify frontend files, install dependencies, perform cleanup, mutate Git or deploy.

Use Goal mode.

## 8. Prepare the next evaluation proposal

If synthetic verification succeeds, prepare a separate D.3 development-evaluation proposal.

Use the existing July experiment only as explicitly labelled development evidence.

Prefer reusing compatible accepted NO_MOVE, HEURISTIC and V1 replay results instead of rerunning them.

Establish compatibility of:

- Source and identity population.
- Recorded event ordering.
- Scenario origin.
- Initial inventory and capacity.
- Graph.
- Event and boundary rules.
- Simulator version.
- Accepted hashes and reader proofs.

Do not assume compatibility without verification.

Predeclare the exact V2 configurations and comparisons before evaluating authentic V2 outcomes. Do not select cases based on which authentic V2 result appears most favorable.

Estimate the smallest required authentic read, scoring, optimization, admission, replay and verification workload.

Prepare an exact separate numerical grant request.

Maintain the existing realized all-station no-worsening criterion.

Zero transfers or identical service outcomes do not establish service improvement.

Subsequent evaluation on distinct windows remains separately gated.

## 9. Deliverables

Return one consolidated D.2 report containing:

1. Implemented policy and reference contract.
2. Exact files created or modified.
3. Mathematical formulation and objective proof.
4. Independent scoring and transfer-validation evidence.
5. Synthetic fixture results.
6. Allowed-inventory-state and conservatism analysis.
7. Solver statuses and regression results.
8. Actual resource consumption and final closure.
9. Remaining methodological limitations.
10. Exact D.3 development-evaluation proposal and numerical grant.

Update PROJECT_STATUS and HANDOFF.

Preserve all accepted and rejected historical research evidence.

Stop after D.2 synthetic verification and preparation of D.3.

D.3 authentic evaluation, geographic expansion and Page 3 implementation require separate explicit approval.

Do not declare the rebalancing problem solved based on synthetic correctness alone.
## 10. Audit amendments: implementation and activation requirements

These clarifications govern the implementation sections above. They do not increase any numerical ceiling or authorize authentic processing.

### Versioned inputs, references and outputs

Bind the V2 contract, both order identifiers, integer rounding, forecast/input hashes, initial inventories, capacities, graph, objective, reference hash and executed-code lineage into the result and cache identity. Reject V1/V2 cross-reading or stale reference reuse. Preserve V1's schema and OPTIMAL-reference requirement. The existing single-scenario C7 validator must not silently validate a V2 result. Use a narrow version-specific result/validator path, reusing unchanged physical-transfer checks where compatible.

Validate complete 24-hour nonnegative finite forecasts and the accepted half-up integer conversion before evaluating tables. Reject missing, malformed or unsafe values; do not clip or fill them. Require integer capacities in [0,20], integer initial stock in [0,K], at most 100 nodes, a move budget at most ten and allowed-arc integer costs in [1,1000]. Preserve exact node populations and forecast-only decision inputs. Bound native domains and intermediate/objective expressions conservatively below the documented safe integer threshold (2^62), before table/model construction; do not rely on floating-point objective equality.

The independent implementation must enumerate every z in [0,K], recompute both paths and their references, and verify both inclusion and exclusion from each allowed table. Checking only the selected row cannot prove table completeness or NO_MOVE feasibility. Reject a mismatched reference population or input hash even when its totals happen to match.

### Native status and benefit classification

INFEASIBLE for valid bounded inputs contradicts the constructive zero-transfer feasibility proof and is an integrity failure to diagnose. MODEL_INVALID is also an integrity failure. UNKNOWN or no incumbent is unresolved; retain native evidence without inventing a plan. A valid FEASIBLE zero-transfer incumbent is a no-improvement outcome, not an integrity failure. A nonzero FEASIBLE incumbent requires independent strict primary-score improvement before it can qualify as a planning improvement; preserve a nonqualifying incumbent without replacement or retry. Native status and forecast-score qualification remain separate from later realized-service acceptance.

A lower summed two-order forecast score is not a measured percentage improvement in rider service. Full-window protection under these two orders neither imposes prefix protection nor proves arbitrary-interleaving or linked-network protection. Keep those limitations explicit in tests, results and the D.3 proposal.

### Continuous clock and charged work

On a separately authorized execution, record the fresh grant start before controller binding, implementation and tests. Its 1,800 seconds includes preparation, stub checks, authentication, verification, publication and handoff; no reset when native work starts. Before any native call, use zero-native-call stubs to establish interception/reservation of direct and indirect calls and fail-closed refusal. Charge failed calls before execution and retain every intent and failure receipt. A process/tool timeout is not proof the worker stopped.

Charge every production and independent table/reference evaluation, selected-trajectory recomputation, cache verification and regression invocation. Each ordered service substep costs at least two derived units; both service substeps in an hour must be counted, for both orders and every evaluated stock. Repeated fixture materialization consumes forecast-cell allowance again; repeated score work consumes derived allowance even when forecasts are reused. Charge schema/output work using declared units before activation. Count legacy fixture solves and indirect helper invocations within the same 60-call/300,000-ms budget. The per-call requested native limit is at most five seconds; native wall time also remains subject to the continuous clock. A five-second solver setting alone is not process-wide enforcement.

All grant categories must be durable and fail closed. Use the existing resource guards and bounded helpers. Aggregate RSS includes child processes; additional disk includes failures, snapshots and scratch. Free disk is at least 10 GiB, available RAM at least 1 GiB at launch and 512 MiB during execution. Reserve final reporting work before exhausting the grant. No hidden unmetered preprocessing, broader suite, authentic fixtures, automatic retry or continued background worker is permitted.

### Stop and next decision

D.2 success means a versioned synthetic implementation and independent correctness evidence within its fresh grant. It does not mean rebalancing effectiveness or Stage 7/Page 3 acceptance. Prepare the D.3 workload and one numeric proposal from metadata and compatible saved descriptors only. If authentic payload inspection is needed to size it, list that as a separately bounded prerequisite; do not perform it during D.2. Preserve all historical grants and failure charges unchanged.

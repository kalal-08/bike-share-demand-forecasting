# Stage 6 Batch 1 completion

**BATCH1_SYNTHETIC_PASS; Stage6 IN_PROGRESS.** No authentic trip, forecast or cached-event rows were read. Batch2/3 and Stage7 have not started.

## Implementation and traceability

- `contracts/optimization.py`: frozen forecast-only inputs, complete24-hour points, decimal half-up rounding, cost units and bounded integer domains/objective.
- `operations/optimizer.py`: exact C7 hourly stock/slack model, outgoing<=initial stock, simultaneous capacity, fleet and move-budget constraints. Native status preserved; no invented timeout or incumbent.
- `operations/heuristic.py`: one deterministic cumulative-pressure/cheapest-arc heuristic. NO_MOVE and HEURISTIC fixed vectors are scored by the same C7 model.
- `operations/validation.py`: independent simultaneous-vector and hourly-surrogate reconstruction, integer/arc/budget/capacity checks and exact objective proof.
- `operations/compare.py`: atomic frozen plans, policy-name/no-move binding, accepted cache, dead PID/create-time/version/input-matched recovery, planning/evaluation firewall, common offers, policy-specific post-stock/evaluation hashes and hourly synthetic inventory timelines.
- Existing Stage4 reader: selected authorized members and planning columns only, charged forecast row/file reads, producer/scientific receipt checks retained. Future labels are forbidden; unselected test days are not authenticated/decoded. Original no-selection calls retain their behavior.
- Existing Stage5 seams: SOURCE_MONTH_SUBSET_V1 with explicit months/provenance; old February/SYNTHETIC payloads remain unchanged. Accepted producer files were not rewritten.

## Validation

Final focused command in `batch1_closure.json`: **49 passed in16.83seconds**, including impacted Stage4 publication and Stage5 cache/extraction regressions. Fresh review found dead-writer recovery and policy-label swapping defects; both were reproduced and fixed. Abrupt process exit, preserved live/unknown locks and reuse of completed native checkpoints passed.

Installed OR-Tools 9.15.6755 on Python3.13.7 produced native OPTIMAL, INFEASIBLE and MODEL_INVALID in small fixtures. FEASIBLE/UNKNOWN mapping/no-incumbent behavior was tested at the response boundary; no actual timeout-incumbent race is claimed.

The independent transfer/slack enumeration found a synthetic optimum2; native optimization agreed. NO_MOVE surrogate=200. An immutable toy three-plan/replay bundle and cache proof are accepted under the linked local manifest. Toy replay intentionally differs from its forecast: lower surrogate cost does not guarantee better replay service.

## Accounting and limits

Executed tests/proof commands: 64.308/1800seconds, including failures. Native calls: 138/200. Configured solver-time reservations: 34.500/600seconds, no refunds. Synthetic rows: 12,768/200,000. Metadata/hash reservations: 52,835,294/67,108,864 bytes, including a conservatively charged48MiB allowance recorded when instrumentation was tightened; not measured device I/O. Peak observed RSS: 349,896,704 bytes; workspace peak: 2,826,128 bytes. Sampling does not prove an instantaneous maximum.

All authentic row/identity-query counters remain zero. Failed commands, grant and code snapshots are retained. No cleanup, dependency changes, database writes, Git mutations, model fitting or later-batch execution occurred. Original V1 and accepted Stages1â€“5 remain preserved. Broader passing suites/source scans were not repeated.

## Remaining decision

The Stage2 metadata producer stores independent coordinate bounds, not paired observed positions. No authentic coordinate row was inspected. Generic optimization is implemented, but authentic geometry/cost/weight selection remains conditional. See `next_pilot_proposal.md` for one consolidated route/grant decision. `stage7_analytical_contract.md` is a draft interface, not authentic frontend data or public rights clearance. No July trajectory eligibility, full Stage6 PASS or Stage7 readiness is claimed.

Closure consistency passed across 500 original fingerprints: only the seven authorized compatibility/validator sources and three handoff documents changed. Prior Stage4/5 accepted-manifest hashes are unchanged. Final cumulative execution=68.761s; final metadata/hash reservations=61,838,542 bytes, including conservative closure headroom. No tests/data processing repeated during closure.

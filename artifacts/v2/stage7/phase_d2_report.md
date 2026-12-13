# Phase D.2 — deterministic ordered-service synthetic implementation

## Verdict and scope

**PASS_SYNTHETIC_IMPLEMENTATION_ONLY.** The versioned `ZONE_ORDERED_HOURLY_V2` implementation and its independent validator passed the approved synthetic checks. This does not establish authentic service improvement, retrospective no-worsening, physical station availability, Stage 7 completion or Page 3 readiness for operational recommendations. D.3 has not started.

The owner activated the amended kickoff with “go with it.” The fresh grant began before binding and implementation; its immutable authorization, all attempts, executed revisions, native-call intents/receipts, accounting, reader proof and closure are retained in `data/v2/stage7/lower_manhattan_phase_d2_20261127_v1/`. The original 1,800-second clock and all numerical ceilings were retained. No D.1b or Phase B/C allowance was borrowed.

## Implemented formulation

`ordered_policy.py` is a separate V2 entry point. Existing V1, the legacy heuristic, admission and event replay are unchanged. Typed `PlanningInputs` preserve the existing complete 24-hour finite nonnegative forecasts and decimal half-up rounding. The V2 domain fixes at most 100 nodes, capacity at most 20, seed 1, one solver worker, at most ten moved bikes and positive integer allowed-arc meter costs at most 1,000.

For each integer post-transfer stock `z` from zero through capacity, the implementation computes the full 24-hour path under departures-first (DF) and arrivals-first (AF). Each path greedily serves the first service type up to available stock/space, then serves the other, propagating the resulting stock. Four exact totals are retained: DF shortage/overflow and AF shortage/overflow. References at the original stock have provenance `EXACT_ANALYTIC_REFERENCE_V2`; no native OPTIMAL status is fabricated for analytical arithmetic.

The allowed table includes exactly those stocks whose four totals are each no greater than their matching NO_MOVE references. Initial stock is always included. CP-SAT jointly chooses transfers and permitted post-transfer stocks, preserving allowed arcs, shared budget, outgoing no greater than initial stock, capacity and fleet conservation. Incoming bikes cannot finance additional outgoing transfers.

The objective is exactly `10001 * sum(all four station totals) + movement-meter cost`. Scenario weights are one; movement is counted once. Movement cost is at most `10 * 1000 = 10000`, so a one-unit primary-score improvement dominates every allowed movement-cost change. Native expression bounds conservatively include both scenarios and the sum of arc-variable domains, below `2^62`. Integer objectives are reconstructed independently; a reported floating-point best bound is descriptive, not the equality oracle.

Positive movement costs exclude movement on a primary tie for an OPTIMAL solution. A nonzero FEASIBLE incumbent qualifies only with strict independently verified primary improvement. UNKNOWN remains unresolved; INFEASIBLE for valid inputs contradicts constructive NO_MOVE feasibility, and MODEL_INVALID is an integrity failure. No fallback or extra tie-breaking solve is substituted.

## Independent verification and cache

`ordered_validation.py` implements service transitions independently using explicit rejection/overflow arithmetic. It does not call the production trajectory or table builder. It enumerates every stock, checks every included and excluded row, reconstructs the reference, checks each selected transition, verifies all physical transfers and recomputes the exact objective.

Bindings include planning inputs, source forecast hash, version, both orders, rounding, implementation/library lineage, analytical reference and complete table hashes. V1/V2 caches cannot be interchanged. The immutable planning publisher persists tables, native result and independent verification before its planning acceptance descriptor. Its normal reader authenticates and independently validates retained content with no solve. Partial checkpoints and stale lineage fail closed. Planning acceptance is explicitly not replay acceptance.

## Synthetic evidence and conservatism

The broad focused run passed **45 tests**. After review-driven controller fixes and a conservative native-domain tightening, **eight targeted checks passed**. Six legacy checks were then repeated under complete frozen helper/test lineage. This is 59 passing executions across 49 distinct collected cases; ten were justified rechecks. The large 100-node/capacity-20 table test was not repeated. Existing unaffected passing evidence was reused.

Evidence covers hand-calculated DF/AF transitions, complete tables, an independently enumerated joint transfer optimum, zero capacity, severe initial imbalance, shared donors, no incoming reuse, malformed/missing/unsafe forecasts, objective dominance, status handling, tampering, partial-cache refusal, normal cache reads, legacy heuristic/reference behavior, unchanged all-station retrospective criteria, linked returns and ghost-return suppression.

Generated support examples (also retained as `synthetic_support_analysis.json` under the final targeted test directory):

| Fixture | Station | Allowed stocks | Interpretation |
|---|---|---|---|
| Useful transfer | A and B, capacity 4 | 0–4 each | A can supply two bikes; the independent joint optimum costs two meter-units and removes the forecast shortage. |
| Equal same-hour pickups/returns | A initially 0 | 0–1 | The AF no-overflow reference limits extra stock. |
| Equal same-hour pickups/returns | B initially 4 | 3–4 | The DF no-shortage reference limits donations; exactly one transferred bike improves the joint score. |
| Donor needs its last bike | A initially 1 | 1–4 | Donating the last bike is forbidden; zero transfers is the optimum. |
| Zero capacity | A | 0 only | NO_MOVE remains feasible. |

Two orders can restrict feasible stocks substantially; these examples demonstrate that restriction rather than concealing it. They neither prove unnecessary conservatism on authentic data nor guarantee protection for every possible within-hour interleaving, linked-trip outcome, forecast error or time prefix. No threshold was relaxed to obtain movement.

## Controller, failures and accounting

The controller reuses the existing sampled resource guard and synthetic native interception. Before native work, stubbed checks prove reservation/refusal with zero native solves. Tests additionally prove native Arrow/DuckDB refusal using nonexistent paths, indirect replay-alias outcome accounting and retained charges on a failing native stub. SQLite access is denied; authentic data paths are blocked. One exclusive worker lock prevents concurrent activation and is retained as a completed-owner receipt after a finished attempt.

A fresh-context review found three controller gaps: native-reader blocking, complete helper/test snapshots and indirect replay outcome accounting. All were corrected and covered by focused checks. The follow-up review found no further material issue. No authentic operation used the earlier gaps; the earlier replay fixtures used the directly counted path.

Preserved early attempts include a launcher import failure, the expected missing-module RED check and an incorrect fixture expectation that assumed no movement. Independent arithmetic showed a valid one-bike move in that fixture; its expected value was corrected. These revisions consumed charges and retained executed snapshots. No failed native call was automatically retried, no counter was reset and no failure was refunded.

Before final reporting reservations: 18 native solves / 4,500 requested native milliseconds, 9,118 forecast cells, 7,604,270 derived units, four admissions / 18 input records, four primary replays / 22 outcomes and 6,053,345 metered metadata bytes. Final proof/report reserves, exact continuous elapsed time, sampled peak resources and final inclusive disk footprint are authoritative in `closure.json`; do not replace them with this earlier checkpoint. Native requested time is not total engineering time. The broad test phase took 279.49 seconds; the targeted phase took 12.08 seconds. Durable fine-grained table accounting contributed substantial overhead in the large synthetic fixture; it is not an authentic full-zone runtime estimate.

No authentic forecast/candidate/ledger payload, identity query, original source scan, retraining, frontend change, dependency installation, cleanup or Git mutation occurred. Compact accepted descriptors were inspected only to size the following proposal; they do not authorize payload interpretation.

## D.3 development proposal — not approved or executed

Predeclare exactly three V2 configurations: the same July 15, 2026 04:00 UTC 35-ID component, 408 arcs, 24 hours, capacity 20, ten-bike budget and initial stocks 6, 10 and 14. Retain graph hash `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`. This is inspected July development evidence, not independent effectiveness validation. Freeze all three V2 plans before accessing evaluation-only outcomes; do not replace a plan after its outcomes are known.

Reuse existing NO_MOVE, HEURISTIC and V1 results only after authenticating the accepted Phase C root `accb45af1b0bf23cf82ded7030a57c66d6532ed957444690f44e0bafb5e9e34e` and proving the same population, identity vintage, event order, origin, synthetic initial stock/capacity, graph and simulator/boundary/ghost-return rules. Policy hash differences are expected for V2; compare explicit physical/evaluation contracts rather than pretending the hashes are identical. Old policies require zero new solves/replays. Their accepted output descriptors and compact summaries may be reused; source trips must not be rescanned.

The 18,146,281-byte `classified_candidates.json` is not pinned by the accepted Phase C manifest. A newly computed hash would not prove historical provenance. Do not trust it automatically. First establish a previously authenticated descriptor/derivation chain, or regenerate only classification from the accepted 3,048,977-byte/19,492-row candidate object and the pinned newest-to-oldest identity chain. This is not new trip extraction. Never decode candidate/forecast bodies under D.2 to resolve this gap.

The planning projection has 1,767,282 bytes and 1,680 selected cells, pinned by Phase A completion verification. All 24 identity descriptors total 10,421,243,904 bytes; saved Phase C authentication anchors may avoid redundant hashing only if descriptors and metadata still match. If reauthentication does not fit the grant, stop. Reclassification is conditional; do not perform it if a valid historical classification proof is established.

Proposed single fresh D.3 grant, conditional on controller/schema integration and zero-native stub preflight:

| Category | Ceiling |
|---|---:|
| Continuous wall time, including integration, tests, all verification/publication/handoff | 1,800 seconds |
| Processing / solver workers | 1 / 1 |
| Authentic V2 native solves / requested native milliseconds | 3 / 15,000; at most five seconds each |
| New primary replays / primary event outcomes | 3 / 65,124 |
| Independent ledger-verification event visits, including reuse checks | 400,000 |
| Admissions / cumulative input records | 12 / 233,904; at most 20,000 per call |
| Candidate source rows | 19,492 once; zero original Stage 1 trip reads |
| Forecast-cell reservations | 10,080 |
| Total derived-work reservations, including both independent table passes and all cache work | 20,000,000 |
| Candidate/forecast/retained-result payload envelope, excluding separately charged identity descriptors | 256 MiB |
| Authentication/proof bytes / metadata bytes | 20 GiB / 64 MiB |
| Conditional identity keys / returned rows | 19,492 / 19,492 |
| Conditional key-generation probes / bounded SELECTs | 467,808 / 936 (24 times at most 39 batches of 500) |
| Conditional cumulative SQLite descriptor-input charge | 10,421,243,904 bytes; not a measured physical-page-read estimate |
| Aggregate RSS / additional disk including failures | 2 GiB / 256 MiB |
| Minimum free disk / launch RAM / running RAM | 10 GiB / 1 GiB / 512 MiB |
| New source extraction, refits, expansion, automatic retries, frontend, cleanup, Git or deployment | 0 |

These ceilings are not measured sufficiency. A controller must reconcile its actual reservation model, retained/new/scratch coexistence and input authentication before activating authentic operations. Three new V2 primary replays fit only if old baselines remain reusable; otherwise stop for the smallest amendment. If future integration needs native synthetic test calls, those need explicit separate numeric provision; none is hidden within the three authentic solves.

Report exact per-node pickup/return numerators and denominators, suppressed returns, absolute failure deltas, relative reductions and success-rate percentage-point changes (N/A when undefined). Keep the unchanged criterion: no participating node worsens either failure count and at least one strictly improves. Zero movement, matching totals or improved aggregate scores alone demonstrate no service benefit. Retain negative cases and continue predeclared valid cases within the grant. Separate independent-window evaluation, expansion and Page 3 implementation remain gated after this development decision.

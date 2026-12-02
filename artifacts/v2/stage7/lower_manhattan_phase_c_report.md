# Lower Manhattan Phase C — authentic development evaluation

## Verdict — 27 November 2026

**PHASE_C_RESEARCH_EVALUATION_COMPLETE. Service improvement under the required retrospective criterion was not demonstrated: 0 of 6 tested transfer policies qualified.** All three NO_MOVE baselines, three legacy HEURISTIC plans and three protected OPTIMIZED plans were generated, independently verified, replayed and retained. Every native solve returned OPTIMAL. Every one of the 105 optimized station/case forecast-surrogate checks passed, but every transfer policy worsened at least one real-replay station outcome.

Each rejected move is labelled: **“This tested move fails the no-worsening criterion.”** No replacement plan was selected, no future-informed prospective fallback was issued, and rejected results did not stop the remaining predeclared cases. There were no retries, extra solves, model changes, source rescans, forecast expansion or frontend changes.

Accepted immutable evaluation bundle: `data/v2/stage7/lower_manhattan_phase_c_20261127_v1/accepted.json`. SHA-256: `accb45af1b0bf23cf82ded7030a57c66d6532ed957444690f44e0bafb5e9e34e`. This accepts the completeness/integrity of the research evaluation, not the transfer plans as successful operational recommendations, full Stage 7 completion or public deployment.

## Frozen scope and accounting gate

The approved input is the exact 35-ID Lower Manhattan component, 408 directed arcs and graph hash `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`, at `2026-07-15T04:00:00Z` for 24 hours. Capacity is synthetic 20 at every node. Stocks 6, 10 and 14 are three controlled sensitivities, each with a shared ten-bike transfer budget. They are not three independent historical windows.

The original clock started before controller binding. Stubbed checks verified native-call reservations/refusal, admission inputs, primary replay outcomes, independent verification and SQLite descriptor accounting using fake functions, with **zero native test solves**. A second check ran in the final preflight after controller refinements; both checks consumed derived work and metadata authority, not authentic solver slots. Existing Phase B native tests were not rerun. The controller, critical code, exact case set and versioned policy were frozen before authentic reads.

All nine plans were frozen before opening the candidate cache or querying identity generations. The run reused the retained 1,680-cell planning projection; three applications charged 5,040 cells and 5,301,846 bytes. Actual model fit and calibration availability were checked from pinned small Stage 4 metadata, without opening its original forecast Parquet. The original trip collection was not reopened.

Policy `ZONE_C7_STATION_TOTALS_V1` retained the approved whole-window per-node shortage/overflow limits and objective `10,001 × (shortage + overflow) + movement-meter cost`. The legacy heuristic implementation was unchanged. Simulations used identical pre-transfer stock within a case, followed by each policy's own post-transfer stock, with matched trip populations and unchanged event/boundary/ghost-return rules.

## Identity, admission and exact population

| Item | Observed |
|---|---:|
| Complete candidate input | 19,492 |
| Distinct pinned identity keys examined/returned | 19,492 / 19,492 |
| Representative identity classifications | 19,492 |
| Admitted linked trips | 19,448 |
| Eligible internal trips | 2,213 |
| Eligible inflows / outflows | 8,292 / 8,943 |
| Excluded pre-origin underway trips | 23 |
| Excluded unresolved-endpoint trips | 21 |
| Excluded directional endpoints: pickups / returns | 19 / 25 |
| Unresolved-time records in this candidate population | 0 |
| Offered pickup events / offered return events, every policy | 11,156 / 10,504 |
| Offered events per replay | 21,660 |

Exact reconciliation: `19,492 = 19,448 + 23 + 21` and `19,448 = 2,213 + 8,292 + 8,943`. Identity representativeness did not override endpoint or underway exclusions. No candidate was truncated to fit admission. The excluded pre-origin-arrival diagnostic is `23 / 10,527`; it is not a calendar-completeness measure.

The preflight derived a conservative event bound of `19,492 + 2,216 = 21,708`: both-network candidates offer at most two endpoints, all other candidates at most one. This tightened workload sizing without changing the approved 350,856-outcome ceiling or any scientific rule. The actual nine primary replays charged 194,940 event outcomes. Independent and cached checks were separately charged as derived work.

## All nine measured policy outcomes

Pickup success denominator is **11,156 offered pickups** for every row. Offered returns are **10,504** for every row. Return success uses attempted returns, excluding suppressed dependent returns; both denominators and suppression are shown rather than silently equated.

| Initial stock | Policy | Successful pickups / offered | Failed pickups | Successful returns / attempted | Full-dock returns | Suppressed returns |
|---:|---|---:|---:|---:|---:|---:|
| 6 | NO_MOVE | 9,388 / 11,156 | 1,768 | 9,393 / 10,136 | 743 | 368 |
| 6 | HEURISTIC | 9,387 / 11,156 | 1,769 | 9,391 / 10,132 | 741 | 372 |
| 6 | OPTIMIZED | 9,391 / 11,156 | 1,765 | 9,396 / 10,140 | 744 | 364 |
| 10 | NO_MOVE | 9,491 / 11,156 | 1,665 | 9,360 / 10,157 | 797 | 347 |
| 10 | HEURISTIC | 9,488 / 11,156 | 1,668 | 9,352 / 10,156 | 804 | 348 |
| 10 | OPTIMIZED | 9,490 / 11,156 | 1,666 | 9,359 / 10,157 | 798 | 347 |
| 14 | NO_MOVE | 9,582 / 11,156 | 1,574 | 9,315 / 10,173 | 858 | 331 |
| 14 | HEURISTIC | 9,580 / 11,156 | 1,576 | 9,313 / 10,172 | 859 | 332 |
| 14 | OPTIMIZED | 9,580 / 11,156 | 1,576 | 9,313 / 10,173 | 860 | 331 |

For example, stock-6 optimized pickup success is `9,391 / 11,156 = 84.1789%`; attempted-return success is `9,396 / 10,140 = 92.6627%`. These are simulated offered-trip outcomes under the declared stock/graph/source assumptions, not measured service availability, unmet real-world demand or revenue.

### Changes against the matching NO_MOVE baseline

Positive count deltas mean more failures. Positive relative reduction means fewer failures. Percentage-point changes refer to success rates and use each policy's reported numerator/denominator. Undefined rates/relative reductions are `N/A`, never zero; all aggregate denominators in this run are nonzero.

| Stock | Policy | Failed-pickup delta | Full-return delta | Pickup failure reduction % | Full-return reduction % | Pickup success change, pp | Return success change, pp |
|---:|---|---:|---:|---:|---:|---:|---:|
| 6 | HEURISTIC | +1 | −2 | −0.0566 | +0.2692 | −0.0090 | +0.0168 |
| 6 | OPTIMIZED | −3 | +1 | +0.1697 | −0.1346 | +0.0269 | −0.0070 |
| 10 | HEURISTIC | +3 | +7 | −0.1802 | −0.8783 | −0.0269 | −0.0697 |
| 10 | OPTIMIZED | +1 | +1 | −0.0601 | −0.1255 | −0.0090 | −0.0098 |
| 14 | HEURISTIC | +2 | +1 | −0.1271 | −0.1166 | −0.0179 | −0.0107 |
| 14 | OPTIMIZED | +2 | +2 | −0.1271 | −0.2331 | −0.0179 | −0.0197 |

Do not interpret fewer full-dock returns caused by increased dependent-return suppression as an unqualified service benefit. For stock-6 HEURISTIC, suppression increased from 368 to 372 while two fewer full returns were counted; pickup failures also rose. The optimized stock-6 case produced more successful pickups and returns but still increased full-dock returns and failed the all-station criterion.

### Station-level retrospective classification

“Worsened” takes precedence when either failure count increases, even if the other improves. “Improved” means neither worsens and at least one improves. “Unchanged” means both counts match. Each row covers all 35 nodes.

| Stock | Policy | Improved | Unchanged | Worsened | Whole-network qualifier |
|---:|---|---:|---:|---:|---|
| 6 | HEURISTIC | 4 | 26 | 5 | FAIL |
| 6 | OPTIMIZED | 4 | 28 | 3 | FAIL |
| 10 | HEURISTIC | 2 | 29 | 4 | FAIL |
| 10 | OPTIMIZED | 1 | 31 | 3 | FAIL |
| 14 | HEURISTIC | 3 | 26 | 6 | FAIL |
| 14 | OPTIMIZED | 1 | 28 | 6 | FAIL |

`per_station_results.csv` in the run namespace contains all **315 station-policy rows**, including initial/post-transfer bikes and empty docks, sent/received bikes, both surrogate/reference totals, exact service denominators, changes and each station's retrospective status. It was derived from accepted compact summaries and retained plan outputs, with no additional source parsing, admission, solve or replay. Its 105 optimized station/case checks all satisfy both forecast-surrogate bounds; that does not certify replay non-worsening.

## Transfers, surrogate objectives and native status

Every row below has native status **OPTIMAL**, so the reported optimum has no nonzero optimality gap. Movement cost is an integer geodesic-meter proxy multiplied by moved bike quantities, not a truck-route cost or money.

| Stock | Policy | Bikes moved | Movement cost | Surrogate shortage | Surrogate overflow | Weighted objective |
|---:|---|---:|---:|---:|---:|---:|
| 6 | NO_MOVE | 0 | 0 | 170 | 163 | 3,330,333 |
| 6 | HEURISTIC | 10 | 1,653 | 170 | 172 | 3,421,995 |
| 6 | OPTIMIZED | 10 | 2,868 | 160 | 153 | 3,133,181 |
| 10 | NO_MOVE | 0 | 0 | 154 | 228 | 3,820,382 |
| 10 | HEURISTIC | 10 | 1,953 | 154 | 237 | 3,912,344 |
| 10 | OPTIMIZED | 10 | 2,320 | 144 | 218 | 3,622,682 |
| 14 | NO_MOVE | 0 | 0 | 142 | 312 | 4,540,454 |
| 14 | HEURISTIC | 9 | 2,554 | 136 | 306 | 4,422,996 |
| 14 | OPTIMIZED | 10 | 2,176 | 136 | 302 | 4,382,614 |

The protected optimizer improved its aggregate predicted objective in all three configurations while protecting every station's two predicted totals. Observed replay outcomes did not follow those guarantees. This is evidence of a surrogate-to-replay gap in this development experiment, not evidence that safeguards were omitted or that a positive operational result was achieved. Hourly net-flow approximation, within-hour linked-event ordering, external flows and synthetic stock are relevant limitations; this run does not isolate their causal contributions.

## Independent verification, publication and recovery evidence

1. `execution_frozen.json`, `resource_preflight.json` and the zero-native-solve controller receipt bind the executed revision, exact cases and enforceable accounting. The original grant timestamp was never reset.
2. `plans_frozen_before_events.json` records all nine solve reservations with zero candidate rows/identity SELECTs at the freeze boundary. Every baseline was OPTIMAL and independently valid. All protected plans passed the independent C7 arithmetic and per-node safeguards.
3. Each policy checkpoint retains original linked-event facts, exact offered-population hash, transfer-plan hash, independent ledger validation, capacity/conservation proof and inventory timeline. All policies within a case use the same offered population and pre-transfer configuration. Return suppression and exclusions are retained explicitly.
4. Cached-result evaluation repeated the prescribed admission/independent checks, but executed zero new solves, primary replays or original-source parsing. These checks consumed the approved 24-admission/15M-derived envelope rather than being treated as free work.
5. `independent_verification.json` and `candidate_verification.json` were durable before acceptance. The normal result reader verified the exact candidate-manifest bytes and all compact output/proof bindings. Only then were those same bytes atomically renamed to `accepted.json`; `accepted_reader_receipt.json` records zero extra processing. No incomplete candidate was published as accepted.
6. All three cases completed, including rejected findings. There were no failed authentic attempts or automatic restarts. Every prior Phase A/B failure and charge remains unchanged. No cleanup was performed.

## Measured cost and final accounting

| Phase | Measured seconds |
|---|---:|
| Final controller checks/preflight | 0.9193 |
| Planning projection and all nine plans | 3.7889 |
| Candidate authentication, identity authentication/query and classification | 26.4555 |
| Nine primary replays plus independent/cached verification | 64.4357 |
| Reader verification and atomic acceptance | 0.2988 |
| End-to-end worker | **96.0348** |
| Original activation to accepted-result closure, including binding time | **463.5761** |

Final reporting/handoff continues under the same original clock and adds only charged output-metadata/report work, not authentic processing. `closure.json` preserves worker acceptance accounting; `final_handoff_closure.json` records final cumulative reporting charges and total clock. No new clock or authority was created.

Final verified handoff closed at **834.9319 seconds (13 minutes 55 seconds)** from the original activation. Final counters are **10,441,490 derived units**, **10,583,061,214 authentication/proof bytes** and **7,210,544 metadata bytes**; all other accepted-result counters below are unchanged. The normal reader also passed at the final accepted pathname, with existing atomic-rename hash/file-metadata proof reused and no extra solve, admission, primary replay or source parsing. The final sampled code/report-inclusive disk peak was170,498,369 bytes; the retained namespace was170,103,628 bytes before the small final handoff receipt. All caps were respected and no execution worker remains active.

Worker peak aggregate RSS was **409,436,160 bytes (390.47 MiB)**; sampled new-disk peak was **170,053,807 bytes (162.18 MiB)**. Minimum available RAM/free disk were 9,265,586,176 / 65,724,157,952 bytes. These measurements cover the worker including children. New code/reports and final receipts are additionally bounded at handoff; retained original data is not copied.

| Counter at accepted-result closure | Charged | Grant ceiling |
|---|---:|---:|
| Candidate rows / input bytes | 19,492 / 3,048,977 | 58,476 / 16 MiB |
| Retained forecast cells / input bytes | 5,040 / 5,301,846 | 10,080 / 8 MiB |
| Identity keys / returned-row reservations | 19,492 / 19,492 | 19,492 / 19,492 |
| Identity probes / SELECTs | 58,476 / 117 | 500,000 / 1,000 |
| Identity query input descriptor bytes | 1,722,912,768 | 10 GiB |
| Authentication/proof bytes | 10,581,028,050 | 12 GiB |
| Metadata bytes | 4,875,959 | 64 MiB |
| Admissions / input-record reservations | 24 / 467,808 | 24 / 467,808 |
| Native solves / reserved milliseconds | 9 / 45,000 | 9 / 45,000 |
| Primary replays / outcomes | 9 / 194,940 | 9 / 350,856 |
| Derived work | 10,409,990 | 15,000,000 |
| Additional native testing / automatic retries | 0 / 0 | 0 / 0 |

All 24 identity files were hash-authenticated conservatively; only the newest three generations required query connections before all requested keys resolved. Authentication bytes and SQLite descriptor reads are separate charges, not measurements of physical page I/O. Report-table derivation and final metadata checks increase only the permitted final reporting counters; final receipts remain authoritative. No charges were reset or refunded, and no closed Phase A/B allowances were borrowed.

## Conclusion and remaining limitations

The implementation/evaluation pipeline worked within the grant, but **none of these six transfer plans is supported as satisfying the required realized-service protection rule**. Do not promote a successful rebalancing percentage or revenue claim from this result, and do not use the observed failures to retrospectively generate a different prospective plan.

The evidence is one previously inspected July snapshot window, 35 recorded IDs and synthetic stock/capacity/geometry. It does not establish physical station identity, calendar-total demand, real inventory, year-round behavior, ten-zone coverage, routing feasibility or arbitrary Page 2 station/date support. A change in stock is a sensitivity of the same event population, not a new independent trial. Forecast-surrogate and linked-event outcomes must remain visibly separate.

The result warrants a separate methodology/validation decision before broader service-benefit claims or expansion. Any new forecast target, altered surrogate, fresh evaluation window, zone expansion or Page 3 build requires separately approved scope and numeric authority. No such work starts from this report. Preserve the rejected results and present the limitations honestly.

## Changed files

Created `scripts/stage7_zone_execute.py`, the private Phase C authorization/controller checks/code snapshots/plans/identity classifications/policy checkpoints/verification/accepted outputs, this report, and the per-station reporting export. Updated current proposal/status/handoff pointers. Existing production zone policy, legacy heuristic, accepted Stages 1–6, Phase A/B artifacts and locked frontend pages were preserved. No Git or external-system mutations occurred.

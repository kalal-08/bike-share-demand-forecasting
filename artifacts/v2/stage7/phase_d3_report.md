# Phase D.3 — ordered V2 July development evaluation

## Verdict

**DEVELOPMENT_EVALUATION_COMPLETE; SERVICE_IMPROVEMENT_NOT_DEMONSTRATED (0/3 V2 cases).** All three V2 solves returned OPTIMAL and selected zero transfers. Corresponding accepted NO_MOVE replays were independently verified and reused. There were **zero new primary replays**, no replacement plans and no automatic retries. All 35 stations have identical V2 and NO_MOVE service outcomes in each case: zero improved, 35 unchanged, zero worsened. The strict criterion requires improvement as well as no worsening; unchanged outcomes do not qualify.

Accepted results preserve the negative finding. Acceptance establishes evaluation integrity, not successful operational recommendations or full Stage 7 completion. July informed policy development and is not independent validation. Results are simulated recorded-trip service outcomes under synthetic inventories/capacities, not actual attempted demand, historical availability or demonstrated operational benefit.

## Frozen scope and scientific contract

Lower Manhattan's same 35 recorded IDs and 408 directed arcs, graph `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`, July 15, 2026 at 04:00 UTC for 24 hours, capacity 20 and stocks 6/10/14, each with a ten-bike budget. Configurations were bound to the saved Phase C case-set hash, and the derived exact arc list/costs were checked, not merely its size or point hash.

`ZONE_ORDERED_HOURLY_V2` and `EXACT_ANALYTIC_REFERENCE_V2` are unchanged from D.2. All three forecast-only plans, references, complete tables and independent proofs froze before candidate, identity classification or realized-result access. Native seed 1 and one solver worker were retained. No recurrence, protection rule, forecast, threshold, movement budget or stock configuration was tuned during D.3.

## Comparator compatibility and classification

Phase C root `accb45af1b0bf23cf82ded7030a57c66d6532ed957444690f44e0bafb5e9e34e` authenticated. All nine old evaluation payloads were authenticated/read once, their evaluation/population/post-stock bindings checked, independently validated and reconciled with accepted per-station summaries. No old policy was solved or replayed. All prior executed-code hashes were checked, including admission, simulator, independent validator, source/identity helpers and contracts.

The unpinned `classified_candidates.json` was not trusted or read. Only classification was regenerated from the pinned 19,492-row/3,048,977-byte retained candidate projection and exact identity generations. Original trips and forecast Parquet were not reopened. The older identity authentication checkpoint lacked an independent accepted descriptor, so all 24 identity files were authenticated once under the fresh grant. No duplicate copy or identity rebuild was made.

The newest-to-oldest lookup examined 19,492 keys and returned 19,492 decisions, using 58,476 key-generation probes and 117 SELECTs. SQLite descriptor-input charges were 1,722,912,768 bytes; this is a conservative opened-file descriptor charge, not measured physical disk-page traffic. Every case reconciled to 19,448 admitted trips, 21,660 ordered events, 11,156 offered pickups and 10,504 offered returns. Source/identity vintage, event ordering, post-transfer inventories and linked-return suppression matched accepted Phase C results exactly.

Old comparator admission projections were rebound only to their proven post-scenario hashes and independently reconstructed from the authenticated trips; they were not readmitted or simulated. Three base admissions sufficed. Since every V2 plan has zero transfers, its replay reference is the exact corresponding original NO_MOVE record, retaining that record's original scenario/hash rather than fabricating a newly executed result.

## Twelve-policy comparison

Pickups show successful/offered; returns show successful/attempted. Each row has 10,504 offered returns. Suppressed dependent returns are separate from attempted returns and are not successful returns. OPTIMIZED is the original protected V1 policy.

| Initial stock | Policy | Bikes moved | Successful pickups | Unsuccessful pickups | Successful returns | Full-dock returns | Suppressed returns |
|---|---|---:|---:|---:|---:|---:|---:|
| 6 | NO_MOVE | 0 | 9388/11156 | 1768 | 9393/10136 | 743 | 368 |
| 6 | HEURISTIC | 10 | 9387/11156 | 1769 | 9391/10132 | 741 | 372 |
| 6 | OPTIMIZED | 10 | 9391/11156 | 1765 | 9396/10140 | 744 | 364 |
| 6 | ORDERED_V2 | 0 | 9388/11156 | 1768 | 9393/10136 | 743 | 368 |
| 10 | NO_MOVE | 0 | 9491/11156 | 1665 | 9360/10157 | 797 | 347 |
| 10 | HEURISTIC | 10 | 9488/11156 | 1668 | 9352/10156 | 804 | 348 |
| 10 | OPTIMIZED | 10 | 9490/11156 | 1666 | 9359/10157 | 798 | 347 |
| 10 | ORDERED_V2 | 0 | 9491/11156 | 1665 | 9360/10157 | 797 | 347 |
| 14 | NO_MOVE | 0 | 9582/11156 | 1574 | 9315/10173 | 858 | 331 |
| 14 | HEURISTIC | 9 | 9580/11156 | 1576 | 9313/10172 | 859 | 332 |
| 14 | OPTIMIZED | 10 | 9580/11156 | 1576 | 9313/10173 | 860 | 331 |
| 14 | ORDERED_V2 | 0 | 9582/11156 | 1574 | 9315/10173 | 858 | 331 |

For V2 versus NO_MOVE, absolute failure deltas, relative failure reductions and pickup/return success-rate percentage-point changes are all **zero** for every stock sensitivity. Rates with undefined denominators are stored as null/N/A; no zero-denominator relative percentages are invented. Offered-return success can be computed separately from the reported explicit numerators/denominators; the displayed return success rate is conditional on an attempted return.

All 420 station/policy/case rows, initial/post-transfer bikes, capacity, denominators, suppressed outcomes and failure deltas are in `per_station_results.csv`. `comparison_summary.json` retains the complete node metrics, transfer vectors, movement costs, native statuses, old applicable surrogate objectives and V2's DF/AF scores. V1's single-surrogate objective and V2's combined two-order objective are not comparable service metrics.

## Why V2 selected no movement

In **every stock case, 34/35 stations permit only their original stock** under the four per-node forecast protections. Only `5788.15` permits a wider range (1 through 19). Fleet conservation forces that remaining station to retain its original stock too. Thus no redistribution of post-transfer stock is feasible. Positive movement costs make needless circulation suboptimal. No additional optimizer, larger solve budget or extra historical scan would change this fixed formulation's result.

All three V2 primary scores were 10,157; weighted objectives were 101,580,157 with zero movement-meter cost. These are predicted two-order scores, not actual replay failure counts. The three solves were OPTIMAL, with combined native solver wall time about 0.074 seconds; the 15,000 reserved milliseconds were ceilings and were not refunded. There are no V2 donor/receiver flows or movement concentration to interpret.

## Diagnosed stations and retained limitations

At stock 10, V2 matches NO_MOVE: donor `5763.03` has 36 unsuccessful pickups/37 full returns, receiver `5805.07` has 36/43, and unmoved `6072.06` has 10/17. Original V1 had 46/37, 27/44 and 10/18 respectively. V2 avoids those additional transfer-induced harms by moving nothing; it also forgoes V1's receiver pickup gains. This is not a new service improvement or proof that linked-trip coupling has been solved. Other stations were evaluated equally; none was omitted or averaged away.

The previous phrase “This tested move fails the no-worsening criterion” remains applicable to genuinely rejected historical transfer policies. V2 is more precisely **unchanged/no demonstrated improvement**, not a new harmful move. Strict protection was not weakened to manufacture an accepted transfer.

## Verification, resources and preservation

Zero-native stubs proved native/direct/indirect admission, primary replay, verification, SQLite descriptor, callback and refusal accounting. V2's accounting callback was explicitly bound. Ordered work used durable prepaid blocks (6,000,000 planning units and 2,500,000 cache units), with exact inner debits and fail-closed exhaustion; unused reservations remain charged. This removed the repeated per-substep accounting-file writes seen in D.2 without making work free.

Preflight bounded the payload/read schedule at 228,101,009 bytes and new disk at 81,788,928 bytes. The worker charged 222,154,736 payload bytes, 10,577,473,641 authentication/proof bytes, 2,310,905 metadata bytes, 13,089,540 derived units, 5,040 forecast cells and 324,900 independent event-verification visits. It used three solves/15,000 reserved native milliseconds, three admissions/58,476 records, zero primary replays, one 19,492-row candidate read and the identity charges above. Handoff-only reservations are added without resetting/refunding these worker charges; final totals and full original-clock elapsed time are in `final_handoff_closure.json`.

Worker phase times: preflight 0.644 seconds; planning 1.234 seconds; authentication/classification 32.255 seconds; matched comparisons 30.769 seconds; cache/publication 7.473 seconds. Worker runtime was 72.566 seconds. Its continuous clock at evaluation close was 605.388 seconds, including integration and a conservative 120-second initial-preparation charge. These timings are one measured development run, not a full-network estimate. Peak sampled worker RSS was 415,973,376 bytes; additional disk was 2,224,441 bytes; minimum free disk/RAM were 70,584,152,064/8,951,386,112 bytes. Final handoff footprint includes the report and CSV.

Complete independent evidence preceded the candidate descriptor. The normal accepted reader verified it before atomic publication. Cached result validation used zero new solves, primary replays, admissions or original-source parsing. Accepted Phase C, D.2, all prior charges and rejected results remain intact. No native synthetic test solve, frontend change, model training, dependency install, cleanup, Git mutation, deployment or expansion occurred.

## Next decision

**Do not expand this method or spend another native budget now.** The blocker is the approved protection formulation's feasible-stock set, not solver performance or missing processing. Preserve the result and close this development experiment. Page 3 can, if separately authorized, honestly explain the original trade-off and V2's conservative no-move result.

Any subsequent attempt to obtain useful transfers requires a separately approved methodological decision about which forecast/retrospective protection claims are supportable and what trade-offs are acceptable. Do not silently relax all-station protection or promise zero service failures. Distinct-window effectiveness validation is warranted only after a predeclared method produces a meaningful candidate; it is not automatically authorized by this completion.

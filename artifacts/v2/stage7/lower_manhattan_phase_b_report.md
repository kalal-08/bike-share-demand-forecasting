# Lower Manhattan Phase B — implementation and synthetic verification

## Decision and completed scope — 27 November 2026

**PHASE_B_SYNTHETIC_VERIFICATION_COMPLETE.** Phase C was unapproved at Phase B closure; it was subsequently separately approved and executed. Read `lower_manhattan_phase_c_report.md` for the current outcome: complete verified evaluation, but no tested transfer policy met the realized-service no-worsening criterion. The owner submitted the revised Phase B kickoff, authorizing a separate 1,800-second synthetic-only grant. Its authorization, cumulative budget, every failed attempt, executed-test code snapshots and prepared configuration metadata are retained in `data/v2/stage7/lower_manhattan_phase_b_20261127_v1/`.

No authentic forecast/candidate payload was decoded. There were no authentic identity examinations/queries, admission, solves, replays, fits, source rescans or forecast expansion. Existing passing Phase A evidence was reused. No dependency installation, frontend changes, cleanup, Git mutations or deployment occurred.

## Reuse, scope correction and frozen cases

Phase A's closed receipt still supports 19,492 complete candidate occurrences, 1,680 planning cells and the unchanged 20,000-record admission-input cap. Its candidate/forecast hashes were read from metadata, not recomputed by reopening the payloads. Accepted Stage 1–6 and Phase A objects were not edited.

**Graph-count correction:** the authoritative Phase A preflight v2 already records **408 directed arcs for its pinned 35-ID component**. The older **410** figure is the full 37-ID Lower Manhattan zone's arc count. The fixed 35-ID graph hash remains `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`. No node, coordinate, distance threshold or graph hash changed. The initial 410-arc assertion stopped metadata publication; its repeated metadata reads remain charged. `graph_count_clarification.json` preserves the explanation.

`frozen_network.json` authenticates the pinned July coordinate metadata and records the 408 directed arcs, selected points and positive integer meter costs. An arc exists only at geodesic distance ≤1,000 meters; cost is `max(1, floor(distance + 0.5))`. September-derived zone cuts and July monthly points remain retrospective synthetic assumptions, with no proof of historical operational availability, road distance or dispatch feasibility.

`proposed_phase_c_cases.json` records three unchanged proposed sensitivities:

| Proposed scenario ID | Capacity at every node | Initial bikes at every node | Shared total move budget |
|---|---:|---:|---:|
| `lm35_jul15_k20_stock6_budget10_zone_v1` | 20 | 6 | 10 |
| `lm35_jul15_k20_stock10_budget10_zone_v1` | 20 | 10 | 10 |
| `lm35_jul15_k20_stock14_budget10_zone_v1` | 20 | 14 | 10 |

All use July 15, 2026 at 04:00 UTC, the same 35 IDs, 24-hour horizon, pinned forecasts and corrected 408-arc graph. These are synthetic inventories, not observed stock/capacity. Cases were prepared from metadata only; no authentic plans were generated. The July window is inspected development evidence, never an untouched holdout.

## Implemented formulation and compatibility

New policy identity: **`ZONE_C7_STATION_TOTALS_V1`**. The original C7 equations, rounding, instantaneous-transfer feasibility and previous default optimizer/heuristic behavior remain intact. `optimizer.solve` adds an optional, version-guarded station-limit argument; absent that argument, accepted older policy versions retain their behavior. The new zone OPTIMIZED entry point refuses to run without frozen station limits.

For each node, independently sum all 24 shortage slacks and all 24 overflow slacks. Freeze an arithmetically verified, matching **OPTIMAL NO_MOVE** result and its per-node totals before generating the protected plan. Both candidate totals must be ≤ their respective reference totals. Constraints apply to whole-window totals, not individual hours or event-ordered service outcomes.

The single-solve objective is:

`10,001 × (total integer shortage + total integer overflow) + integer movement-meter cost`.

The domain requires move budget ≤10, each arc cost ≤1,000, and weights exactly 10,001/10,001/1. Maximum movement cost is 10,000, so improving the primary integer sum by one dominates every possible movement-cost difference. Inputs outside that domain are refused. No extra objectives or tie-breaking solves are introduced. Stable station/arc ordering, seed, one worker and frozen software support reproducibility; equivalent mathematical solutions are not claimed to have a unique canonical transfer vector.

Legacy `heuristic.py` is unchanged. The accepted pickup-pressure algorithm remains a comparator and is not silently made subject to the new station safeguards. It is scored with the declared common experiment inputs; previous artifacts keep their original input weights and behavior. New policy version/inputs change planning hashes and invalidate incompatible plan reuse without modifying old evidence.

Native statuses are retained. NO_MOVE must be OPTIMAL; the other policies may retain independently valid FEASIBLE incumbents while disclosing bound/gap and lack of optimality. UNKNOWN/no incumbent produces no invented plan. Failed/invalid native results are saved before validation fails. Zero movement is legitimate when selected from forecasts; retrospective rejection never creates a future-informed fallback.

## Prepared execution and verification paths

- `zone_inputs`, `solve_zone`, `freeze_reference` and `validate_zone` implement and independently check the versioned policy. Existing transfer validation reconstructs moves, source stock, post-stock capacity, budget, conservation, hourly slack equations and objective arithmetic without importing solver transitions.
- `planning_graph` freezes the proximity/cost rule. `load_planning` accepts only the existing planning-column contract, rejects evaluation labels and incomplete trajectories, and preserves origin/availability checks. `load_candidates` retains the complete bounded record population and occurrence provenance, charging candidate bytes/rows rather than invoking extraction.
- `freeze_zone_plans` persists native results, reference and implementation/solver lineage. Complete compatible checkpoints are reused with zero solves. Interrupted/partial work retains intents and ownership evidence and refuses automatic restart.
- `freeze_zone_collection` commits all three predeclared cases before `load_phase_c_candidates` may retrieve candidate events. A synthetic three-case test exercised this barrier, all nine solves, then admission/replay and zero-replay cache verification. No authentic values were used.
- `evaluate_zone` reuses the accepted linked-trip admission, event replay and independent ledger verifier. Qualification derives per-node metrics from the verified ledgers, checks matched populations/conditions and requires the complete declared node set. Both failures must not increase at every node, with at least one strict improvement. Suppressed returns and offered/attempted-return denominators remain separate. Failure wording is exactly “This tested move fails the no-worsening criterion.”

## Test evidence, failures and resource accounting

All tests ran through `scripts/stage7_zone_synthetic.py` under durable cumulative accounting and resource guards. Indirect native solves, admission, replay, forecast construction, fixture input reads and independent-verification work consume reservations. Each test additionally reserves 100,000 derived units for bounded reference/enumeration/fixture work; row transforms receive separate conservative multipliers. Native solver settings outside one worker/≤5 seconds are refused. Failed/repeated work is not refunded.

The fixture firewall blocks genuine `data/v2` payload opens and SQLite access outside the fixture namespace. Its only supported native Parquet input path is bounded `ParquetFile` inside that namespace, with pre-reserved rows/bytes. Alternative public `read_table`, `ParquetDataset`, `dataset`, `OSFile`, `memory_map` and `input_stream` entry points are refused. This is a controlled local test harness, not a general OS sandbox for arbitrary hostile Python code. Existing task tests use only the supported fixture paths.

| Attempt | Observed result | Purpose |
|---|---|---|
| 1 | Expected collection failure | New policy module absent before implementation; no native work |
| 2 | 17 passed | Initial versioned-policy tests |
| 3 | 60 passed, 1 failed | Policy plus affected optimizer/reader/simulation/readiness regressions; one synthetic source-scope fixture was falsely blocked |
| 4 | 4 passed | Corrected fixture-scope guard and meter refusal/expiry checks |
| 5 | 11 passed | Affected scope, cached replay, meter and Stage 6 catalog paths |
| 6 | 14 passed | Native-reader firewall, planning readers, fixture candidate and geometry extraction paths |
| 7 | 26 passed | Complete policy/meter tests at that revision |
| 8 | 9 passed | Final three-case barrier, unexpected station refusal, complete-population evaluator, loaders and meter boundaries |

The only implementation-related failed regression was the overstrict source-label check; it is fixed and green. Synthetic fixtures may intentionally exercise real scope labels, so provenance labels alone cannot classify their payload as authentic. A final read-only review found an Arrow native-reader bypass; unsupported APIs were then explicitly blocked and the regression passed. The narrow follow-up review found no further material issue. Earlier valid default-optimizer and unaffected Stage 5/6 tests were not repeated after unrelated harness/loader changes.

Final focused tests cover shared donor competition, both protected totals, objective dominance, missing/extra forecast stations, reference/result tampering, required optimal baseline, no-incumbent handling, overflow trade-offs, stable graph costs/order, complete raw candidate retention, three-case event-access barrier, linked-trip ghost returns, cached verification, incomplete populations and interruption refusal. This is synthetic correctness/compatibility evidence, not authentic solver/replay feasibility or an effectiveness result.

Before closeout, cumulative charges were: **98/100 native solver calls**, 62/100 admissions, 22/100 replays, 163/2,000,000 synthetic trip-record reservations, 17,021/1,000,000 forecast cells, 14,271,808/50,000,000 derived reservations and 20,148,472/134,217,728 metadata/proof bytes. These include all failed/repeated attempts. Use `phase_b_closure.json` for final metadata charges, elapsed time, footprint and resource peaks. Eight metered test attempts took 90.5713 seconds in total; peak aggregate test RSS was 225,267,712 bytes (214.83 MiB). The full continuous grant clock also includes implementation and review time. No unused Phase B capacity carries into Phase C.

The grant closed at **1,130.0657 seconds (18 minutes 50 seconds)**. Final metadata/proof charges were **20,227,132 bytes**; other counters above were unchanged. Minimum observed available RAM/free disk were 7,917,584,384 / 65,589,604,352 bytes. The namespace retained 1,103,787 bytes before its final closure receipt; counting all relevant code/documents conservatively added 475,212 bytes, for 1,578,999 bytes before that receipt. This includes retained failed tests and snapshots; no cleanup occurred. The small final receipt remains far inside the 2-GiB cap.

## Historical separate Phase C grant — subsequently approved and executed

The owner approved this exact package with final clock/accounting/acceptance/reporting clarifications. The grant is now closed; its limits are not ongoing authority. Current evidence and final charges are in `lower_manhattan_phase_c_report.md` and the private Phase C closure receipts. The proposal text below remains the historical basis, not a request to rerun it.

Reuse the three prepared cases, 35-ID/408-arc graph, original candidate cache and 1,680-cell planning projection. The original trip and forecast Parquet collections remain unopened. Freeze all nine plans before candidate decoding or identity work. Authenticate/reuse pinned proofs, query the final 24-generation identity chain once per unique key batch, classify once, and retain the complete shared offered-trip/exclusion population across cases/policies. No identity rebuild, new extraction, automatic retry or replacement solve is proposed.

| Resource | Proposed Phase C ceiling |
|---|---:|
| New continuous clock including final controller binding, stubbed controller checks, authentication, publication and acceptance | 1,800 seconds |
| Sequential processing / solver workers | 1 / 1 |
| Original trip rows/bytes, original forecast-Parquet rows/bytes, extractions, fits | 0 |
| Candidate-cache physical row reservations | 58,476; prefer one read of 19,492 |
| Candidate-cache input bytes | 16 MiB |
| Retained forecast-cell read/application reservations | 10,080; prefer one read and reuse |
| Retained forecast projection bytes | 8 MiB |
| Distinct identity keys / identity rows returned | 19,492 / 19,492 |
| Identity key-generation probes | 500,000 |
| Identity SELECTs, ≤500 keys each | 1,000 |
| Identity query input descriptor bytes, separate from authentication | 10 GiB; reserve each opened generation once, charge reopenings again |
| Authentication/proof-read bytes | 12 GiB |
| Task metadata reads | 64 MiB, within the overall proof-read envelope |
| Admission invocations / cumulative admission-input records | 24 / 467,808; ≤20,000 per call |
| Authentic solver calls / reserved native milliseconds | 9 / 45,000, each ≤5 seconds |
| Additional synthetic native solver calls | 0; reuse Phase B native evidence |
| Primary policy replays / offered-event outcomes | 9 / 350,856 |
| Derived-work reservations, including independent and cached verification | **15,000,000** |
| Aggregate RSS / additional Phase C disk | 2 GiB / 2 GiB, including scratch, failures and code snapshots |
| Free disk / launch RAM / running RAM reserves | 10 GiB / 1 GiB / 512 MiB |
| Native memory/spill if used | 512 MiB / 1 GiB, inside aggregate limits |

**Why these differ from the earlier combined proposal:** Phase B now has its own closed grant; the old combined 3,600-second proposal is not active authority. A new 1,800-second Phase C ceiling is proposed, not demonstrated sufficiency. Its controller must reuse native test evidence; any genuine need for more native testing or replacement calls requires an amendment before that work.

The old 5-million derived ceiling did not explicitly cover the full independent/cache path under the now-tested reservation convention. For a conservative 38,984 offered events, nine primary replays plus their independent and cached verifications at eight units/event require 8,420,544 units. Twenty-four admission passes at eight units/input require 3,742,464 units. Their subtotal is 12,163,008; candidate reads, classification, forecast application, identity-result processing, per-node arithmetic and bounded metadata/controller work must also fit. Propose 15 million; do not relabel verification as free work. The 24 admissions cover one base plus three post-transfer admissions per case, then the same checks during cache verification. They do not increase the per-call admission limit or concatenate cases.

The pinned identity descriptors still total **10,421,243,904 bytes**. At most `24 × 19,492 = 467,808` probes and `24 × ceil(19,492/500) = 936` SELECTs fit the proposed 500,000/1,000 ceilings. Charge descriptor bytes for generation files opened by SQLite independently of hash authentication; this is a conservative parsing-input reservation, not a claim to measure physical page I/O. Authenticate each file once or reuse an admissible unchanged proof; do not treat query parsing as hash verification. Identity files already exist and are not copied into the new disk allowance.

Twelve GiB authentication covers the identity descriptors, at most two GiB of new output/failure material and bounded cached-input/metadata proofs, subject to final preflight. Preflight must confirm controller read multiplicities, exact meter categories, output coexistence, remaining counters and all nine invocation paths before any authentic work. Prepared domain APIs and the three-case barrier are tested; the final authentic-grant controller binding has not run. Identity lookup speed, authentic 35-node solve feasibility within five seconds, actual exclusions and full linked replay remain unmeasured. The Phase A 17.43-second profile and tiny synthetic timings do not estimate them. No new broad benchmark is proposed.

## One owner decision and stop

Approve or amend the complete separate Phase C package above, including the corrected 408-arc graph count, retrospective synthetic geometry, exact versioned safeguards, three stock sensitivities and revised derived/read accounting. Preserve all original and failed charges in a new linked namespace. If approved, finish the bounded controller binding/preflight first, then execute only the nine predeclared policy cases within that grant. Stop on unproven baseline, missing identity/provenance, exhausted limits, incomplete comparisons or incompatible scientific contracts. No improvement is guaranteed and no Page 3/public effectiveness claim follows automatically.

Phase B stops here. No authentic Phase C processing, frontend work, cleanup, dependency changes, Git mutations, training or deployment is authorized by the Phase B grant.

## Changed files and implementation rulings

Created: `src/v2/operations/zone_policy.py`, `scripts/stage7_zone_synthetic.py`, `tests/v2/test_zone_policy.py`, `tests/v2/test_zone_synthetic_meter.py`, this report, and the private authorization/accounting/test/graph/configuration artifacts. Modified: the narrow optional station-limit branch in `optimizer.py`, current proposal/report pointers and PROJECT_STATUS/HANDOFF. Existing `heuristic.py`, accepted data, original proof receipts and frontend files remain unchanged.

Ruling: the exact 35-ID graph hash and preflight v2 take precedence over the stale narrative arc count; preserve 408 derived arcs rather than invent two more. Ruling: allow synthetic fixtures to exercise source-scope labels while enforcing file access at the fixture boundary. Ruling: reuse existing independent C7 arithmetic and ledger validation instead of introducing a second simulator or a different hourly recurrence. No unrelated cleanup or refactoring was performed.

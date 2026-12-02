# Lower Manhattan pilot — amended execution boundary

## Current decision

On 27 November 2026 the owner approved Phase A, separate synthetic Phase B and then the exact separate Phase C grant with final clarifications. **All three bounded phases are complete and their execution authority is closed.** Read `lower_manhattan_phase_c_report.md` for current outcomes and accounting: all nine policy evaluations verified, but none of the six tested transfer plans passed the station-level retrospective criterion. Preparation and proposal sections below are historical, not ongoing execution authority. No Page 3/frontend implementation, broader coverage or further experiment starts automatically.

Graph-count correction: the exact pinned 35-ID component has **408 directed arcs**, as recorded in authoritative preflight v2. The older 410 count described all 37 mapped cohort IDs in the browsing zone. The graph hash is unchanged; no arcs were added to make the stale count fit.

Use `lower_manhattan_phase_a_preflight_v2.json` as the current execution specification. The earlier v1 preflight is retained as historical sizing evidence and is not an execution specification: it predates final executed-code binding and producer-metadata accounting. The accepted source/forecast data and Pages 1–2 are unchanged.

## Six incorporated amendments

1. **Admission is bounded before exclusions.** `admit_trips` accepts at most 20,000 input trip records, not 20,000 finally eligible trips. The existing extraction helper also accumulates at most 20,000 scoped occurrences. Phase A therefore uses a separate bounded disk-backed candidate projection. It retains unresolved selected-node times and opposite-endpoint records, does not classify identities or call admission, and reports candidate counts separately from unknown final eligible counts. Exceeding 20,000 candidates requires a later population/contract decision, not truncation or silent splitting.
2. **Retrospective diagnostics cannot select a prospective plan.** Plans must freeze before evaluation events. An evaluated candidate that worsens a required outcome is labelled “This tested move fails the no-worsening criterion.” Do not use that outcome to advertise a prospective “Keep bikes in place” recommendation or silently substitute another tested plan. Reporting NO_MOVE as a comparator is allowed.
3. **Freeze the exact research scope.** Use the July 2026 35-ID Lower Manhattan component and origin `2026-07-15T04:00:00+00:00`, the accepted collection/cohort/forecast pins, and the rule/geometry inputs listed in the current preflight. Its graph hash is `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`. The 1 km proximity rule is a research assumption. July monthly points and September-derived browsing cuts are retrospective; even a synthetic graph derived from them must disclose that basis. No origin-safe geometry or road/truck feasibility is established. Geometry approval is required before solving.
4. **Keep forecast labels outside planning.** Reuse the accepted normal Stage 4 reader with an explicit planning-only column projection of `test_20260715T04.parquet`. Browser packs contain observed labels and are not planning inputs. Validate all 48 cells per node, availability/cutoffs, intervals and model lineage using the existing production adapter. Phase A's neutral synthetic scenario shell only checks compatibility; its stock/capacity and empty transfer graph are not approved experimental settings. No plan is produced.
5. **Approve a precise scientific policy before Phase B.** Existing optimization minimizes weighted aggregate shortage/overflow; the heuristic is primarily pickup-pressure based. Neither implements the proposed station-level no-worsening constraints. Recommended Phase B decision: predeclare per-station, separate full-24-hour sums of predicted shortage and overflow relative to a frozen NO_MOVE surrogate, using the same rounded forecasts and event-order surrogate. Require both sums not to increase; prefer strict improvement of at least one, then minimum movement, then stable deterministic ties. Do not constrain each hour silently. Independently verify the constraints. This policy remains proposed. Real replay must separately report both outcomes for every participating node and all exclusions. Surrogate feasibility never guarantees realized improvement or real operational benefit.
6. **Sequence grants and preserve all charges.** “After Phase A” means after its measured report and approval of the exact Phase B/C population, geometry, configurations, surrogate policy and numeric grant. NO_MOVE and HEURISTIC also invoke CP-SAT in current infrastructure: budget three solves per case, plus explicit failures/replacements if authorized. Authentication and source projections are separate charged work. No automatic retry, refund, closed-grant reuse or expansion is authorized.

## Implemented Phase A path

`scripts/stage7_zone_profile.py` provides metadata-only preflight and a separately grant-gated profiling runner. It reuses the existing meter's durable reservation/authentication/phase accounting, sampled resource watchdog, normal forecast reader, and planning validator. One Arrow worker streams 16,384-row batches; no DuckDB, identity database, solver, simulator or row-list admission is invoked.

The projection retains the established extraction fields, exact raw IDs, occurrence keys and provenance. It conservatively retains selected-node records with unresolved time even outside the nominal window. Counters reconcile source = outside scope + candidates. Internal/external-or-unassigned populations remain provisional until pinned identity/admission decisions are separately authorized. Candidate output may exceed the admission cap while staying within disk/RAM/processing limits.

The runner requires an exact owner grant bound to the versioned preflight, continuous activation time, limits and complete critical-code hash mapping. Initialize a new `authorization.json` and separate `budget.json` only after approval; historical budgets are not modified. The grant status is `OWNER_APPROVED_PHASE_A`, scope `PROFILE_ONLY_NO_ADMISSION_IDENTITY_SOLVE_REPLAY`. Freeze listed executed source files in the new namespace. A PID/create-time lock and source intent survive interruptions. Any existing intent, manifest or lock refuses automatic restart. Partial candidates and failed charges remain; a completed projection is pinned for later explicit authenticated reuse. There is no automatic re-extraction/recovery route.

Publication produces `profile_manifest.json`, not scientific acceptance. Identity generations are inherited pins, not authenticated/query-ready databases. Phase B must size and authorize identity work from the actual candidate population. Unknown exclusions and final admission remain unknown during Phase A.

## Historical Phase A grant — approved 27 November 2026, executed and closed

| Resource | Ceiling |
|---|---:|
| Worker | 1 sequential worker |
| Continuous elapsed time | 1,800 seconds, including authentication, profiling, verification and publication |
| Source-row reservations | 5,100,000 |
| Endpoint checks | 10,200,000 |
| Derived-row reservations | 50,000,000 |
| Forecast-cell reservations (`forecast_rows`) | 115,200 |
| Source-input bytes | 2 GiB |
| Authentication/proof-read reservations | 4 GiB |
| Forecast-input bytes (`forecast_bytes`) | 8 MiB; original accepted Parquet, replacing the ambiguous “pack bytes” label |
| Extraction attempts | 1; zero automatic retries |
| Identity examinations/queries, solves, replays, fits | 0 |
| Aggregate RSS, including children | 2 GiB |
| New disk, including candidates, failures, snapshots and accounting | 2 GiB |
| Free-disk reserve | 10 GiB |
| Available RAM before/during | 1 GiB / 512 MiB |
| Native memory/spill if DuckDB is later introduced | 512 MiB / 1 GiB; current implementation uses no DuckDB |

At preparation these ceilings were proposed. They were subsequently approved exactly and are now closed, without carry-forward authority. The 1,800-second runtime was an unproven ceiling. Source and forecast payloads were authenticated before decoding rows. Full descriptor bytes were charged for source input even with projection; this is a conservative reservation convention, not measured physical device I/O. Authentication separately charged input/output hashes. The normal reader's two producer-budget metadata reads were conservatively charged against the proof-read envelope, not described as hashed payload authentication. Reservations preceded work and were not refunded.

## Metadata preflight observations — 26 November 2026

- Source: 4,993,137 physical occurrences; 871,865,372 bytes. The accepted July descriptor is inherited through the authenticated 24-generation manifest chain. Parquet footer/schema inspected; no rows decoded.
- Forecast: 115,200 physical cells; 2,288,248 bytes. Selected output is at most 1,680 cells for 35 IDs. Parquet footer/schema inspected; accepted source/cohort lineage linked through Stage 2's authorization and the Stage 4 manifest. Payload hashes await the profiling grant.
- Bounded JSON/HTML metadata reads: 1,582,299 bytes. This excludes Parquet footer/device-I/O telemetry; two dataset footers were inspected.
- Existing Stage 4 producer budget: 6,032,632 bytes; conservatively reserve 12,065,264 bytes for its two normal-reader metadata consultations. No old accounting was edited.
- Observed preflight headroom: see exact free disk and available RAM in the current receipt. The initial observation was approximately 62 GiB free disk and 9.4 GiB available RAM. Recheck immediately before launch.
- Peak additional coexistence is bounded by the 2-GiB namespace cap, including partial candidates, proof files and code snapshots; retain every accepted historical artifact. Reserve growth before each writer batch, with existing safety margins. Runtime watchdog enforces aggregate RSS/disk/free-space. Input + maximum candidate authentication + bounded proofs fits the 4-GiB authentication envelope. Actual candidate volume and runtime remain unmeasured.

## Synthetic verification and preparation history

Eight focused tests cover conservative unresolved-time and independent-endpoint retention, exact reconciliation, over-20,000 disk projection without admission, reservation refusal, duplicate/order failure, interruption charges/no retry, exact/expired authority refusal, and end-to-end synthetic publication/code snapshots/restart refusal. Six existing readiness regressions also passed: 14 combined tests in 3.54 seconds. After adding explicit producer-metadata read charging, the affected eight tests passed in 3.61 seconds.

The first test launch used `.venv`, which lacks PyArrow and failed collection; switched to the established `.venv-v2` without installing anything. Initial metadata preflight caught an implementation assumption: Stage 4's collection pin is the Stage 3 feature collection, not the Stage 1 trip collection. The linkage now follows accepted Stage 2 lineage/authorization to Stage 1. That failed preflight decoded no rows and published no receipt. Retained v1/v2 preflight receipts distinguish the final code/accounting revision.

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_stage7_zone_profile.py tests/v2/test_stage7_zone_readiness.py -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m scripts.stage7_zone_profile --preflight artifacts/v2/stage7/lower_manhattan_phase_a_preflight_v2.json
```

## Historical Phase A approval request — satisfied

Approve the exact Phase A grant above, bound to `lower_manhattan_phase_a_preflight_v2.json`, for one new namespace. This authorizes profiling only. Stop with its measured costs, conservative candidate volume, geometry options and one consolidated Phase B/C policy/resource request. No authentic optimization, replay, forecast expansion, Page 3 build, cleanup, downloads, dependencies, PostgreSQL writes, Git mutations or deployment follows automatically.

## Historical combined Phase B/C proposal — never activated; superseded by separate grants

Phase B was subsequently authorized independently for synthetic work only. Current Phase C approval must use `lower_manhattan_phase_b_report.md`, including 408 arcs, separate identity parsing reads and the 15-million derived-work proposal. Do not activate the historical combined clock or borrow its proposed limits.

### Scope and frozen inputs

Reuse the completed Phase A namespace `data/v2/stage7/lower_manhattan_phase_a_20261127_v1`, its authenticated 19,492-record candidate projection, its pinned 1,680-cell planning projection and all inherited source/cohort/identity pins. No new original trip or forecast Parquet read, download or extraction is proposed. No admission-limit extension is needed: the full input is 508 records below the unchanged 20,000 cap.

Approve one synthetic fixed planning graph derived from the retrospective July monthly points for the exact 35 IDs and 410 directed arcs at the proposed 1 km threshold. Graph hash remains `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`. Use positive integer meter costs, nearest-integer rounding with minimum one meter, sorted directed ID pairs for stable ordering, frozen software/seed and one solver worker. This is an explicitly retrospective development experiment with synthetic inventory, not historically available operator planning, road distance, truck dispatch or a new independent holdout. If this geometry basis is unacceptable, stop for origin-safe evidence; do not widen extraction automatically.

### Phase B — focused implementation and synthetic proof

Retain the existing 24-hour C7 hourly balance surrogate and its half-up rounding. Independently freeze the complete NO_MOVE reference before evaluating future events. Require an optimal fixed-NO_MOVE surrogate reference; a timed-out/unproven reference is a blocker, not a weaker baseline to beat. Use separate **per-station full-window sums** of predicted shortage and overflow, each no greater than that frozen reference. These are not per-hour constraints and are not promises about actual replay failures.

For the new optimizer policy, minimize total surrogate shortage plus overflow first, then movement-meter cost in a **single solve**: set shortage/overflow weights to 10,001 and movement weight to 1. At most ten moved bikes on at most 1,000-meter arcs makes movement cost at most 10,000, so one fewer surrogate failure dominates any movement-cost change. Use stable inputs/seed/software and retain the selected transfer checkpoint; do not claim an independently proven lexicographic tie break among equally valued transfer plans. No movement is a legitimate forecast-only result. Do not add extra solves silently.

Add independent verification of each node's reference totals, transfer feasibility, hourly stock/balance/slack bounds and the two no-worsening inequalities. Verify the relationship between solver slack and the independent hourly surrogate; do not substitute a different within-hour model or change C7 silently. If exact compatibility cannot be demonstrated, return the smallest contract decision before authentic solving. Synthetic fixtures must cover pickup-heavy, return-heavy, balanced, no-improvement and infeasible/unavailable cases, donor reserve, receiver limits, conservation, incoming-transfer non-reuse, boundary/ghost-return behavior and outcome-based fallback prohibition. Reuse valid existing reference tests; do not rerun unrelated suites.

Keep the existing transparent heuristic as a comparator under the same physical constraints. It is not certified by the optimizer's new no-worsening constraints. Score and label any forecast/realized failure honestly; do not silently replace its plan with NO_MOVE using future results.

### Phase C — three predeclared cases, nine authentic policy evaluations

At the same July origin and full 35-node graph, use synthetic capacity 20 at every node and initial stocks **6, 10 and 14** respectively. Each case has a **shared total move budget of ten bikes**, not ten per node. Node-specific forecasts determine pressure; these stocks are controlled sensitivities, not observed inventory or an equalization target. No other stock/budget/date/geometry grid is proposed.

Before opening the candidate events for evaluation, freeze all three cases and their NO_MOVE/HEURISTIC/OPTIMIZED plans using planning-only data. Then authenticate the candidate cache and examine its pinned ride keys against the existing final 24-generation identity chain with `_lookup`, using batches of at most 500. Authenticate generations or reuse valid matching proof anchors without identity rebuilds. Exact distinct-key counts remain unknown until this separately approved read; budget the conservative 19,492-key upper bound.

Classify once and reuse the linked-trip decisions. Pass the complete candidate population to existing admission, preserving exact independent exclusion reasons and uncertainty rather than inventing external flow. Cache resulting events/dispositions with population/identity/source lineage. All nine evaluations must use the same admitted offered-trip population and event-order/ghost-return rules. Persist each completed result, then run independent transfer/replay/conservation checks and normal cached-reader verification without repeating authentic processing. No automatic retry or replacement execution is proposed.

Report every node, both failure counts, offered pickups/returns, attempted/successful returns, suppressed dependent returns, exclusions, pending/boundary status and conservation. Show raw before/after counts and percentage reductions only with correct nonzero denominators; report zero-baseline changes as counts/N/A. Network summaries use summed counts and matched populations, not unweighted averages of station percentages. Require every node to avoid worsening both replay outcomes and at least one strict improvement for the retrospective qualifier. A tested failure receives only “This tested move fails the no-worsening criterion.” Do not turn that future-informed diagnostic into a prospective fallback or tune/reselect candidates from this window. No improvement is guaranteed.

### Proposed linked numeric grant

| Resource | Proposed ceiling |
|---|---:|
| Continuous elapsed time, including implementation/tests, authentication, evaluation, verification and publication | 3,600 seconds |
| Synthetic preparation within that clock | At most 1,800 seconds |
| Workers / solver workers | 1 sequential processing worker / 1 solver worker |
| Original trip-source rows/bytes, original forecast-Parquet rows/bytes, new extractions | 0 |
| Candidate-cache physical row reads | 58,476 (at most three complete reads of 19,492; prefer one) |
| Candidate-cache input bytes | 16 MiB |
| Retained planning-projection cells read/applied | 5,040 (three times 1,680; prefer one read and reuse) |
| Retained planning-projection input bytes | 8 MiB |
| Distinct identity keys examined | 19,492 |
| Identity key-generation probes | 500,000 |
| Authentic identity SELECTs, at most 500 keys each | 1,000 |
| Identity rows returned | 19,492 |
| Authentication/proof-read bytes | 12 GiB |
| Combined synthetic/authentic derived reservations | 5,000,000 |
| Synthetic CP-SAT calls / authentic CP-SAT calls | 100 / 9, each at most five seconds; no replacement calls |
| Reserved synthetic/authentic solver milliseconds | 500,000 / 45,000 |
| Authentic policy replays | 9; no automatic repeat |
| Authentic offered-event outcomes | 350,856 (nine times at most 38,984 events) |
| Aggregate RSS, including children | 2 GiB |
| Additional Phase B/C disk including scratch, failures and snapshots | 2 GiB; retain Phase A's 5,065,694 bytes separately |
| Free-disk reserve | 10 GiB |
| Available RAM before/during | 1 GiB / 512 MiB |
| Native memory/spill, if used | 512 MiB / 1 GiB, counted in aggregate limits |

These are proposed ceilings, not measured sufficiency or an extension of the closed Phase A grant. Existing `_lookup` has a worst-case metadata bound of `24 × 19,492 = 467,808` key-generation probes and `24 × ceil(19,492/500) = 936` SELECTs. The 24 identity files total 10,421,243,904 bytes; the 12-GiB allowance provides room for candidate/planning/output proof authentication under the 2-GiB additional-disk cap. Preserve valid existing proofs and avoid redundant hashes. Identity lookup, native solving, replay and the new safeguard implementation remain unmeasured: the 17.43-second Phase A time does not estimate their runtime. Preflight must prove exact counter definitions, worst-case derived/read reservations, solver invocation counts and disk coexistence fit before authentic work. No optimistic counter relabeling is allowed.

At most 38,984 offered endpoints exist per case before exclusions because there are 19,492 candidate trip records. All nine policies therefore reserve at most 350,856 replay outcomes. Independent verification and repeated in-memory reductions must additionally consume the derived-work envelope; do not count verification as free work. Only the existing admitted trip population is reused; never inflate the input by concatenating the three sensitivity cases into one admission call.

### One owner decision

Approve or amend this **entire** Phase B/C scientific/configuration/resource package: retrospective synthetic graph, exact C7 reference/no-worsening policy and weights, three stock sensitivities, linked identity examination, nine policy evaluations and the numeric ceilings above. Upon approval, implement/test Phase B first; authentic Phase C remains conditional on that proof and successful resource preflight. Use a new linked grant and namespace; preserve all original and failed charges. Stop at exhausted limits or scientific/integrity boundaries. No automatic scope expansion, frontend/Page 3 implementation, cleanup, Git mutations, training or deployment is included. Phase A is complete and no Phase B/C work is authorized by its prior grant.

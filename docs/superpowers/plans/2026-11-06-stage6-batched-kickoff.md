# Citi Bike V2 Stage 6 Batched Implementation Plan and Kickoffs

> Execution checkpoint2026-11-06: Batch1 synthetic and one July Batch2 pilot are complete. Owner approved RouteA synthetic unit costs/weights and a linked forecast-row limit230,400. Batch3 remaining17 cases are proposed only; see artifacts/v2/stage6/next_batch3_proposal.md. Meter-cost defaults below remain historical proposals, not active policy.

> For agentic workers: use `superpowers:executing-plans` for authorized inline execution. Preserve the current checkout. This document is an execution-plan supplement to the canonical nine-stage roadmap, not a replacement roadmap. No implementation or processing is authorized by its creation.

**Goal:** Complete forecast-driven instantaneous transfer optimization, matched research-scope replay and a stable analytical handoff for the interactive Stage 7 website.

**Architecture:** Consume selected accepted Stage 4 trajectories and pinned source-once objects. Reuse the Stage 5 admission, replay, independent validator and publication helpers. Stage 6 produces immutable analytical results; Stage 7 packages rights-cleared static data and implements the interactive website.

**Tech stack:** Existing Python/Parquet/SQLite/native processing and installed OR-Tools. No new framework, database or frontend dependency is required by this plan.

**Specification:** Canonical master plan C7/C8/C9, Sections K/L/L1, applicable Phase 2 amendments and approved ADR-0005/0011. Incorporates the owner's Stage 6 kickoff and scope/Stage 7 addendum attached on 2026-11-06. Approved contracts govern requirements; accepted evidence governs verification claims. A prompt/addendum cannot silently supersede an approved ADR or gate.

## 1. Audit outcome and corrections

The two submitted prompts are broadly aligned. Merge them into the three batches below; remove their duplicate admission/final-response checklists. The addendum's planning-only boundary applies to this revision. Do not execute the older kickoff independently alongside this plan.

| Priority | Finding | Correction and owning batch |
|---|---|---|
| P0 | The objective is described conceptually although C7 specifies exact hourly equations. | Implement the C7 recurrence and bounded slacks below; do not replace it with cumulative demand or another stock objective. Batch 1. |
| P0 | Current Stage 5 extraction rejects any source month other than February; ReplaySource/cache/result scope labels also enumerate February. | Add a small explicit, versioned source-scope/month extension with backward-compatibility tests. Do not rebuild accepted Stage 5 artifacts. Batch 1, verified in Batch 2. |
| P0 | Stage 4's current normal trajectory reader authenticates the bundle and iterates every test partition. | Add a consumer-authorized selected-member/column path retaining bundle/scientific-acceptance checks. No whole-test decode to retrieve one day. Batch 1. |
| P0 | Forecast files also support evaluation; selecting nodes from future-label eligibility can leak outcomes. | Project planning fields only. Do not admit labels, label-derived eligibility or replay statistics to selection/planning. Batch 1/2. |
| P0 | Post-transfer stock differs by policy, while Stage 5 admission binds its planning hash. | Preserve one common offered population; rebind admission from the same cached scoped trips to each post-transfer scenario. Verify common event IDs/exclusions while allowing policy-specific evaluation hashes. Batch 1/2. |
| P0 | Source-snapshot forecasts and strict linked-trip replay represent different populations. | Preserve both scopes and exclusion denominators; do not claim equal forecasting and replay demand or silently rescale forecasts. Batch 2/3. |
| P1 | “Full destination cannot receive” is too strong under simultaneous C7 transfers. | A full node may receive if the complete simultaneous vector also sends sufficient initially available stock and all final capacities/budgets hold. No extra loading-order/no-cycle constraints. Batch 1. |
| P1 | “Retry does not double-charge” conflicts with cumulative failure accounting. | Charge every actual retry/read/solve. Idempotent observation/checkpoint reuse does not incur fictitious repeated work; failed reservations never receive refunds. All batches. |
| P1 | Time-limited CP-SAT runs are not guaranteed to produce identical plans across reruns/platforms. | Pin version/settings, cache accepted plans and separate semantic plan hashes from timestamps/runtime telemetry. Require exact deterministic optima in small reference fixtures; do not promise identical fresh FEASIBLE incumbents. Batch 1. |
| P1 | Final scenario count, weights, arcs, interval use and budgets are not approved. | Resolve once in a consolidated policy receipt. The defaults below are proposals, not existing authority. Batch 1. |
| P1 | Stage 7's map needs grounded, rights-assessed display geometry. | Record geometry source/vintage/status before claiming map readiness. Synthetic optimization arcs do not establish NYC coordinates. Batch 1/3. |
| P1 | End-state totals alone cannot drive an inventory timeline or scoped interactive controls. | Supply node/hour inventory summaries, policy/scenario catalogs, validity relations and applicability metadata. Stage 6 owns analytical meaning; Stage 7 owns public packaging/UI. Batch 3. |
| P2 | Re-auditing all historical stages, mandatory model routing and a forced success footer add cost or misleading status. | Review outstanding conditions by dependency only; preserve old verdicts; report actual status. No model-name requirement or unconditional success footer. All batches. |

### Evidence inspected for this revision

- Stage 5 accepted manifest: `data/v2/stage5/accepted_research_v1/manifest.json`, SHA-256 `35a956d9ad6a0735b9c05986cc52d7ff4de25399f0ca2d7810373be4c4c58868`; completion receipt and readiness handoff agree.
- Stage 4 accepted manifest: `data/v2/stage4/recovery_20261104_v1/accepted_research_v1/manifest.json`, SHA-256 `53b8bd47f54a11a064066d3d14887950ea797247da217b2e48ac5126c6efdbd2`.
- Existing reader limitations were inspected in `src/v2/modeling/artifacts.py:read_bundle`, `final_acceptance.py:read_accepted_trajectories`, `operations/extraction.py:extract_once/publish_cache`, `contracts/scenario.py:ReplaySource`, and `operations/artifacts.py:read_result`.
- Installed package metadata reports OR-Tools `9.15.6755` in `.venv-v2`. Import/API/native solve compatibility is **NOT_VERIFIED** in this planning audit.
- Existing accepted metadata identifies these source partitions; no trip rows or Parquet footers were read:

| Month | Physical occurrences from member receipts | Canonical object bytes | Candidate forecast object bytes |
|---|---:|---:|---:|
| July 2026 | 4,993,137 | 871,865,372 | 2,288,248 |
| August 2026 | 5,246,236 | 925,357,693 | 2,330,001 |
| September 2026 | 4,982,855 | 880,172,595 | 2,241,303 |

The forecast filenames are `test_20260715T04.parquet`, `test_20260815T04.parquet` and `test_20260915T04.parquet` in the accepted Stage 4 bundle. They identify candidate partitions, not proof that every requested node/origin/lead is eligible. The final identity delta chain is approximately 10.42 billion bytes; reuse only anchored hash proofs with matching pinned hashes and size/mtime/file identity. Otherwise include fresh authentication in the grant.

## 2. Global constraints and stop boundary

- Preserve V1, accepted Stages 1–5, local work, all failed charges and the nine stages. Read AGENTS/status/handoff and verify branch/HEAD/workers before execution. Do not switch branches or create worktrees.
- No source downloads, ZIP/CSV parsing, accepted-data rebuilds, model fitting/recalibration, cohort refreeze, PostgreSQL writes, dependencies, Git mutations, deployment or Stage 7 implementation.
- Use one worker, bounded native operations and phase-scoped monitoring. No broad whole-history disk census per hash chunk/event. Runtime is continuous from each grant's recorded activation, including recovery and verification; owner approval precedes activation.
- Reuse valid proofs/caches. Record original executed code and every repair revision. Do not restart an old script against changed code or infer a dead worker from silence.
- Preserve `SOURCE_SNAPSHOT_RECORDED_IDS_V1`, `NY_WALL_PROVISIONAL_V1`, `OWNER_APPROVED_PROVISIONAL` and retrospective availability disclosures. Synthetic inventory/instantaneous transfers are not observed stockouts, truck routes or measured savings.
- Stop at exhausted limits, unresolved integrity, scientific-contract changes or unavailable required evidence. Consolidate genuinely necessary decisions; no routine approval at each partition/policy.
- Planning document generation grants nothing. Batch 1 needs explicit synthetic/policy approval; Batch 2 needs an exact authentic grant; Batch 3 needs measured expansion/closeout approval.

## 3. Proposed policy package for one owner decision

These defaults keep Stage 6 bounded and make Stage 7 controls meaningful. They are not approved merely because they appear here.

| Item | Proposed lean choice | Approval/evidence condition |
|---|---|---|
| Horizon and forecast use | Both directions, all 24 single-hour leads; primary objective consumes points only. Retain unrounded 80% intervals/status for display and diagnostics. | Preserve C7. No interval-derived joint probabilities or new robust optimization. |
| Candidate origins | July 15, August 15 and September 15, 2026 at 04:00Z, 24-hour windows. | Check exact accepted forecast rows and maturity before use; do not infer admission from filenames. July is development/pilot; August/September are downstream evaluation. |
| Nodes | First three IDs in accepted ordered training-frozen cohort: `6140.05`, `5788.13`, `6233.04`. | Confirm origin-safe trajectory completeness. If unavailable, report rather than silently choosing favorable replacements. |
| Capacity and stock | Synthetic capacity 20 per node; C7's 30/50/70% initial stocks = 6/10/14. | Stage 5's 25/50/75% choices do not automatically replace Stage 6 C7 defaults. |
| Move budgets and cases | Budgets 5 and 10 bikes; seed 42; primary RETURNS_FIRST. Three origins × three stock levels × two budgets = **18 paired scenarios**, three policies each. | One July stock10/budget5 case is the pilot; 17 remain for expansion. This satisfies the lean 10+ distinct-scenario aim without gratuitous random seeds. Both tie rules are already tested in Stage 5; do not multiply the full grid without need. |
| Geometry/arcs | Prefer approved pre-origin/training-vintage recorded coordinate proxies; use geodesic meters as an explicit proxy. Complete directed non-self graph for three nodes unless justified restrictions exist. | Verify coordinate provenance, timing and units. If unavailable, propose an explicit synthetic cost graph separately; never invent NYC positions or silently switch units. |
| Point rounding | Nonnegative expected counts rounded decimal half-up once before solving; preserve original floats and rounding version. | Reject negative/nonfinite/missing points. No arbitrary additional count scaling unless justified. |
| Objective weights | Proposed `Wd=10000`, `Wa=10000`, `Wmove=1` **only when costs are integer meters per bike**. | Arbitrary research penalty units, not money or operationally estimated preferences. Owner must approve units/trade-off using synthetic examples; no tuning on July/August/September outcomes. Synthetic graph units need a different explicit approval. |
| Solver | Installed verified CP-SAT; seed42; one search worker; proposed 5-second limit per solve; preserve native status. | Verify installed APIs and integer bounds. No automatic upgrade. |
| Missing incumbent | Optimized result unavailable; retain NO_MOVE/HEURISTIC comparisons with explicit incomplete-policy status. | No fake optimized fallback. A separately approved fallback is labeled FALLBACK_NO_MOVE, not OPTIMIZED. Required failed cases cannot silently disappear from final admission. |
| Heuristic | One deterministic surplus/deficit greedy rule using hourly forecast-derived cumulative-pressure targets, approved arcs/costs and budget; stop when no beneficial feasible move exists. | Freeze precise target/benefit/tie rules from synthetic examples. Track outgoing initial-stock limits separately so incoming bikes do not authorize extra pickups. |

Use positive movement cost/weight to discourage waste; do not add unapproved hard bans on simultaneous opposing/cyclic arcs. Report redundant FEASIBLE movement if present rather than pretending physics forbids it.

### Required C7 mathematics

For allowed arcs `i != j`, integer `x[i,j] >= 0`, enforce:

```text
out[i] = sum_j x[i,j] <= I0[i]
Ipost[i] = I0[i] - out[i] + sum_j x[j,i]
0 <= Ipost[i] <= K[i]
sum_(i,j) x[i,j] <= B
sum_i Ipost[i] = sum_i I0[i]

S[i,0] = Ipost[i]
S[i,h] = S[i,h-1] - d[i,h] + a[i,h] + uD[i,h] - uA[i,h]
0 <= S[i,h] <= K[i]
0 <= uD[i,h] <= d[i,h]
0 <= uA[i,h] <= a[i,h]
min Wd*sum(uD) + Wa*sum(uA) + Wmove*sum(cost[i,j]*x[i,j])
```

Use all 24 hourly cells; do not substitute terminal net balance. Bound variables/coefficient products and objective totals safely below the solver's integer limits. Independently reconstruct constraints/objective from the submitted solution. If comparing surrogate components for NO_MOVE/HEURISTIC, evaluate their **fixed transfer vectors under the same C7 model**; count any additional fixed-plan scoring solves explicitly. Do not compare a different heuristic scoring formula as if it were the solver optimum.

## 4. Planning/evaluation and Stage 5 compatibility seam

- Planning inputs contain only accepted forecasts/interval metadata, origin, cohort, geometry policy, synthetic state, budget, weights and solver configuration. Future labels, label-derived eligibility, event contents, source-window activity and replay outcomes never enter node selection or planning.
- Freeze all three plan payloads and decision hashes before admitting evaluation events. The solve/heuristic modules must have no future-event parameter/import.
- Keep base scenario hash, policy/forecast hash, transfer-plan hash, post-transfer-stock hash, common offered-population hash and evaluation hash distinct. Semantic hashes exclude elapsed time and write timestamps.
- Apply each independently valid transfer vector once before replay. Total fleet stays constant, but post-transfer node stocks intentionally differ between policies.
- Reuse one complete scoped trip cache per source/window. Rebind Stage 5 admission to each post-transfer scenario without re-extracting; assert identical offered event identities, exclusions and initial base population. Served departures/dependent returns may differ causally; do not force identical realized service denominators.
- Extend only the explicit February-specific source-scope/reader boundaries required for July/August/September. Preserve old default behavior, old accepted hashes/readability and final identity-generation pinning. Changes to accepted producer data are prohibited.
- A source-month subset remains a source-month subset even when timestamps cross month boundaries. Keep unknown/unbounded time and unknown endpoints in explicit ledgers; do not manufacture external flows or complete calendar coverage.

## 5. Review focus and implementation ownership

| Planned file/interface | Smallest responsibility |
|---|---|
| `src/v2/contracts/optimization.py` | Frozen planning/policy/transfer data and field validation. |
| `src/v2/operations/optimizer.py` | Exact bounded C7 CP-SAT construction, solve/status and objective components. |
| `src/v2/operations/heuristic.py` | One deterministic forecast-only heuristic. |
| `src/v2/operations/validation.py` | Add a pure independent transfer verifier; preserve existing replay validation. |
| `src/v2/operations/compare.py` | Freeze plans, apply stock vectors, reuse event cache, paired metrics and compact analytical outputs. |
| Existing modeling reader and Stage 5 source-scope seams | Minimal optional selection/scope extensions with old-caller defaults and pin checks intact. |
| `tests/v2/test_optimizer.py`, `test_policy_comparison.py` | Exact reference arithmetic/enumeration, status mapping, firewall, cache/recovery, matched population and UI handoff contract tests. |

Reuse existing publication/resource helpers; introduce no solver plugin architecture or wholesale monitor rewrite. Keep useful rationale comments, not syntax narration. Run focused tests for changes and broaden only when compatibility impact warrants it.

## 6. Batch 1 kickoff — policy freeze, synthetic optimizer and interfaces

**Execution text, valid only after explicit owner approval:**

> Resume/create the Stage 6 goal. Verify current AGENTS, branch/HEAD, worker state, status, canonical K/C7/C8/C9/L, ADRs and accepted Stage 4–5 receipts. Reuse prior passing evidence; do not reopen earlier stages. Reconcile and obtain one consolidated approval of material policy choices in Section 3 before dependent implementation. Use the approved synthetic grant; no authentic trip or forecast-row reads.
>
> Implement the C7 model, one heuristic, independent transfer validator and planning/evaluation boundary. Add only necessary selected-member forecast-reader and source-scope extensions. Prepare the versioned Stage 7 analytical contract described below. Use synthetic fixtures and metadata-only producer receipts to verify objective/constraints, selected scope and compatibility with existing schema versions. Do not read authentic cached event/forecast payloads under the zero-row synthetic grant.
>
> Validate native solver status mapping, integer overflow/rounding, zero-budget/no-stock cases, legal simultaneous full-node exchange, invalid arcs/budgets, independent enumerated tiny optima, complete 1–24h admission, NULL/interval states, future-event mutation, version-specific caches and interrupted publication. Normal valid C7 inputs admit NO_MOVE with slacks; test INFEASIBLE using an explicitly forced impossible fixture rather than disguising a broken base model as expected behavior. Status-wrapper tests may inject genuine enum values; do not rely on a timing race to force FEASIBLE/UNKNOWN.
>
> Freeze policies, intended 18-case catalog and geometry route before evaluating future events. Report proposed versus approved items and prepare the exact July grant from accepted metadata. Do not execute Batch 2 automatically without its approval. No Git mutations, source processing or Stage 7.

**Proposed Grant A:** 1,800 executed synthetic/test seconds, including failures and native solves; at most 200 tiny-fixture solves / 600 aggregate solver seconds; 200,000 synthetic operator rows; 64 MiB metadata/authentication; 1 GiB cumulative new Stage 6 disk; 2 GiB aggregate RSS; 10 GiB free disk; 1 GiB available RAM before / 512 MiB during. Zero authentic trip/forecast rows and identity queries. Metadata/import checks and required native tiny synthetic solves are allowed only when this batch is approved. These are ceilings, not an engineering deadline.

- [ ] Record approved policy/units/geometry decisions and grant before expensive work.
- [ ] Write failing reference tests, implement the narrow interfaces, run focused checks and preserve red/green evidence.
- [ ] Publish synthetic acceptance and exact Batch 2 proposal; stop at that boundary if unapproved.

## 7. Batch 2 kickoff — one July planning/extraction/replay pilot

**Execution text, valid only after exact Grant B approval:**

> Verify Batch 1 acceptance and freeze exact source, selected forecast object, origin, three nodes, stock10/capacity20/budget5, policies and code. Activate a new durable continuous pilot grant. Authenticate selected accepted forecast fields through the consumer path; never decode all test days or pass held-out labels into planning. Require both directions and leads1–24 with correct `[O+h-1,O+h)` mapping. Confirm declared interval/calibration policy and source/correction lineage.
>
> Freeze NO_MOVE, HEURISTIC and OPTIMIZED plans with independent transfer proofs, then extract the approved July source object once, using both endpoints and retaining valid returns after the horizon plus explicit unresolved-time/assignment diagnostics. Resolve only scoped keys through pinned final identity generations. Publish the complete scoped-trip cache and durable source-proof checkpoints before later expensive work.
>
> Reuse that cache for the three policy evaluations; rebind post-transfer scenarios, assert common offers/exclusions and independently verify every event's conservation/capacity. Separate surrogate terms, movement units and synthetic replay outcomes. An UNKNOWN/no-incumbent optimizer does not supply a valid optimized plan. Record failures and exact missing proof instead of expanding or tuning.
>
> Publish pilot artifacts, bounded normal-reader/cache checks and timings by authentication, forecast projection, extraction, identity, solving, replay, validation and publication. Build the measured August/September and remaining-scenario proposal, including recovery/closeout headroom. Stop after July; no automatic expansion.

**Proposed Grant B, to verify in Batch 1:** 3,600 continuous seconds; one original-source extraction; 5,100,000 source-row reservations and 1 GiB logical source-file bytes (metadata currently 4,993,137 / 871,865,372). Separately allow at most 120,000 forecast input rows / 16 MiB selected forecast-object bytes; exactly one named partition, not all bundle members. If needed, separately reserve at most 120,000 accepted station-observation metadata rows / 64 MiB metadata-object bytes for the three-node geometry lookup; these are not trip rows or proof of physical identity. At most 20,000 scoped occurrences/keys, 480,000 key-generation probes / 2,000 SELECTs, 20,000 admitted trips / 40,000 offered events, 20 million derived rows, 200,000 replay-output rows and 16 GiB authentication. At most nine native solves / 45 aggregate solver seconds, including fixed-plan objective scoring and at most one exact replacement per policy; at most three fresh policy replays. Proposed physical limits: 2 GiB aggregate RSS, 3 GiB cumulative new Stage 6 disk, 512 MiB native memory / 1 GiB spill when used, 10 GiB free disk and 1 GiB/512 MiB RAM reserves.

The bounds are not current authority or demonstrated sufficiency. Preflight must reconcile native reservations, geometry metadata reads, source dispositions and proof-anchor authentication within them. No automatic second source extraction. Reuse authenticated checkpoint recovery; every actual repeated solve/read remains charged. Stop with the smallest amendment if source/forecast metadata or required worst-case coexistence does not fit.

- [ ] Prove complete forecast-only planning input and freeze the three plans.
- [ ] Complete one charged source extraction and exact scoped identity/disposition reconciliation.
- [ ] Accept the three-policy pilot and reusable event cache; propose measured expansion, not full Stage 6 PASS.

## 8. Batch 3 kickoff — measured expansion, analytical handoff and closure

**Execution text, valid only after measured Grant C approval:**

> Reuse the accepted July cache and pilot result. Freeze the remaining 17 case identities and any approved repair revision. Keep July labeled development and August/September labeled the predeclared downstream evaluation; do not tune policies from their outcomes. No policy/grid/date expansion is authorized by unused allowance.
>
> Authenticate only required August/September source objects and named forecast partitions. Extract each newly admitted source/window once, preserving contributing-source limitations. Continue sequentially across approved cases using accepted caches and checkpoints. Execute the same three policies and independent checks for every required case; log invalid/incomplete cases and never remove them from the denominator to obtain PASS.
>
> Complete the Stage 7 analytical schemas/catalogs/readers, inventory timelines, common-support comparisons and geometry/quality statuses. Verify two distinct supported selections can return their own correct values and hashes using the normal reader, with no source scan or solve. Unsupported filter combinations return an explicit state. This is a data-interface check, not frontend implementation.
>
> Evaluate all Stage 6 gates. Publish PASS_RESEARCH_SCOPE only for the approved complete scope. Then activate the separately budgeted closeout slice for dependency-checked cleanup and handoff. Delete only explicitly approved, owned disposable scratch; retain reparse fixtures rather than following links. Protect event caches for Stage 7, accepted models/results, proof anchors, grants, failures and executed code. Prove the accepted reader after cleanup. Update status/verdict/handoff and stop before Stage 7.

**Grant C remains measured/proposed:** Do not invent a full-stage allowance now. Nominal expansion is 17 scenarios / up to51 new policy replays, with at most two additional source extractions and 10,229,091 physical source occurrences from current metadata. Native calls include optimization, fixed-plan scoring and explicitly bounded recovery; a 5-second per-solve limit is not total stage runtime. Derive authentication/row/disk/time ceilings from the July pilot and name reused proof anchors. Separate a proposed 900-second closeout/cleanup slice so owner waits do not consume it. No previous-stage grant transfers.

- [ ] Verify all 18 planned scenarios, with explicit policy/eligibility/solver status and paired denominators.
- [ ] Publish Stage 7 analytical handoff; classify genuine unresolved release/map prerequisites.
- [ ] Accept Stage 6, validate exact-path cleanup and final readers, update handoff and stop.

## 9. Stage 7 analytical handoff: interactive without a mandatory backend

Stage 6 owns analytical meaning and local accepted artifacts. Stage 7 owns C9 export sanitization, artifact-specific rights review, byte/network budgets, React/TypeScript/Vite, MapLibre, ECharts, UI/UX, browser testing and deployment. No raw processed trip table, SQLite database, model joblib, full event ledger or local absolute path belongs in public packs. PostgreSQL is unnecessary in the mandatory V2 static delivery path; preserve V1 PostgreSQL functionality.

Document the following versioned datasets and reader signatures before Stage 6 closes. Reuse existing schemas where they fit; do not create a second copy of the full forecasting collection.

| Dataset | Required analytical fields and behavior |
|---|---|
| Scenario catalog | Stable scenario/origin/cohort/node/policy IDs, horizon, synthetic stock/capacity, move budget, seed, tie policy, available comparisons and immutable result references. |
| Forecast view | Node, direction, origin, lead1–24, target interval, original point and 80% bounds/status, model/calibration lineage; actual labels only in a separately marked revealed evaluation view. |
| Transfer view | Policy, allowed/chosen arcs, integer quantities, post-transfer stocks, cost units, native status/incumbent/objective/bound/gap, independent feasibility result and plan hash. |
| Inventory timeline | Node/policy/hour boundary, synthetic stock, internal-transit/global conservation summaries and precisely defined sample time. Derive bounded summaries once from accepted local ledgers, not by replaying on every UI filter. |
| Replay/paired metrics | Node-level where defined and whole-scenario totals, offered versus served denominators, full-dock/rejected-rental counts, external flows, exclusions, movement trade-offs and matched deltas. Zero baseline percentage is NULL with reason. |
| Geometry/identity | Exact recorded ID, approved display label, nullable source-reported coordinates with vintage/quality/rights status; optional geodesic proxy and explicit schematic fallback. No fabricated physical station versions or NYC points. |
| Scope/quality | Target, availability/timezone/physical-identity limitations, source-snapshot/correction vintages, required/optional/unavailable field flags and hashes. |
| Selection relations | Separate forecast and scenario catalogs. Explicit valid `(origin,node,direction,lead)` and `(origin,node_set,stock,budget,policy)` combinations, plus station/cohort/scenario applicability. |

Stage 7's general forecast explorer need not be restricted to Stage 6's three optimization nodes. Conversely, a scenario cannot display optimization results for the other 97 IDs. The lead slider changes displayed hourly forecasts/inventory summaries; it does not silently resolve a shorter-horizon optimizer. If alternate horizons or budgets have no accepted case, disable them with an explanation.

Preserve these planned experiences within existing Stage 7 tasks:

- MapLibre zoom/pan and approved station selection, accessible synchronized table, forecast timeline with both directions/all24 leads and 80% intervals.
- Synchronized map/table/chart/detail state, synthetic transfer arrows and precomputed policy/stock/budget comparison controls.
- Clearly distinct historical recorded activity, retrospective forecasts and synthetic inventories/transfers. Optional current GBFS is separate P1 with freshness/rights/CORS/ID checks; it is not a Stage 6 gate or required live optimizer.
- Responsive layout, keyboard/focus/contrast/text alternatives, basemap failure fallback, loading/empty/stale/error states and stale-response/version regression checks.
- Professional restrained design using the existing L1 reference register. No new decorative dependencies, branding copies or mandatory paid service.
- Finite, versioned, rights-cleared exports and mandatory recurring cost of zero. Static hosting still supports genuine selection/filter interactions; arbitrary live solving, bike tracking, booking/payment/accounts are out of scope.

Every required local analytical field needs authentic evidence or explicit missing status. Stage 7 may resolve its own public rights/geometry/tile/deployment gates later; Stage 6 cannot claim a fully ready NYC map while geometry is unavailable. Report readiness by capability (analytics ready; map/rights/hosting prerequisites) rather than an unrestricted green label.

## 10. Closure, efficiency and approval handoff

Review earlier conditional/research verdicts only for outstanding dependencies: original gate, applicable amendment, accepted evidence, research limitation and effect on Stage 7. Do not reopen broad research, rewrite historical PDFs or upgrade Stage 0 to unrestricted PASS. The Stage 6 verdict remains research-scope and must preserve unsupported original production counts/claims.

Engineering estimates are not mandatory processing durations. A reasonable initial planning target is 4–8 active engineering hours across contracts, code, tests and handoff, with low confidence; synthetic fixtures and bounded native processing should be measured, not turned into a day-long default run. Grant A's30 minutes and Grant B's60 minutes are ceilings, not promised runtimes. Re-estimate Grant C from actual work; avoid the previous monitoring/hash fanout and whole-history copies.

Progress should report meaningful starts, phase changes, failures and completion. Use bounded observation calls and the owner's preferred approximately20–25-minute cadence for long unchanged workers; no rapid repetitive polling, giant logs, repeated tests or uncontrolled retries. Follow host communication requirements.

Final handoff should be short and link the detailed evidence: mathematical/policy version, gate verdict, all paired outcomes and failures, exact denominators, solver/rounding units, cumulative grants/charges, measured phase/RAM/disk costs, normal-reader/cache proof, analytical schema/catalog readiness, cleanup savings/protected artifacts, changed files, Git status and remaining owner decisions. No forced success sentence.

### Ready-to-use initial approval wording

> Approve Stage 6 Batch 1 under this consolidated plan's Grant A and the explicitly confirmed policy package. Use goal mode and the existing checkout. Resolve material geometry/weight questions in one decision receipt before dependent code; implement and test the minimal optimizer/heuristic/independent verifier and selected-input compatibility seams. No authentic forecast/trip-row processing or Batch 2/3 expansion is authorized. Finish with synthetic acceptance, the Stage 7 analytical contract draft and an exact July pilot proposal. Preserve prior work, counters and accepted artifacts; no Git mutations or Stage 7.

This revision is **READY FOR OWNER POLICY/BATCH 1 APPROVAL**, not an implementation or successful Stage 6 result.


## Final execution checkpoint - 2026-11-06

All three batches are complete: PASS_RESEARCH_SCOPE,18 cases/54 policy results. Read artifacts/v2/stage6/batch3_closure.json and stage6_verdict.json for accepted pins, accounting and cleanup. Stage7 remains NOT_STARTED. Earlier proposed or pending descriptions are historical.

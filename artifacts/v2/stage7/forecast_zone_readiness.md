# Forecast coverage and zone rebalancing readiness

Current continuation, 26 November 2026: use `lower_manhattan_pilot_proposal.md` for the six approved amendments, implemented Phase A adapter, synthetic evidence and exact pending profiling grant. Its `lower_manhattan_phase_a_preflight_v2.json` supersedes the sizing-only v1 receipt for execution binding. The original readiness findings below remain historical evidence; their proposed limits are not active authority.

## Decision and authorized scope

Completed on 2026-11-24. The owner selected coverage/readiness checks and synthetic preparation first. The implementation adds a bounded metadata diagnostic and synthetic regression tests. Forecast generation, source-row processing, optimization, replay and frontend changes remain subsequent decisions.

**Recommendation — reuse accepted forecasts for a bounded Lower Manhattan pilot.** Forecast expansion is unnecessary to establish a useful connected research network. Existing indexed coverage supports a 35-ID connected component under a proposed 1 km straight-line rule. Planning geometry and replay-volume feasibility still need explicit resolution. Broader Page 3 coverage across all ten zones requires further work.

## Current evidence and status

- VERIFIED — Branch `stage/0-admission`, HEAD `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`. Extensive pre-existing modified/untracked work is retained. No Python/DuckDB processing worker appeared in the process inventory. Node processes belong to development/tooling and were left alone.
- SUPPORTED BY ACCEPTED EVIDENCE — Stage 0 remains CONDITIONAL_PASS. Stage 1 accepted 24 source snapshots, 92,085,994 physical occurrences and 92,076,567 canonical rides. Stage 2 V3 and Stages 3–6 record PASS_RESEARCH_SCOPE. These verdicts do not establish public-release readiness or physical/calendar completeness.
- VERIFIED — Pages 1 and 2 and accepted Stage 7 exports exist. The earlier Stage 6-era `Stage7 is NOT_STARTED` status/handoff text is historical. Shared Explore/Scenarios station/date persistence is not implemented. Explore currently uses a fixed demo link to `index.html#scenarios` and does not transfer selection state.
- VERIFIED — The accepted Stage 2 manifest, cohort JSON, Stage 4 manifest, Stage 7 catalog and three monthly coordinate packs were compared with their recorded hashes. This authenticates the metadata inspected, not every underlying dataset or every forecast cell anew.

Primary evidence includes `artifacts/v2/ingest/stage1_verdict.json`, the stage verdict files, `data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json`, `data/v2/stage4/recovery_20261104_v1/accepted_research_v1/manifest.json`, `data/v2/stage6/batch3_grid_v1/accepted_interface_v2/manifest.json`, and `artifacts/v2/stage7/explore_local_closeout.md`.

## Ten-zone matrix

VERIFIED metadata calculations from `zone_readiness_v1.json`. Counts below use September 2026 display coordinates and the current Explore zone-cut code. The graph threshold is a PROPOSED 1,000 m geodesic radius, not an approved truck-feasibility test. Every listed cohort ID has the common origin `2026-09-15T04:00:00Z` in the accepted export index. That index was built only after complete arrival/departure 24-lead groups passed the exporter.

| Browsing zone | Mapped IDs | Cohort/common-origin IDs | Largest connected group | Directed candidate arcs | Additional training-threshold candidates |
|---|---:|---:|---:|---:|---:|
| Lower Manhattan | 236 | 37 | 35 | 410 | 187 |
| Midtown Manhattan | 238 | 51 | 48 | 484 | 174 |
| Upper Manhattan | 237 | 0 | 0 | 0 | 222 |
| South Brooklyn | 284 | 0 | 0 | 0 | 174 |
| Central Brooklyn | 290 | 1 | 1 | 0 | 235 |
| North Brooklyn | 289 | 4 | 4 | 12 | 272 |
| Western Queens | 243 | 0 | 0 | 0 | 234 |
| Eastern Queens | 252 | 0 | 0 | 0 | 200 |
| South Bronx | 178 | 0 | 0 | 0 | 169 |
| North Bronx | 189 | 0 | 0 | 0 | 142 |

The ten zones total 2,436 mapped IDs and 93 cohort IDs. Other mapped areas contain 28 IDs and no cohort ID. Seven cohort IDs lack September map pins. The full browsing catalog contains 2,674 IDs, including 210 without a September pin. These are month-specific observations. Threshold candidates pass the saved training summary but have neither expanded forecasts nor transferred calibration approval.

The saved training summary contains 2,444 IDs: 2,197 meet the historical 95% coverage and 1,000-endpoint minimum in both directions, while 247 fail at least one threshold. IDs absent from that training summary remain unassessed. Passing these thresholds is only one prerequisite for expansion.

At the July 15 origin, Lower Manhattan contains 37 indexed cohort IDs with a 35-ID largest component; Midtown has 51 with a 47-ID largest component. In August those figures are 37/35 and 52/48. North Brooklyn has a four-ID complete graph at all three origins. Origin-index availability is therefore sufficient for a bounded research pilot. Actual per-cell authentication and planning admission remain execution checks.

## Cohort and forecasting architecture

- VERIFIED — `src/v2/data/stage2_repair.py` ranks threshold-passing IDs by the smaller training-direction activity, then exact ID string, and takes at most 100. The adopted scope is described in `artifacts/v2/stage2/full_stage_execution_proposal.md`. This is a predeclared research-scope cap, not proof that only 100 IDs can support forecasts.
- VERIFIED — `src/v2/modeling/fitting.py` uses two global direction-specific HistGradientBoostingRegressor models, Poisson loss, 50 iterations, 15 leaves, seed 42. Direct horizons share a model with lead and calendar features. The feature set includes lag 1/24/168, shifted 24/168-hour means, recent average, local target hour/weekday and UTC offset. `models.py` adds one-hot station identity with `handle_unknown='ignore'`.
- VERIFIED — Unseen IDs can technically receive all-zero station encoding with numeric history retained. The current `predict_trajectory` function still requires complete 24-lead groups and origin-safe features. Technical compatibility does not validate new-ID accuracy.
- SUPPORTED BY ACCEPTED EVIDENCE — Validation compared the point model with persistence, UTC day/week and recent-average baselines. The point model won separately in both directions. The inspected production path did not use Random Forest or external XGBoost/LightGBM. Eight full-stage fits comprise three rolling validation fits per direction and one final fit per direction. Final fit cutoff is May 1, 2026 at 04:00 UTC.
- SUPPORTED BY ACCEPTED EVIDENCE — Calibration pools absolute residuals by direction and lead, with practical support thresholds. Its 80% coverage applies empirically to the accepted cohort/population. It neither transfers automatically to additional IDs nor supplies a joint 24-hour confidence envelope.

### Ranked approaches

1. REUSE UNCHANGED — Existing forecasts within one connected pilot subset. Best next step; no fitting, feature expansion or recalibration.
2. PROPOSED — Origin-safe seasonal baseline for additional stations where a demonstrated zone gap remains. Evaluate new populations and calibrate separately.
3. PROPOSED — Reuse fitted models on that same population as a comparison. Unseen encoding and dense preprocessing require measured evaluation.
4. DEFER — Targeted refitting, followed eventually by broader zones, only if measured evidence justifies it.

The accepted Stage 2 count/mask panel and Stage 3 features cover the frozen cohort. All-ID Stage 7 history can assist historical diagnostics but its final-vintage eligibility is not a substitute for training-only cohort construction. New training populations need their own selection vintage and lineage.

## Geometry, stock and linked-trip prerequisites

1. REQUIRES APPROVAL — The ten browsing zones use fixed coordinate cuts chosen from September coverage. Even July monthly coordinates incorporate observations after a July 15 origin. Using those locations or boundaries as historical operator knowledge would leak availability information. For the smallest pilot, declare a fixed synthetic planning graph independently of replay outcomes, retaining the browsing geography only for context. Alternatively acquire/build origin-appropriate geometry under a separate grant. Neither route requires pretending physical station identity has been proved.
2. SUPPORTED BY ACCEPTED EVIDENCE — Existing capacities are synthetic 20-dock scenarios with stocks 6/10/14 and move budgets 5/10. Verified historical capacity and starting inventory are unavailable in the inspected accepted interfaces. Capacity/current GBFS observations must not become historical inventory. Use explicit assumptions and bounded stock/capacity sensitivity.
3. VERIFIED — `src/v2/contracts/scenario.py` currently limits a scenario to 100 nodes. `src/v2/operations/events.py` limits the input to admission to 20,000 trip records, before exclusions. A 200–300-node zone would cross the existing node contract. A 35-node pilot fits the node cap but its input population remains unmeasured. Do not split a linked replay silently to evade the admission cap.
4. VERIFIED — Stage 5 extraction selects source records touching declared nodes and retains unknown/unresolved cases for admission. Existing three-node event caches cannot establish a 35-node event population. A new bounded extraction is needed for an expanded replay. Unknown IDs remain exclusions; known out-of-network endpoints may form explicitly classified external flows.
5. VERIFIED — Independently replaying two zones would treat some cross-zone riders as separate external inflows/outflows. A failed pickup in one could leave a ghost return in the other. Wider multi-zone evaluation therefore needs a shared linked-trip execution state, even if transfer arcs remain zone-constrained. Explicit external-flow assumptions and censored/suppressed outcomes must be visible.
6. VERIFIED — C7 and the current optimizer implement one instantaneous preposition at the origin, a 24-hour hourly surrogate, integer bikes, no incoming-bike reuse to authorize additional outgoing bikes, capacity bounds and a move budget. Timed/rolling transfers, vehicle schedules and travel times require a separately versioned extension. A short visible rush segment must not silently change the optimization horizon.

## Planning indicators and policy interpretation

PROPOSED — Derive cumulative arrivals minus departures through all 24 leads. A feasible initial-stock band under a lossless aggregate trajectory has lower bound `max(0, -min(cumulative_net_flow))` and upper bound `min(capacity, capacity-max(cumulative_net_flow))`, including the zero prefix. An empty band identifies incompatible stock/capacity under that surrogate. Donor surplus is constrained by this band and the donor's later peaks. Equal stock percentages are not station-specific needs.

Hourly net flow hides within-hour order. Reuse the declared replay tie rules and compare conservative arrivals-first/departures-first sensitivities where appropriate. A cumulative band is a planning indicator, not a verified service guarantee. Forecast residual dependence and uncertain stock require sensitivity analysis rather than adding marginal interval endpoints as though jointly calibrated.

The no-worsening function added by this preparation is **retrospective only**. It compares both counts for every declared replay node, rejects missing node populations, and requires one strict improvement. Prospective planning can constrain forecast-surrogate shortage and overflow against a frozen no-move surrogate. Held-out realized outcomes cannot choose plans or replacements. The correct retrospective rejection message is “This tested move fails the no-worsening criterion.” Zero-transfer decisions remain valid outcomes.

## Existing outcomes and Page 3 fields

VERIFIED — All 18 saved case JSONs were authenticated against the accepted catalog. Under the new diagnostic rule, 10 optimized cases have no station-level increase in either count and at least one improvement. Eight fail. This is retrospective description of already inspected cases, not a new held-out validation or a newly selected policy. The zero-event, unmapped node 5788.13 remains an assumed synthetic buffer in all cases.

The accepted normal reader was exercised for NO_MOVE, HEURISTIC and OPTIMIZED on `20260915_stock6_budget10`, without source reads, solving or replay:

| Station | Pickup failures, no-move / optimized | Full-dock returns, no-move / optimized |
|---|---|---|
| 6140.05 | 52 / 56 | 46 / 46 |
| 6233.04 | 19 / 23 | 15 / 13 |
| 5788.13 | 0 / 0 | 0 / 0 |

For this case, 6140.05 has 769 offered pickups and 760 attempted returns; 6233.04 has 685 offered pickups and 677 attempted returns. The latter has 678 offered returns and one suppressed return. Both policies have matching attempted-return denominators in this case. Rates must still use each policy's actual denominator generally. The zero-event node's rates are NULL.

REUSE UNCHANGED — The analytical interface already provides initial stock/capacity, integer transfers and post-stock, per-node offered/accepted/rejected departures, offered/attempted/successful/full/suppressed returns, and hourly inventory. Compute empty docks as capacity minus stock, and successful rates from the existing exact counts. Use percentage points for success-rate changes, relative percentages for failure reductions and NULL for a zero denominator. No new metrics scan is needed for existing cases.

EXTEND LATER — A small versioned Page 3 export must bind these fields, the displayed outcome window, synthetic basis, scenario/policy IDs, population, exclusions, timestamps, approval/rejection label and source hashes. Explicit pending/censored return status should be derived from retained replay evidence only if available; it cannot be inferred as zero from missing fields. Shared station/date state, unavailable combinations and two-card presentation are frontend work outside this preparation.

## Smallest next action and resource proposal

**PROPOSED, not activated — one forecast-input and replay-volume profiling grant before a zone solve.** This is the remaining measurement step needed to size the authentic zone pilot.

- Candidate network: the 35-ID Lower Manhattan July component in `zone_readiness_v1.json`, chosen by connectivity without replay-outcome selection. If its admission population exceeds 20,000, report the measured requirement. A smaller connected network would need a predeclared selection rule before reading its outcomes, or approval to extend the admission contract.
- Inspect one fixed origin, July 15, 2026 at 04:00 UTC, as development evidence. This date and the browsing zone definitions have already been inspected. It cannot support a fresh untouched-test claim. Predeclare unused optimization windows and frozen configuration before later effectiveness claims.
- Forecast work: reuse one accepted daily partition or existing date packs, with at most 115,200 forecast-cell reservations. July 15 browser packs total 6,396,034 bytes. Do not refit models. Authenticate and project complete 48-cell trajectories per node through the normal planning adapter.
- Replay profiling: project one accepted July source object once for node/window membership and unresolved quality cases, without solving or replaying. Allow at most 5,100,000 source-row reservations, 10,200,000 endpoint checks and 50,000,000 derived reservations. Accepted July metadata reports 4,993,137 physical rows. Persist a reusable versioned projection with original occurrence keys and inherited identity pins. Identity lookup/examination authority is zero in this profiling phase; measure scoped counts and propose lookup limits afterward. Unresolved times and invalid/unknown IDs must remain included in diagnostic scope.
- Suggested ceilings: 1,800 elapsed seconds, one worker, 2 GiB aggregate RSS, 2 GiB new disk including scratch, 4 GiB authentication, 2 GiB source input bytes, 8 MiB forecast-pack bytes, 10 GiB free reserve, 1 GiB available RAM before launch and 512 MiB during. DuckDB limits remain 512 MiB memory and 1 GiB spill if used. Runtime is an unproven ceiling; estimate 5–30 minutes from older three-node extraction, with low confidence for a larger scope. Check actual source/proof file sizes before asking to activate this grant. Any mismatch stops before source reads.
- Preflight must independently account for authentication, verification, publication and recovery coexistence. New durable authorization and accounting are required. Old grants remain closed. Failures consume their reservations. No automatic retry or larger network follows this proposed profile.

This proposal can measure source scope and reuse a compact projection without generating a zone outcome. A subsequent zone-simulation grant needs actual scoped row counts, identity-query requirements, sensitivity case count, output/spill estimates and a freeze-before-replay plan. Model and simulator policies require explicit owner adoption before prospective claims.

## File impact

| Actual path | Action | Responsibility and dependency impact |
|---|---|---|
| `scripts/stage7_zone_readiness.py` | CREATE | Bounded metadata diagnostics, current UI zone extraction, candidate connectivity and retrospective fixture assessment. Depends on small pinned catalogs and current outline grammar. No frontend import. |
| `tests/v2/test_stage7_zone_readiness.py` | CREATE | Six synthetic checks for pins/resources, geometry, masks, graph and all-node outcome rules. |
| `artifacts/v2/stage7/zone_readiness_v1.json` | CREATE VERSIONED ARTIFACT | Metadata matrix, input hashes, exact read bytes, elapsed diagnostics and limitations. |
| `src/v2/data/stage2_repair.py` and accepted V3 objects | REUSE UNCHANGED | Cohort threshold evidence. New populations require a new cohort/version, not replacing the 100-ID artifacts. |
| `src/v2/forecasting/` and accepted Stage 3 collection | REUSE UNCHANGED | Features, baseline and mature-label contracts. Expansion deferred. |
| `src/v2/modeling/models.py`, `fitting.py`, `calibration.py`, `artifacts.py` | REUSE UNCHANGED | Existing model and forecast readers for accepted IDs. New-ID evaluation/calibration requires approval. |
| `src/v2/operations/extraction.py`, `events.py`, `simulation.py` | REQUIRES APPROVAL | Expanded network extraction, scoped identity and linked-event admission need an authentic grant. Over 20,000 input records passed to admission requires a limit amendment, even if exclusions leave fewer eligible trips. |
| `src/v2/contracts/scenario.py`, `optimization.py`, `operations/optimizer.py` | REUSE for bounded pilot | Up to 100 nodes, one-shot transfers and 24 leads. Larger networks or timed transfers require a contract amendment. |
| `src/v2/operations/compare.py`, `validation.py`, `catalog.py` | REUSE; EXTEND LATER | Existing planning firewall, independent verification and node metrics. Future versioned no-worsening diagnostics must not become a test-driven candidate selector. |
| `data/v2/stage7/preview/overview.html`, `explore-candidate.html` | REUSE UNCHANGED | Locked design. Geographic cuts were read, not edited. |
| Stage 7 scenario export/shared selection | EXTEND LATER | Requires a concrete approved Page 3 implementation. No new module tree is proposed now. |
| This report, `docs/PROJECT_STATUS.md`, `docs/HANDOFF.md` | MODIFY/CREATE | Record current preparation and distinguish closed accepted research from pending pilot authority. No stage gate or target change. |

New artifact identities must inherit cohort, target, source/correction vintage, forecast/model/calibration, geometry, arc/policy and replay pins. Canonical P2 supports dependency-specific invalidation. Raw/canonical objects and compatible cached proofs remain reusable.

## Validation and boundaries

Executed commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_stage7_zone_readiness.py -q -p no:cacheprovider --tb=short
python -B scripts/stage7_zone_readiness.py --output artifacts/v2/stage7/zone_readiness_v1.json
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_stage7_zone_readiness.py tests/v2/test_stage7_history_full.py -q -p no:cacheprovider --tb=short
```

Results: six preparation checks passed in 0.16 seconds. Nine combined preparation/export regressions passed in 3.87 seconds. The catalog diagnostic took 2.312 seconds and read/authenticated 3,647,855 metadata/code bytes. A separate bounded read authenticated 18 saved cases and their catalog (5,339,922 bytes including verdict/interface). The existing normal scenario reader returned all three policies in 0.040 seconds and rejected an unsupported case. These metadata readers performed no real-data scans, fits, inference, solves or replay. No full-suite rerun was necessary for this isolated diagnostic addition.

Observed costs are diagnostic elapsed time and file bytes. Peak RSS, device I/O and a full pilot's peak disk remain UNMEASURED. Future grants must include those measurements. The preparation does not change prior accounting. Before final handoff, verify input hashes, syntax/diff and task-file changes. Do not reinterpret this preparation as a zone pilot PASS or release approval.

The original production identity/calendar questions remain historical limitations. Under ADR-0011 they do not block the narrower snapshot research target. Actual operator benefit, real failed-rider attempts, provider timezone, public display rights and dispatch timing remain unsupported unless separately evidenced.

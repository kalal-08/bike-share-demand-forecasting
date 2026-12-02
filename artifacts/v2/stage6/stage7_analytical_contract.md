# Stage 7 analytical handoff contract

Status: **STAGE6_ANALYTICAL_V1 — accepted research scope**. Stage7 is NOT_STARTED. This is a local analytical interface, not permission to publish source data or start frontend implementation.

The authoritative accepted-interface pin is recorded in `stage6_verdict.json` and `batch3_closure.json`. Its immutable manifest is `data/v2/stage6/batch3_grid_v1/accepted_interface_v2/manifest.json`; it binds the catalog, exact per-case configurations, original scientific acceptance and final reader revision. The scientific proof index retains retrievable source/cache, planning/evaluation and executed-code checkpoints. Original Batch1/2 and worker manifests remain unchanged.

| View | Accepted keys and content | Coverage and limits |
|---|---|---|
| Scenario catalog | scenario/origin/node-set,24h horizon, capacity20, stock6/10/14, budget5/10, seed42, tie rule, three policies |18 cases; July15/August15/September15 2026 at04:00Z; three frozen recorded IDs |
| Forecast trajectories | node/direction/origin/leads1–24, target boundaries, original point,80% lower/upper,status, calibration/model/source/cohort hashes |144 cells per origin; no evaluation labels enter planning |
| Transfer plan | policy, allowed arcs, integer moves, post-stock, plan/planning hashes, unit costs |One-shot instantaneous transfer; no truck route or travel-time claim |
| Solver diagnostics | native status/incumbent, limit/time, objective components,bound/gap, version/seed/workers, weights/rounding |OPTIMAL on no-move/heuristic fixed-plan scoring is not global transfer optimality; termination reason remains NOT_REPORTED when unavailable |
| Inventory timeline | node/policy/hour0–24 and boundary rule; h0 post-transfer before events |Internal transit and external-flow values are regional, not per-node quantities to sum |
| Node metrics | offered/accepted/rejected departures; offered/attempted/suppressed/successful/full returns; nullable rates |Rental denominator is offered departures; return denominator excludes suppressed returns; zero denominator gives NULL |
| Paired metrics | absolute outcomes, common offered-population hash, deltas against both NO_MOVE and HEURISTIC, movement/cost trade-offs |54 policy results; six configurations share each event window and are not independent observations |
| Admission and exclusions | considered/eligible trips, exclusion categories, directional endpoints, pre-origin arrivals and denominator/rate |Source-month subsets only; not complete calendar totals or all attempted demand |
| Display geometry and node support | nullable paired source observations, provenance,vintage,rights and planning role; offered-event counts |Two IDs mapped;5788.13 is zero-event/unmapped in all three windows. No geographic transfer arrow to it; table/schematic fallback is required |
| Configuration | exact move budget, allowed arcs/unit costs, weights100/100/1, solver version, seed42, limit5s,worker1,rounding,capacity version |Read pinned metadata; never infer configuration by parsing a scenario ID |

## Normal consumer

Use `src.v2.operations.catalog.read_selection(accepted_interface_ref, stage6_root, scenario_id, policy)`. It authenticates the manifest/catalog/view/configuration pins and returns scenario, policy, trajectory, plan, objective, timelines, metrics, admission denominators, lineage and research/rights labels. Unsupported combinations or modified files fail closed. Two distinct accepted stock selections were verified after cleanup with zero source reads, solves or replays.

The producer still uses frozen forecast-only `PlanningInputs` and `OptimizationPolicy`, independent plan/replay verifiers and version-pinned source identities. Future replay events never enter solver or heuristic inputs. Reusable event caches retain explicit physical source-month subsets; event dates are not silently truncated to source month. Independent forecasting endpoints and strict linked-trip replay remain different populations.

## Dynamic static-hosted website

Stage7 owns C9 rights-cleared minimized exports, payload/network budgets, React/TypeScript/Vite/MapLibre/ECharts, responsive/accessibility/security tests, attribution and zero-cost hosting. No raw trips, row-level provenance, model files, local paths, private ledgers or unapproved precise coordinates enter public packs. PostgreSQL is not required for these finite precomputed selections; preserve V1 database functionality.

General forecasts may use supported accepted Stage4 data beyond these three optimization IDs. Stock/budget controls select existing accepted cases; a lead slider changes the displayed trajectory, not the optimization horizon. Synchronize station/origin/direction/lead/scenario filters only where applicable. Keep node, cohort and regional metrics separate and expose unavailable combinations honestly.

Historical recorded activity, retrospective forecasts, synthetic inventory/transfers and optional current GBFS must have separate labels/timestamps. Live GBFS is optional and is not a Stage6 acceptance gate. Full geographic overlay, rights clearance, map-tile terms and public hosting remain Stage7 checks. Optimization did not lower rental rejections in these cases; report adverse trade-offs alongside lower full-return counts and the unmapped synthetic-buffer limitation.

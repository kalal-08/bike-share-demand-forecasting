# Stage 6 Batch 2 July pilot

**PASS_RESEARCH_SCOPE for the one approved July case. Full Stage6 remains IN_PROGRESS.**

## Matched population and correctness

Origin2026-07-15T04:00Z,24hours; frozen IDs6140.05/5788.13/6233.04; synthetic cap20/stock10; budget5; complete directed synthetic graph with cost1 per bike/arc; weights100/100/1; seed42; RETURNS_FIRST. Paired reported coordinates were collected only AFTER planning and never entered costs.

One source scan:4,993,137 rows =4,990,759 outside selected scope +2,378 scoped records. Of those,2,372 were eligible (1,170 inflow,1,174 outflow,28 internal),2 ongoing arrivals were excluded and4 linked endpoints were unresolved. Eligible trips produced2,400 offered events (1,202 departures/1,198 returns). Ongoing-arrival exclusion=2/1,200=0.1667%. Global source assignment flags:3,028 start IDs and15,181 end IDs unassigned; they are overlapping source diagnostics, not per-node demand losses. No unresolved-time records occurred in the examined source snapshot.

The144 selected planning cells (3 nodes ×2 directions ×24 leads) passed model/calibration/interval/origin checks. All three plans were frozen with source_rows_at_freeze=0. Exact final-generation ride decisions used2,378 keys/7,134 probes/15 SELECTs. Every policy's independently checked transfer conserved30 bikes; every one of2,400 offered events per policy passed conservation/capacity validation. There were no additional source scans, native refits or replays on accepted-cache reuse.

## Results

| Policy | Moved bikes | Surrogate objective | Synthetic rental rejections | Synthetic full-dock returns |
|---|---:|---:|---:|---:|
| NO_MOVE |0|12700|100|112|
| HEURISTIC |0|12700|100|112|
| OPTIMIZED |5|12205|100|107|

All native solves were OPTIMAL. For NO_MOVE/HEURISTIC that means optimal **fixed-plan surrogate scoring**, not globally optimal transfer selection. Optimization sent5 bikes from6233.04 to5788.13. It reduced simulated full-dock returns by5 (4.46% against112), with **no reduction in rental rejections**. Movement cost5 is an abstract synthetic penalty, not kilometers or money. Objective components and native bounds are in batch2_closure.json.

## Node/geometry limitation

Paired display positions were found for two IDs;5788.13 has none and has zero admitted offered events in this July source/window. The predeclared optimizer still used its assumed synthetic capacity as a buffer. That is permitted by this research graph, but is not proof of a physically usable station or real operational benefit. Do not remove/reselect this ID after seeing the outcome. Record zero-event/unmapped flags for all future cases. A geographic arrow to this endpoint is unavailable; an honest schematic/table can show the complete synthetic graph. Display rights and physical historical identity remain NOT_VERIFIED.

## Costs, recovery and publication

Corrected worker wall time=69.470s. Phase times: forecast/plans1.221s; input authentication50.630s; one extraction11.440s; identity/geometry/cache3.047s; three replays/independent validation1.828s; accepted-reader/cache1.057s. Peak observed RSS=919,445,504 bytes; active workspace peak=23,580,784 bytes. Sampling/logical file-byte charges do not prove instantaneous maximum or physical device I/O.

The original reader missed the accepted prediction_status rename and spent115,200 forecast-row reservations before failing. Schema aliases/required-column checks and pre-decode durable reservation are corrected; seven focused regressions passed. The owner approved110,400 additional rows, effective cumulative cap230,400. The failed115,200 remain charged; no other limit or original clock changed. Original failure/code lineage and synthetic preparation attempts remain retained. Native calls3/9, configured solver-time reservations15/45seconds, authentic replays3/3 and source attempts1/1.

The accepted immutable manifest, event cache, plan bundle, separate display coordinates and per-policy checkpoints remain local/ignored. Completed input hash proofs were anchored at closure after file-identity continuity checks, without backdating, for measured Batch3 reuse. Code licensing does not authorize publishing raw events/coordinates. No cleanup, new dependencies, PostgreSQL/Git mutations or Stage7 occurred.

See next_batch3_proposal.md. The remaining17 cases require a new measured grant; no automatic expansion. The Stage7 analytical contract remains a draft until the required views and valid-combination catalog are complete. Physical/calendar/provider-timezone limitations remain; the 24-month compatibility audit is metadata-only.

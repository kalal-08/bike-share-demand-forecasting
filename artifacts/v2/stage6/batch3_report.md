# Stage 6 Batch 3 and final research-scope closure

Status: **PASS_RESEARCH_SCOPE**. Stage 7 is NOT_STARTED.

The fixed catalog contains18 cases and54 policy results: three origins, stocks6/10/14, budgets5/10, seed42 and RETURNS_FIRST. The July stock10/budget5 result was reused;51 new native solves and51 fresh replays completed. All54 plans and replays passed independent integer/stock/capacity/budget/arc/conservation checks. Native statuses: {'OPTIMAL': 54}. OPTIMAL on fixed no-move/heuristic scoring is not a claim that those transfer policies are globally optimal.

## Work and resources

Two new scans reconciled10,229,091 August/September rows; July was not rescanned. Across the three accepted windows15,222,228 rows were processed once. Selected forecast reads were230,400 new rows; the prior failed115,200 reservation remains charged. Batch2 plus Batch3 forecast reservations total460,800 versus345,600 successfully read rows.

The Batch3 worker took93.286s end to end. Forecast/input preparation1.124s; freeze51 plans4.744s; two scans, scoped identity and caches32.761s; exact paired replay/cache/views54.300s; finite acceptance0.120s. Peak processing aggregate RSS953,057,280 bytes; observed active workspace peak253,742,219 bytes. These are worker measurements; the continuous expansion charge also includes code/tests/review and closure (560.758s), not just worker runtime. Closeout has a separate900-second grant and inherited counters. Authentication is logical reserved file bytes, including a documented112,208,224-byte conservative small-hash allowance; it is not device I/O telemetry.

## Results and limitations

Optimized full-dock returns decreased in all18 configurations, by2–8 versus no-move. Rental rejections improved in0 cases, stayed equal in10 and worsened in8, by up to8. The hourly forecast surrogate can trade off realized event outcomes; do not market this as universal improvement. Exact deltas against both no-move and heuristic, movement quantities and surrogate cost components are retained in manifest-bound views.

ID5788.13 had zero offered events and no paired display coordinate in all three windows. Its assumed synthetic capacity can act as a buffer. Do not infer physical closure/usability, invent geometry, remove the ID after seeing results or claim real dispatch benefit. Each window is a declared source-month subset, not a verified calendar-total population. All excluded/ongoing arrivals and denominators remain available from the normal reader. Repeated configurations share event windows and are not independent empirical samples.

## Verification and retention

Nine focused tests passed; existing Batch1/2 passing evidence was reused. A final read-only review led to three fixes: expose admission/lineage, pin scientific-proof references and reserve unmetered small hashes. A final configuration projection exposes exact move budget/weights/arcs/native version without decoding IDs. None changed planning or replay results. The normal accepted reader demonstrated distinct stock selections, exact supported metrics/configuration and zero source/solve/replay work.

Cleanup removed426 dependency-free Stage6 synthetic test files, freeing2,602,116 bytes. All284 protected files kept identical file metadata;43 reparse fixtures were retained without traversal. Raw data, accepted Stage1–6 inputs/results/caches, original code snapshots, failed receipts and all accounting remain. No unrelated code or historical dataset was deleted.

## Stage 7 boundary

The analytical interface STAGE6_ANALYTICAL_V1 is ready for local finite scenario/policy selection. Stage7 owns rights-cleared C9 exports, payload/security/accessibility/responsive tests, map/tile attribution and zero-cost static hosting. General forecasts are not limited to the three optimization IDs. Full geographic arrows are unsupported for5788.13; provide an honest table/schematic or partial map. No Stage7 implementation, downloads, dependency/Git/PostgreSQL changes occurred.

Final metadata consistency detected a live authentication-journal reference in the first closure receipt. Its immutable snapshot and versioned scientific/interface receipts supersede that finalization reference; original receipts remain historical. A focused mutation regression passed. No source, solve or replay work was repeated. The current interface is accepted_interface_v2/manifest.json; schema remains STAGE6_ANALYTICAL_V1.

Closeout closed in553.132s, including final tests, proof repair, cleanup and documentation; no counters reset. Retained Stage6 regular-file bytes at closure:278,469,824; Batch3:254,013,691; closeout:492,367. Reparse fixtures are excluded from byte census. Exact written/deleted paths are recorded in batch3_changed_files.json and the pinned cleanup result. Processing telemetry does not claim device-I/O or whole-machine peak measurements.

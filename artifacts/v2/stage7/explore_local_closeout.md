# Stage 7 Explore local design review handoff

Status **PASS_LOCAL_COORDINATE_CATALOG_AND_EXPLORE_VERIFICATION**. The candidate is ready for design review. Public Stage 7 release gates remain open. The working Overview, Explore and combined mockups retain their prior hashes and navigation.

## Accepted data

- All 24 accepted source partitions from October 2024 through September 2026 reconciled exactly against the Stage 2 cohort counts and masks. The earlier accepted November pilot was reused without a ledger reread. The merged result contains 92,028,570 countable pickups and 91,805,178 countable returns. These are recorded completed-trip endpoints within the accepted snapshots, including diagnostic observations later masked as unavailable for display.
- The local catalog covers 2,674 recorded IDs across 731 UTC dates, including partial boundary dates. The snapshot window is 2024-10-01 04:00 UTC to 2026-10-01 04:00 UTC exclusive. Sparse counts and masks are distinct from scoped zeros. Unbounded masks and both DST candidate hours are retained.
- Stage 4 export contains 10,598,400 directional forecast cells for 100 evaluated IDs, 92 source test partitions, and 93 UTC origin dates including the final partial date. All leads and direction pairs verified. Held-out labels are present for 10,543,200 cells and withheld for 55,200.
- The accepted local manifest contains 6,593 versioned files totaling 1,144,972,152 bytes. SHA-256 of the manifest is `f0ff44df302e4b53549761ffae1b961efe408ef14cfc9d9f7b8e2c3fdb304e92`. Each pack was read back and authenticated. Retained history packs were compared byte-for-byte against the verified aggregates before adoption.

## Costs and recovery

Full grant elapsed 3,737.73 seconds including recovery. Cumulative charges were 187,637,992 ledger rows, 21,968,100 reference rows, 10,713,600 forecast rows and 5,939,500,737 authentication bytes. Peak aggregate RSS across attempts was 1,183,268,864 bytes. Peak additional disk was 1,204,335,100 bytes. All stayed within the recorded grant.

The initial October whole-ledger query exhausted DuckDB spill. The approved replacement used bounded Arrow batches. All source partitions then passed. A month-wide UTC merge exhausted DuckDB memory and was replaced with three-day windows. The first forecast grouping query exhausted DuckDB memory after reserving one daily member. The recovery verified the existing history packs without rewriting them, then grouped one forecast partition at a time in Arrow and Python. Prior budgets and executed runner revisions remain in the ignored local run directory. No accepted input was rebuilt and no CSV was read.

## Review surface

Run `.venv-v2/Scripts/python.exe -B -m scripts.stage7_explore_review --port 8766` if the review server is stopped. Open <http://127.0.0.1:8766/data/v2/stage7/preview/explore-candidate.html>. The server is loopback-only and serves an explicit allowlist of the candidate, working previews, accepted packs and linked evidence. Direct file URLs cannot fetch the split packs.

The candidate has a local NYC map with clustered pins, map and manual A/B selection, and three nearby suggestions. Both charts share a date, forecast start, scale and hour cursor, with 3h, 12h and 24h views. Historical comparison stays available for IDs without a shared forecast. When held-out counts exist for both stations, visitors can enable Observed afterward. The selectors and charts remain usable if map data is unavailable. Historical station identity and public display rights remain unverified.

Earlier data export suite: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_stage7_history_full.py tests/v2/test_stage7_history_pilot.py -q -p no:cacheprovider`, 7 passed. Chrome checks verified the accepted September sample exactly, all 24 table rows, forecast start switching, overlays, unmatched and unavailable forecasts, historical comparison, unavailable boundary hours, keyboard cursor, map/list selection and fallback, six viewport widths down to 320 px, zero console errors, and refusal to serve a raw-data route. A separate metadata check confirmed the catalog, pack inventory, cumulative charges and working preview hashes.

Review the candidate before replacing the working Explore page or changing Overview navigation. Public deployment, expanded forecast coverage and public map coordinates remain separate gates.

## Implemented Explore design direction

Keep one map and two station charts. Allow both stations to be selected on the map or manually. Rank nearby suggestions by distance from Station A and identify which share the selected forecast start. Offer a historical comparison when the pair has no common forecast start. Omit map radius and chart shading unless they represent a defined distance or time window.

Keep Historical activity and Forecasts as separate modes using the same pickup and return chart layout. Historical activity shows recorded completed-trip counts for the selected date. Forecasts show the accepted model predictions for a supported start time. An optional observed overlay shows matching held-out counts when available. In both modes, show the selected hour and values inside each chart, synchronize the cursors, and support hover, tap and keyboard inspection. The 3h, 12h and 24h controls change the display window. Keep simulated inventory, bike moves and replay outcomes on Scenarios.

## Accepted coordinate catalog and browser verification

The separately approved expansion exited 0 using:

    .venv-v2/Scripts/python.exe -B -m scripts.stage7_coordinate_expansion --authorization artifacts/v2/stage7/coordinate_expansion_authorization_v1.json

- 23 new physical Parquet passes reconciled exactly: 87,103,139 source rows and 174,206,278 endpoint projections. September reused its authenticated shards. A preflight check initially rejected the valid admission order. The guard now validates exact month membership and retains manifest order. No source rows were read by the rejected preflight.
- 24 UTC monthly packs passed SHA-256, population, catalog membership, location-policy and directional reconciliation checks. The accepted manifest is `data/v2/stage7/coordinate_expansion_v1/web/manifest.json` with SHA-256 `78ea3ba081854ea1a9b43e9e99f0ca722f98f2b122c5b0e75feef2dc07ac6c9c`. Monthly browser packs total 13,186,307 bytes.
- Across the 2,674 searchable IDs, 2,639 have a source-reported point in at least one month and 35 have none. The NYC viewport can display 2,635 IDs in at least one month. Ten ID/month points fall outside that viewport, across four additional IDs. They remain in the catalog and stay selectable without a pin or nearby suggestion. Five ID/months were ambiguous. Monthly point coverage ranges from 2,194 to 2,464 IDs before the viewport filter. September has 2,464 map points and 210 IDs without a pin.
- Run elapsed 1,037.96 seconds. Authentication charged 18,129,187,892 bytes. Peak aggregate RSS was 1,524,658,176 bytes and peak additional disk was 2,544,942,524 bytes. Minimum free disk was 48,853,098,496 bytes. All remained within grant.
- Geometry and research-scope tests: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_station_geometry.py tests/v2/test_research_scope.py -q -p no:cacheprovider`, 17 passed. Node checks verified geographic outlier filtering and removal of stale pins for out-of-period dates.
- Headless Chrome used the accepted map and history/forecast packs at 1,440px and 480px window settings. Both runs passed three nearby suggestions, keyboard map selection, map/list synchronization, exact agreement for 192 pickup/return values per viewport across September 15 starts at 00:00 and 04:00 UTC, all three chart windows, responsive chart positions, history fallback, zero versus unavailable, a delayed stale response and clearing pins on the October 1 boundary. Earlier browser checks verified continued chart operation with the map catalog absent.

Local review is the end of this scope. Keep the working pages and navigation until design approval. Public map data rights, release and deployment remain separate.

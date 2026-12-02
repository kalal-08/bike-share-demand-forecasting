# Stage 7 coordinate pilot result and proposed catalog expansion

## September pilot accepted

Status **PASS_COORDINATE_PILOT_ONLY**. The owner approved the September-only grant in this goal thread. The recorded command was:

    .venv-v2/Scripts/python.exe -B -m scripts.stage7_coordinate_pilot --authorization artifacts/v2/stage7/coordinate_pilot_authorization_202609_v1.json

The command exited 0. The receipt is local at `data/v2/stage7/coordinate_pilot_202609_v1/pilot_receipt.json`, SHA-256 `0a35b6cc16a01c7c3d1a6a4d8cb3fcad8585ad142f3f3d45958a146e2edb4fd4`. The authenticated extraction checkpoint SHA-256 is `3c45900eae8bc7c5c1e0e899fc2e045de85ac7e7cd379f049d575547f9aacdeb`. The 16 point shards total 144,534,958 bytes and are available for expansion reuse.

| Metric | Measured |
| --- | ---: |
| Source rows / endpoint projections | 4,982,855 / 9,965,710 |
| Qualifying pickups / returns | 4,979,938 / 4,968,279 |
| Missing-ID pickups / returns | 2,917 / 14,576 |
| Authentication charged | 1,025,922,631 bytes |
| Projected compressed columns from footers | 286,406,040 bytes |
| Total elapsed / extraction / summary | 39.58 / 23.08 / 12.51 seconds |
| Peak sampled aggregate RSS / new disk | 889,339,904 / 145,658,590 bytes |
| Minimum sampled free disk / available RAM | 52,109,787,136 / 5,403,168,768 bytes |

Both directional totals equal 4,982,855. No other endpoint disposition occurred in this source partition. Synthetic fixtures supply the duplicate, conflict, invalid-pair and relocation evidence. The synthetic suite was not rerun because the runner and rule were unchanged.

Of the 2,674 catalog IDs, 2,464 have a September UTC event-month point from the September source partition, leaving 210 without a pilot pin. Of those, 37 have insufficient support and 173 have no September observations in the pilot summary. No ID/month was ambiguous in this pilot. The cross-month groups contain 40 August and 2,199 October IDs, all with insufficient support within this one source partition. The two existing preview IDs have supported same-endpoint observations: `6140.05` at `40.74173969, -73.99415556` and `6233.04` at `40.746872, -74.00821`. The three-observation rule produced 2,464 September pins at each of 50, 75 and 100 metres. At 75 metres, changing the minimum to two or five observations gives 2,475 or 2,455 respectively, keeping the two-date requirement. These counts describe the pilot only. Source-reported points do not establish physical identity, continuity of service or public display rights.

## Approved expansion grant

Status **PASS_LOCAL_COORDINATE_CATALOG**. See the [recorded grant](coordinate_expansion_authorization_v1.json) and [final local verification](explore_local_closeout.md#accepted-coordinate-catalog-and-browser-verification). Read the other 23 accepted Stage 1 Parquet source objects once, sequentially. The pinned Stage 2 inventory lists 87,103,139 physical rows and 15,438,813,619 source-object bytes for these objects. Reuse the authenticated September point shards and pinned exceptional identity decisions. Allow no September source reread, ZIP/CSV reads, rebuild of identity, or downloads.

| Resource | Proposed hard ceiling |
| --- | ---: |
| Elapsed time, including focused checks, authentication and publication | 5,400 seconds |
| New physical source rows / endpoint projections | 87,103,139 / 174,206,278 |
| Total authentication, including source objects and checkpoint/output proofs | 20 GiB |
| Aggregate RSS / new disk including scratch and failures | 2 GiB / 6 GiB |
| Free disk reserve | 10 GiB |
| Available RAM before launch / during execution | 1 GiB / 512 MiB |
| Native memory / spill | 512 MiB / 1 GiB |
| Processing workers | 1 |

The new physical-source allowance is one pass with zero retry headroom. Known cumulative source reservations on success would be 92,085,994 rows and 184,171,988 endpoint projections including the closed pilot. An interrupted uncheckpointed source read must stop if rereading would exceed the remaining grant. Use separate durable expansion accounting and charge all failed work.

The pilot's elapsed time and retained points scale by physical rows to about 12 minutes and 2.53 GB of new points. These are first-order estimates. Allow 30–60 minutes in planning for different monthly sizes, authentication, event-month merge, exact reconciliation and catalog publication. The 90-minute grant is a ceiling. Verify peak coexistence and authentication totals against pinned metadata before launch.

Keep bounded source-month checkpoints and reduce one UTC event month and station shard at a time across all contributing source checkpoints. Preserve cross-month endpoints, stable occurrence indices and exact observed coordinate pairs. Authenticate accepted input ancestry and checkpoint descriptors, reserve before reading, and reuse completed shards on recovery. Reconcile each source and direction, then verify unique catalog ID/month keys, exclusion reasons and exact browser projections. Include an explicit out-of-scope status for any event month beyond the browser date range and retain its reconciliation. Export compact monthly packs with no row-level provenance, under an atomic local manifest. Use the same 3-occurrence, 2-date, 75-metre policy. Keep public rights unverified pending a separate release gate.

After an accepted local catalog, finish the authorized Explore candidate using the unchanged historical and forecast packs. Preserve working previews and stop at local design review. No deployment, dependencies or Git mutations.

## Expansion preparation

The event-month reducer now combines all supplied source shards before applying the support, representative-pair and spread rules. It processes one UTC month and station shard at a time. A synthetic August/September fixture verifies that neither source has sufficient support alone, the merged September point meets the policy, the exact UTC October boundary is excluded from September, and input order does not change the selected point. Focused geometry and research-scope suite: 13 passed. No authentic expansion reads occurred.

The browser projection now reports mapped, ambiguous, insufficient-support, missing-pair and no-observation states for each UTC month. It preserves exact IDs and approved coordinate pairs, excludes occurrence provenance, and rejects duplicate station/month entries. The focused geometry and research-scope suite passed 14 tests. This validation used synthetic fixtures only.

Metadata preflight authenticated the 24 linked Stage 1 manifests and matched each accepted accounting anchor, canonical object descriptor, Parquet footer population and pinned Stage 2 identity EOF entry. The [input inventory](coordinate_expansion_input_inventory.json) records 23 projected passes and one September checkpoint reuse. All 24 source months are present. The 23 new objects total 87,103,139 rows and 15,438,813,619 bytes, matching the proposed grant. Only compact proofs and footer metadata were read. Source-object and shard content authentication remains an execution step.

The expansion grant loader now requires the exact proposed limits and policy, binds the input inventory SHA-256 (1faa1e281dda032988f02ba1118fed0890ed591253571a51b3811ac4901de62f), and refuses any schedule that rereads September or exceeds the approved population. Focused geometry and research-scope suite: 15 passed, including rejection of a proposed grant, mutated inventory and September reprocessing. The guarded processing and publication path remains to be wired.

The guarded per-month extraction step now reuses the pilot extractor. It reserves both row counters before parsing, verifies exact counts by direction, and pins the point shards and missing-pair evidence in a durable checkpoint. It rejects a second pass into the same work directory and refuses to project the September reuse entry. Focused geometry and research-scope suite: 16 passed. The synthetic extraction produced a departure and arrival on opposite UTC months. The full controller and final publication still need wiring.

## Controller readiness

The initial guarded runner now authenticates the pinned manifests, identity proof, accepted history catalog and September shard checkpoint, then processes the authorized schedule and publishes local monthly packs behind a manifest. The accepted history catalog pin for the grant is SHA-256 403aaff6444f1616d499fb340572ab7c7b7c9708f70291f475cb6b05e5218252 and 248,082 bytes. The end-to-end synthetic test verified one new source pass, September shard reuse, merged coverage and publication. The focused suite passed 17 tests. An authentic grant has not been recorded, and the interrupted-run resume path still needs verification before launch.

The controller now supports checkpoint recovery after a recorded pre-publication stop. It retains the old stop receipt in the budget, subtracts elapsed runtime, reauthenticates retained output under the same byte ceiling, and refuses uncheckpointed source work or a watchdog stop. A synthetic interruption at the merge proved that recovery publishes from retained points while the test explicitly prohibits any new source projection. Focused suite: 17 passed. Abrupt or partial-publication stops fail closed for inspection.

While the expansion grant is pending, the separate Explore candidate now has 3h, 12h and 24h comparison windows, synchronized in-chart values and mode-specific guidance. The accepted pack loader and full-day accessible table remain in use. A Node smoke check verified script parsing, window boundaries, pointer indexing, inspected-hour retention and all 24 table rows. Full browser verification awaits the map catalog. The working Overview and Explore pages were not edited.

Explore now offers only forecast dates and UTC starts shared by the selected pair. Station B has manual ID search, and a pair with no shared start can switch directly to historical comparison while retaining both selections. Node smoke checks passed against the accepted September demo start and a synthetic disjoint forecast pair. Browser verification and map integration remain pending.

The local review server and Explore candidate now read accepted, month-scoped coordinate packs. The browser verifies the selected pack, discards superseded responses and offers the three nearest mapped IDs with distance and forecast-start availability while preserving manual Station B search. Synthetic checks passed for tie order, distance, unmapped fallback and HTTP access to accepted monthly files only. Pin placement and browser review remain pending.

The candidate has a local georeferenced borough layer with visible NYC Open Data attribution. The five-borough source response (be770a4463b68c2bacc0b0443380fe77936be0fb9c1835b5e9de53ff21effc34, retrieved 11/09/2026 21:47:32) was reduced to a 68,311-byte preview asset. Monthly points use the same projection, with clustered network view, Station A neighborhood zoom, and an A/B viewport. Node fixtures passed for projection, grouping and both viewport modes. No Citi Bike sources were read. Authentic map verification, public display rights and local design review remain open.

The candidate now has the map and A/B selectors side by side, followed by shared filters and equal-width charts that stack on small screens. Headless Chrome loaded the accepted September 15 demo forecasts and rendered both station charts and the 24-hour table at desktop and narrow viewport settings. The review server returned 404 for the unaccepted map manifest, and the accepted forecast comparison remained usable. Full-catalog map and browser interaction checks still depend on expansion.

Headless Chrome interaction checks passed at 1,440px and 480px window settings. A temporary in-memory map pack used the two accepted September pilot points without publishing an expansion manifest. The browser verified map zoom, keyboard pin selection, nearby suggestions, unmapped manual selection, history fallback, all chart windows and responsive chart placement. It matched all 192 displayed pickup/return cells per viewport against accepted exports for two shared forecast starts. The fixture did not verify network-wide map coverage.

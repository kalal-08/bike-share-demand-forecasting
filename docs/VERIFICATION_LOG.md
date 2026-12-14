# Citi Bike verification log

> Historical references to files outside the public checkout appear as paths. The retained evidence remains in the research workspace.

## Live demo release · 14 December 2026

The verified demo is live at the Worker URL in the [current results](results/V2_RESULTS.md). Cloudflare Workers Static Assets serves the independent release package deployed through Wrangler. The [final results receipt](results/v2_final_results_receipt.json) records the release version, 2,197 forecast IDs across two studies, and 181 saved historical comparisons. Entries below retain the status and limits of each earlier checkpoint.

Combined UI locked at review 20261213-4 (2026-12-13). Chrome passed at 320, 390, 800, 1366 and 1920 px. The private package matches the locked UI. Live street tiles and the borough outline are suitable with attribution. The full package remains local pending an explicit public file manifest and clean-checkout verification. [Public release review](PUBLIC_RELEASE_REVIEW.md).

Local repository cleanup (2026-12-13). Archived 26 unreferenced historical files and the generated V1 predictions CSV with SHA-256 copies and an archive manifest. Retained 276 reviewed paths with dependencies from current documentation, code, tests, proofs or existing work. Updated the V1 reference to explain CSV regeneration. Rechecked the private static package in Chrome, including both map states, all four reload positions and the April 20 replay. Public export review, Git staging, push, deployment and the post-deployment README rewrite remain pending.

Combined UI local lock (2026-12-13, review 20261213-2). Chrome verified one-page navigation at 390, 1366 and 1920 px, browser Back, reduced motion, default examples and the exact April 20 link. Rechecked chart wheel handoff at both 3h boundaries. The review server now revalidates preview HTML, with a revised Explore frame URL. At 390 and 1366 px a normal reload displayed Historical activity without the old chapter number. The street map info control started closed and opened on click or touch, with map data credits below. Repository packaging and public map-data clearance remain separate release work.

Single-scroll local preview (2026-12-12). The Stage 7 preview index now joins Overview, Explore, Scenarios and Results under one sticky header using the established chapter pages. Chrome verified smooth section navigation, keyboard focus, reduced motion, browser Back, the exact April 20 replay link and chapter sizing at 320, 390, 800, 1366 and 1920 px. Explore rendered the street map normally, and with map providers blocked it retained the local outline, station pins, charts and page wheel scrolling. The mobile calendar fit the visible viewport. Opening the preview in the Codex right panel was queued.

Page 3 local lock (2026-12-12, preview 59). Added a short explanation of why some truck stops follow a forecast peak under See full replay. Chrome verified the default Lower Manhattan replay, both saved truck stops, and the new note inside the expanded section at 390 and 1366 px.

Earlier truck timing screen (2026-12-12). Reviewed all 73 late-stop comparisons. In 34, the late stop was only for the opposite service direction. Two cases reused prior no-pass screens, 14 had no reachable earlier appointment before the relevant peak, and one was at the earliest allowed load hour. The remaining 22 passed the route and peak prefilters. The forecast-risk screen scored 12 appointments and none passed. No matched replay qualified to run. Page 3 remains on its verified timings. Case-level receipt (`../data/v2/stage7/page3_earlier_timing_screen_20261212.json`).

Page 3 rush-hour audit (2026-12-12). Matched 181 saved comparisons across ten areas to retained forecasts and compared truck-stop timestamps with the earliest positive forecast maximum per direction. 173 comparisons had both peaks at all stops. Eight had at least one stop without a positive return peak. Chrome verified display for all 181 comparisons and all six featured timing variants, plus the mobile disclosure. Case-level peak and timing evidence (`../data/v2/stage7/page3_rush_hour_peak_audit_20261212.json`).

Four-page scope reconciliation (2026-12-12, preview 53). History covers 2,674 IDs. Forecast coverage is 2,197 IDs: the original 100 plus 2,097 additional IDs. Latest accuracy figures apply to the additional 2,097. The remaining 477 comprise 247 sparse IDs and 230 without a training-period summary. Results now summarizes the live 181-case development catalog: 53 helpful, 94 ties and 34 station-harm cases (29.3%, 51.9%, 18.8%). April 20 remains the illustrative case. Chrome verified all four pages at 1440 and 390 px, live counts, scope wording, matching green and no overflow. A Results encoding-write failure was corrected with explicit UTF-8 and rendered-page verification.

Page 3 local lock (2026-12-12, preview 45). Linked five older comparisons and verified all 181 saved selections through the live reader in Chrome. Counts across ten areas are 53 helpful, 94 ties, and 34 station-harm comparisons. The nine areas outside Lower Manhattan reconcile to 40 helpful, 80 ties, and 17 station-harm cases. All 181 rendered verified inventory and rider details. Desktop and narrow viewport overflow checks, JavaScript syntax, and git diff checks passed. The layout and featured default were retained.

Local four-page lock (2026-12-11, preview 43). Chrome loaded Overview, Explore, Scenarios, and Results at 1440 and 390 px. Verified all four navigation targets from each page, no horizontal overflow, both Overview illustration controls and route emphasis, and the default helpful Scenarios decision with full replay collapsed.

Four-page local review (2026-12-11). Updated navigation to the standalone previews, aligned the Overview copy with the forecast and matched replay method, and documented Scenarios area and date eligibility. Scenarios now uses green for helpful moves, violet for ties, and neutral gray for station harm. Results distinguishes the original 42-case chart from the 84 saved Scenarios comparisons. Chrome loaded all four pages at 1440 and 390 px and verified navigation targets, the Scenarios default and populated date picker, and the collapsed replay details. The Overview illustration geometry and saved analytical results were retained.

Final three-area follow-up (2026-12-11). Screened 108 unused area-date starts on 12 verified corridors. One shared pass apiece over the accepted April and May sources supported 76 matched comparisons and 152 independent ledger checks in 141.0 seconds. Independently reconciled all saved ledgers and publication flags. Chrome verified all ten area filters and 22 new cards, exact counts and links, and keyboard disclosure at 1440, 390 and 320 px. Node syntax and git diff checks passed.

Six-area May follow-up (2026-12-11). Verified 21 frozen routes against retained 26A and March designation evidence, completed one shared May source pass in 92.4 seconds, and reopened 21 comparisons with 42 independent ledger checks. Chrome verified seven area options, all four new cards and their pickup denominators at 1440, 390 and 320 px, and the exact Midtown link and keyboard disclosure. Page 3 markup differs only by script version. Node syntax and git diff checks passed.

May area follow-up (2026-12-11). Reopened eight prior paired ledgers and reconciled their certified hashes and station deltas. Audited all 730 daily starts across ten areas, including 174 exact inventory starts. Verified both new replay batches (39 cases, 78 independent ledger checks) and all 11 publishable moves. Chrome verified the exact date list for each area, all new replay cards, narrow and desktop layouts, keyboard access, and May 16 area disambiguation. Node syntax and git diff checks passed.

Multi-area May follow-up (2026-12-11). Checked 26 starts across ten areas and froze 11 forecast witnesses. Seven passed the historical route checks, were evaluated in one authenticated May source pass, and received 14 independent ledger checks in 76.0 seconds. Chrome verified all four published cases, the original default, May 16 and the exact May 8 link at desktop and narrow widths. Node syntax and git diff checks passed.

North Brooklyn May 16 (2026-12-11). Built nine modeled paths and screened 20 appointments. Cross-checked the selected 64-segment route against LION 26A and the March NYC truck-route map, including a geometric check of two split segments. One matched replay completed in 61.6 seconds with two independent ledger checks. Chrome verified the original default, area labels on the shared May 16 date, exact North Brooklyn link, truck stops and service denominators at 1440, 390 and 320 px. Node syntax and git diff checks passed.

Ten-area readiness and Results preview 16 (2026-12-11). Authenticated eight forecast arrays and 174 exact-start inventory packs, then verified the ten-area roster, route exclusions, and reserved origins. Both Page 3 hashes matched the locked baseline. Chrome verified the Results wording and keyboard evidence at 1440, 390, and 320 px.

Page 4 preview 14 (2026-12-11). Chrome verified both forecast blocks at 1440, 390, and 320 px, keyboard access to Evidence, four live evidence links, and the exact April 20 replay. Pages 1–3 scope figures were checked. The compact receipt preserves the original fields exactly.

Forecast expansion (2026-12-11). The first attempt was stopped after bucket 1 when the UTC input roster was found to omit the trailing UTC date; its pending output was retained. The corrected run authenticated all 5,848 history packs, reproduced all 8,064 pilot cells, and published eight arrays in 68.885 seconds. Independent readback in 0.741 seconds verified the output hashes, shapes, coverage reconciliation, metric arithmetic, and unchanged Page 4 hash.

Page 4 preview 13 (2026-12-11). Chrome verified the forecast scope note, existing figures and no horizontal overflow at 1440, 390 and 320 px. Git diff check passed.

Page 4 preview 12 (2026-12-11). Chrome verified the scope wording, headline figures, April 20 counts, and keyboard disclosure without overflow at 1440, 390, and 320 px. The replay report returned HTTP 200. Git diff check passed.

Page 4 preview 11 (2026-12-11). Chrome verified the final copy, headline figures, and layout at 1440, 390, and 320 px. The evidence disclosure opened by keyboard, all three evidence links returned HTTP 200, and the April 20 link opened the exact saved replay. Both locked Page 3 file hashes matched before and after.

Page 3 preview 32 and Page 4 preview 8 (2026-12-11). Chrome verified gray, plum and green outcome styles, both keep-in-place notes, and the April 20 example at 1440, 390 and 320 px. Git diff check passed.

Page 4 final check (2026-12-11). Chrome passed figure and wording checks, layout at 1440, 768, 390 and 320 px, keyboard disclosure, all links and the exact July 10 example. Both locked Page 3 hashes matched. Git diff check passed.

Page 4 (2026-12-11). Chrome verified the 9.4% and 7.0% lower forecast errors, replay counts of 11, 14 and 17, layout at 1440, 390 and 320 px, keyboard navigation and HTTP links. Page 3 files match their locked checksums. Git diff check passed.

Page 3 lock at preview 31 (2026-12-11). Local HTTP check confirmed live Browse replays and plain start-line markup. No new browser layout test or replay ran during the lock.

Page 3 preview 29 (2026-12-11). Chrome verified Browse replays, Featured examples, All comparisons, and outcome filtering at 1440, 390 and 320 px.

Page 3 preview 24 (2026-12-11). Verified footer removal on the local preview while preserving historical simulation context and full replay.

Page 3 preview 23 (2026-12-11). Verified the quantity explanation against all 42 saved cases and checked one-bike and seven-bike illustrations and keyboard disclosure in desktop and narrow Chrome.

Page 3 preview 22 (2026-12-11). Chrome passed all 42 saved cases at 1440, 390, and 320 px, both picker modes and August 29 starts, keyboard disclosures, and conditional forecast headings. JavaScript syntax and git diff checks passed.

Page 3 lock (2026-12-11). Chrome passed all 42 original comparisons at 1440, 390 and 320 px, both August 29 starts, six featured timings, keyboard disclosure and inbound fallbacks. Verified final wording and footer link removal. JavaScript syntax and git diff checks passed.

Midtown August 21 (2026-12-11). **VERIFIED TIE.** One bike delivered. Failed pickups stayed 1 of 3,000 and blocked returns stayed 0 of 2,924. No station changed. Pages 3 and 4 unchanged. Pilot evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md`)

Midtown follow-up (2026-12-11). **AUGUST 19 DONOR DIVERGENCE VERIFIED / AUGUST 20 NO MOVE PROPOSED.** The follow-up evaluated 360 appointments and froze none. No new rider reads or replay. Pages 3 and 4 unchanged. Trace and screen (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md`)

Midtown August 19 pilot (2026-12-11). **VERIFIED RESEARCH REPLAY / STATION HARM.** The modeled one-bike move increased failed pickups from 34 to 35 of 4,497. Blocked returns stayed at 4 of 4,514. Midtown was not added to Page 3. Page 4 remains on hold. Pilot and verification (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md`)

Page 3 originals (2026-12-11). Chrome checked all 42 original comparisons at 1440, 390, and 320 px against receipt station inventories and aggregate service denominators. Both August 29 starts, the six featured timings, keyboard controls, and inbound fallbacks passed. JavaScript syntax passed. The Midtown inventory and forecast packet hashes matched the published manifests.

Page 3 decision examples (2026-12-11). `node --check` passed for `scenarios.js`. Local Chrome verified all 13 dates at 1440, 390, and 320 px, both rejected cases against saved totals, six verified retimings, keyboard disclosure, and exact, mismatched, and forecast-only links.

May larger-move pilot (2026-12-11). Verified the two predeclared forecast decisions and one matched comparison with identical starting stock and 8,231 offered rider events. Two independent ledger checks passed. May 19 delivered exactly two bikes and had two extra failed pickups at the donor. May 21 opened no replay. Execution used 77.67 seconds and 866,086,912 bytes peak RSS. Chrome verified the existing 11 dates and both pilot dates stayed out of the picker. Accounting (`../data/v2/stage7/larger_move_may_pilot_20261211_v1/accounting.json`)

Older rush-hour timing batch (2026-12-10). Froze nine changed appointments before reading rider outcomes. Five shared monthly projections recovered original admissions, with 1,590 read-only identity SELECTs. Nine candidate arms and 18 independent checks reconciled 75,839 offered rider events per matched set. Three improved without station harm, three tied and three had station harm. All 27 forecast decisions closed. One worker used 180.83 continuous seconds and 1,068,916,736 bytes peak RSS. Chrome verified all 11 dates, all six replacement times, both truck stops, exact origin links, rejection of ties and harms and desktop and narrow layout. Closed accounting (`../data/v2/stage7/older_rush_timing_execution_20261210_v1/accounting.json`)

Rush-hour timing follow-up (2026-12-10). Froze six changed appointments before opening rider outcomes. Six matched replays and 12 independent checks reconciled 49,905 offered events across cases. Two passed the station-wise gate, two tied, and two had station harm despite unchanged group totals. One worker used 95.60 continuous seconds and 366,542,848 bytes peak RSS. Chrome at 1440, 390 and 320 px verified all 11 dates, both replacement timings and inventory, hidden rejected moves, exact starts, keyboard access and normal reload. Closed accounting (`../data/v2/stage7/rush_timing_followup_20261210_v1/accounting.json`)

June 24 timing replay (2026-12-10). Recovered 7,394 occurrence rows with 330 read-only identity SELECTs. Reconciled 7,616 offered rider events and the original admission hash. Independent checks passed for the saved baseline and one frozen candidate. All ten stations passed the pickup and return no-worsening gate. The attempt used 51.01 continuous seconds and 224,645,120 bytes peak RSS. Live Chrome verified the new exact-origin route, both inventory snapshots, group totals, all 42 case entries, keyboard controls, narrow layouts, and denial of the raw replay URL. Closed accounting (`../data/v2/stage7/june24_rush_timing_replay_20261210_v1/accounting.json`)

Page 3 Scenarios candidate (2026-12-10). Live Chrome checks at 1440, 390 and 320 px covered keyboard operation, July 10 pickup and return denominators, truck inventory, May 18 tie, August 24 harm, August 21 forecast-only screen, and exact, partial and unsupported Explore handoffs. A synthetic duplicate exercised the ambiguous-case picker. The loopback server rejected a raw replay input URL.

Full replay handoff (2026-12-09). Checked 73 exact component dispositions and 210 new station-case metrics. Verified 30 matched arms, one projection per needed month, prior reference and work accounting preservation, normal reader reopening, and both reserved origins. [Full replay completion](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_completion.md)

Full replay preflight (2026-12-09). Verified exact forecast and inventory eligibility, disjoint component memberships, reserved origins, six source descriptors and physical Parquet footers, prior evidence counts and consolidated grant arithmetic. Zero new trip rows, identity queries, screens or replay. Full replay preflight (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_preflight.md`)

June 1 (2026-12-09). One source pass and two independent arms verified. Reconciled pickup, return and suppressed-return counts at every station. The ordinary reader reopened the published case, rejected a mismatched origin and preserved both reservations. June replay and handoff (`../artifacts/v2/stage7/time_aware_rebalancing_batches/june_01_verified_replay.md`)

June 1 runner safeguards (2026-12-09). Three synthetic tests passed. Below-reserve launch creates no execution namespace. A no-move screen reads no replay inputs. A screen failure preserves its receipt. The authorized authentic attempt remains unstarted.

Page 3 seven-date audit (2026-12-09). Checked all 18,718 fixed-date selections through the published reader, reconciled 66 station metrics to their network totals and verified the protected origins. No new source reads or replay. Seven-date audit (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_seven_date_audit.md`)

Page 3 data handoff (2026-12-09). Checked 334 retained station-case metrics and strict verdicts, all 26 replay references, exact June forecast and inventory parity, prior-hour cutoff and all four normal reader states. Preserved both reserved origins. No new replay. Verified Page 3 data handoff (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_data_handoff.md`)

24-month inventory handoff (2026-12-09). Two-date June pilot matched all 25 earlier verified rows and verified 36 additional selections. Six archive waves reconciled 178 exact origins and all 26 retained cases. Four focused tests and normal reader checks for verified zero, stale, archive absence, wrong origin and replay references passed. Inventory handoff (`../artifacts/v2/stage7/time_aware_rebalancing_batches/inventory_24_month_handoff.md`)

24-month forecast handoff (2026-12-08). June pilot passed exact parity on 1,050 retained trajectories. Full expansion verified 5,848 source pack bindings, 730 dates, 2,674 IDs, every saved daily pack range, and normal reader cases for complete, partial, unsupported origin, warm-up, final boundary and accepted Stage 4. Nine synthetic tests passed. Forecast handoff and metrics (`../artifacts/v2/stage7/time_aware_rebalancing_batches/forecast_24_month_handoff.md`)

June forecast metadata preflight (2026-12-08). Verified accepted manifest hashes, the 730-date roster, 304 history pack descriptors, 30 June origins and proposed grant arithmetic. No forecast payload, history pack body or original trip row was read. June preflight and grant (`../artifacts/v2/stage7/time_aware_rebalancing_batches/forecast_24_month_june_preflight.md`)

May follow-up (2026-12-08). One shared 4,694,878-row source pass fed four matched comparisons and eight independent ledger checks. Verified 55 station-case pickup and return comparisons, the preserved May 16 and 23 receipts and both reserved origins. Closed in 168.307 seconds with 909,824,000 bytes peak RSS. Follow-up results and evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_followup.md`)

May weekly pilot (2026-12-08). Verified both matched comparisons with four independent ledger checks and all 36 station-case pickup and return comparisons. One source pass covered 4,694,878 rows. Closed in 108.526 seconds with 871,682,048 bytes peak RSS. The work stopped at the service verdict. Both immutable comparisons and the compact replay cases are pinned in the closure. Result and next wave (`../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_pilot_result.md`)

May weekly-forecast pilot (2026-12-08). **PREFLIGHT CLOSED / GRANT PROPOSED.** Forecast-only screening froze May 23 and May 16 at 10:00 UTC. No trip rows decoded or rider outcomes opened. Page 3 UI and reserved windows unchanged. Pinned handoff and limits (`../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_pilot_preflight.md`)

Historical forecast and Page 3 data (2026-12-08). **CLOSED / 730 DATE ROWS.** Weekly research forecasts completed on 629 earlier dates, 85 have compatible starting inventory, and 20 verified replays are indexed for Page 3. Independent validation remains reserved. Plan and executed closeout (`../artifacts/v2/stage7/time_aware_rebalancing_batches/historical_forecast_page3_expansion.md`)

Minimum-transfer replay follow-up (2026-12-08). **ALL 15 VERIFIED.** Five improved without station harm, four stayed neutral, and six worsened service somewhere. Page 3 has positive historical examples; wider policy promotion remains gated. Complete replay results (`../artifacts/v2/stage7/time_aware_rebalancing_batches/minimum_transfer_screen.md`)

Minimum-transfer screen (2026-12-08). **CLOSED / SERVICE GATE REJECTED.** Screened all 80 unused dates, froze 15 forecast witnesses and replayed two one-bike moves. Both added one blocked return. NO_MOVE remains default. Forecast screen and verified results (`../artifacts/v2/stage7/time_aware_rebalancing_batches/minimum_transfer_screen.md`)

Rebalancing coverage (2026-12-08). **CLOSED / 730 DATES AUDITED.** Found 80 unused dates with origin-matched forecast and reconciled inventory, pending linked-trip replay. Reserved dates and rejected service gate preserved. Coverage matrix and accounting (`../artifacts/v2/stage7/time_aware_rebalancing_batches/rebalancing_coverage_24m.md`)

Rush-hour dispatch experiment (2026-12-07). **CLOSED / SERVICE GATE REJECTED.** August 24 avoided one failed pickup and added three blocked returns at the receiver. August 21 had no forecast witness. Lock the research result; NO_MOVE remains default. Verdict and Page 3 evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/rush_hour_dispatch.md`)

August 29 return-protection replay (2026-12-07). **CLOSED / NEUTRAL.** Both arms had 9 failed pickups and 12 blocked returns with zero station-level changes. NO_MOVE remains the default. Verified verdict (`../artifacts/v2/stage7/time_aware_rebalancing_batches/post_unload_return_protection.md`)

Post-unload return protection (2026-12-07). **FORECAST WITNESS FROZEN.** The new guard rejects both prior August moves under their saved forecasts. The unused August 29 forecast yielded one frozen witness for a matched comparison. No new rider outcomes were opened. Diagnosis, metrics and replay proposal (`../artifacts/v2/stage7/time_aware_rebalancing_batches/post_unload_return_protection.md`)

August arrival-capacity pilot (2026-12-07). **CLOSED / SERVICE GATE REJECTED.** Both matched replays verified. Station 5636.11 had more blocked returns on both dates. August expansion stopped. Independent dates remain reserved. Verified verdict (`../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_verdict.md`)

August arrival-capacity pilot (2026-12-07). **CLOSED INCOMPLETE.** August 22 is frozen. August 31 stopped at the 110-dock model bound before linked trip reads or replay. Attempt and linked recovery proposal (`../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_attempt_01.md`)

August 2026 rebalancing coverage (2026-12-07). **COVERAGE CLOSED / PILOT GRANT PENDING.** Checked 31 date descriptors, reconciled 28 new inventory windows and reused two receipts. Frozen pilot dates are August 22 and 31. Zero new trip reads or replays. Coverage and proposed limits (`../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_pilot.md`)

August 19 observed-inventory development (2026-12-07). **SERVICE_GATE_REJECTED.** One frozen forecast-qualified transfer was independently replayed against NO_MOVE on 17 stations. Both arms had 156 failed pickups, 19 blocked returns and 16 suppressed returns, with no station differences. Batch 4 remains gated. Pilot results (`../artifacts/v2/stage7/time_aware_rebalancing_batches/weekday_inventory_development_plan.md`)

September observed-inventory pilot (2026-12-06). **INSUFFICIENT_RECONCILED_INVENTORY.** All 35 forecasts passed coverage. Four station records passed freshness and open-service checks, but only one reconciled all dock counts. No qualifying transfer pair or replay. September evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/september_observed_inventory_pilot_plan.md`)

Observed July inventory extension (2026-12-06). **INSUFFICIENT_INVENTORY_EVIDENCE.** 34 of 35 archived station records passed. Station 5788.15 was stale/offline, and 33 verified usable capacities exceeded the timed model bound. No replay ran. July remains NO_MOVE and Batch 4 remains gated. Audit and closure (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

Published static comparator (2026-12-06). **CLOSED_FORECAST_STATION_HARM.** The locally adapted static route improved its inventory-and-distance objective by 11.87%, but three stations worsened expected pickup failures and seven worsened expected blocked returns. July remains NO_MOVE, and Batch 4 remains gated. Result and receipts (`../artifacts/v2/stage7/time_aware_rebalancing_batches/published_static_comparator.md`)

Reciprocal variable-timing checkpoint (2026-12-06). **COMPLETE FORECAST SCREEN · NO_MOVE.** All 2,100 packages in the declared timing grid failed the unchanged forecast gates. Six synthetic checks passed, the linked recovery reconciled 2,090 new scores with ten retained results, and both attempts remain charged. Batch 4 still lacks a qualifying July replay. Timing result and receipts (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

Reciprocal synthetic and July checkpoint (2026-12-06). **SYNTHETIC PASS · JULY NO_MOVE.** The three forecast regressions passed and six unchanged checks carried forward. All ten prospective July packages exceeded both stations' cumulative forecast loss caps. No witness or matched July replay exists. Batch 4 and UI remain gated. Results and receipts (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

Reciprocal synthetic verification attempt (2026-12-06). **CLOSED_SYNTHETIC_INCOMPLETE.** The recovery controller blocked its own synthetic receipt read before running any fixture. The three forecast checks remain pending. Both prior attempts and charges are preserved. Recovery closeout (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

Reciprocal synthetic attempt (2026-12-06). **CLOSED_SYNTHETIC_INCOMPLETE.** Six of nine checks passed. Three forecast cases hit one custody-index defect. The source correction is pending focused verification. The failed snapshot and charges remain preserved. Synthetic closeout (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

July population diagnostic (2026-12-06). **CLOSED_VERIFIED_DIAGNOSTIC · NO_MOVE.** The 1,680-cell comparison reconciled recorded labels and 21,660 replay offers. The populations differ in 19 pickup and 18 return cells. All four first-harm cells match on label versus offered counts. The result identifies no origin-available correction. Batch 4 and UI remain gated. Decision and closed receipts (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

July selector eligibility closeout (2026-12-06). **NO_MOVE.** The retained trace resolves all 854 previously unchecked timely second endpoints in unscored slots. None adds an eligible quantity. All 1,020 choices admitted by the frozen rule failed a forecast service safeguard. A qualifying July replay remains a prerequisite for Batch 4. Coverage closeout (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md`)

July skipped-choice verification (2026-12-06). **CLOSED_FORECAST_ONLY_SCREEN · NO_MOVE.** Both synthetic observer checks passed before retained reads. Replay-path, duplicate-read and excess-reservation guards passed. The worker read the three pinned inputs once each (5,252,789 bytes) and reconciled all 899 new scores in one trace readback. Closeout charged 272,052,310 derived reservations in 13.300 continuous seconds. Peak RSS was 57,769,984 bytes and guarded disk was 725,322 bytes. The two screen attempts retain 511,974,748 combined derived reservations. Screen report (`../data/v2/stage7/time_aware_july_skipped_20261206_v2/report.md`) · Closure (`../data/v2/stage7/time_aware_july_skipped_20261206_v2/closure.json`)

July skipped-choice checkpoint (2026-12-06). **CLOSED_ADAPTER_FAILURE.** The observer stopped the first score before a result could be saved. The adapter fix passed donor and receiver synthetic checks. Authentic continuation needs a fresh one-attempt grant. NO_MOVE, replay hold and Batch 4 hold remain in effect. See the attempt and closeout (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_skipped_choice_attempt_01.md`).

July selector diagnostic checkpoint (2026-12-06). **NO_ACTION reproduced and closed.** All 121 first scoring failures were forecast service trade-offs. The trace reconciled 120 station loss cap failures and one pair directional protection failure. Vehicle reachability did not run. Retention of NO_MOVE is supported, with no justified policy correction. Batch 4 and Pages 3–4 remain on hold. See the diagnostic and closed evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_no_action_diagnostic.md`). The original July checkpoint follows.

Time-aware July pilot checkpoint (2026-12-06). **NO_ACTION · CLOSED.** One schedule froze empty after 121 scored appointments. Evaluation inputs remained unopened, so realized strict acceptance was not evaluated. No batch progression is supported. NO_MOVE remains the default and Pages 3–4 stay on hold. See the July verdict and closed evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_03_july_verdict.md`). The synthetic checkpoint follows.

## 2026-12-06 - Stock-10 diagnostic closeout

Retained diagnostic evidence records 21,660 matched events, 22 service changes and four stations worsening under the strict gate. Four retained files were read once (32,657,113 bytes), with 4,000,000 derived reservations retained and the 130.302-second diagnostic closed. This documentation update reused the completed evidence. See the resolution decision (`../artifacts/v2/stage7/rebalancing_resolution_report.md`), Diagnostic report (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/report.md`), verified findings (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/findings.json`), closed accounting (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/accounting.json`), closure receipt (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/closure.json`).

## 2026-11-09 — Stage 7 local Explore data and candidate

All 24 source partitions reconciled exactly. The local export and two-station candidate passed focused synthetic and Chrome verification. See the [local closeout](../artifacts/v2/stage7/explore_local_closeout.md) for the immutable pack manifest, recovery history and measured accounting. Public release has not started.

## 2026-11-01 — Full-stage acceptance correction

Stage 2 full-stage v1/v2 PASS claims are withdrawn pending versioned repair.
Code inspection demonstrated copied training/panel outputs, incomplete final
identity classification, lost unbounded-time masks and unsafe lock replacement.
The old zero-duplicate census claim is unsupported: accepted Stage 1 evidence
records 483 exact duplicate and 58 conflicting occurrences. Previously reported
test totals do not supply fresh production-path correctness evidence.
Historical records below, artifacts, counters and failure receipts are retained.
Only repair implementation and synthetic tests are authorized in this continuation.

Fresh synthetic/regression command (existing `.venv-v2`, no dependency changes):

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_stage2_versioned_repair.py tests/v2/test_station_hour.py tests/v2/test_cohort_temporal.py tests/v2/test_station_hour_artifacts.py tests/v2/test_dst.py tests/v2/test_research_reader.py tests/v2/test_research_scope.py tests/v2/test_research_pilot_controls.py tests/v2/test_full_stage_execution.py tests/v2/test_stage2_repair.py -q -p no:cacheprovider --tb=short --junitxml=data/v2/implementation/repair-v3-lineage/final_focused_results.xml
```

Result: **69 passed in 45.23 seconds**, including 13 new production-path tests.
An earlier focused run recorded 68 passing cases; both XML receipts are retained.
The initial new test failed at collection because its production module did not
exist. Subsequent fixture runs exposed SQL syntax/parameter-order defects, which
were corrected before final verification. No authentic data processing occurred.

Fresh-context review identified publication ordering, training checkpoint lineage,
authentication charging, full-panel cache materialization, identity-scan recovery
and executed-code preservation gaps. Corrections were implemented; the final
focused run passed. The reviewer did not run tests or verify authentic scale.
Pre-edit v1/v2 scripts are retained locally under
`data/v2/implementation/repair-v3-lineage/`; these are pre-edit code snapshots,
not independent proof of the exact code executed by historical workers.

## 2026-11-01 — Stage 2 research audit and repair passed (v2)

Executed `scripts.stage2_repaired_execution` targeting `data/v2/stage2/full_stage_20261101_v2`;
worker exit 0, PASS_RESEARCH_SCOPE. Superseded `full_stage_20261031_v1` due to audit findings:
deduplication filter vs training reconciliation, empty quality summary, non-root vintage binding,
and overlapping test accounting.

Deduplication audit: Scanned all 24 collection manifests (92,085,994 occurrences) and confirmed
zero duplicate or conflicting ride IDs in the authentic collection dataset. ADR-0011 training
reconciliation executed with exact typed signatures. Directional quality accounting published in
`accepted_research_v2/quality_summary.json` with exact counts summing to denominators:
departures: 92,029,623 COUNTED, 48,717 MISSING_STATION_ID, 7,654 TEMPORAL_UNCERTAINTY = 92,085,994;
arrivals: 91,805,688 COUNTED, 271,957 MISSING_STATION_ID, 8,349 TEMPORAL_UNCERTAINTY = 92,085,994.

Lineage and output correction vintage hash explicitly bound to collection root SHA-256:
`44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`.
Accepted manifest: `ed7b823794de09807075a1e4d68a57d986863daa8c3f2858b9e102b5b4189a79`.
Verification receipt: `6fdd62afbf84b6320e9282a5f033a67380b06a07acbdb968a135c2bba3809afa`.
Resource metrics: peak RSS 1.61 GiB (cap 2.0 GiB), peak additional disk 226 MiB (cap 16 GiB),
runtime 360s (cap 28,800s), source reads 162,901,809 (cap 165M), projections 325,803,618 (cap 330M).
Test inventory reconciled to 56 distinct passing tests across all 9 Stage 2 test files (12.88s).
All 10 temporary scratch scripts safely cleaned. Stopped cleanly at Stage 2 handoff boundary.

## 2026-10-29 — Native/staging benchmark completed within approved limits

Executed scripts.stage2_native_benchmark in the existing .venv-v2 environment;
worker exit 0, PASS_BENCHMARK_ONLY. Fixed whole-group sample: 743,916 occurrences
from October 2024, January/April/June 2026. Cumulative source reads: 1,867,909.
No original CSV/ZIP was reparsed. Exact bidirectional EXCEPT ALL passed for six
training/final count, quality and uncertainty-mask relations.

Native A core: 26.611 seconds; staged B core: 32.433; worker total: 72.622.
Proof reuse: 1.206; identity lookup: 1.585; bounded identity sample: 1.622;
exact reconciliation: 3.763; output authentication/cache/publication: 1.509.
Peak measured RSS: 928,968,704 bytes; sampled new disk: 368,907,086 bytes.
The final counter charges 78/128 SELECTs, 36,045/48,000 probes and 500,000
identity-scan reservations. Authentication reserved 17,371,752 bytes.

The initial combined focused gate passed 13 cases. Review found four sequential
SELECTs missing from the SELECT counter; the scan-row reservations already existed.
The narrow regression reproduced RED; all five affected native tests passed GREEN.
Fourteen distinct cases are resolved, 20.457 synthetic seconds charged including
earlier failures. Original code/result/budget and the post-run correction receipt
are preserved; no source or identity work was repeated. Independent recheck could
not run due reviewer usage limits. Public report/JSON distinguish these facts.

Only 2,000 sampled keys were finally classified. Other benchmark keys remain
IDENTITY_NOT_BENCHMARKED; no real cohort, complete labels or full Stage 2 PASS.
Revised full-stage budgets are proposed only. No full-history worker, cleanup,
dependencies, Git/database mutations, downloads or Stage 3.

## 2026-10-29 — Full-stage authorization preflight, metadata only

Verified branch/HEAD remain stage/0-admission /
f8b86c7141642e7b3f51451bd76b1e5b291ab07b. Reviewed current verdict, handoff,
status, ADR-0011 and Section G. Process inventory returned no Python worker.
Parquet footer/file/manifest inspection confirmed 24 source months, 92,085,994
occurrences, 14,919 row groups, 16,318,986,214 compressed source bytes and
10,421,243,904 identity bytes. The fixed training-source subset has 58,758,852
occurrences / 3,594 row groups / 10,439,813,020 compressed bytes.

No source row was decoded and no identity contents queried. No prior successful
test or source authentication was repeated. The owner approved full Stage 2
completion in scope; the required larger numeric grant is proposed in
full_stage_execution_proposal.md, not active. No runtime/disk limit was raised,
worker launched, data written, or Git state mutated. Documentation checks apply;
no new runtime code exists in this preflight, so tests were not rerun.

## 2026-10-29 — Single authentic research pilot accepted

Executed `.venv-v2/Scripts/python.exe -B -m scripts.stage2_research_pilot
data/v2/stage2/research_pilot_20261028_v1`; exit 0. Both selected objects reached
EOF once, reconciling 8,555,249 decoded/reserved physical occurrences. Scoped
identity checks used 98 occurrences / 196 endpoint visits / 47 SELECTs / 2,332
key-generation probes. Exact ledger/projection checks, typed output publication
and zero-source-reparse cache checks passed. No authentic attempt failed.

Final marker PASS_RESEARCH_PILOT_ONLY binds manifest
`3a5735848e0e2a4554a31e59862129db807383f70fc010eca31874b2b64b19db`
to verification receipt
`667127e65c108a2640d055d099b16b48e4ae22eabf0858862452f3d2f4360ccd`.
A separate normal public-reader check passed after worker termination: eight
typed eligible research rows, eight original counts NULL, zero new source rows;
238,287 additional hash bytes were charged. Stage 1 root and closure hashes
remain unchanged. No repeated full source authentication was performed.

Worker runtime: 3,885.845 seconds; final grant accounting: 6,748.236 seconds.
Input authentication: 2,320.913 seconds; source scan: 1,558.124; scoped
reconciliation: 1.150; publication: 1.912; cache: 1.302. Measured RSS peak:
478,908,416 bytes; sampled disk peak: 1,353,174 bytes. All caps held, including
the 89-second charged synthetic total. Per-operation measurements and limitations
are preserved in `artifacts/v2/stage2/research_pilot_validation.json`.

No full-suite rerun was needed after the passed scoped preconditions; source and
contract code remained pinned throughout execution. Full Stage 2 is not passed,
no authentic training cohort frozen, and no expansion or Stage 3 executed.

## 2026-10-29 — Research pilot preconditions passed; one attempt running

Reconciled active ADR-0011/C4–C8/G/P2/agent and status wording for the owner-approved
research direction. Separate selected source membership/final label vintage from
training-only source projection/dedup vintage. Original counts remain NULL where
unsupported; original evidence facts were not relabelled. The scoped lookup uses
all final pinned identities and preserves potentially relevant uncertainty.

32 unique focused synthetic cases are resolved. The initial run had 30 passes
and a Windows long recovery-path failure; shortened preserved-lock filenames
fixed it. The affected 19-case run passed, including a new invalid-ID distinction
case. Acceptance-binding regression passed separately. 89 seconds are charged
to the 600-second synthetic sublimit, including conservative earlier RED charges.
JUnit/log/counter evidence is in the private pilot workspace; no full suite rerun.

One fresh review found two Important issues: publication lacked a final public
acceptance gate and launch locking occurred after mutable counter writes.
Both reproduced RED, were fixed GREEN and passed reviewer recheck. Public reads
now require the final accepted manifest hash, matching verification receipt and
no resource stop; launch locking precedes meter construction/writes.

Code/contract hashes and exact caps are pinned in
`data/v2/stage2/research_pilot_20261028_v1/preconditions.json`. The one worker
is running under its immutable authorization and separate durable budget.
Authentication and later source reservations are charged without refunds.
No full Stage 2 PASS, real cohort freeze, expansion or Stage 3 is authorized.

## 2026-10-28 — Consolidated Stage 2 research-contract draft

Prepared proposed ADR-0011 with exact source-scoped target/entity/quality rules,
training-only cohort choices, downstream claims and full research acceptance.
The original historically verified target remains unsupported where evidence is
absent. Added non-operative canonical/Phase 2 proposal pointers and a single
bounded implementation/pilot resume package. No accepted scientific gate changed.

Seven scoped pre-change documents were copied and hash-verified in ignored
`data/v2/stage2/adr0011_resume_package_20261028/`. Documentation/link/JSON checks
and focused diff checks are appropriate; code and source data did not change,
so no prior test suite or data validation was rerun. No target adoption, pilot,
network/contact, cleanup, dependency/database/Git mutation or Stage 3.

## 2026-10-28 — Scoped Stage 2 report/lookup audit

Reviewed current reports/receipt and existing `_chain`, `_lookup`, `_source_rows`
and `_classify` source. No authentic Parquet/SQLite reads or network requests.
Targeted JSON descriptor inspection found declared ROW_GROUP_RANGES for April
(3,860,371 rows / 59 distinct groups) and May (4,694,878 / 4,695). This was
metadata inspection, not fresh ordinal/source verification.

Marked the executed acquisition proposal historical with a completed-receipt
link. Reclassified 205,325,976 probes as the old all-input bound, not measured
cost. Proposed existing lookup after conservative pilot-scope filtering, capped
at 50,000 classified occurrences / 1,200,000 probes / 2,400 SELECTs, subject to
owner scope approval. Checked arithmetic and documentation/JSON references;
no code changes, benchmark or test reruns. Exact route-specific claim changes
and the provider-first recommendation are in
`artifacts/v2/stage2/lookup_and_evidence_routes_review.md`.

## 2026-10-28 — Authorized historical-metadata grant closed

Executed the one approved CDX index request, capped at 100 entries / 64 KiB,
15-second timeout, no redirects/retries. HTTP 200 returned a 3-byte empty index;
SHA-256 37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570.
Zero relevant captures meant zero capture requests. The receipt preserves the
exact URL, authorization, caps, timing and closed status. No query expansion or
access bypass. Previous HTTP 429 receipts remain unchanged.

Neither historical identity nor contributing-window evidence was established.
Reconciled current owner-decision fields separately from historical foundation
counters. Kept full-hour approval, provisional training thresholds and the
unapproved authentic grant explicit. Added the smallest provider-evidence route
and a separately approvable snapshot-target alternative; no amendment adopted.
No production code, trip/identity scan, database/dependency/Git change or cleanup.
No synthetic suite rerun was needed for this metadata/documentation-only work.

## 2026-10-28 — Owner-amended proposal and targeted discovery

Recorded full-hour eligibility approval. Replaced proposed blanket quarantine
exclusion with a reason-specific contract matrix; training thresholds remain
provisional and a single-version production restriction is not endorsed.
Clarified physical occurrence/reservation counts and proposed bounded identity
SELECT/key-probe accounting. No production code or numeric grant was changed.

Executed exactly two urllib Wayback availability metadata requests for the
official station-information URL at the predeclared candidate timestamps, with
8-second timeouts and 64-KiB response caps. Both returned HTTP 429; total runtime
2.294 seconds. No retries or archived station payload retrieval. See
`artifacts/v2/stage2/targeted_evidence_discovery.json` for exact URLs and failures.
Neither evidence gate passed. Added a bounded future acquisition proposal and
an unsent operator request draft. No authentic input read, grant consumption,
CSV parsing, downloads of trip data, Git/database/dependency changes or cleanup.
Tests were not rerun: this was a documentation/metadata-only amendment.

## 2026-10-28 — Stage 2 evidence continuation

Read current verdict, handoff/status, master Section G/C2–C6/P2 and applicable
ADR supersession clauses. Branch/HEAD remain stage/0-admission at
f8b86c7141642e7b3f51451bd76b1e5b291ab07b. Initial working tree has 91 porcelain
entries; preserve all prior work. No Git mutation or active worker intervention.

Inspected operator System Data/Service Updates, NYC DOT data feeds and NYC
Comptroller primary documentation. No historical mapping/partition evidence
sufficient for the proposed pilot was located. A third-party candidate landing
page yielded no extractable content and remains NOT_VERIFIED. See
`artifacts/v2/stage2/historical_evidence_review.md` for exact sources and limits.

Preflight measured 75,645,665,280 free-disk bytes and 6,971,461,632 available-RAM
bytes. These are metadata observations, not execution permission. No authentic
rows or payloads were read/hashed; no archives downloaded or CSVs parsed.
No implementation changed, so prior 35 passing tests were reused, not rerun.
Updated the conditional pilot proposal and current Stage 2 BLOCKED handoff.

## 2026-10-28 — Stage 2 synthetic foundation

Updated the kickoff with seven audit amendments; implemented evidenced identity,
bounded independent endpoint aggregation, explicit training-only cohort policy
and immutable typed artifact publication using existing helpers/dependencies.
The initial tests failed on missing modules, then exposed serialization/callback
and logical column-order issues; those were corrected before the passing run.

Command: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_station_hour.py tests/v2/test_cohort_temporal.py tests/v2/test_station_hour_artifacts.py tests/v2/test_dst.py -q -p no:cacheprovider --tb=short`
Result: **32 passed in 3.12s**. Includes exact directional counts, NULL/zero,
identity reuse/gaps, DST grids, future-activity mutation, missing-hour cohort
denominators, resource refusal, abrupt exit/checkpoint recovery and corrupted
projection refusal. Full V1/Stage 1 suites were not repeated for new modules.

Metadata-only manifest inspection: 24 source months, 48 declared source/identity
objects, 26,740,230,118 bytes. No payload hashing, Parquet/identity row reads,
source requests, CSV parsing, database writes or Git mutation. Real historical
mapping, source-window completeness and throughput remain NOT_VERIFIED.
Stage 2 is IN_PROGRESS; see its foundation note and proposed pilot limits.

Final independent review found one Important identity-overlap issue: a
conflicting alias could otherwise produce an eligible zero without any event.
The grid now masks overlapping mapping evidence before reading endpoints.
Cache hits also compare exact expected projections, including when a changed
output and its manifest have both been rehashed. Both regressions failed before
the fixes. The focused recheck has no remaining Critical/Important findings.

Final command used the same four test files plus
`--basetemp data/v2/stage2/foundation_20261028/synthetic_final_1 --junitxml data/v2/stage2/foundation_20261028/focused_results.xml`.
Result: **35 passed in 3.52s**; subprocess wall time 4.236s. At 50ms sampling,
peak test-process-tree RSS was 219,668,480 bytes; peak fixture files 45,230
bytes, retained 43,900 bytes. These sampled synthetic measurements can miss
transient peaks and are not a real-data throughput estimate.

## 2026-10-28 — Stage 1 final closure

Stage 1 Section F gate is PASS for canonical-source ingestion, still
SOURCE_SNAPSHOT_ONLY. The closure matrix separates source-integrity evidence
from unresolved Stage 2 identity/calendar quality work and Stage 3/4 admission.
No Stage 0 full PASS or production-label eligibility is claimed.

Added bounded receipt verification to the existing CLI, preserving legacy
April source authorization. Real collection command returned
PASS_REUSED_COLLECTION_RECEIPTS: 24 months, 92,085,994 occurrences, 48 payload
descriptors, zero payload bytes rehashed and zero CSV rows parsed. Existing
full byte/row proofs were reused with explicit scope. Canonical outcomes:
92,076,567 CANONICAL, 483 EXACT_DUPLICATE, 58 CONFLICTING_RIDE_ID, 8,886
QUARANTINED; these sum exactly to source occurrences.

Fresh final focused tests (test_cli.py, test_archive.py, test_dst.py): 42 passed
in 1.96s. Initial harness invocation had 16 setup errors because its temporary
parent directory did not exist; creating the separately owned closure workspace
resolved it. Intermediate CLI-only run: 17 passed in 1.33s. No real source
operation failed or restarted. Prior full 336 V2 / 113 V1 evidence was reused
for unchanged modules. Source/identity comparisons were not repeated.

Storage clarification follows Phase 2 pp.57–61/77–78, ratified ADR-0009 and
ADR-0010: immutable local Parquet/SQLite/manifests, optional V2 derived DB
serving, no PostgreSQL dependency for static packs. Current ingestion guide,
status, handoff, master checkpoint and Phase 2 reference wording are reconciled.
All existing data grants/counters remain closed and unchanged; no cleanup,
dependency, DB or Git mutation occurred. Stage 2 is NOT_STARTED.

## 2026-10-28 — Final Stage 1 Batch 3 verification

Eight authorized months closed; 24 unique source snapshots accepted,
92,085,994 occurrences, 100,743,000 cumulative reservations. September recovery
used retained source Parquet and no new CSV rows/downloads. All 32 independent
partitions, exact reconciliation and both caches passed; original failed
identity, RAM stop, suspension amendment and elapsed charges remain preserved.

The subsequent all-closed path's UnboundLocalError was reproduced by a focused
RED and fixed by using BatchGuard(ledger, work_root, []) for root cleanup.
Relevant GREEN: 53 passed. Fresh final V2 suite: 336 passed in 297.00s; V1
compatibility: 113 passed in 23.00s. One read-only review found 0 Critical and
0 Important issues. Post-test authentication passed for all 24 generations;
existing exact proofs reused, genuine cache hit, zero CSV rows, counters equal.
Cleanup plans found no eligible registered disposable files; no protected
artifacts were deleted. Final report status BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY.

Preservation: 315 baseline files, 306 unchanged, nine approved changes, zero
missing; original manifest pins passed. Git branch/HEAD unchanged; diff check
has no whitespace errors (three existing LF/CRLF notices only). Nineteen
historical chats archived, main chat preserved. No Stage 2, Git mutation,
dependency change, training or PostgreSQL writes. Current source evidence:
`artifacts/v2/ingest/batch3_validation.json` and `batch3_execution_report.md`.
Stage 0 CONDITIONAL_PASS and unresolved production identity/calendar gates are
preserved; this is not full Stage 1 or production-target admission.

## 2026-10-27 — August closed and September continuation

Fresh authentication: August accepted manifest equals budget/handoff pin, cleanup
receipt equals budget pin, all final/cache flags true and closed epoch
1793123132.3199832. Exact counts 5,246,236 rows / 10,492,472 endpoints, all CANONICAL,
zero affected parents; production NULL. All 32 identity partitions passed. Cleanup
PASS in 1,963.849s with 23 reader probes/zero reparse and zero eligible/deleted
disposable files. Snapshot count 23/24, cumulative source rows 87,103,139 and
reservations 95,756,000. Same PID 37540 continued to September: parent auth
121.430s and official metadata 2.566s PASS, one archive/two metadata requests
observed under the original grant. No extra worker, source retry or Git change.

## 2026-10-27 — July closed source snapshot and August continuation

Fresh small-receipt authentication confirmed July's manifest matches budget and
handoff, cleanup receipt matches its budget pin, status COMPLETE and closed epoch
1793109281.951509. Identity result: 4,993,137 decisions, five reused partitions,
zero CSV rows. Reconciliation: 4,993,137 occurrences / 9,986,274 endpoints, all
CANONICAL, zero affected parents, production NULL. Both cache paths passed.
Cleanup/closeout: PASS in 1,990.448s, 22 generation-reader probes, no eligible or
deleted disposable files. Finalization source accounting stayed unchanged.
Accepted source snapshots 22/24; cumulative rows 81,856,903; closed reservations
90,504,000. Same PID 37540 began August parent/metadata/acquisition under original
authority; parent authentication 148.581s and official metadata 2.304s passed.
No source reparse, additional identity build, new worker, dependency or Git change.

## 2026-10-27 — Approved time-only adapter preflight and launch

Seven guard tests observed RED; 74 focused tests passed in 5.61 seconds. Reporter
target tests observed four RED, then 49 focused passed in 3.44 seconds. Initial
full suite: five synthetic Windows path-length failures / 326 passed; retained
receipt july-finalization-full-v1.json. Short owned fixture path rerun: 333 V2
passed in 276.60 seconds. Compatible .venv V1 command --ignore=tests/v2: 113 passed
in 20.53 seconds. Affected finalizer entry checks reran: two passed in 0.33 seconds.
All receipts are under the Batch 3 root, with guard telemetry and failed work charged.
No production parser, verifier or engine changes. Diff whitespace check passed
with three existing LF/CRLF notices. Available launch RAM 5,224,071,168 bytes;
free disk 88,230,481,920 bytes. One hidden finalizer launched: actual PID 37540,
creation 1793101359.4706707, launcher 17484; stderr empty at initial live sample.
Identity/source/parent/checkpoint authentication remains active, not yet claimed PASS.

## 2026-10-27 — July verification runtime stop

Replacement identity completed; the next 900-second reservation failed at epoch
1793093902.5633898, before deadline 1793094779. PID 34456 and accepted July manifest
are absent. Fresh small-file checks authenticated five partition files against
accounting pins, descriptor scopes, verifier and engine-wrapper hashes. These
cover 781,251 decisions; 92,500 partially checked decisions lack a complete proof.
Identity/output descriptor anchors match accounting. The full identity and parent
objects were not rehashed in this diagnostic; authenticate them before reuse.
No source rows/reservations, retry or tests were added. Failure/resource receipts
remain intact. Proposed extra time is not execution authority.

## Approved July recovery preflight and launch — 2026-10-27

Owner approved one replacement July build and 12,600 recovery seconds, unchanged
aggregate/physical caps, zero downloads and CSV reparsing. Immutable linked
month_recovery_202607_v1.json preserves the original budget hash and elapsed debt.
New private runner uses existing activation, resource, lock and publication
helpers. Five interruption-validation tests were observed RED, then 66 focused
tests passed in 33.76 seconds. Full tests/v2: 320 passed in 249.35 seconds.
The bare .venv pytest command failed with nine V2 collection errors for absent
pyarrow/duckdb; receipt july-recovery-v1-regression-v1.json is retained. The
established .venv pytest tests --ignore=tests/v2 command passed 113 tests in
11.93 seconds (july-recovery-v1-regression-v2.json). No dependencies changed.
git diff --check exited zero, with preexisting LF/CRLF warnings only.

One hidden recovery worker launched at 12:06:43 IST. Process inspection confirmed
actual PID 34456/creation 1793083003.8523967 and launcher PID 28200. The batch
writer lock records the actual owner. Retained-input authentication is ACTIVE;
this is launch evidence, not completed source or identity verification. Stdout/
stderr logs are retained. Do not count July accepted or restart a live worker.


## Batch 3 July interruption diagnosis — 2026-10-27

Read-only process/terminal checks found original PID 2652 absent and session
96090 unavailable; no other task-related Python worker was observed. OS last
boot predates Batch 3; termination cause is NOT_VERIFIED. Retained July accounting
is PENDING with non-resumable identity progress 2,822,144 and no completion
descriptor, verification checkpoint or accepted manifest. The partial identity,
locks, code lineage and original resource counters were not modified.

Small March manifest, source/ordered proofs, original authorization and executed
capsule SHA-256 pins authenticated. No large source object or CSV was reprocessed.
Current Git branch/HEAD still match stage/0-admission / f8b86c7141642e7b3f51451bd76b1e5b291ab07b;
89 dirty/untracked status entries remain preserved. Actual cumulative source
reservations are 90,504,000 including unaccepted July; no refunds were made.
JSON syntax checks passed for the updated verdict and private interruption
observation. git diff --check exited zero (existing LF/CRLF warnings only).
No regression suite was rerun because diagnosis changed no runtime code. Recovery
requires new replacement-build and July-runtime authority; proposal not executed.

## Batch 3 archive/preflight and closeout regression — 2026-10-26

All 19 listed historical review chats were inactive before archival and returned
archived=true. The main V2 chat is preserved; the latest owner request starts
Batch 3 under its exact new grant, without changing any closed allowance.
Preparation authenticated all 16 parent generations and 74,004,000 inherited
reservations. Parent-authentication guard: 96.576 seconds, 36,380,672-byte sampled
RSS, minimum free disk 99,147,853,824 bytes, minimum available RAM 6,320,488,448.

Eight synthetic closeout fixtures were run against the old code: six failed for
the expected 900-versus-2,700 reservation behavior; two legacy/larger-requirement
fixtures already passed. The narrow shared-guard minimum then passed 77 combined
Batch 1/2/3 and recovery regressions in 10.50 seconds. Fixtures assert insufficient
monthly/aggregate authority, protected final reserve, recent-progress extension,
preserved charges and legacy policy. Receipts: closeout-red-v1.json and
closeout-green-v1.json in the new private Batch 3 workspace.

Full V2 and compatible V1 preflight results are not yet claimed. No new archive
request, source CSV parse, accepted artifact mutation, dependency or Git change
occurred. Source execution follows successful preflight and frozen code lineage.

## Batch 2 final verification PASS_SOURCE_SNAPSHOT_ONLY — 2026-10-26

All eight March–October 2025 snapshots are accepted/closed; source worker exited
0 and both locks are absent. Final V2 suite: 307 passed in 230.48 seconds;
compatible V1/Stage 0 suite: 113 passed in 21.56 seconds; focused batch/reporting/
recovery regressions: 75 passed in 10.13 seconds. Exact commands and original
failed receipts remain in private guarded validation records and the public
Batch 2 execution report. No dependency installation or Linux CI run occurred.

Fresh-context independent review found no unresolved issue. A subsequent primary
cleanup regression proved blank diagnostic strings were falsely treated as root
dependencies; the narrow fix preserves explicit real dependencies and passed
focused plus final full V2 tests. Original failed tests and execution capsules
remain preserved; linked v8 records the tested closeout revision.

Final authentication: all 16 generations/identity/canonical objects, 86.982
seconds; exact registered-fixture cleanup, 366.940 seconds; genuine source-cache
reuse, 1.158 seconds, with row reservations refused and accounting unchanged.
Deleted 2,875 fixtures / 45,583,835 bytes; no eligible registered bulk remains.
No accepted or raw data, failure ledger, code or required checkpoint was deleted.

`batch2_validation.json` reconciles 24 unique months, 16 accepted, 8 remaining,
65,373,506 occurrences and 74,004,000 cumulative reservations. Git/manifest/V1
preservation passed; no source row reparse in closeout. Stage 0 CONDITIONAL_PASS,
Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED. Historical identity/calendar and
continuous/all-attempt resource peaks remain unverified. `batch3_proposal.md`
is prepared only; no final-eight-month acquisition is authorized by this record.

## October monthly closure PASS; shared closeout active — 2026-10-26

Fresh small-manifest hashing confirmed October SHA-256
e26936ef32936f9d53233a8485ea3b359714269e8209c1d69a78e70f8487a259
matches COMPLETE/finalized/cache-verified budget and closed month handoff.
Closure epoch 1793018086.8238432. Closeout took 1,093.066 seconds; all 16 reader
probes passed, zero files/bytes deleted. Sixteen source snapshots / 65,373,506
occurrences are now accepted. Batch reservations 36,143,000; cumulative 74,004,000;
reserved downloaded payload 7,058,573,524 bytes, with no refunds.

The same worker remains live in shared-root closeout and has not written final
result.json. Source acceptance is not full-goal completion: final regressions,
review, artifact authentication, inventory/reporting and the next proposal remain.
No further source month, model training, PostgreSQL write or Git mutation occurred.

## October reconciliation and both caches PASS — 2026-10-26

Exact reconciliation passed in 255.668 seconds: 4,731,900 canonical monthly
occurrences, 9,463,800 endpoint rows and zero affected parent decisions. Candidate
cumulative occurrences are 65,373,506: 65,368,908 canonical, 58 conflicting,
483 exact duplicates and 4,057 quarantined. Production eligibility remains NULL.
Candidate/public zero-source caches passed in 185.782 / 82.316 seconds. Same
worker entered registered monthly closeout. No October closure or final Batch 2
PASS is claimed until its remaining monthly and final handoff gates complete.

## October independent identity proof PASS — 2026-10-26

Fresh small-file SHA-256 checks matched the complete identity descriptor and
verification.json to accounting pins. The descriptor pins accepted September,
65,373,506 candidate occurrences and the 535,023,616-byte immutable identity
(recorded SHA-256 f0ce2f3fd6b6c3b0f9a838b20c40ccc657a625f7ac485b2b7deb57bdfbc9538c).
The observer did not rehash that full object. All 32 partition receipts exist;
the verification result reports PASS, 4,731,900 identity rows and zero source CSV
rows reparsed. Combined build/verification passed in 4,965.013 seconds. Same worker
entered endpoint reconciliation; no October admission is yet claimed.

## October one-pass source proof PASS — 2026-10-26

Fresh source_proof.json and budget.json inspection confirmed 4,731,900 parsed
occurrences, five admitted members EOF/CRC PASS, source snapshot completeness
and 4,736,000 durable reservations. Parse time was 717.952 seconds. The admitted
source occurrence range begins at 60,641,607 after closed September. Cumulative
reservation debt is 74,004,000; all failures and unused reservations remain charged.
Same worker entered logical ordering. No October admission or production-target
completeness is claimed by this source proof.

## October acquisition/integrity PASS; initial parse active — 2026-10-26

The final authorized month's acquisition passed on request 1 in 279.658 seconds.
Transfer proof pins 924,115,389 bytes, SHA-256
6a8ea3a973ed92caa6129795ff5e0cc758aa9d42c81af579b8f1ebf9f555a6be.
All-member integrity passed in 12.881 seconds for five admitted CSV members.
Same worker PID 44852 began its initial parse and reported 16,384 occurrences at
epoch 1793010778.6240058. No further source request, retry or reparse occurred.
Provider-published checksum/member-list evidence remains NOT_VERIFIED; this is
recorded official HTTP/local artifact evidence, not independent provider SHA-256.

## September closure PASS; October automatic continuation — 2026-10-26

Fresh SHA-256 of September accepted/manifest.json matches budget and handoff:
e315243001c1e17d36a281f43439371c9196d0466375fd5fe02049dcf788b584.
Budget is COMPLETE/finalized/public-cache verified and closed at epoch
1793010147.7942536. Closeout took 946.805 seconds; all 15 representative reader
probes passed and zero files/bytes were deleted. Fifteen source snapshots and
60,641,606 occurrences are accepted. Cumulative reservations remain 69,268,000;
reserved downloaded payload totals 6,134,392,578 bytes including failed attempts.

Same authenticated v7 worker PID 44852 automatically opened October. Parent
authentication passed in 90.404 seconds; official metadata passed in 2.182 seconds.
No October source rows were observed parsed at this checkpoint. No new grant,
request-limit change, dependency change, Git mutation or later stage occurred.

## September cache proofs PASS; closeout active — 2026-10-26

Candidate zero-source-reparse cache passed in 153.673 seconds and public-cache
authentication passed in 76.092 seconds. Budget flags COMPLETE, finalized and
public_cache_verified are present, while month_closed_epoch is not yet set.
The live worker is performing existing closeout checks; its cleanup plan checked
130 dependencies and found zero eligible deletions. This observation is not a
closed-month admission claim. No CSV parsing or identity verification was repeated.

## September identity and endpoint proofs PASS — 2026-10-26

Fresh small-proof authentication confirmed verification.json matches its
accounting checkpoint SHA-256. It reports PASS, 5,287,447 identity rows and zero
source CSV rows reparsed. All 32 partition receipts are present. Combined build
and independent verification passed in 4,252.760 seconds. Reconciliation passed
in 276.135 seconds: 5,287,447 canonical monthly occurrences, 10,574,894 endpoint
rows and zero affected parent decisions. Its cumulative snapshot has 60,641,606
occurrences: 60,637,008 canonical, 58 conflicting, 483 exact duplicates and 4,057
quarantined. These cumulative figures describe the candidate generation, not a
newly accepted month; production eligibility remains NULL. Candidate/public
cache and closeout gates must complete before September admission.

## September complete ride-identity descriptor observed — 2026-10-26

Fresh SHA-256 of identity_descriptor.json matched accounting's durable pin:
e315243001c1e17d36a281f43439371c9196d0466375fd5fe02049dcf788b584.
It pins the closed August parent, 60,641,606 occurrences and a 597,942,272-byte
identity SQLite with recorded SHA-256 ca4f8c947bfe09d104ad22b3eaa21cdb9ea13258b4974cb8e1ff32bb403e4eda.
The observer did not rehash the full SQLite or reread CSV rows. Same worker
entered independent verification and checkpointed two of 32 partitions. No
September admission is claimed. Historical station validity remains unverified.

## September one-pass source proof — 2026-10-26

Fresh inspection of source_proof.json and budget.json confirmed 5,287,447 parsed
occurrences, six admitted CSV members with EOF and CRC PASS, source snapshot
completeness and 5,293,000 durable reservations. Parse time was 680.385 seconds.
The source occurrence range starts at 55,354,160 after closed August. Cumulative
reservation debt is 69,268,000; no failed source/payload charges were refunded.
Same worker PID 44852 remains live and entered logical ordering. This is a source
proof, not monthly acceptance or historical station/calendar completeness.

## August closure PASS; September queue started — 2026-10-26

The closeout-only worker exited 0. Existing retained-output/cache/reader closeout
passed in 837.816 seconds; cleanup_result.json reports zero files/bytes deleted
and 14 successful representative reader probes. The month budget is COMPLETE,
finalized, public-cache verified and closed at epoch 1793002887.50568. The month
handoff authenticates the original candidate manifest, source accounting and
the separate closeout authority. This is SOURCE_SNAPSHOT_ONLY, not full Stage 1
or production station-hour admission. No CSV reparsing/download/build occurred.

The closeout worker sampled peak RSS 382,386,176 bytes, minimum free disk
102,631,895,040 bytes and peak retained Stage 1 logical size 34,114,419,504 bytes.
These are sampled logical-resource measurements, not exact NTFS allocation or
a continuous physical-resource guarantee. Its guard runtime was 848.662 seconds;
preparation/tests remain separately included in the grant's wall clock.

The queue resumed under the original Batch 2 grant, frozen v7, as PID 44852 /
creation epoch 1793002908.0454693 / session 67919. September is open, not accepted.
No successful August work is repeated. The overall Batch 2 goal is not complete.

## Approved August closeout activation — 2026-10-26

The closeout-only grant extension test was observed RED, then the focused command
covering test_batch2_august_recovery.py and test_batch1.py passed 43 tests in
8.72 seconds. Receipts august-closeout-red-v1.json and august-closeout-green-v1.json
preserve exact commands/results. No broader test totals are relabelled as this
revision's fresh results. A separate linked 1,200-second grant preserves earlier
failed accounting and physical limits. PID 21892 reserved the unchanged
900-second closeout phase. Only required retained-output authentication and reader
checks run; the replacement registration has no deletable namespaces.

## August completed proofs; closeout blocked — 2026-10-26

Independent verification passed in 402.187 seconds on finalization reuse: all
32 partitions complete, 31 reused, 5,121,533 identity rows, zero source CSV rows.
Endpoint reconciliation passed in 293.715 seconds: 5,121,533 monthly occurrences,
10,243,066 endpoint rows and zero affected parent decisions. The first candidate
cache failed because its outer budget still said BLOCKED. A new regression was
observed RED, then 63 focused/collection checks passed in 41.96 seconds after
fixing the authorized producer transition to PENDING. Public reader gates did
not change. The v6 capsule preserves v5 and pins the permitted revision.

Checkpoint authentication on retry took 7.283 seconds. Candidate cache reuse
passed in 135.641 seconds and public cache authentication passed in 88.662 seconds.
No identity verification, endpoint reconciliation, CSV parsing or download was
repeated by this retry. Both workers exited; closeout refused its 900-second
reservation with 433.382 seconds remaining. The budget is BLOCKED, with finalized
and public-cache proofs retained, but no month closure. August is not accepted.

The extension charged 1,966.618 seconds through the final failure, including
preparation, tests and failed work. Per-worker resource evidence is retained;
do not substitute the smaller retry RSS for the full-extension peak. Observed
first-worker peak RSS was 377,790,464 bytes; maximum sampled retained Stage 1
storage across these two workers was 34,113,279,359 bytes. No physical limit,
counter, failed receipt or prior authorization was reset. The final scoped
revision has 63 fresh focused passes; the earlier 296-test V2 and 113-test
original-environment receipts remain separately identified, not relabelled.

## August time-only finalization validation — 2026-10-26

The owner approved a separate 2,400-second August-only extension. Its private
immutable receipt links the original recovery SHA-256 and stopped-budget SHA-256;
the original grant, counters and failed artifacts are unchanged. Five new tests
first failed for missing extension enforcement; the missing checkpoint entry and
remaining-phase estimate were independently observed RED. Final focused checks
passed: 41 tests in 10.93 seconds. The V2 regression command passed 296 tests in
267.33 seconds; the later estimate change is covered by the final focused run.
Original-environment bare pytest failed collection in nine V2 modules due to
missing pyarrow/duckdb. The compatible original/Stage 0 command with
`--ignore=tests/v2` passed 113 tests in 11.24 seconds. No dependencies were added.
Exact commands and outputs are preserved in the private august-finalization-*
validation receipts. Fresh test directories af1–af9 were used; none was deleted.

Worker PID 22372 authenticated the completed identity and retained checkpoint
inputs in 94.282 seconds, then reused logical ordering in 0.012 seconds. The
linked v5 source capsule SHA-256 is
`7f9ac23f8d81c65f18d16322a3fd268114302fab20b696a302351057ced4cef0`.
The v3/v4 capsules remain preserved. This is not an August acceptance claim.

## August recovery runtime stop — 2026-10-26

Fresh read-only inspection confirmed PID 33204 is absent and recovery budget
status is BLOCKED. Recorded progress is 5,109,372 occurrences with 31 of 32
independent partitions complete; 31 partition receipt files are retained.
The completed replacement identity is 578,617,344 bytes. No final accepted
manifest is present. The prior terminal failure was `approved recovery runtime
exhausted`; its 900-second forward reservation could no longer fit the grant.
No tests, CSV scans, identity builds or full-object rehashes were repeated in
this inspection. Existing passing test receipts remain historical evidence.
The failed receipts, immutable authorization and charged owner pause are retained.

## Approved August replacement activation — 2026-10-26

The owner approved one replacement identity build and 9,000 recovery execution
seconds inside unchanged aggregate/physical limits. The separate immutable
month_recovery_202508_v1.json links the original grant and stopped-budget pin.
Tests demonstrated missing namespace/debt safeguards (6 RED failures), followed
by 27 GREEN checks. The activation test was then observed RED, followed by 35
focused GREEN checks. All 290 V2 tests passed in 317.79 seconds using the existing
guarded runner and a fresh a5 test namespace. Durable receipts are
august-recovery-red-v1.json, august-recovery-green-v1.json,
august-activation-red-v1.json, august-activation-green-v1.json and august-full-v4.json.
No new V1 run is claimed; unchanged V1 regressions remain due at final handoff.

Single worker PID 33204 / creation epoch 1792988448.5399015 / session 46369
authenticated retained source/ordering proofs, July's chain, original ZIP and
failed identity before activating batch2_202508_recovery1. Authentication passed
in 77.876 seconds; ordering reuse in 0.014 seconds. The original 892,202,142-byte
Parquet is referenced, not copied. No CSV source rows, downloads or new source-row
reservations were used. Original budget hash remains
63c4e18d9e5fe1a6a16cc1d4f4da1869d62f766d31edaccc1b1910e11d3b26b0.
The failed 423,366,656-byte identity hash is
0e0f7d6005dc77b05d421de4ea4cc82ba33407f5e068f2a827f4029d637c7c62.

The 555,968-byte v4 capsule SHA-256 is
accc99fc0bb16f14660366a8275c1a3ba55103831f5f151d91381b2d5a629037,
linked to the untouched v3 capsule. Namespace activation preserves original
source debt and failed resources; the new build allowance is separate and cannot
reset after consumption. Old and new namespaces count together for disk guards.
No deletion scope is added for the replacement namespace. Identity preflight is
active, not August acceptance. `git diff --check` passed with existing unrelated
LF/CRLF warnings. No source/production contract or physical limit changed.

## August runtime stop and recovery proposal — 2026-10-26

Session 83207 returned exit code 1 with `LimitExceeded: monthly maximum runtime`.
Fresh psutil checks found PID 17512 absent and no matching queue worker. The
durable budget records last identity progress 3,747,840, initial-build allowance
consumed, 21,307.698 charged month seconds, 63,975,000 cumulative reservations,
and no completed identity descriptor, verification or August accepted manifest.
The last slice was 21,430 seconds; the attempted 900-second phase reservation
could not fit the 21,600-second maximum. Failed operation time is 19,995.350 s.

A 16,761.689-second progress gap is observed. Its underlying cause remains
NOT_VERIFIED; `Get-WinEvent` for System events 42/107 in the preceding ten hours
returned no supporting records. The earlier observation-host timeout alone was
not proof of worker termination; the subsequent PID/session checks established
the actual terminal state. No data or contract defect is established by this stop.

Read-only checks freshly authenticated the ordered source proof and accepted
July parent against accounting, then pinned the stopped budget/accounting,
timings, reader, v3 capsule, grant and closed-writer receipt in the private
august_runtime_stop_v1.json. No source rows were parsed, data files modified,
counter reset, permission changed or build restarted. The private recovery
proposal requests separate authority for one replacement build and 9,000 recovery
seconds; it is not approval. The 13 accepted snapshots and scientific safeguards
remain unchanged. Source code/tests were not changed; redundant suites were not run.

## July 2025 accepted and closed — 2026-10-26

The unchanged v3 worker completed July under the existing Batch 2 grant. All
five source members reached EOF/CRC PASS: 4,988,053 rows and 4,993,000 charged
reservations. Logical ordering passed in 119.237 seconds; the one initial
identity build plus independent 32-partition verification passed in 4,292.952
seconds. Endpoint reconciliation passed in 309.279 seconds: 9,976,106 ledger
rows, all monthly rows canonical and zero affected parent decisions.

Candidate/public zero-source-reparse caches passed in 146.857/68.800 seconds.
Registered closeout passed in 686.408 seconds, including all 13 pinned reader
probes. Zero files/bytes were deleted. The closed budget and handoff freshly
match accepted manifest SHA-256
`844f1bf6893e50ee3d03d026d816390849ea582f136d62346f9c21d83c1cbef6`.
Cumulative reservations are 58,848,000 with no refunds. Thirteen snapshots are
accepted; production eligibility remains NULL and full Stage 1 remains incomplete.

August was registered automatically with that July parent pin. Parent
authentication passed in 62.979 seconds and official metadata in 2.235 seconds;
acquisition is active. No prefetch or additional scope/limits were authorized.
Fresh small-receipt assertions verified the manifest/accounting/handoff pins,
closure/cache flags, all reader probes and August parent. `git diff --check`
passed with existing unrelated LF/CRLF warnings. No redundant test-suite or
source-row rerun was performed for this evidence-only update.

## Approved April request and linked v3 recovery — 2026-10-25

The owner approved exactly one additional April archive request (four total),
with no other limit, prefetch or month-scope change. The separate immutable
archive_request_extension_202504_v1.json links the original grant and preserves
the original March amendment. Monthly request accounting now supports distinct
unique pinned amendments and refuses duplicate stacking. Two new tests failed
before the implementation, then 48 focused tests passed in 8.17 seconds and all
281 V2 tests passed in 228.54 seconds. Durable receipts:
april-extension-red-v3.json, april-extension-green-v3.json and april-full-v3.json.
Commands used the existing guarded validation runner with tests/v2/test_batch2.py,
tests/v2/test_batch1.py and tests/v2/test_acquire.py (g8), then tests/v2 (g9).
No V1 source changes or new V1 run; the historical 113-pass receipt was reused.

The new resume_april helper reauthenticated the retained prefix, verified prior
capsule bytes/embedded source, original accepted manifests, March's closed
handoff, failed receipt and existing counters before creating execution_preflight-v3.json.
Its capsule SHA-256 is d8a4c02c9c327ca3c99d91249705bc07c0336a72748d892bfaddfb59483837ce,
linked to the immutable v2 capsule. Body PID 17512 / creation epoch
1792940468.7896187 / terminal session 83207 was verified live.

Parent authentication passed in 38.530 seconds; cached metadata in 0.011 seconds.
April request 4 resumed at byte 171,966,464 with the pinned If-Match and exact
Range, advanced the durable prefix and completed. Acquisition passed in 307.729
seconds including local authentication; member-byte integrity passed in 11.302
seconds. Source parsing has started; this is not monthly acceptance or whole
Stage 1 PASS. No old CSV rows, March closeout or identity builds were repeated.
All failed counters, original grant start and resource ceilings remain unchanged.

## April transfer fixes and acquisition audit — 2026-10-25

The owner requested diagnosis and fixes after the worker exhausted April's three
requests. Terminal session 79427 exited 1; PID 42392 is absent. The closed-writer
receipt, failures.jsonl, monthly budget and all three transfer-failure receipts
are preserved. No April CSV rows were parsed. A fresh streaming SHA-256 check of
the 171,966,464-byte retained prefix matched its durable checkpoint.

Reproduction: the new test in tests/v2/test_acquire.py failed because the retained
prefix was reread after opening the HTTP response. The fix hashes before opening
the response; entity, range, prefix, request and payload checks remain. A second
red/green regression proves the census no longer constructs deep Path objects
per directory. The closeout null-path regression is also fixed. Alternating the
authenticated old census with the new census returned identical complete totals:
old 5.0153/5.0639 seconds; new 4.2276/4.2619 seconds. Network improvement remains
NOT_VERIFIED; no recovery request was launched.

Commands used the existing guarded validation runner and new short basetemp
directories r3/r4/r5/g4/g5/g6/g7 beneath the Batch 2 private tests directory.
Focused command: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_acquire.py
tests/v2/test_batch2.py tests/v2/test_pilot_census.py tests/v2/test_april_pilot.py
tests/v2/test_source_once_integration.py tests/v2/test_batch1.py -q -p
no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/tests/g6`:
73 passed in 49.54 seconds. Full command: `.venv-v2/Scripts/python.exe -B -m pytest
tests/v2 -q -p no:cacheprovider --tb=short
--basetemp=data/v2/stage1/batch2_202503_202510/tests/g7`: 279 passed in 252.66 seconds.
Durable runner receipts are census-green-v3.json and fixes-full-v3.json. V1 was
not changed or rerun in this fix; its prior 113-pass result is historical.

Read-only acquisition audit: nine cached original ZIPs freshly matched accepted
provenance hashes (5,743,054,158 bytes total). Eighteen official HEAD attempts,
including three bounded follow-up attempts, verified 14 of 15 missing sizes.
August 2026 had two TLS handshake timeouts; its current size remains NOT_VERIFIED.
No archive bodies, CSV records or source-row reservations were consumed. These
diagnostic requests are recorded separately, not silently substituted for or
refunded from existing execution receipts. The comparison and approval boundary
are in artifacts/v2/ingest/batch2_execution_report.md. No prefetch, additional
April archive request, final-eight acquisition or physical-limit increase is
authorized. `git diff --check` passed with existing Stage 0 line-ending warnings.

## Batch 2 queue preflight — 2026-10-25

The active owner goal authorizes March–October 2025 under the separate Batch 2
grant. Queue configuration preserves legacy defaults, new monthly namespaces,
predecessor aggregate debt, closed monthly receipts and explicit-grant reporting.
Focused regressions were observed RED then GREEN; original failed receipts remain
in the private Batch 2 workspace. The realistic optional-byte parent-pin shape
was separately reproduced and corrected before the broad checks.

Guarded commands, with fresh prospectively owned test directories:

```powershell
.venv-v2/Scripts/python.exe -B -m data.v2.stage1.batch2_202503_202510.validate preflight-v2 .venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/tests/preflight-v2
.venv-v2/Scripts/python.exe -B -m data.v2.stage1.batch2_202503_202510.validate preflight-v1 .venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch2_202503_202510/tests/preflight-v1
git diff --check
```

Results: **273 V2 passed in 246.66 seconds; 113 V1/Stage 0 passed in 19.31 seconds**
(pytest timings, not whole-worker elapsed cost). V2 sampled peak RSS 434,716,672
bytes and minimum free disk 121,464,250,368 bytes; limits held during this check.
Syntax checks and diff whitespace checks passed. No new source rows/downloads
were consumed by these synthetic suites. This is preflight evidence, not month
acceptance; Stage 1 remains IN_PROGRESS and Stage 2 NOT_STARTED.

## Final Batch 1 review fix verification — 2026-10-25

Fresh independent review authenticated actual source/admission receipts and found
one Important reporting-only pin-check gap; no Critical/Minor findings or declined
judgments. The gap was fixed with four RED/GREEN mutation cases. The reporter now
lives in `scripts/stage1_batch1_closeout.py`, so tests require no ignored local
code. A public-entry-point own-launcher case then reproduced a false worker
refusal; process-family exclusion fixed it while foreign-worker refusal remained
covered. Six reporting tests passed in 0.63 seconds. No authentic data/proof rebuild.

Final commands and outputs:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch1_202411_202502/tests/portable-v2-all
# 262 passed in 230.70 seconds; guarded receipt final-v2-portable-regression.json.
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch1_202411_202502/tests/final-v1
# 113 passed in 19.10 seconds; guarded receipt final-1-regression.json.
.venv-v2/Scripts/python.exe -B -m scripts.stage1_batch1_closeout
```

The private guarded `final_authentication.py` subsequently authenticated all eight
generation byte chains and February's genuine source-cache reuse in 136.487
seconds, with zero CSV rows and unchanged counters. Its v2 post-regression exact
registered-file dry run found zero eligible files/bytes. Existing cleanup receipts,
failures and earlier test runs remain intact. Current final validation authenticates
small reporting receipts against their budget/manifest pins and includes the fresh
post-test proof. No datasets were redownloaded, parsed or rebuilt for the fix.

## Stage 1 Batch 1 completion — 2026-10-25

Four months, November 2024–February 2025: PASS_SOURCE_SNAPSHOT_ONLY. Worker
25824/session 29663 exited 0 after independent identity verification (32 partitions
per month), exact reconciliation, zero-reparse candidate/public caches and
monthly/shared registered cleanup. Batch rows 10,177,037; reservations 10,189,000;
cumulative reservations 37,861,000; no refunds. Inventory eight of 24 accepted.
Final manifest SHA-256:
`284a8ab3ece9df0912d35c4c6a263e151cd6228d27367c0ab6b0fc28af22040f`.

Recovery command: `.venv-v2/Scripts/python.exe -B -m scripts.stage1_batch1_recovery`.
Its `--prepare` command froze a separately authorized 14,400-second February
window and v3 lineage, preserving the v2 capsule, stop receipt and original debt.
System events establish standby 05:07:34–11:07:57 local. Recovery used 2,988.740
seconds, zero additional CSV rows, no downloads and unchanged physical ceilings.

Focused command: `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_batch1.py tests/v2/test_batch1_recovery.py -q -p no:cacheprovider --tb=short`:
27 passed in 7.56 seconds, after expected failing closure/recovery demonstrations.
Relevant regression command adds `tests/v2/test_collections.py tests/v2/test_fresh.py tests/v2/test_acquire.py tests/v2/test_cleanup.py`:
73 passed in 55.11 seconds. Exact distinct basetemp arguments are in the execution
record. Earlier broad V2 247 and separate V1/Stage 0 113 passing results remain
separate historical runs, not a newly combined total. `git diff --check` passed.

Exact latest synthetic commands, run before the authentic recovery worker:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_batch1.py tests/v2/test_batch1_recovery.py -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch1_202411_202502/tests/recovery-green
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_batch1.py tests/v2/test_batch1_recovery.py tests/v2/test_collections.py tests/v2/test_fresh.py tests/v2/test_acquire.py tests/v2/test_cleanup.py -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch1_202411_202502/tests/recovery-regressions
```

Final evidence generation uses the guarded assertions in private
`batch1_202411_202502/executed/batch1_closeout.py` (now a compatibility entry point
to the repository-owned `scripts/stage1_batch1_closeout.py`, also used by portable
synthetic tests). It checked current small pins,
accepted receipts, exact-proof reconciliation, four original manifest pins,
reservation totals and 291 baseline-file fingerprints. No baseline file was
missing; only documented scoped documentation/evidence changes are permitted.
No full-history row scan was repeated for reporting. All cleanup plans passed
with zero eligible deletions. Required and uncertain artifacts remain retained.
See `artifacts/v2/ingest/batch1_validation.json` and `batch1_execution_report.md`.
Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. No later batch,
Git mutation, dependencies, PostgreSQL or training was executed.

## October reporting correction — 2026-10-25

Documentation/reporting only; no source processing or new execution grant.
The correction check initially rejected a one-attempt claim. Inspection of both
transfer-attempt receipts and `transfer-failure-1.json` established a timeout at
882,900,992 bytes followed by authenticated range resume. The original two-request
counter was correct. Preserve all receipts, charges and original validation.
The versioned `artifacts/v2/ingest/october_reporting_corrections.json` records
observed versus reserved payload and total-retained versus new-owned disk scopes.
The human report, ingestion checkpoint and queue-clock/disk wording are corrected;
historical completion hashes refer to the pre-correction document versions.

Validation: a read-only PowerShell assertion check passed JSON parsing, the
unchanged original validation SHA-256, both transfer-attempt receipts, charged
and observed budget values, scoped disk measurements, accepted-manifest SHA-256
and 24 unique inventory months with 20 remaining. `git diff --check` passed,
with existing Stage 0 LF/CRLF warnings only; the Git index remains empty.
No model/source tests were rerun for these documentation-only changes.

## October 2024 fresh-source pilot — 2026-10-24

PASS_SOURCE_SNAPSHOT_ONLY under the separate October grant, not full Stage 1
PASS. One 1,006,602,893-byte official ZIP transfer and one source parse completed;
six member hashes/CRCs and EOF receipts reconcile 5,150,054 rows. Source
reservations are 5,156,000 new / 27,672,000 cumulative, without refunds/resets.
One initial identity build and all 32 independent partitions passed, followed by
exact endpoint/affected-parent reconciliation and authenticated cache publication.
Manifest SHA-256: `2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`.

The authentic worker took 5,373.207 seconds; sampled peak RSS 335,417,344 bytes,
pilot-owned data 2,851,147,099 bytes and total Stage 1 21,504,489,292 bytes.
The original four-hour grant and unchanged physical limits were preserved.
All source/quality production eligibility remains NULL; station validity/calendar
completeness and provider confirmation remain unverified.

Fresh commands/results are recorded in `artifacts/v2/ingest/october_pilot_report.md`:
223 V2 tests passed in 294.42 s; 113 separate V1/Stage 0 passed in 20.70 s;
19 final cleanup-focused tests passed in 1.51 s (overlapping broad tests plus
later operator regressions). The UTC-helper and interrupted-closeout regressions
were observed RED then GREEN; fresh-context review findings were addressed.

Cleanup revision 1 safely deleted zero files because workspace/search scopes
were mistaken for inputs. Its evidence/code remain. The regression-tested fix
retains actual file/required-directory dependencies; revision 2 removed only
1,380 registered synthetic bulk files / 22,391,541 bytes. Exact intent/outcome
journals reconcile; source/public caches and all four pinned monthly reader
probes passed afterward with zero new source rows. Unknown/unregistered files,
nested junctions and all real/raw/code/accounting artifacts remain preserved.

Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS and Stage 2 NOT_STARTED.
No other month, download queue, model, PostgreSQL, dependency or Git mutation.
The current inventory and separate remaining-20 proposal are
`october_queue_inventory.json` and `remaining20_execution_plan.md` under ingest
artifacts. Historical entries below retain their original execution context.

## Scoped cleanup and October readiness — 2026-10-24

Exact-file cleanup passed under `cleanup_authorization_v1.json`: 4,439 synthetic
bulk files / 442,686,647 bytes removed; 38,729 non-deleted-file checks and all
three accepted real collection readers passed. Six protected spills, the failed
real April identity, unknown files, metadata, code and all accounting were retained.
No real CSV parsing, source acquisition, identity rebuild or counter refund.

Fresh focused tests: 13 passed in 0.35 s. Full V2: 208 passed in 251.41 s.
Separate V1/Stage 0: 113 passed in 11.34 s. Exact commands, initial red/setup
failures, binary probe and two additional actual crash/journal cases are retained
in `artifacts/v2/ingest/cleanup_execution_report.md` and private receipts.
Plan/journal path sets, 4,439 intent/outcome pairs and byte sums reconcile;
repeat invocation returned ABSENT_NO_ACTION with no second savings credit.

Protected preservation obligations were not released. The future retention policy
and October prompt are proposals only. Branch/HEAD and empty index are preserved;
Stage 0 CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.

## Terminal May/June source-once verification — 2026-10-24

Both collections are accepted SOURCE_SNAPSHOT_ONLY. Fresh small-manifest hash,
COMPLETE budget and cache-reuse checks passed for May and June. Four preserved
legacy/April source-once manifest pins and original authorization ledger pins
remain unchanged. No CSV reparse, downloads, cleanup or Git mutation occurred.
See `artifacts/v2/ingest/may_june_completion_handoff.md` and the two generated
`completion_2026-05_result.json` / `completion_2026-06_result.json` receipts.

Final fresh commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/source_once_may_runtime_v2/t33
.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short
git diff --check
```

Results: **195 V2 tests passed in 257.16 s**, **113 separate V1/Stage 0 tests
passed in 23.33 s**, diff check exit 0 (existing LF/CRLF warnings only).
The new exact-file/temp-name census fixtures first failed twice, then passed
within the fresh full suite. Previous Windows path-length failures remain
historical; short owned test paths avoided them without changing system settings.
Independent narrow static review found no critical/important issue; it did not
repeat real-data verification. Test resource/accounting evidence is separately
linked in `postacceptance-validation-001.json`; closed monthly ledgers are intact.

Inventory check: exactly 24 unique target months, three cached and 21 remaining.
Six proposed cleanup files still total 347,668,480 bytes, all protected pending
complete dependency review; no deletion authorized. The remaining-month plan is
a proposal only. Stage 0 CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.

## Completion-authorized May/June continuation — 2026-10-24

Owner authority `may_june_completion_authorization_v2.json` supersedes only the
old runtime ceilings. The closed ledgers and historical failures below remain
unchanged. The 300-second diagnosis completed in 24.34 seconds. Fresh focused
checks passed 23 tests in 25.29 seconds before the final closed-ledger preflight
binding fixture was added. Full V2 and separate V1/Stage 0 regressions are running;
their results and real acceptance are not yet claimed. No source CSV was parsed,
download performed, replacement identity built or real monthly worker launched.

## May verification runtime closeout — BLOCKED, 2026-10-23

The PID/creation-time matched recovery worker was stopped with its authenticated
full identity intact. Actual charge at stop: 14,271.560534799937 seconds; remaining
128.43946520006284 seconds reserved for this mandatory closeout. Ledger charge is
14,400 seconds, preserving every earlier reservation/failure without refunds.
The recovery launch used 1,708.5347211000044 seconds but produced no complete
independent-verification proof. Exact comparison has no completed range. No May
result exists and June has not launched. Do not interpret this as a dataset
integrity failure or acceptance.

Windows reported process peak working set 588,275,712 bytes and 74,039,860,091
logical read bytes at stop; those are not network bytes or proof of physical
disk reads. Unsaved guard disk-peak counters remain unavailable. Original source
and checkpoint pins, failed receipts, code lineage and the 27-test regression
receipt remain retained. Detailed handoff: ingest
`may_verification_runtime_boundary.md`; private `attempt-003-closure.json`.

## May authenticated checkpoint recovery — active, 2026-10-23

The complete built identity authenticated against library accounting, source
proof and the accepted April parent before the owner-matched old worker was
stopped. The original identity, executed code, failed evidence and charges remain
retained. Its descriptor is not independent verification or acceptance evidence.

The production sampler now exactly matches the isolated tested candidate. The
new recovery ownership-path regression first failed with a WindowsPath
subscription TypeError, then passed after replacing subscription with a path
join. Fresh checks in `.venv-v2`:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_source_once_checkpoint_recovery.py tests/v2/test_source_once_integration.py::test_watchdog_and_row_checks_do_not_run_overlapping_censuses -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/source_once_may_1/synthetic-sampler-focused-green-023
```

Result: seven passed in 4.97 seconds. Relevant regressions used the same existing
environment with `-X faulthandler`, the same check-only pytest flags and private
basetemp `synthetic-production-regression-024`: source-once integration,
checkpoint recovery and April pilot modules; 27 passed in 25.65 pytest seconds.
The private receipt records 27.203364100074396 subprocess seconds,
312,291,328-byte sampled aggregate peak RSS and total Stage 1 retained disk
18,715,665,834 bytes. The inherited `peak_additional_disk_bytes` field here is
not a baseline-subtracted delta; use the explicit sampled total field and the
original baseline when deriving additional retained storage.

`git diff --check` passed with three preexisting Stage 0 CSV line-ending warnings.
V1/Stage 0 regressions were not repeated after this V2-only guard change; the
earlier 113-pass result remains historical. No full-suite rerun is claimed.

Checkpoint-only recovery launched in session 19676, PID 22476, with initial May
charge 12,563.025813699933 seconds. It may verify and publish the existing identity,
not build another one. June remains gated on May acceptance under its unchanged
separate grant. Detailed scope, original failure preservation and telemetry
limitations: `artifacts/v2/ingest/sampler_checkpoint_execution.md`.

## May/June source-once integration — active, 2026-10-23

Owner authority: `artifacts/v2/ingest/may_june_source_once_authorization.json`,
derived from the submitted bounded execution prompt. Existing goal resumed; no
duplicate goal, Git mutation, download, CSV reparse, dependency change, cleanup
or Stage 2 work occurred.

Both retained monthly source hashes, accepted manifest/receipt anchors, original
recipe files, schemas and metadata populations passed preflight. Bounded samples
contain finalized member hashes; full production eligibility remains unverified.
The May logical-order descriptor subsequently passed in 217.14975950005464
seconds. The live worker is session 82581 / PID 27872, matched by process creation
time to `source_once_may_1/launch-002.json`; May identity construction is active,
not accepted. June is queued only after May acceptance.

Final fresh checks before that resumed build:

- `.venv-v2/Scripts/python.exe -B -X faulthandler -m pytest tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/source_once_may_1/synthetic-v2-017`: **167 passed**, 165.52 pytest seconds; 168.10759279993363 monitored seconds.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/source_once_may_1/synthetic-v1-012`: **113 passed**, 31.14 pytest seconds. Separate existing compatible environments; no unified-environment claim.
- `git diff --check`: exit 0, with existing Stage 0 CRLF warnings; no conversion performed.
- Branch/HEAD remain `stage/0-admission` /
  `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; index empty.

Initial expected-red fixtures and previous broad-run failures are retained.
The resource guard's duplicate census was reproduced and removed without changing
limits. A first real launch was stopped before allocation, with 249.42170880001504
seconds conservatively charged and original executed code preserved. The Windows
abrupt-exit fixture twice reported native access violation 3221225477 in broad
runs, while its focused rerun passed. It now uses hard Windows termination at the
same checkpoint and still requires exact code 83 and all recovery assertions.
The exact DLL root cause remains NOT_VERIFIED; no native failure was treated as a
successful test or accepted source artifact.

Synthetic reservations total 1,200 seconds within May's unchanged 14,400-second
grant. Recorded guarded test time is 953.1732011998538 seconds; an additional
conservative 50 seconds covers startup and the short unmonitored red checks.
Those short checks' RSS and the stopped preallocation worker's undurable peak
telemetry remain NOT_VERIFIED. Closed accounting is never refunded.

Current evidence: `may_june_source_once_progress.md`, per-month private
budget/launch/closure records, and the pending integration section of
`stage1_verdict.json`. Full source-once acceptance, final costs and the revised
remaining-21-month proposal are still outstanding.

## April bounded ordering correction — pilot PASS, 2026-10-23

Owner authorization: `april_ordering_authorization.json`; executed code and test
proofs frozen in `april_ordering_frozen.json`. Original failed scope retained.
Nine new regression tests first failed as expected. Focused tests then passed 39;
full `.venv-v2` tests/v2 passed 157 (154.03 pytest seconds), and `.venv` original
tests excluding tests/v2 passed 113 (27.86 seconds). Fresh basetemp paths and
aggregate parent/child guards were used. Ordered-path abrupt process exits cover
the reader, identity, verification and manifest boundaries and partial-identity
refusal. All source code remains frozen at the executed hashes.

Executed `.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.april_pilot
--execute-approved-april-pilot --ordered-rebuild`; session 93020 exited 0.
Validated exact ordinal coverage, then 59 bounded row-group ranges. Reader
descriptor was pinned before allocation. Exactly one additional initial identity
build ran; failed and new files were metered together and every old pin matched.

Phases, seconds: bridge 16.33825610007625; descriptor 30.49029469990637;
identity plus independent verification 3706.2950000999263; exact equivalence
2020.0114833000116; candidate authentication 14.913203099975362; original-output
preservation 12.503889600047842; public cache reuse 22.51526329992339. New closure
clock 5825.9692972999765 seconds. No separate exact identity-subphase split claimed.

Matched 3,860,371 canonical/occurrence rows, 7,720,742 quality rows, zero quarantine,
all fields and original ordered digest across 236 durable ranges. Missing station
assignments remain departures 1,939 / arrivals 10,498, not silently discarded.
Accepted manifest SHA-256:
`1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06`.
Both receipt and budget are COMPLETE. Zero CSV/downloads/new reservations/copies.

Actual synthetic runtime reconciled upward to 465.4419126999924 seconds using
the larger command/guard lifetime per continuation run; 600 seconds remain charged
once, without refund. Max authentic debt includes the final cache-check closure,
not the earlier pre-cache budget value. After twenty reserved handoff seconds:
pilot 6644.356462600059 seconds; Stage 1 cumulative 28817.628142999834 seconds;
source reservations unchanged at 22,516,000. Original 21/18-GiB aggregate,
5-GiB shared-pilot and 2-GiB RSS caps were respected. Authentic sampled RSS peak
965,898,240 bytes; shared pilot peak 1,158,365,353; temporary peak 22,652,610.

All 399 original metadata records, seven failed-pilot pins, 17 failed top-level
metadata records, frozen code and phase hashes matched. No worker/lock remains;
branch/HEAD unchanged and index empty. No cleanup, dependencies, PostgreSQL, Git
mutations or Stage 2. Stage 0 remains CONDITIONAL_PASS; full Stage 1 is not PASS.
See `april_ordering_closure.json`, `april_ordering_execution.md` and the unexecuted
`april_ordering_followon_proposal.md` for current evidence and follow-on estimates.

## April source-once pilot — blocked, 2026-10-23

Owner grant: `artifacts/v2/ingest/april_source_once_authorization.json`; original
and recovery frozen code envelopes preserved. Only the authenticated legacy-proof
bridge/budget adapter, optional collection budget gate and owned-lock support were
implemented. No dependency or scientific-contract changes occurred.

Fresh `.venv-v2` tests/v2: 147 passed in 128.46 pytest seconds; `.venv` original
tests excluding tests/v2: 113 passed in 12.40 pytest seconds. All command-wall
timings and focused runs are in `april_source_once_synthetic_validation.json`.
Latest sampler-focused run: 12 passed. Abrupt subprocess exits, not only raised
exceptions, exercise partial identity and publication boundaries. Total synthetic
measurement is 223.2397366 seconds; full 600-second reservation remains charged.

Actual command: `.venv-v2/Scripts/python.exe -B -X faulthandler -m
src.v2.data.april_pilot --execute-approved-april-pilot`, with
`--resume-checkpoints` after adapter-only startup failures. The initial redundant
resource walks and retained hostile-fixture links were corrected; both failures
and original code remain preserved. No identity build started in those attempts.
The third launch authenticated the original recipe and original accepted April
files. Bridge: 5.633335800026543 seconds PASS. Initial identity phase:
36.07306760002393 seconds FAILED on append-only ordinal/order validation.

Read-only boundary diagnosis found a physically permuted but complete 66,000-row
ordinal column; expected position 75,207 contains 75,208. `_source_rows` assumes
physical order; ADR-0010 requires logical identity stability. No automatic fix,
identity rebuild or acceptance followed this integrity guard failure. SQLite
retains 73,728 committed IDs and no reusable identity descriptor. Full equivalence,
independent identity verification and authentic cache/publication remain NOT_RUN.

Total pilot charge: 798.3871616000542 seconds, preserving all failed attempts and
the synthetic reservation; Stage 1 total: 22,971.65884199983 seconds. Source-row
reservations stay 22,516,000; downloads/CSV rows/new reservations/copies are zero.
Post-failure preservation completed in 2.7678477 seconds under a separately
recorded ten-second reservation, without refund. All four April output hashes,
eight small pins and metadata for 399 original files match. No worker/lock or
accepted pilot manifest exists. Authentic sampled RSS peak: 255,324,160 bytes;
synthetic-suite RSS peak is NOT_VERIFIED. No complete capacity PASS is claimed.

Detailed evidence: `april_source_once_result.json`, `april_source_once_pilot_report.md`;
proposed next scopes: `source_once_followon_proposal.md`. No Git mutation,
cleanup, PostgreSQL, May/June processing, downloads or Stage 2 occurred.

## June verification extension — accepted source snapshot, 2026-10-23

Frozen authorization: `artifacts/v2/ingest/june_verification_extension_authorization.json`.
Executed `.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.june_admit --execute-approved-june-admission --extension-90-minutes`.
Session 20917 exited 0. Full correspondence 2,386.424835 seconds; typed checks
254.728409; preservation 67.580188; independent cache 227.601425; publication
0.124160. Terminal worker clock plus ten-second preflight reserve charges
2,985.67375419999 seconds. All earlier failed time/row debt is preserved.

The old 11.5M stdout prefix was not resumable proof. All 13,939,717 occurrences
were rechecked without CSV decoding; 140 authenticated range checkpoints now
persist. Reconciliation: 13,939,176 canonical + 483 exact duplicates + 58 conflict
occurrences/29 IDs; 27,879,434 endpoint ledger rows. Six Parquet outputs and 15
independent timestamp samples passed typed verification. Production eligibility
remains NULL and replay FALSE. The accepted manifest is authenticated by COMPLETE
accounting; its hash is recorded in `june_verification_extension_closure.json`.

Fresh synthetic commands: `tests/v2/test_source_verification.py -k range_checkpoints`
failed first for the missing checkpoint interface, then passed; the no-rebuild
identity fixture also failed first and passed after correction. Relevant suite:
30 passed in 35.84 seconds. Full `tests/v2`: 138 passed in 110.66 seconds. Final
focused source/admission tests: 19 passed in 29.10 seconds. Separate `.venv`
original/Stage 0 regressions (`tests --ignore=tests/v2`): 113 passed in 19.25 seconds.
All used `-B -q -p no:cacheprovider --tb=short`. `git diff --check` passed with
preexisting CRLF warnings only. No dependency installation or original V1 diff.

Post-run checks authenticated all 71 prior receipt/backup pins, 22 current
verifier/configuration pins, 17 original executed-code versions, all current
phase-proof hashes and the accepted manifest/accounting link. All 239 preexisting
private file sizes match; old failed stops remain. No worker or staged file exists.
No third expensive typed/cache scan was needed: the successful worker's fresh
proofs already cover those checks. New code and all generated raw/private data
remain local; no Git mutation or public data release occurred.

Stage 0 remains CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.
The remaining-21-month plan requires its own authentic source-once pilot and
measured budgets before queue execution. No additional month was started.

## June zero-CSV admission — terminal runtime boundary, 2026-10-22

Frozen grant: `artifacts/v2/ingest/june_admission_authorization.json`. Executed:
`.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.june_admit --execute-approved-june-admission`.
Session 64438 terminated with reported exit 1 and `runtime ceiling` receipt.
New charge 3,062.2889724000124 seconds, no source rows/reservations/downloads.
Full correspondence remained incomplete after observed 11,500,000 occurrences;
typed verification, cache and publication were not reached. June remains
BLOCKED, not accepted. Other physical guards did not trigger. Original failure
records and overshoots remain unchanged. Exact terminal evidence:
`june_admission_closure.json`; no automatic continuation is authorized.

Fresh validation before launch: 137 V2 tests passed in 116.93 seconds; 113
non-V2/original Stage 0 regressions passed in the separate V1 environment in
11.20 seconds. Eight admission fixtures and 34 related fixtures passed. One
earlier broader run reproduced the known Windows native subprocess exit
3221225477 instead of deliberate exit 91; isolated and final broader reruns
passed. Its cause remains unverified. No dependency change was made.

The 24-month/21-missing inventory and plan ZIP-size table reconcile exactly to
15,253,342,419 missing bytes. Administrative closure verified 60 old small-file
pins, 17 original-code versions and 22 current verification/configuration files;
no mismatches. All 239 original file sizes and rounded timestamps still match.
The grant's large numeric NTFS ticks lost precision during JSON serialization;
they are not an exact timestamp-preservation proof. No grant was rewritten.
Post-stop large-file hashes were not recomputed outside the exhausted clock.

## Stage 1 implementation-only verification — 2026-10-22

The owner authorized synthetic-only source-once/storage and verification changes.
Detailed RED/GREEN, regression, preservation and independent review results are
recorded in `artifacts/v2/ingest/source_once_implementation.md`. No authentic source
rows were processed or outputs migrated; prior June grants/receipts remain frozen.
The earlier execution results below are historical, not results of this code update.

Final post-stop synthetic regressions for the June checkpoint run: 105 V2 passed
in 77.31s; 113 prior/V1 passed in 11.65s in the separate existing environments.
Frozen executable and small receipt/checkpoint pins matched. Inventory remains
24 unique months / 3 cached / 21 required. No worker or June accepted marker.
Private proofs/output/raw ZIP remain Git-ignored; diff check passed with existing
line-ending warnings; branch/HEAD unchanged and index empty. No post-boundary
large-file verification or authentic-data processing was executed.

## Latest Stage 1 closure — June finalization complete, verifier disk BLOCKED, 2026-10-22

Owner-authorized June-only 4,800-second/zero-CSV recovery ran as session 71318.
Source/recipe/preservation-byte authentication passed in 19.918805s, independent
identity proof in 493.694272s, full finalization in 1,199.939312s and output-file
hash calculation in 5.522136s. Durable source, identity and finalization pins match.
Finalizer reports 13,939,717 occurrences = 13,939,176 canonical + 483 exact
duplicates + 58 conflicting occurrences across 29 ride IDs. This is not admission.

Typed verification spilled to disk and hit the unchanged 8-GiB monthly cap. Sampled
peak 8,623,626,859 bytes, post-stop footprint 8,629,132,249, versus cap 8,589,934,592.
The watchdog sampled after a burst; strict-byte-limit compliance cannot be claimed.
Scratch retained: 347,668,480 bytes. No cap increase, deletion, hidden relocation
or automatic retry. No completed typed proof, post-authentication, cache, candidate
or accepted manifest. The output hash descriptor was not saved and must not be invented.

Extension charge 1,737.8410190999275s; unused 3,062.1589809000725s; June cumulative
5,338.029267799924s. Zero new CSV rows/downloads/reservations. All failed charges,
old files/locks, accepted April/May and source proofs are preserved. No source
worker remains. No authentic-data processing after the resource boundary.

Current evidence: `june_finalization_closure.json` and
`june_finalization_execution.md`; remaining-21-month budgets are proposed only in
`remaining21_budget_proposal.md`. Stage 0 CONDITIONAL_PASS, Stage 1 IN_PROGRESS,
June BLOCKED_DISK, Stage 2 NOT_STARTED. No Git/dependency/PostgreSQL/training changes.

## Latest Stage 1 closure — May accepted, June runtime BLOCKED, 2026-10-22

Owner approved a separate 1,800-second zero-CSV May verification extension.
Session 73596 accepted May: all-field comparison, typed checks, hashes, one
zero-reparse cache and atomic publication passed. Accepted manifest:
`9cdda66509fc0a768ff09b2873f30d857d5b6a0f00bee618577cd3c2aa31138e`.
The extension used 1,502.0266827000305 seconds, zero CSV rows; all earlier debt
and failed receipts remain preserved.

June then ran automatically under its unchanged limits. All six members and
5,384,468 rows reached EOF; 5,390,000 reservations remain charged. Its source cache
checkpoint was durably pinned, but finalization stopped at the runtime ceiling.
The watchdog reports 3,600.1882486999966 seconds, retained without refund. No June
candidate/accepted manifest, final reconciliation or cache exists. No source
processing occurred after the stop. The terminal closure supersedes stale ACTIVE
status/inherited old OOM text as current evidence without rewriting those receipts.

Fresh commands:
`.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short`
passed 95 tests in 61.29s; the existing `.venv` command with
`tests --ignore=tests/v2` passed 113 prior tests in 19.66s. A fresh bare `.venv-v2`
collection failed on missing `dotenv` in `tests/test_load_trips.py`; no install or
silent omission. Diff checking passed with existing Stage 0 line-ending warnings.

Evidence: `artifacts/v2/ingest/may_verification_extension_execution.md` and
`may_verification_extension_closure.json`. Next proposal:
`next_stage1_june_checkpoint_proposal.md`, not executed. Stage 0 CONDITIONAL_PASS,
Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED. Branch/HEAD unchanged; index empty.
No downloads, other months, training, PostgreSQL writes, dependencies or Git mutations.

## Latest Stage 1 closure — May runtime exhausted, 2026-10-22

- Owner approved the exact May allowance increase and one fresh cached comparison,
  preserving failed debt and all physical limits. The initial frozen authority is
  may_comparison_authorization.json. Scoped corrective execution is separately
  pinned in may_comparison_correction-001.json; no original grant was overwritten.
- New tests failed first for inherited offsets, missing fresh comparison entry,
  late recipe rejection, derived-output pollution of source proof, interrupted
  publication recovery, stale exhausted debt and later failure-resource clocks.
  Corresponding focused fixes passed; source/proof files are reused in place.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short`:
  final 91 passed in 122.42s.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short`:
  113 passed in 11.60s. These are 204 distinct cases across existing environments.
- Bare `.venv-v2/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`:
  collection failed in tests/test_load_trips.py for unchanged missing dotenv.
  No dependency was installed or single-environment full-suite PASS claimed.
- Fresh command `python -B -m src.v2.data.may_compare --execute-approved-comparison-and-june`,
  session 29478, exit 1 after source proof, at an internal global-join memory limit.
  All 4,694,878 May rows matched canonical fields/provenance; five member byte/SHA/
  CRC/EOF receipts were sealed before output verification. Source-proof SHA-256:
  a32b0b484ed6fcd65a8bb45aead9e89e9a09d1faf72a20835487585698e4715e.
- The bounded-key join correction passed tests without raising DuckDB memory/spill
  or external guards. AST comparison authenticated the executed source verifier
  backup and proved compare_stream unchanged; no further CSV decode was needed.
- Corrected command adds `--resume-proof-only --authorization may_comparison_correction-001.json`;
  session 53797, exit 1 at runtime boundary during post-verification file digest.
  All 8,555,249 collection occurrences passed independent canonical/quarantine,
  provenance, duplicate/outcome and both endpoint comparisons. Typed manifest
  verification returned before the stop, but no descriptor was durably saved.
  No candidate/accepted May manifest or private cache check exists. June never began.
- New reservations 4,699,000; May total 9,398,000; Stage 1 total 17,126,000.
  No source rows parsed during continuation. Closed measured May time is
  6,408.011147199897 seconds; comparison/continuation time 3,600.0702785999747.
  The conservative 70 ms synchronous closure excess is retained, not refunded.
  All real-source processing stopped at the configured runtime boundary.
- Measured peaks: RSS including children 1,466,744,832 bytes, May disk
  4,535,975,681, retained Stage 1 disk 7,659,798,110; minimum RAM 8,568,246,272
  and free disk 124,354,600,960. No physical-limit expansion or failure occurred.
- Terminal small-receipt checks confirmed original May/combined failures and grant
  unchanged; source-proof hash unchanged, no active source worker or writer lock,
  no June namespace. No raw/Parquet data was rehashed after budget exhaustion.
- Canonical plan changes are execution-status corrections only. Stage 0 remains
  CONDITIONAL_PASS; Stage 1 IN_PROGRESS, April initial PASS, May runtime BLOCKED,
  June NOT_STARTED and Stage 2 NOT_STARTED. No Git action, source download,
  PostgreSQL write, model training, dependency change or scientific gate relaxation.

Current evidence: may_comparison_closure.json and may_comparison_execution.md.
Next proposal: next_stage1_verification_only_proposal.md, zero CSV rows/downloads,
unchanged physical limits, proposed bounded additional verification clock only.
No source processing or next stage is authorized by that proposal.

Date: 2026-10-20. Commands below were executed from the repository root unless noted. Reports contain observed outcomes; future commands are not passes.

- `git status --short --branch`: clean V1 `main` before work.
- `git switch -c stage/0-admission`: succeeded; base `89fa8ff7f5b5b2fe4e03be536cbbb890596a9772`.
- `.venv/Scripts/python.exe -m pytest -q`: initial V1 13 passed.
- `.venv/Scripts/python.exe -m pip check`: no broken requirements.
- `py -0p`, `node --version`, `npm --version`, `git --version`: Python installations listed; Node v24.16.0, npm 11.13.0, Git 2.51.2.windows.1 observed.
- `Get-CimInstance Win32_Processor`, `Win32_ComputerSystem`, `Get-PSDrive C`: Ryzen 5 7530U, 6 physical / 12 logical cores, 25,032,716,288 bytes RAM; approximately 140 GB free before installation/source work.
- Python 3.13 `-m venv .venv-v2`, then local pip install of Polars/DuckDB/PyArrow/OR-Tools/scikit-learn/Pydantic/tzdata/psutil/pytest/pandas: succeeded. Exact versions and transitive lock are in Stage 0 artifacts. No global install.
- `.venv-v2/Scripts/python.exe -m scripts.stage0_smoke`: dependency smoke passed; CP-SAT toy optimum 3, Parquet/DuckDB sum 6, Pydantic and tiny sklearn fit passed. This is not a forecasting experiment or real-source end-to-end proof.
- `.venv-v2/Scripts/python.exe -m pip check`: no broken requirements.
- Read-only SQL transaction: PostgreSQL 18.4 reachable; V1 tables `trips`, `station_hourly_demand`, `top_stations_train` present. No counts or model metrics reproduced.
- Public GitHub API reads: repository public; V1 workflow run 32572302548 completed successfully at base SHA. No new CI run triggered.
- Focused Stage 0 tests initially failed collection because the new audit module did not yet exist; after implementation, 6 passed. Added cumulative-budget guard test: 7 passed.
- Initial full November download was interrupted after lack of prompt progress. The partial bytes are retained locally, and the complete declared request size is conservatively reserved in `source_budget.json`. A diagnostic range probe received 16,384 bytes. Subsequent source access uses sequential bounded ranges and durable pre-request reservations.

Rulings: explicit owner request overrides redundant clone/worktree scaffolding. Representative samples cannot close exhaustive integrity gates. Unknown source timezone blocks a claimed real-source UTC spike; dependency toys are reported separately. All raw sample storage is local-only.

## Final checks and admission

- Bounded ranged source attempt: exit 1, TimeoutError, 172.67 seconds, 94,851,690 bytes written. No complete new archive was admitted. Final conservative source reservation is 767,842,764 bytes out of 2,147,483,648; actual retained source/probe bytes total 487,035,498. Initial live file-size readings were stale; corrected retained-byte counts are in source_attempts.json.
- Cached April archive inspection: four CSV member CRC and SHA-256 checks passed, local ZIP SHA-256 recorded, official listing length reconciled. Runtime 17.43 seconds. Retained sample 250,000 rows; conservatively reserve 250,001 for the pre-review off-by-one iterator. Authentic DST sample and source timezone remain NOT_VERIFIED.
- Columnar slice smoke: Pandas and Polars reconcile on the same 20,000 source rows; DuckDB reads 20,000 Parquet rows. The two rereads reserve 40,000 rows, cumulative 290,001 out of 500,000. This is not the required representative full-member benchmark.
- Read-only final reviewer found four Important resource-bound issues. Fixed exact iterator bounds (regression failed then passed), durable parse reservations, projected disk checks and external wall-clock watchdog. Added tests for repeat row-budget calls, pending writes and a deliberately stalled subprocess killed at its deadline. No second review was claimed.
- `.venv/Scripts/python.exe -m pytest -q`: 24 passed.
- Original V1 five-file suite: 13 passed.
- `.venv-v2/Scripts/python.exe -m pytest tests/test_stage0_audit.py -q`: 11 passed.
- Both environment `pip check` runs: no broken requirements.
- `git diff --check`: passed.

Final admission decision: BLOCKED. Stage 1 cannot begin until representative DST/time evidence, cohort adequacy and bounded real-source spike gates are closed. Exhaustive admitted-archive integrity remains a separate Stage 1-to-modeling gate. No Stage 1 implementation, push or deployment occurred.

## Owner-authorized follow-up from f8b86c7

Prior successful checks were accepted and not repeated. No V1 source, SQL, requirements or CI was changed.

- `git status --short --branch`, `git log -1 --oneline`: clean stage/0-admission at f8b86c7 before follow-up.
- Official November/March HEAD: 200, matching byte lengths/ETags, byte ranges supported. See resume_object_metadata.json.
- Domain-restricted official source search plus system-data page review: timestamp fields documented, but authoritative timezone/fold convention not found. This is a bounded unresolved documentation question, not proof that no provider statement exists.
- `wsl --list --quiet`: WSL not installed; Docker command unavailable. No installation attempted.
- New focused tests initially failed collection before the follow-up module existed; implemented quality/range probes then passed four tests; added changed-object/attempt-cap checks and passed six.
- `.venv/Scripts/python.exe -m scripts.stage0_followup --source-probe`, then `--source-probe --early-members`: both commands exit 0. Samples remain PARTIAL_SOURCE_SAMPLE. Early member selection was needed because stored ZIP member order led to late-month rows. Ten pinned ranges total 7,173,960 bytes; no whole-archive integrity upgrade.
- `.venv-v2/Scripts/python.exe -m scripts.stage0_followup --spike`: exit 0 for negative-path verification, report status BLOCKED. Five thousand rows pass raw/columnar reconciliation; UTC guard rejects actual naive timestamps. No model or baseline was trained; no valid UTC forecast was produced.
- `.venv-v2/Scripts/python.exe -m pip install --dry-run --ignore-installed --only-binary=:all: --platform manylinux_2_28_x86_64 --platform manylinux_2_27_x86_64 --platform manylinux2014_x86_64 --platform manylinux_2_17_x86_64 --python-version 3.13 --implementation cp --abi cp313 --abi abi3 -r artifacts/v2/stage0/requirements-v2-windows-py313.lock.txt --report data/v2/stage0/linux_wheel_resolution.json --disable-pip-version-check`: exit 0, Linux wheels resolve. This is not Linux import/runtime/CI evidence; nothing was installed.
- A report-extraction command initially failed on Windows default cp1252 decoding of PyPI metadata. Retried with explicit UTF-8, succeeded; no package or source data changed in that correction.

Current decision remains BLOCKED on provider timestamp semantics and dependent UTC spike only. Other deferred gates are explicitly classified in stage0_verdict.json. New evidence is uncommitted per latest owner instruction; no new audit branch or roadmap was created.

## Owner-approved provisional timestamp execution

This checkpoint supersedes the preceding provider-only blocker. ADR-0006 and the minimal canonical-plan/Phase 2 amendments implement the owner's `NY_WALL_PROVISIONAL_V1` approval. Basis: `OWNER_APPROVED_PROVISIONAL`; provider_timezone_verified=false. No provider response or official confirmation is claimed.

- Read-only Git inspection: branch `stage/0-admission`, HEAD `f8b86c7`; existing dirty work preserved, index empty. No Git mutation was performed.
- Added acceptance tests before implementation: focused run observed 10 failures and five passes because the new policy classifier, physical grid and seasonal probe did not yet exist. After implementation: 15 passed.
- `.venv-v2/Scripts/python.exe -m scripts.stage0_followup --approved-spike`: exit 0 twice. The first 5,000-row run exercised the provisional UTC path; its outputs were retained with `-initial` filenames before adding an explicit ambiguity flag to the private grid and revalidating. Both source parses were charged: 330,001 -> 340,001 cumulative reserved rows. No source download occurred.
- Final spike: 9,976 unambiguous and 24 ambiguous endpoint fields; zero guessed ambiguous offsets; 46 candidate station/direction/hour keys, eight in the cohort; 14 trips fail timestamp/endpoint replay eligibility. No simulator replay was run. Source hash and archive/member/row provenance accompany preserved raw timestamp strings in ignored local output.
- Final grid: 20 training-sample stations, two directions, 336 physical hours, 13,440 buckets. All counts NULL/PARTIAL_SOURCE, including both affected fall-back hours. Parquet/DuckDB row/null reconciliation passed. Origin baseline eligibility was executed for 960 candidates; all excluded due to incomplete histories, evaluation denominator zero, no metric. Positive eligible real-source baseline remains NOT_VERIFIED; a successful fixture is not substituted.
- Final processing: 0.9546539 seconds excluding dependency imports; end RSS 166,903,808 bytes (not peak); two private output files total 397,746 bytes; free disk 138,228,170,752 bytes. This is a tiny slice, not a full-member/backfill benchmark.
- `.venv/Scripts/python.exe -m pytest tests/test_stage0_followup.py tests/test_stage0_audit.py -q`: exit 0, 26 passed in 1.52 seconds.
- `.venv/Scripts/python.exe -m pytest -q`: exit 0, 39 passed in 12.59 seconds, including the original V1 suite. No original test was edited.
- Read-only evidence assertions: 30 JSON files parsed; private SHA-256 hashes matched; 13,440 NULL counts, eight explicit ambiguity flags, 24 unassigned endpoints and policy-basis fields reconciled. `git diff --check` passed; V1 protected-path diff and staged diff were empty; private Parquet outputs are ignored. CSV line-ending normalization warnings were informational, not whitespace failures.
- No dependency installation, database write, remote request, training, new CI workflow, push, merge or Stage 1 execution was performed. Previously successful audits were reused.

Verdict: CONDITIONAL PASS, not full PASS. Provider-only admission blocker resolved by approved assumption; positive eligible real-source baseline remains open because partial samples cannot establish complete hours. Request owner direction before revising resource limits or beginning any later stage. Remaining later-stage gates retain NOT_VERIFIED status.

## Owner-approved cached-April verification: early stop

This checkpoint supersedes the preceding CONDITIONAL PASS verdict with BLOCKED for the required positive complete-window proof. Prior timestamp/columnar checks remain valid; no contract or unrelated gate changed.

- Verified branch `stage/0-admission`, HEAD `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`, existing dirty work and empty staged diff. Preserved the original five V1 test files, source, SQL, requirements and CI.
- Added three focused rejection tests before implementation. Command `.venv/Scripts/python.exe -B -m pytest tests/test_stage0_followup.py -k 'april_sample or missing_station_disqualifies or unbounded_selected' -q`: initial exit 1, three failures because the function did not exist; after implementation exit 0, three passed and 15 deselected in 0.12 seconds. Tests prevent sample-based approval, verify direction/role/lead taint and unbounded-time propagation.
- `.venv-v2/Scripts/python.exe -B -m scripts.stage0_followup --april-precheck`: exit 0, report BLOCKED. Retained sample hash matched recorded source provenance. Exactly 100,000 rows examined; 46 missing start-station fields and 17 missing end-station fields. Station remained `5276.04`; both directions and the seven daily origins April 15-21 at 04:00Z were unchanged.
- Uncertain required historical cells by origin: 5, 1, 1, 9, 2, 6, 6. Uncertain required target cells: 7, 0, 0, 0, 0, 0, 0. All have MISSING_STATION_ENDPOINT evidence. These are lower-bound rejection witnesses, not complete quality totals; zero witnesses do not establish eligible targets. All seven full trajectories fail, so the requested stop condition fired before opening/scanning the ZIP. No baseline prediction or metric was issued.
- Native Windows peak working set: 31,948,800 bytes. Processing runtime: 0.6407125 seconds. Evidence JSON: 6,111 bytes. Free disk at the final processing guard: 138,242,015,232 bytes. Runtime watchdog, peak-memory and projected-write reserve checks were active; limits 30 minutes, 2 GiB RSS, 2 GiB additional disk and 10 GiB reserve were respected.
- Durable parse reservation: 340,001 -> 440,001 / 500,000. The check-only 5,000,000-row ceiling was authorized but unnecessary; original active limit remains unchanged. No additional source downloads or source-byte reservations occurred. No further source processing followed the early stop.
- `.venv/Scripts/python.exe -B -m pytest tests/test_stage0_followup.py tests/test_stage0_audit.py -q`: exit 0, 29 passed in 1.53 seconds.
- `.venv/Scripts/python.exe -B -m pytest -q`: exit 0, 42 passed in 4.37 seconds.

Current decision: BLOCKED. `april_precheck.json` records exact affected leads and the stop reason; `april_precheck_report.md` records file changes and handoff. Full archive/partition completeness, complete-window positive baseline and actual full-scan resources remain NOT_VERIFIED. No downloads, training, PostgreSQL writes, dependency changes, staging, commit, push, merge or Stage 1. Stop for owner direction; do not choose new origins/stations or weaken quality rules automatically.

## Owner-approved target amendment: documentation only

Owner accepted Option B as `KNOWN_ID_RECORDED_ENDPOINTS_V1`. ADR-0007 records the explicit scientific target change, not a test workaround. Stage 0 remains BLOCKED pending separately authorized implementation and independent positive real-source complete-window baseline verification.

Documentation changes:

- Canonical master plan: C2 independent directional endpoint eligibility and identity evidence; C3 unchanged timestamp quarantine scoped to the explicit target; C4 ledger, source completeness and known-ID zero/NULL semantics; C5-C6 target-version lineage, origin/label safeguards and metric comparability; C7-C8 activity-proxy/imbalance limits and separate conservation-safe replay; C9 public pack/dashboard/model wording. Stage 0/2/3 sections distinguish pending implementation from historical strict-policy proof and specify future fixture requirements.
- Phase 2 register: reconciled BIKE-DG-02/03, T23/T26 and FR-003/005/006/007/008/009/010/011/012/013/014/015 with the new target, preserving all unrelated gates.
- ADR-0005 item 2 and ADR-0006 station-assignment paragraph explicitly identify the narrow ADR-0007 supersession. New ADR-0007 records rationale, limitations and scope. No competing roadmap or glossary was created.
- PROJECT_STATUS and HANDOFF: accepted target, implementation/ledger pending, prior 42-test and April rejection evidence explicitly historical, budgets unchanged, separate approval required for any code/source verification, and no Stage 1.

Affected downstream contracts: canonical endpoint eligibility and unassigned ledger; station-hour observation/quality states; features, labels and full forecast trajectories; model/run/comparison lineage, metrics and calibration interpretation; solver known-ID flow proxies; linked-trip simulator populations/conservation and evaluation firewall; public packs, dashboard captions and model limitations. Historical V1, source artifacts, machine verdict and prior April results are preserved, not relabelled as new-target evidence.

Only eight documentation files are in scope: the master plan, Phase 2 register, ADR-0005/0006/0007, PROJECT_STATUS, HANDOFF and this log. Validation uses document consistency assertions, Git whitespace checks and before/after file-hash comparison against an exact documentation allowlist. No tests, source rows, dependencies or runtime behavior are changed; the previous 42 passing tests are not asserted to prove the new target. Parsed reservation stays 440,001 / 500,000; no resource exception is activated. No staging, commit, push, merge or Stage 1.

Executed validation: `git diff --check` passed (only pre-existing CSV line-ending normalization warnings). Read-only Python assertions passed for target/version consistency, explicit supersession of the old blanket-taint clauses, ledger rate/zero/NULL rules, pending implementation, unchanged BLOCKED machine verdict and unchanged parse reservation. Before/after SHA-256 comparison confirmed exactly the eight allowed documentation files changed, including one new ADR; every tracked/nonignored non-document file, including probe/test code and evidence artifacts, was unchanged. Branch/HEAD remain `stage/0-admission` / `f8b86c7`; `git diff --cached --name-only` is empty. Tests were not rerun.

## Known-ID Stage 0 probe implementation: synthetic fixtures only

Owner authorized implementation of ADR-0007 in the existing probe and focused synthetic tests, with no real-source processing. Verified branch `stage/0-admission`, HEAD `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; preserved existing unstaged/untracked work and the empty index. No contract, resource ceiling, architecture or admission gate changed.

| Contract | Executable implementation / evidence |
|---|---|
| C2 / ADR-0007 independent endpoints | `quality_probe` counts a valid departure/arrival independently when its opposite ID or time is unavailable. Confirmed-invalid elapsed durations quarantine the linked record rather than manufacture a completed trip. |
| C4 time-appropriate IDs | Caller-supplied, bounded, non-overlapping station versions and evidence hashes; no ID inference from names/coordinates, no acceptance merely from a nonempty ID or cohort membership. Synthetic evidence is not authentic historical identity verification. |
| C4 unassigned ledger | Returned with every probe grid: manifest/member/row/direction provenance, raw identity/time, classification, overlapping reason codes and explicit unknown-time category. Counts/rates by direction and time/type use matching supplied-input denominators; empty denominator is unavailable. |
| C2 accounting | Duplicate provenance or nonempty ride IDs fail before a result is returned; upstream reconciliation is required. This is not a Stage 1 duplicate-resolution implementation. |
| C3 / ADR-0006 | Both ambiguous UTC buckets stay NULL; validity intervals cannot choose a fold. Known-ID unbounded time taints its supplied station/direction partition; unassigned endpoints retain time quarantine in the ledger without blanket target contamination. Normal spring skip and 23/25-hour grids remain correct. |
| C4 / C5 | Complete-source zero versus incomplete-source NULL, independent directional eligibility, all 24 UTC-week leads and future-label mutation invariance asserted numerically. |
| ADR-0007 replay separation | Only two independently valid timed endpoints can be a linked replay candidate; unknown IDs never become EXTERNAL. Candidate scope explicitly excludes actual replay conservation and origin-boundary admission. No simulator was run. |

The core probe now returns the grid and quality ledger together; callers cannot accidentally obtain a grid-only result that silently discards the ledger. The April rejection helper uses the shared new-target masks, never upgrades a partial sample to complete, and retains 48 required history/48 target cells per origin. Existing real-source runners require explicit station-validity evidence before source paths/imports are used. Their historical reports are not regenerated. No real-data CLI input mode was added.

Test-first evidence:

- `.venv/Scripts/python.exe -B -m pytest tests/test_stage0_followup.py -k known_id -q -p no:cacheprovider`: exit 1, 19 failed / 17 deselected against the old implementation (missing target API and missing early identity-evidence guards).
- Follow-up tests passed 36 cases after initial implementation. Additional tests exposed two missing guarantees: the result did not always retain ledger/target lineage, and invalid policy was accepted on empty input. Both were observed failing and then corrected. Reason-code assertions were also observed failing before being added to the ledger.
- `.venv/Scripts/python.exe -B -m pytest tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`: exit 0, **52 passed in 1.60 seconds**.
- `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`: exit 0, **65 passed in 4.05 seconds**, including unchanged V1 regressions.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`: exit 0, **52 passed in 1.90 seconds**.
- `git diff --check`: exit 0; only existing CSV line-ending normalization warnings. Protected V1-path and staged diffs are empty.

Files changed in this execution: `scripts/stage0_followup.py`, `tests/test_stage0_followup.py`, `docs/PROJECT_STATUS.md`, `docs/HANDOFF.md`, this log, and new source-independent `artifacts/v2/stage0/known_id_implementation_validation.json`. All prior source artifacts, budget files, historical verdicts, ADRs, canonical plan, V1 files, SQL, dependencies and CI remain preserved.

Stage 0 stays **BLOCKED** pending separately authorized positive complete-window real-source proof, source-partition coverage and authentic time-valid station evidence. The probe is deliberately in-memory for bounded slices; streaming quality-ledger and duplicate reconciliation must be arranged before any full-archive experiment. The 500,000 active row ceiling and 440,001 reservation are unchanged. No downloads, source-row parsing, model fitting, PostgreSQL writes, dependency changes, Git mutations or Stage 1 occurred. Stop here.

Final read-only scope verification: SHA-256 comparison of the pre-edit snapshot of 91 nonignored non-CSV/non-archive files identified only the six intended new/modified paths above, with no removed paths. Raw-data paths were excluded and never opened. Evidence JSON assertions confirmed unchanged parsed/source budget values, the preserved BLOCKED historical verdict, no Stage 1 authorization and the recorded 52/65/52 test results. The staged and protected V1 diffs remain empty; branch/HEAD are unchanged.

## Owner-approved targeted roadmap corrections and separate map review

Date: 2026-10-20. Scope: planning documentation only. Stages 0–8, V1, completed Stage 0 probe/tests/evidence, scientific definitions and resource limits remain preserved. No Stage 1 or Stage 7 implementation is authorized by this work.

Applied only to the canonical master plan:

- Stages 1–3 / P2: cache-invalidation regressions within existing stage tests. Changed time/parser/quality policies invalidate affected parsed artifacts; target definition and time-valid station mapping propagate through station-hour manifests and feature hashes. Unaffected raw/target-independent canonical caches may remain valid. No cache service, workflow or new stage is introduced.
- Stage 4A: XGBoost or LightGBM remains optional within the existing 1–2 fitted-candidate budget; neither becomes a required dependency.
- C7 / Stage 6: preserve native CP-SAT statuses; extract solution values only for OPTIMAL/FEASIBLE and independently verify constraints. Timeout is termination metadata, not a native status or inferred proof of an incumbent. Add future MODEL_INVALID/UNKNOWN/time-limit fixtures; no solver implementation was created or executed.
- Stage 5B: align with ADR-0005/C8's strict pre-origin linked-trip exclusion and evaluator-only arrival-exclusion numerator/denominator. Do not initialize pending historical trips or manufacture external inflows. Return exactly at O remains an explicit Stage 5 event-boundary decision, not silently resolved here.
- Stage 6 fixtures/review wording: verify the approved instantaneous stock/capacity/integer/arc/budget/conservation abstraction, not a truck/loading schedule or unapproved no-cycle constraint. Real operator feasibility is not claimed.

Pre-origin verification before editing: `.venv/Scripts/python.exe -B -m pytest tests/test_stage0_audit.py -k boundary_crossing -q -p no:cacheprovider` exited 0, one passed / ten deselected in 0.08 seconds. A separate in-memory, three-trip synthetic assertion using the existing `crosses_origin` predicate confirmed one excluded in-window arrival divided by two otherwise eligible in-window arrivals = 50%; an out-of-window return does not enter the denominator. A trip starting at O is not excluded by the strict predicate. No real-source rows, full simulator or new tests were run/created for this check.

The interactive-map addendum was reviewed separately, not applied to architecture/PRD contracts. Phase 2 reference pages 53/55, 57/60, 62 and 66–67 plus canonical C7/C9/Stage 7 already cover retrospective station maps, forecasts/intervals and recorded simulated transfers. An optional present-time GBFS view needs its own identity/freshness contract and owner approval; it is not a Stage 0 admission condition.

Minimal live-access evidence, observed 2026-10-20 at 11:38:32 UTC: followed the official System Data page's GBFS discovery link to the published Lyft 2.3 station feeds. Three bounded, read-only GETs (system_information, station_information, station_status; 12-second socket timeout, at most 2 MiB per response, no retries, memory only) returned HTTP 200 and Access-Control-Allow-Origin `*` when sent candidate static origin `https://kalal-08.github.io`. The response sizes were 312 / 801361 / 1081601 bytes; TTL was 60 seconds. This is a header-level CORS check, not verified JavaScript fetch from the eventual deployed origin.

Current information/status feeds each contained 2,519 unique string IDs with a complete within-snapshot join. Station short_name `5276.04` currently maps to GBFS station_id `1786698158713921798`; this present observation does not establish historical identity validity. Preserve both as strings, never floating-point numbers. Feed ages were approximately 33–37 seconds at request start, while 72 station last_reported ages exceeded a proposed five-minute freshness threshold, including implausibly old values. This is not proof of 72 outages; it proves that feed retrieval time alone cannot establish station freshness. Current GBFS system timezone is not provider confirmation of historical trip timestamp semantics.

Official source policies, GBFS 2.3 specification, OpenFreeMap terms/quick start, OSM tile policy, MapTiler pricing/key guidance and static-host limits were inspected. OpenFreeMap is a candidate no-key, advertised-free basemap with no service guarantee; MapTiler Free has quotas/attribution and needs an account/key. No tile fanout, account creation, paid service, feed archiving, proxy, deployment, polling loop or new dependency was used. Public live-display rights, actual deployed-origin browser CORS/CSP, full station mapping and map rendering remain release/P1 checks, not completed Stage 0 gates. Map/GBFS proposed amendments and ADR remain proposals only.

Files changed in this execution: `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md` and this log only. Documentation/scope checks and final Git state are recorded in the task report; future cache/solver/simulator/frontend tests are specifications, not newly passing implementation tests. Stage 0 remains BLOCKED pending its existing real-source complete-window baseline proof.

Executed final documentation checks passed: exactly nine numbered stage headings (0–8), stale pending-arrival/batch-execution/UNKNOWN-incumbent wording removed, optional boosting retained, native status wording and target/identity cache lineage present. `git diff --check` passed with only the existing CSV line-ending warnings. SHA-256 scope comparison against 92 pre-edit nonignored non-CSV/non-archive files identified only the two documentation paths above; the other 90 snapshot files were unchanged and none were removed. Stage 0 verdict/budget assertions passed, branch/HEAD remained `stage/0-admission` / `f8b86c7`, and the index stayed empty. No full regression run was needed for prose-only changes; the one executed existing boundary test is the only pytest result claimed for this task.

## Final Stage 0 revision and roadmap consistency review

Date: 2026-10-20. Authority: the owner's final Stage 0 revision prompt, followed by resume. Scope remained targeted documentation and evidence reconciliation; the broader instruction to handle interruptions did not override explicit prohibitions on source-row processing, downloads, training, budgets, database/dependency changes, Git mutations or later stages.

Preflight observed `stage/0-admission`, HEAD `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`, with an empty index and the existing dirty worktree. A read-only SHA-256 snapshot covered 79 nonignored documentation/code/test/SQL/CI/Stage 0 metadata files, excluding raw source, archive and sampled-row bodies. Memory lookup found no relevant Bike notes. No new worktree, clone, dependency install or competing plan was created.

Ruling: the explicit owner constraints override execution-skill defaults for commits, isolated worktrees and workflow scaffolding. Existing status/handoff plus this log carry the execution record. Only a final read-only reviewer is used; there is no repeated implementer/reviewer loop. PDF content was read with the preinstalled bundled pypdf runtime; its absence in the project V1 environment was not a reason to alter dependencies.

Inspected accepted ADR-0005/0006/0007, canonical C2–C9 and Stage 0/roadmap/frontend clauses, Phase 2 amendments, status/handoff, known-ID implementation evidence, the existing quality/baseline probe and relevant exact fixtures. No demonstrated contract-preserving implementation defect required a code change. The previously recorded 65 full-suite and 52/52 focused results were reused, not rerun or represented as fresh tests.

Document cross-check: located and hashed the 43-page Phase 1 research PDF, 89-page Phase 2 reference, 30-page implementation PDF and imported master Markdown in Downloads. Text and annotation references were scanned for design sources, followed by complete relevant page reads (Phase 1 9/20/42; Phase 2 54/55/66–69; implementation PDF 19–20), plus targeted source/architecture reference extraction. Exact hashes, source variants, limitations and superseded requirements are in `../artifacts/v2/stage0/revision_review.md`. No PDF, external website, feed, screenshot or raw trip sample was modified or newly downloaded. One full-page extraction command initially failed with Windows cp1252 `UnicodeEncodeError` on the rupee symbol; rerunning the same read-only command with process-local `-X utf8` succeeded. No persistent environment setting was changed.

Corrected documentation drift in the master header/scope, Phase 2 amendment register and ADR-0007 status: the probe is already implemented and synthetically verified, but production ingestion and positive complete-window proof are outstanding. Aligned Stage 0 goal/item 14 with the accepted ADR-0005 no-training source/baseline spike; no solver/export gate was removed from its actual later stage. Added PDF-origin cross-references to L1 without accepting proposed design/navigation/GBFS requirements. Current status/handoff point to the consolidated review; historical verdicts, source artifacts, hashes and budgets remain untouched.

The review records all 24 FR families against existing stages/test/evidence, the old-policy seven-origin rejection counts and the smallest metadata-first execution proposal. `seasonal_prediction` uses target bucket minus 168 hours: each origin needs 24 weekly-lag hourly cells per direction and 24 target labels per direction. The first April case has a 192-hour contiguous envelope; all seven predeclared origins fit 336 hours. This is not proof of actual coverage or the full future Stage 3 feature contract. Cached April member hashes/CRC do not establish arrival coverage across source partitions. Historical station validity, source-partition evidence, bounded streaming/deduplication preparation and fresh cumulative processing authorization remain prerequisite to the positive real-data proof. The proposed five-million-row ceiling was not activated.

Executed checks so far: `git diff --check` exited 0 with the two existing CSV LF/CRLF warnings; inline PowerShell assertions confirmed exactly nine numbered stages and removal of the three stale active implementation-status formulations. `Get-PSDrive C` observed 136,845,766,656 free bytes during this revision; this is not a full-data resource benchmark. Member-manifest metadata reconciliation observed four entries, 164,591,965 compressed member bytes and 753,543,600 uncompressed bytes; full row counts remain NOT_VERIFIED. Final scope/consistency verification and reviewer outcome are appended after completion, not assumed here.

Stage 0 remains **BLOCKED**; planning revision is for owner review, not final lock. Stage 1 remains unauthorized. This revision has issued no new predictions, forecast scores, calibration outputs, simulation metrics or deployment claims.

Final read-only reviewer result: no Critical/Important findings, one stale active Stage 0C paragraph. Ruling: reclassify that paragraph as an in-scope required documentation correction, not optional polish, because leaving an instruction to implement an already completed target could cause repeated work. Updated it to distinguish recorded 65/52/52 synthetic evidence from missing authentic complete-window proof, retaining the historical April/42-test caveat. No production-code change, regression fixture or second review loop was needed. The reviewer declined independent PDF/site/license verification, real-source coverage, test execution, full pre-existing-branch review and task-snapshot preservation proof; these are explicitly covered by the stated extraction limitations, reused evidence, BLOCKED gate and coordinator's separate scope comparison, not silently claimed as reviewed.

Final coordinator checks: SHA-256 comparison against the 79-file pre-edit scope identified only six modified documentation files plus new `artifacts/v2/stage0/revision_review.md`, with no removed paths. Inline PowerShell assertions passed for all 24 FR IDs, nine stages in order, all 17 frontend URLs, unchanged 500,000/440,001 parsed-row and 2,147,483,648/775,016,724 source-byte limits/reservations, preserved BLOCKED/no-Stage-1 verdict and provisional timezone flag, and recorded 52/65/52 fixture results. `git diff --check` exited 0 with the existing CSV LF/CRLF warnings. The index remains empty and branch/HEAD unchanged. No new test suite was run for these prose-only corrections. Final disposition: revision ready for owner review; Stage 0 BLOCKED; real-source verification requires separate approval.

## 2026-10-20 — Owner-approved source-snapshot amendment, documentation only

The owner reviewed the exact Stage 0 amendment and instructed that it be updated. Recorded ADR-0008 and reconciled canonical master Sections A/E/T, the Phase 2 change register, ADR-0005/0006/0007 supersession references, PROJECT_STATUS and HANDOFF. This explicitly reduces the evidence required only for CONDITIONAL_PASS: an authentic, fully examined source snapshot may support a separately labelled positive diagnostic without pretending that its raw IDs have verified historical validity or that all calendar-window activity is covered. Full PASS retains the original production-target complete-window proof. Production C2–C6 definitions, the nine stages, time/leakage/replay/rights safeguards and all active budgets are unchanged.

`SOURCE_SNAPSHOT_COMPLETE`, `CALENDAR_WINDOW_COMPLETE` and `SOURCE_SNAPSHOT_ONLY` are distinct documented claims, not implemented flags or observed new results. Snapshot zeros and labels cannot replace production NULLs/ineligible labels. Historical identity, contributing-source coverage and production eligibility remain required before affected Stage 3 forecasting/evaluation artifacts or Stage 4 modeling. Conditional admission also requires every other applicable Stage 0 requirement and owner decision; it is not automatic approval of ADR-0001..0004. Stage 1 always needs separate authorization.

The diagnostic has not been implemented or executed. Current production-target probe guards remain unchanged; never supply invented validity intervals or synthetic evidence to bypass them. The proposed later experiment keeps cached April, source-ID 5276.04, seven predeclared origins, both directions and all 24 leads. Its 5,000,000 cumulative parsed-row ceiling (4,559,999 additional rows), 2 GiB peak RSS, 2 GiB additional disk, 30-minute runtime and 10 GiB free-disk reserve remain an unapproved execution proposal, not active permission. The active parsed-row ceiling/reservation remains 500,000/440,001 and source-byte limit/reservation remains 2,147,483,648/775,016,724. No archive/source sample was opened, parsed, downloaded or retried; no training, database/dependency changes or Stage 1 occurred.

Validation executed: inline PowerShell assertions passed for Stages 0–8 in order, ADR-0008 scope and supersession references, BLOCKED/documentation-only status, relative ADR links, unchanged budgets and the historical BLOCKED/no-Stage-1 machine verdict. `git diff --check` exited 0 with only the existing two CSV LF/CRLF warnings. Branch remains `stage/0-admission`, HEAD `f8b86c7`, and the index is empty. No pytest was rerun for this documentation-only amendment; prior fixture/regression evidence is retained, not claimed as a new run. Historical verdict/source/budget artifacts remain untouched. Outcome: documentation amendment applied; Stage 0 BLOCKED; diagnostic implementation and execution require separate approval.

Task-scope SHA-256 comparison against 83 pre-edit files found eight modified documentation files and one new ADR, no removed files and 75 unchanged files. Source code, tests, SQL, CI and every snapshotted Stage 0 evidence/budget file were unchanged. Existing unrelated local work was preserved; nothing was staged or committed.

## 2026-10-20 — ADR-0008 implementation and single cached-April experiment

Owner authorization: the generated execution prompt was submitted with an instruction to proceed. This separately authorized minimal diagnostic implementation/tests and one cached-April experiment, not another stage or automatic retry. Branch/HEAD verified as `stage/0-admission` / `f8b86c7`; the dirty checkout was preserved. No applicable repository AGENTS.md was found; supplied global instructions governed. Implemented `scripts/stage0_snapshot.py` and `tests/test_stage0_snapshot.py` without changing the existing production probe, dependencies, V1 source/SQL/tests or CI. Reused timestamp conversion, physical UTC hours and seasonal baseline helpers. Private SQLite tables bound duplicate/quality storage; source records remain ignored, not public packs.

Test-first evidence: the initial behavior test failed because the diagnostic module did not exist. Focused synthetic cases then caught malformed-row accounting and disk-monitoring edge cases, fixed before real-source access. Before the real experiment, focused tests passed 74 cases and the full suite passed 87. The single real command was `.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot --execute-approved-cached-april`; exit code 1, run `snapshot-20261020T144651`. It verified the pinned 164,592,563-byte ZIP SHA-256, parsed 237,000 rows from the first member and stopped before EOF when Windows denied replacement of `snapshot_parse_exception.json`. No further archive attempt occurred.

Failure diagnosis: a synthetic test held the receipt open for reading and reproduced the same WinError 5. This demonstrates Windows reader/replacement incompatibility; the exact real reader process was not instrumented. The correction removes redundant per-batch receipt replacements: `parse_budget.json` is the sole live durable reservation authority and the receipt is updated only at closure. A locked authoritative budget still fails closed before further decoding; use stdout progress rather than holding live budget files open. The stopped receipt was reconciled upward from 677,001 to the authoritative 678,001, retaining 238,000 new reservations for 237,000 actual rows, including the unused final 1,000. The general ceiling remains 500,000; the 5,000,000 check exception is CLOSED_NO_RETRY. Remaining 4,321,999 rows are not another grant.

The interrupted source path yielded zero verified member EOFs and zero eligible origins. Each fixed April 15–21 origin has 48 incomplete history cells and 48 incomplete labels; no real predictions were issued. These are source-incomplete exclusions, not new missing-ID station-data rejections. All production counts remain NULL/ineligible. The initial all-null mutation comparison was annotated as `NOT_VERIFIED_NO_ELIGIBLE_ORIGIN`, retaining its original true null-path result separately. The failed runner's code hash was not captured before execution; the corrected runner now pins its code before any future attempt. Neither annotation reparses source rows or upgrades evidence.

Observed resources: 70.6166 seconds, peak RSS 68,804,608 bytes including processing children, peak scratch/output 33,955,701 bytes and minimum free disk 136,786,157,568 bytes. No hard ceiling was breached. This is prefix evidence, not full-member/backfill throughput. A read-only aggregate reconciliation of the retained private ledger confirmed 237,000 unique rides, no observed duplicate/conflict/malformed/missing-ride-ID rows in that prefix, 158 unassigned endpoints (121 departure, 37 arrival) and 2,341 direction/hour/type/category groups. Directional quality denominators are 237,000, not monthly totals; no station-bias bound is implied. Ledger and detail outputs remain under ignored `data/v2/stage0/snapshot-20261020T144651/`.

Final corrected-code checks, all synthetic/offline:

- `.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`: exit 0, **77 passed in 4.55s**.
- `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`: exit 0, **90 passed in 8.62s**.

The 25 new snapshot cases cover independent endpoints, ledger/count reconciliation, out-of-scope raw IDs versus historical validity, zero/NULL, member completeness/hash/interruption, duplicate conflicts, malformed records, DST/nonexistent/unbounded times, invalid duration, full both-direction 24-lead numeric baselines, non-vacuous future mutation, budget/resource stops, Windows receipt locking and complete/incomplete synthetic end-to-end runners. Original production validity guards still pass. Corrected code was not retried on real source.

Evidence: `snapshot_validation.json`, `snapshot_verification.json`, `snapshot_parse_exception.json`, updated BLOCKED `stage0_verdict.json` and preserved `stage0_verdict-before-snapshot.json`. Current status/handoff and ADR-0008 record the closed check-specific authorization. Historical April/November source artifacts remain untouched. No downloads, training, PostgreSQL writes, dependency changes, staging, commits, pushes, merges or Stage 1 occurred. A separately identified retry needs owner approval and new receipt/report paths; propose charging the prior 70.62 seconds within the same total 30-minute source-processing envelope, not an automatic extension. Full PASS still requires historical identity, contributing-source coverage and production baseline proof; unresolved ADR-0001..0004 approval entries are not silently accepted.

Final scope/evidence checks passed: comparison against 84 pre-edit files found 15 changed/new paths, 75 unchanged and no removals; existing source/scripts/tests/SQL/CI, source-byte budget and historical April/November evidence were unchanged. The archived prior verdict preserves all original JSON values. JSON parsing, row/receipt reconciliation, closed exception, all seven rejected-origin masks, runner/test/failed-report/private-ledger/budget hashes, Stages 0–8 and BLOCKED/no-Stage-1 assertions passed. `git diff --check` exited 0 with CSV/budget line-ending warnings only. Private ledger/details are ignored; index empty, branch `stage/0-admission`, HEAD `f8b86c7`. Full changed-path list is in `snapshot_validation.json`. No real source worker or pending evidence write remains.

## 2026-10-20 — Final Stage 0 verification and single corrected retry

Owner submitted the generated final-verification prompt. Branch/HEAD matched
`stage/0-admission` / `f8b86c7`; 107 existing nonignored files were inventoried
before edits. Root AGENTS.md was read. One corrected retry, bounded official
metadata review and necessary Stage 0 evidence updates were authorized; no
downloads, training, PostgreSQL writes, dependencies, Git mutations or Stage 1.

Test-first retry case failed on the missing argparse option, then passed after
the minimal entry-point patch. The retry preserves original evidence, refuses
another invocation and carries forward runtime/disk/row charges. Commands:

- `.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py -k explicit_retry -q -p no:cacheprovider --tb=short`
  — expected RED: one failed, argparse exit 2; 25 deselected.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`
  — exit 0, 78 passed in 3.79 seconds.
- `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`
  — exit 0, 91 passed in 7.30 seconds.
- `.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot --execute-approved-cached-april-retry`
  — exit 1, run `snapshot_retry-20261020T154203`, exactly one attempt this task.

The source command verified the pinned ZIP and first member EOF/hash/CRC, parsed
1,226,093 unique rows, then Windows denied replacement of authoritative
`parse_budget.json`. The precise external locking/denial cause was not identified.
The scanner failed closed before another batch. No further source attempt or
post-failure code fix was made. First receipt-fix behavior did not establish that
authoritative-ledger replacement is reliable on this machine.

The runtime report remains unmodified with 1,905,001 durable reservations. Preserve
the failed 1,906,001 candidate under `snapshot_retry_failed_reservation_candidate.json`
with identical bytes/hash, charging its extra 1,000 at closure without decoding
or refunds. Budget/closed receipt now agree on 1,906,001; general limit 500,000
unchanged. Remaining 3,093,999 under the closed exception grants no permission.

Observed retry runtime 458.4323 seconds; combined with predecessor 529.0489 seconds.
Peak aggregate RSS 75,612,160 bytes; conservative cumulative disk bound 177,235,458
bytes; minimum free disk 135,786,799,104 bytes. No source-run ceiling breach.
These are interrupted-path observations, not completed April/backfill throughput.

All seven fixed origins have 24 history and 24 target exclusions per direction
because the snapshot is incomplete. Read-only aggregate verification confirmed
1,226,093 rides, zero duplicate records, 1,125 unassigned endpoint records
(536 departure/589 arrival) and matching directional time-ledger totals. All
672 grid counts and production counts remain NULL; all 336 potential diagnostic
pairs are withheld. Production evaluation was NOT_RUN, not a production 0/336
score. Future mutation remains NOT_VERIFIED_NO_ELIGIBLE_ORIGIN. No raw source
row was reprocessed for these aggregate-only checks.

`final_metadata_review.md` records a bounded official-source review: historical
station validity and archive partition/cross-month coverage remain NOT_VERIFIED.
Current GBFS, old inspections and aggregate monthly station counts are insufficient
under the unchanged contracts. ADR-0001–0004 acceptance is not inferred from
experiment authorization. Approved later-stage gates remain later gates.

A separate read-only reviewer found no Critical/Important issue in the scoped
retry delta; review did not judge real-source success or unrelated existing work.
Current `stage0_verdict.json` is BLOCKED; old verdict preserved as
`stage0_verdict-before-final-verification.json`. Full/conditional admission both
lack positive complete-snapshot proof; full PASS additionally lacks production
identity/coverage/baseline evidence. Stage 1 admission is not satisfied and execution
authorization is NOT_GRANTED. See `final_verification_review.md` and
`final_verification_validation.json` for exact outcomes, remaining approvals and
final scope checks. No further experiment is authorized.

Final validation passed: all Stage 0 JSON parses; budget, closed receipt and
preserved failed candidate agree on 1,906,001; runtime report retains its original
1,905,001. All origin masks and resource bounds reconcile, tested/runtime code
hashes match and Stages 0–8 remain intact. Scope comparison: 13 modified, seven
created, 94 unchanged, zero removed against 107 pre-edit files. Original source
reports and first private ledger remain byte-identical; prior verdict backup
preserves all JSON values. `git diff --check` passed with existing line-ending
warnings only. Private outputs are ignored, index empty, branch/HEAD unchanged,
zero Python workers and no unresolved pending writes. No additional source run.

## 2026-10-20 — Synthetic-only durable budget-writer correction

Owner delegated routine implementation and submitted the remaining-fixes prompt.
Its explicit no-source-processing/no-budget-change boundaries remain in force;
no repeated routine approval was requested. Preflight recorded 114 nonignored
files, branch `stage/0-admission`, HEAD `f8b86c7` and an empty index. All existing
changes and original failed reports were preserved.

`scripts/stage0_snapshot.py` now creates pending candidates exclusively,
flushes/fsyncs, checks expected authoritative state, and retries only the same
Windows-denied replacement with bounded two-second backoff. It rejects invalid
count/batch state, preserves failed candidates and detects uncertain successful
replacement without double charging. Expected-state checks prevent cooperating
stale writers overwriting newer debt; this is not a new concurrent-storage system.
No source row is decoded until its reservation succeeds.

The first five targeted regressions failed against old code and passed after
the patch. Further fixtures exposed malformed integer state, zero-batch charging
and watchdog error handling. A read-only reviewer found one Important issue:
emergency report I/O could stall the watchdog. A new subprocess test reproduced
that timeout, then the fix bounded the best-effort evidence thread join to 50 ms
before unconditional exit 124. The reviewer did not perform another post-fix
review; the implementer ran the final regression suites.

Final commands and observed results:

- `.venv-v2/Scripts/python.exe -B -m pytest tests/test_stage0_snapshot.py tests/test_stage0_followup.py tests/test_stage0_audit.py -q -p no:cacheprovider --tb=short`
  — exit 0, **94 passed in 8.14 seconds**.
- `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --tb=short`
  — exit 0, **107 passed in 12.00 seconds**.

Sixteen new parameterized cases include actual Windows reader releases at
0.05/0.15/0.35 seconds, identical-candidate retries, persistent denial, stale
writers, pending preservation, uncertain commit, disk-full, malformed counters,
zero batches and denied/stalled emergency writes. All fixtures use temporary
synthetic files. Syncing improves persistence but is not a verified power-loss
guarantee for rename metadata. The exact external real-run denial cause is unknown.

Cumulative reservations remain **1,906,001**, general ceiling **500,000**, closed
exception **5,000,000**. No data rows/downloads, training, PostgreSQL writes,
dependencies, security changes, Git mutations or Stage 1. Metadata was reused,
not re-researched. The last real result remains one verified member, incomplete
source and no eligible origin; it was not rerun or relabelled as fixed admission.

`budget_writer_fix_review.md` explains why another full restart is not established
feasible within 3,093,999 remaining rows and 1,270.95 processing seconds. Its one
proposed fresh scan requires a recorded 6,000,000 cumulative-row/40-minute
amendment, with a 30-minute cap on the new run and unchanged memory/disk/free-space
bounds. These values are inactive proposals, not changed limits or guarantees.
The partial ledger is not assumed resumable. Full/conditional gates and outstanding
station/partition/decision evidence remain unchanged. Stage 0 is BLOCKED.

Latest evidence: `budget_writer_fix_review.md`, `budget_writer_fix_validation.json`
and current verdict/status/handoff. Existing source reports retain their original
code hashes and outcomes. Final scope checks are recorded in the new validation
artifact; no earlier source artifact is rewritten by this correction.

Final scope validation passed: eight existing files modified, two created,
106 unchanged and zero removed against 114 pre-edit files. Actual row/source
budgets, original source reports, V1 paths, original Stage 0 helpers, requirements
and CI are unchanged. Current runner/test hashes, JSON/gate checks and whitespace
checks are recorded in `budget_writer_fix_validation.json`. Index empty;
branch/HEAD unchanged, no Python worker or unresolved pending write. UTC date
2026-10-20; final local verification date 2026-10-21 Asia/Kolkata.

## 2026-10-21 — ADR-0009 final bounded checks, closed BLOCKED

Audit regressions: full-suite pytest initially failed the final-run fixture on
the in-process RSS cap. Fixture resource isolation preserves actual guards.
Two failed-preflight receipt-activation tests first failed, then passed after
moving resource preflight ahead of attempt activation. Focused/full suites passed
98/111. The explicit second-and-last final-retry fixture then failed on its absent
CLI option, followed by 99 focused passes (9.37s) and 112 full-suite passes (13.42s).
Commands and phases are retained in admission_final_validation.json.

Same-directory disposable writer preflight and pip check passed; no authoritative
debt was reset. ADR-0009 architectural acceptance and cumulative 8,000,000-row/
3,600-second exception are reconciled into the master/Phase 2/status/handoff.
General row limit remains 500,000. All prior source failures remain preserved.

Source commands: `.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot
--execute-approved-stage0-final`, then the separately named
`--execute-approved-stage0-final-retry` after owner response "check now" and fresh
1.176 GiB RAM preflight. Sessions 54311/57236 are terminal; both resource-stop
records identify available-RAM reserve. Best observed completion is two of four
CSV members at 965,093 rows each. No complete snapshot or positive baseline exists.
No third source attempt is authorized. Source download bytes and PostgreSQL writes
remain zero; no model, package, security, Git or Stage 1 change occurred.

Both interrupted RUNNING headers, private databases/journals and resource stops
are retained. Terminal closure reports and receipts reconcile **4,067,001**
reserved rows without refund. Exact interrupted parsed counts and complete
endpoint/duplicate reconciliation remain NOT_VERIFIED. Accounted processing is
**1,392.5372144s**, including conservative shutdown/reconciliation charges; source
output peaks sum to 432,893,891 bytes plus 1 MiB closure allowance. Worker RSS
stayed below 128 MiB; host free RAM fell to 41,586,688 then 16,031,744 bytes.

Independent derived-only verification confirms 672 NULL snapshot/production cells,
seven excluded origins, each with 24 history/24 target exclusions per direction,
and zero eligible pairs out of 336. No CSV rows were reread for this check.
Historical identity/calendar evidence remains unverified; provisional timezone,
production guards, rights and later-stage gates are unchanged. Verdict **BLOCKED**;
stable memory and new explicit experiment scope are needed before further parsing.

Post-source validation repeated focused/full commands: **99 passed in 8.59s**,
**112 passed in 11.37s**. A fresh read-only reviewer found no Critical/Important
issue and one Minor historical-wording drift; deferred in the execution ledger.
Reviewer did not inspect source bytes, recover private SQL or rerun tests.
Main-thread closure checks confirmed all four receipts closed, unchanged general
limit, 24 candidate months/four manifest members, empty index, ignored private
paths and no Python worker/pending file. `git diff --check` passed. Active verdict
and handoff remain BLOCKED with zero remaining authorized attempts.

## 2026-10-21 — separately authorized memory recovery, CONDITIONAL_PASS

The owner closed WinZip, read-only checks confirmed its background tool absent
and over 13 GiB RAM available, then requested "resume the goal then" after the
explicit one-additional-scan request. ADR-0009 records the narrow new authority;
the two earlier closures remain historical. Row/time/RSS/disk ceilings unchanged.

The memory-recovery opt-in fixture first failed (1 failed, 3 passed), then the
minimal CLI branch passed 100 focused tests in 8.44s and 113 full-suite in 11.31s.
Same-directory disposable writer preflight passed; no authoritative debt reset.
Command: `.venv-v2/Scripts/python.exe -B -m scripts.stage0_snapshot
--execute-approved-stage0-memory-recovery`. Session 79656 completed with exit 0.

`snapshot_memory_recovery_verification.json` reports PASS_SOURCE_SNAPSHOT_ONLY:
all four pinned member EOF/hash/bytes/CRC checks, rows 965093/965093/965093/965092,
total 3,860,371 unique rides and zero exact/conflicting duplicates, malformed rows
or missing ride IDs. Both direction ledgers reconcile. Unassigned endpoints are
1,939 departures and 10,498 arrivals; IDs remain raw snapshot IDs, not independently
historically valid entities. The manifest/schema/April inventory now record full
counts without promoting other months or calendar-window completeness.

All seven fixed origins are eligible with all 24 leads and both directions: 336 pairs,
zero rejected origins. Independent read-only SQLite, manifests, code/detail hashes,
hand-derived UTC-week arithmetic and 336 actual future-label mutations passed.
All 672 production counts stay NULL. Source CSV rows reparsed for independent
verification: 0; the post-check took 1.0963282 seconds, conservatively charged 2 seconds.

Debt: 7,931,001/8,000,000 rows; the general limit remains 500,000. New reservations
of 3,864,000 include 3,629 unused rows, not refunded. Accounted cumulative processing
is 2,354.014568 seconds, below 3,600 seconds. Current worker runtime is 959.477353
seconds; peak RSS is 75,059,200 bytes, minimum available RAM is 14,158,327,808 bytes
and minimum free disk is 139,342,815,232 bytes. The cumulative source-output peak
bound is 875,727,190 bytes, plus a 1 MiB final metadata allowance.
No new downloads, production training, PostgreSQL/dependency/security changes,
Git mutations, public raw-data release or Stage 1 work.

Post-source commands repeated the focused/full suites: 100 passed in 8.43 seconds
and 113 passed in 10.53 seconds. Source-report SHA-256:
1f4daa8d24def8ebabcd1d78ae455249ba24c9246f0e541dca005834cda66e10;
private trajectory/grid SHA-256
d2ee8fa3d2756794ae1031a6a8d93ab2446d2d3d07e64610ae9304d39f6e16b9.

Current verdict: CONDITIONAL_PASS under existing ADR-0008, not full production PASS.
Historical station identity, contributing-archive/calendar coverage and a positive
production-target baseline remain before affected Stage 3/4 admission. Exhaustive
history/cohort, full-backfill engine/resources, actual Linux/CI and release rights,
accounts and tiles retain their approved later gates. Stage 1 is conditionally
technically ready for separate owner approval, but is NOT_AUTHORIZED/NOT_STARTED.
The successful source receipt is CLOSED_NO_RETRY; stop before the next stage.

Final read-only review found no Critical, Important or actionable Minor finding.
The reviewer independently checked code/report hashes, receipts, accounting and
conditional-gate consistency, but did not repeat source processing, SQL or tests.
Main-thread independent source reconciliation and the fresh regressions above
cover those executed checks; historical identity/calendar/production conditions
remain unverified rather than being waived. Final metadata checks confirmed five
closed receipts, unchanged limits, aligned April counts, no worker or pending file,
an empty Git index, ignored private evidence and unchanged V1 protected paths.
`git diff --check` passed; existing LF-to-CRLF notices are not content failures.

## 2026-10-21 — Stage 1 implementation, failed initial batch and local cache audit

The owner explicitly submitted the audited Stage 1 kickoff for implementation
and one bounded cached-April batch. Branch/HEAD remain stage/0-admission/f8b86c7.
Stage 0 stays CONDITIONAL_PASS. New contracts, safe ZIP/CSV streaming, SQLite
duplicate reconciliation, canonical/quality Parquet, immutable manifests and
local source-audit/ingest/verify-ingest interfaces are implemented. No dependency,
database, network, Git or later-stage mutation was performed.

Pre-change fingerprints covered 129 tracked/nonignored files; important shared
documents were backed up in ignored local storage. The fresh static reviewer
identified UTC session truncation, insufficient exact output verification and
direct-verifier authentication gaps. Focused RED-to-GREEN tests covered their
fixes before source execution. The reviewer did not run source or tests.

Executed authentic command (once):

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.cli ingest --config configs/v2/sources.json --months 2026-04 --report artifacts/v2/ingest/initial_ingest.json
```

Session 37977 exited 1 after 1,319.224617 wall seconds. The final exact-provenance
join hit DuckDB's internal 1 GB temporary spill cap before manifest publication.
Durable accounting is FAILED_NO_RETRY: 3,864,000 reserved rows and
1,320.6988183999201 charged seconds. Last printed checkpoint: 3,800,000 rows and
three member EOFs. The final-loop completion is a code-path inference, not a
saved four-member Stage 1 receipt. No accepted manifest or cache verification
exists. All failed candidate/accounting files remain preserved. See
`artifacts/v2/ingest/initial_failure.json` and `execution.md`.

The unbounded join was reproduced with 40,000 synthetic records under 16 MB
memory/1 MB spill. Bounded exact ordinal checks pass the same cap and still detect
injected corruption. The CLI now handles DuckDB resource errors explicitly.
These corrected versions have not verified the authentic candidate. Their hashes
are distinguished from the backed-up executed source; no resource limit changed.

Final executed regression commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short
.venv/Scripts/python.exe -B -m pytest --ignore=tests/v2 -q -p no:cacheprovider --tb=short
.venv-v2/Scripts/python.exe -B -m pytest --ignore=tests/test_load_trips.py -q -p no:cacheprovider --tb=short
```

Results respectively: 51 passed/19.12s, 113 passed/11.42s, 160 passed/29.02s.
Union: 164 distinct tests. Bare full-suite collection fails for missing dotenv
in V2 and missing DuckDB in V1; no dependencies were installed or tests silently
skipped. No actual Linux/CI execution was performed.

The owner subsequently requested cache-first source auditing. A separate bounded
local-byte/header audit, not another ingestion, verified original April–June ZIPs
and 15 compatible member headers. April's pinned ZIP hash reuses its accepted
Stage 0 member receipt; May/June CRC/SHA/EOF checks are fresh. No trip rows were
parsed, extracted or downloaded. The first stdout was truncated; one repeat
retained the full receipt. Total measured audit time: 11.1540182s. SHA/member
evidence and the exact executed Python are in local_cache_audit.json.

The new source_inventory.json lists exactly 24 unique months, October 2024 through
September 2026: three full originals cached, 21 full archives required. Original
HTTP receipts/checksums/remote byte identity and May/June logical row quality are
NOT_VERIFIED; complete archive bytes do not establish calendar or station-history
completeness. No V1-derived station-hour/model outputs are treated as ground truth.
Stage 0 inventory/receipts remain historical and unchanged.

Verdict: Stage 1 initial batch BLOCKED, full Stage 1 incomplete. Preserve the
failed namespace; separately authorize verification-only candidate recovery,
without source-row reparse or accounting reset. No second source attempt, other
month or Stage 2 has started. Current evidence is under artifacts/v2/ingest/.

## 2026-10-21 — Owner-approved April verification-only recovery

The owner approved exactly one recovery, one zero-reparse cache-reuse check and
then a stop. No source-row reparse, download, budget reset, extra month, Stage 2
or Git action is authorized. The original failed receipt remains pinned at
2856448c1893e41cb4406a664c2e66150a1eec4bd556fd463929e2de0865b431.
The new isolated namespace is data/v2/stage1/april_recovery_1.

The recovery module reuses the existing archive, canonicalization, UTC, bounded
verification, resource and publication interfaces without changing their scientific
contracts. Its fingerprint index comes from the accepted Stage 0 raw-ride ledger,
not V1-derived station-hours/models. It verifies original code provenance, exact
member/ordinal populations and raw fingerprints, every typed canonical transform,
exact candidate/quality values, hashes and preserved original inputs. No candidate
row is rebuilt. A separate current verifier hash is retained alongside the original
snapshot/parser identity; the failed snapshot is never silently rekeyed.

RED: eight recovery/CLI cases initially failed for the missing recovery interface;
the first six were run before implementation and publication/cache cases were
added as the interface was completed. A corrupt-accounting edge case exposed a
KeyError and was corrected to a fail-closed ValueError. GREEN before source:
60 focused tests passed in 28.84s; 113 prior tests in 12.26s; 169 V2-env tests with
the four V1-loader exclusions in 41.85s. Union: 173 distinct cases. The metadata-only
recipe check reproduced the original snapshot hash; no ZIP/Parquet/SQLite records
were read in that preflight. Existing dependency and Linux/CI limitations remain.

Started once, session 92349:

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.cli recover-ingest --execute-approved-april-recovery --report artifacts/v2/ingest/recovery_result.json
```

The guard carries 1,320.6988183999201 failed-run seconds plus the 60-second audit
reservation into the original 3,600-second cumulative ceiling; reserved CSV rows
remain 3,864,000. All original RSS/disk/free-space/reserve limits remain unchanged.
Publication and cache success require terminal evidence, not this running entry.

Terminal addendum: independent static review found two Important gaps: COMPLETE
before the required cache check under abrupt termination, and no acceptance-time
pin for the full reference ledger. A Minor exact-FALSE replay gap was also found.
The controller stopped session 92349 fail-closed (exit 1, no remaining process)
before publication/cache. The last saved stdout checkpoint is 3,800,000 retained
transformations; no final Stage 1 reconciliation count is claimed. Original and
interrupted receipts remain unchanged. recovery_closure.json records terminal
liveness and conservative debt: 633 recovery seconds; 2,013.6988183999201 total
under 3,600, with 3,864,000 CSV reservations unchanged and zero additional CSV parses.

The executed code is backed up separately from subsequent synthetic corrections.
Missing reference pins now refuse recovery; candidate/cache state remains
provisional until checking finishes; NULL replay flags fail exact-FALSE validation.
All three regressions were observed RED. Final tests/v2 run: 63 passed in 34.54s.
Bare V2 pytest failed collection for tests/test_load_trips.py: missing dotenv,
an unchanged dependency limitation. There was no authentic retry or second review.

Historical ledger pins found in snapshot_validation.json and
final_verification_validation.json refer to older, different failed directories,
not the accepted full ledger. A new current hash is not historical proof. Final
verdict: BLOCKED; no artifact accepted, no cache hit, no further month or download.
See recovery_review.md, recovery_result.json, recovery_validation.json and the
current status/handoff. The original Stage 0 evidence and V1 remain preserved.

## Fresh cached-April verification — completed 2026-10-21

The owner separately approved one original ZIP stream, at most 3,864,000 new
reservations and 7,728,000 cumulative Stage 1 reservations. No other resource
ceiling changed. Prior failed/interrupted receipts and recovery_closure.json
were checked by SHA-256 and carried forward: 3,864,000 prior rows and
2,013.6988183999201 prior seconds. Closed Stage 0 counters were not touched.

- Baseline `tests/v2`: 63 passed in 31.10s. New verifier tests first failed for
  the missing module, then passed. The row-progress accounting enhancement exposed
  a shared-list CAS bug synthetically; deep-copying the durable snapshot corrected
  it before any authentic execution. Final focused tests: 10 passed in 13.93s.
- Independent static pre-run review found no Critical/Important issue. Its later
  bookkeeping-only follow-up did not finish because of reviewer usage limits;
  local review and focused tests covered that final adjustment.
- `.venv-v2/Scripts/python.exe -B -m src.v2.data.source_verify --execute-approved-april-stream`:
  session 53618, exit 0, FRESH_SOURCE_INITIAL_BATCH_PASS. Original recipe provenance
  authenticated; pinned source SHA and all four member CRC/SHA/bytes/EOF passed.
  Counts: 965,093 + 965,093 + 965,093 + 965,092 = 3,860,371 source rows.
- Fresh typed comparison authenticated every staging field and provenance value.
  Independent duplicate classification and all output/quality values reconciled.
  Canonical rides 3,860,371; exact/conflicting duplicates, missing ride IDs and
  quarantines zero. Endpoint ledger 7,720,742; missing start IDs 1,939 and end IDs
  10,498 remain explicitly recorded. Other station IDs are historically unverified.
- One private candidate cache check passed with zero additional CSV rows. Only then
  was manifest `ce1429ddac38c9506e580fa8b0adbf464623d2ed7432518e59cc6ef55f5d5cb5`
  published and authenticated by COMPLETE accounting. Final metadata-only check
  confirmed the manifest anchor and byte-identical prior receipts.
- Additional reservations 3,864,000; cumulative 7,728,000/7,728,000, no refunds.
  Attempt runtime 863.5460578999482 seconds; cumulative 2,877.2418560999213/3,600.
  Peak process-tree RSS 1,951,174,656 bytes, aggregate Stage 1 disk 3,123,204,864
  bytes, minimum free disk 129,840,607,232 bytes and minimum available RAM
  10,332,790,784 bytes stayed within unchanged hard bounds.
- Final `.venv-v2/Scripts/python.exe -B -m pytest tests/v2 -q -p no:cacheprovider --tb=short`:
  73 passed in 43.87s. `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short`:
  113 passed in 10.77s. Bare V1-environment full collection failed for missing
  DuckDB; no dependency was changed. Split total 186 distinct tests, not a claim
  that one environment passed the entire suite.
- `git diff --check`: passed, existing LF/CRLF warnings only. Branch and HEAD stayed
  stage/0-admission/f8b86c7141642e7b3f51451bd76b1e5b291ab07b; no staging/commit/push.

Verdict: Stage 1 IN_PROGRESS — INITIAL BATCH PASS; Stage 0 CONDITIONAL_PASS
unchanged. Historical station validity, calendar-window completeness and positive
production-target proof remain unverified. No full Stage 1 PASS, new month,
download, training, PG write or next stage. Stop after the bounded handoff.
See fresh_verification_authorization.json, fresh_verification_execution.md,
fresh_verification_result.json and fresh_verification_validation.json.

## Cached May–June sequence — terminal BLOCKED, 2026-10-21

- Owner authorized one bounded cached May attempt followed by June after May
  passes, with combined limits and automatic scoped fixes. No download occurred.
  Executable pins and April debt links are in may_june_authorization.json.
- `.venv-v2/Scripts/python.exe -B -m src.v2.data.cached_batches --execute-approved-may-june`:
  session 31766, exit 1. May parsed to finalization, then the global logical hash
  sort exhausted the unchanged 1 GB DuckDB spill cap. No accepted May manifest
  or cache proof; June namespace absent. Failed receipts remain unchanged.
- Parquet metadata only: May source rows 4,694,878; collection occurrences
  8,555,249; quality rows 17,110,498; quarantine 58; canonical partitions April
  3,860,342 and May 4,694,366. Independent source/output and duplicate/endpoint
  reconciliation did not complete, so these counts do not establish admission.
- May reserved 4,699,000 rows; cumulative 12,427,000. Failed controller clock
  2,747.9408685999224 new seconds; closure adds conservative 60-second metadata/
  preservation debt without rewriting receipts. May has 801,000 rows and
  792.0591314000776 seconds remaining. Failed peak resources were not durably
  recorded. No refunds, resets, source retries or contract changes occurred.
- Scoped fixes: bounded logical hashing; original source-checkpoint hashes saved
  before finalization; absent-anchor recovery refusal; independent source-derived
  duplicate classification; 1 GiB RAM launch reserve; future exception resource
  reporting. The rejected verification-only recovery was never executed. May's
  missing original provenance anchor cannot be replaced by current hashes or
  byte-only ZIP verification. A full fresh comparison exceeds remaining rows.
- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_cached_batches.py -q -p no:cacheprovider --tb=short`:
  10 passed in 25.53s. Full V2 directory: 83 passed in 73.94s.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short`:
  113 passed in 11.12s. Split total 196 distinct cases; not one-environment full
  PASS. Prior missing-dotenv collection failure preserved; no dependency change.
- Independent static review confirmed the corrected fail-closed decision and no
  remaining Critical/Important issue in those corrections; no real rows reviewed.
- Bounded preservation command (session 28709, exit 0) completed in 29.3375871s:
  all 14 original accepted/failed/grant pins matched, 169 preexisting files checked,
  no file deleted, no source worker or June namespace. Present disk and metadata
  observations are recorded separately from unknown failed-attempt peaks.
- `git diff --check`: passed, existing line-ending warnings only. Branch/HEAD
  remain stage/0-admission/f8b86c7141642e7b3f51451bd76b1e5b291ab07b; index empty.

Verdict: April initial batch PASS, May BLOCKED, June NOT_STARTED, Stage 1
IN_PROGRESS (not full PASS), Stage 0 CONDITIONAL_PASS unchanged. The exact next
processing-budget decision is proposed in next_stage1_batch_proposal.md. No
additional source processing, other month, Stage 2, Git or PostgreSQL write.


## 2026-11-01: Citi Bike V2 Stage 2 Research Scope Execution and Acceptance

- Owner explicitly approved the full-stage numeric grant and ADR-0011 predeclared training policy in data/v2/stage2/full_stage_20261031_v1/authorization.json (SHA-256 7ff8e5a19ccbcbe358b4373e67beea5970a3852fb737c108b5dbff8e2a4d2af2).
- Executed two-pass native aggregation with FullStageMeter bounded resource accounting:
  - Phase 1 (Proof reuse): Authenticated 24 collection manifests from October 2024 through September 2026 (root SHA-256 44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc).
  - Phase 2 (Training pass): Scanned 16 training months (October 2024-January 2026, 58,758,852 physical source occurrences). Generated monthly counts/masks, aggregated combined_counts.parquet and combined_masks.parquet, and froze the top 100 qualifying cohort stations (each with >=95% eligible hours and >=1,000 qualifying endpoints in both directions) into training_cohort.json (cohort hash: 1034ae4d3d0f17e1483408cce634c904f9597cabd8849984794a1428f63a9f73).
  - Phase 3 (Full-scope pass): Scanned full 24-month collection (92,085,994 physical occurrences). Generated dense 17,520-hour UTC panel for the 100 cohort stations (3,504,000 station-hour-direction rows). Enforced uncertainty masks, NULL target counts on masked hours, and zero-count safeguards. Executed bounded identity scan sweep across 24 manifests (48,000 probes, 48 selects).
  - Phase 4 (Publication): Published immutable research artifact under data/v2/stage2/full_stage_20261031_v1/accepted_research_v1/: manifest.json (SHA-256 4fd47679b74cccfa22a2e93ad4caa7f73366cfa01aed2e44ebad0e3d38a5056a), station_hours.parquet (3,504,000 rows, 17 columns), quality_summary.json, and pinned quality_ledger.json.
  - Phase 5 (Cache verification): Verified publication through read_station_hours(...), matching exact expected 3,504,000 rows.
  - Phase 6 (Validation): Produced stage2_validation.json (SHA-256 bcfbe623a0f6cc1479e071e347b194d0433f879a580a3c1f2733ca91e03e23ff). Updated budget.json status to PASS_RESEARCH_SCOPE.
- Measurements:
  - Source reads: 155,539,724 (approved ceiling: 165,000,000)
  - Endpoint projections: 311,079,448 (approved ceiling: 330,000,000)
  - Identity probes: 48,000 (approved ceiling: 100,000,000)
  - Identity selects: 48 (approved ceiling: 500,000)
  - Peak RSS: 1,469,636,608 bytes (~1.37 GiB, approved ceiling: 2 GiB)
  - Peak additional disk: 237,247,551 bytes (~226 MiB, approved ceiling: 16 GiB)
  - Minimum available RAM: 5,006,360,576 bytes (>5 GiB, minimum allowed: 512 MiB)
  - Total cumulative runtime: 2,093 seconds (~35 min, approved ceiling: 28,800s)
- Tests:
  - Full Stage 2 research & unit test suite: 56 passed in 9.47s (pytest tests/v2/test_research_scope.py tests/v2/test_native_benchmark.py tests/v2/test_station_hour_artifacts.py tests/v2/test_full_stage_execution.py tests/v2/test_station_hour.py tests/v2/test_cohort_temporal.py tests/v2/test_dst.py).
- Verdict: PASS_RESEARCH_SCOPE. Stage 2 complete. No downloads, no PostgreSQL writes, no Git mutations, no Stage 3 work started.


## 2026-11-01: V3 authentic acceptance, recovery and approved retirement

## Current acceptance — 2026-11-01: PASS_RESEARCH_SCOPE (V3)

Stage 2 is complete for ADR-0011's `SOURCE_SNAPSHOT_RECORDED_IDS_V1` research
contract. Stage 0 remains CONDITIONAL_PASS and accepted Stage 1 is preserved.
Stage 3 has not started and requires separate authorization.

The V3 accepted manifest is `data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json`
(SHA-256 `f0e5a684e4276b64ad705f5eaaa78fd584a95356273ac03e2747e82d01553648`).
Its authentic admission and post-cleanup reader receipts support all five research
gates: 24 source months, 92,085,994 physical source occurrences, 100 frozen
training-selected raw IDs and 3,504,000 station-hour-direction rows. Independent
panel comparison found zero differences. The cohort hash is
`b690012a60efc552cc8bb94e8de6d72da9689a1faec73899d951a1eb41146c6d`.
See `artifacts/v2/stage2/stage2_v3_closure.json` for current metrics and receipts.

The separate cleanup retired 5,296 dependency-cleared Parquet files, freeing
3,743,002,208 bytes (3.49 GiB). All 107 protected pins and the source budget remained
unchanged. V1, raw/Stage 1 objects, accepted V3 files, accounting, code snapshots,
compact historical evidence and imported legacy helpers remain. Historical v1/v2
bulk is retired and cannot be reproduced in full from its retained files; its
reported PASS claims remain withdrawn. The normal V3 reader returned all
3,504,000 rows after cleanup with zero source reparse. Final focused regression:
82 passed in 38.76 seconds; earlier overlapping runs are not added to that total.

This verifies snapshot-recorded ID activity, not historical physical-station
validity, calendar-total demand, observed inventory or provider-confirmed timezone.
Original unsupported counts remain NULL. Timestamp semantics remain
OWNER_APPROVED_PROVISIONAL. No downloads, dependency or database changes, Git
mutations, training or Stage 3 execution occurred. Both execution grants are
closed; remaining headroom does not authorize another run.

### Exact authentic disposition reconciliation

| Direction | Outcome | Occurrences |
|---|---|---:|
| arrivals | CONFLICTING_RIDE_ID | 58 |
| arrivals | COUNTED | 18,554,281 |
| arrivals | EXACT_DUPLICATE | 483 |
| arrivals | MISSING_STATION_ID | 271,926 |
| arrivals | OUT_OF_COHORT | 73,250,897 |
| arrivals | TEMPORAL_UNCERTAINTY | 8,349 |
| departures | CONFLICTING_RIDE_ID | 58 |
| departures | COUNTED | 18,704,501 |
| departures | EXACT_DUPLICATE | 483 |
| departures | MISSING_STATION_ID | 48,717 |
| departures | OUTSIDE_WINDOW | 512 |
| departures | OUT_OF_COHORT | 73,324,069 |
| departures | TEMPORAL_UNCERTAINTY | 7,654 |

Each direction reconciles to 92,085,994 source occurrences. Out-of-cohort and
unknown-ID endpoints remain distinct. Eligible panel cells: 1,751,648 departures
and 1,751,642 arrivals; the remaining 352/358 cells retain uncertainty NULLs.
All 3,504,000 original physical/calendar target cells remain NULL.

### Resources, recovery and evidence scope

Source grant charged elapsed: 11419.044s of 28,800s (including recovery/failed time). Source reservations 161,326,954; endpoint projections 322,653,908; derived operators 4,378,189,125; identity examination 92,085,994; point probes 11,776; SELECTs 70.

The final resumed native invocation took 732.429s; candidate/default cache checks took 0.719/0.722s; independent authentic research admission took 17.179s. These are final-invocation costs, not a cold full-history runtime. Recorded processing peak RSS is 1,246,748,672 bytes and peak new work disk is 8,238,460,752 bytes. The earliest failed-attempt RSS peak is unrecorded; do not infer it from later peaks.

Recovery preserved two failed October projections, a failed spilled cohort summary, an interrupted June label projection, a control-update pending receipt and every original charge. Standard UNPIVOT, bounded summary joins, native census, metadata-continuous authenticated proofs and frozen-cohort checkpoints avoided repeating completed work. Additional source reservations above the nominal repair: 10,482,108; none refunded. Known historical v1/v2 reservations remain 318,441,533; uncertain historical processing debt remains separate.

Retirement deletion: 187.690s; post-cleanup normal reader: 87.767s. Cleanup elapsed at the postcheck: 660.308s plus 60s reserved preparation, within 1,800s. Measured retained V3 work at that checkpoint: 4,977,174,698 bytes. Bulk authentication plus source hashing: 14,907,961,620 bytes; an additional conservative 64-MiB control-hashing debt reservation is recorded separately, keeping cumulative reservations below 16 GiB. Source budget SHA stayed unchanged.

Validation commands:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_stage2_versioned_repair.py tests/v2/test_station_hour.py tests/v2/test_cohort_temporal.py tests/v2/test_station_hour_artifacts.py tests/v2/test_dst.py tests/v2/test_research_reader.py tests/v2/test_research_scope.py tests/v2/test_research_pilot_controls.py tests/v2/test_full_stage_execution.py tests/v2/test_stage2_repair.py tests/v2/test_pilot_census.py -q -p no:cacheprovider --tb=short --junitxml=data/v2/stage2/full_stage_20261101_v3/final_closure_results.xml
powershell -NoProfile -File scripts/stage2_cleanup.ps1 -Plan data/v2/stage2/full_stage_20261101_v3/cleanup_plan.json -ExpectedPlanSha256 2d7b6a82163ae99a882d086e2f71377c9e0d0598b3f41a1fe900f340a32dc3c2 -DryRun
.venv-v2/Scripts/python.exe -B data/v2/stage2/full_stage_20261101_v3/post_cleanup_validate.py
```

Results: 82 focused tests passed in 38.76s; the dry run admitted exactly 5,296
paths and a protected-target fixture was refused before deletion. Post-cleanup
validation returned all 3,504,000 rows with 103 authenticated cache hits, zero
source reparse and 107 unchanged protected pins. No full repository suite or
source scan was repeated for retirement. All code was retained because its
active/test/recovery dependency closure did not justify removal.


## 2026-11-02: Stage 3 implementation and synthetic handoff

## Current Stage 3 checkpoint — 2026-11-02

Stage 3 is IN_PROGRESS: implementation and synthetic verification passed, but
no authentic pilot or full-stage run has started. Stage 2 remains
PASS_RESEARCH_SCOPE, with its accepted V3 and closed accounting preserved.

Implemented the audited kickoff and eight corrections in `src/v2/forecasting/`:
origin-safe native features, fixed chronological roles and mature-label queries,
four independently eligible UTC baselines, pooled metrics, quality-reason
propagation, bounded manifest readers, separate Stage 3 accounting, scoped input
caches and immutable publication/recovery. A consumer reader does not reopen the
producer's grant. Code/runtime versions and executed source snapshots bind outputs.

Fresh validation: 38 focused V2 checks passed; 6 V1 feature/metric regressions
passed separately in the original environment. Tests are synthetic only.
No real panel decoding/hashing, downloads, cleanup, database/dependency changes,
Git mutations, fitting/calibration or Stage 4 work occurred.

Next decision: approve `artifacts/v2/stage3/authentic_pilot_proposal.md`, its
`proposed_contract.json` and `proposed_pilot_limits.json` together. These remain
PROPOSED, not active grants. Fixed pilot: ID 4395.07, both directions, 48 hourly
origin timestamps (96 directional rows), 24 leads each. Proposed ceilings:
1,800s, 2-GiB aggregate RSS, 2-GiB new disk, 6-GiB authentication, 3.6-million
physical source-row reservations, 16-MiB source-file reservations, 96 origin rows,
2,304 lead rows, 200,000 derived-work reservations, 10-GiB free disk and 1-GiB/
512-MiB launch/runtime available RAM. DuckDB: 512,000,000-byte memory and 1-GiB spill.

The proposed lag/rolling choices and exact train/validation/calibration/test dates
need that consolidated approval. They do not alter the accepted frozen cohort.
Pilot PASS is not full Stage 3 PASS; later expansion and the canonical two-origin
human review remain required. Goal remains active at this authorization boundary.

See `artifacts/v2/stage3/stage3_verdict.json` for status and
`docs/superpowers/plans/2026-11-02-stage3-origin-baselines.md` for the revised prompt.
Earlier stage checkpoint statements below are historical; their evidence remains.

Validation used production functions with small native/Parquet fixtures. Exact
reference assertions cover h1/h24, origin lags/rolling means, UTC-day/week sources,
future mutation, missing/masked versus zero, independent directions, 23/25-hour
calendar days, withheld holdout labels, label maturity, matched/native metrics,
positive trajectory eligibility, durable accounting, cache invalidation and abrupt
process exits. The fresh review found one manifest/acceptance crash window; the
new regression failed before the fix and passed afterward. Live/foreign locks
remain fail-closed; original failed accounting is not reset.

Commands:
```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_forecast_origin.py tests/v2/test_label_maturity.py tests/v2/test_folds.py tests/v2/test_baselines.py tests/v2/test_stage3_trajectories.py tests/v2/test_stage3_artifacts.py tests/v2/test_station_hour_artifacts.py tests/v2/test_dst.py -q -p no:cacheprovider --tb=short --junitxml=data/v2/stage3/implementation_20261102/final_synthetic_results.xml
.venv/Scripts/python.exe -B -m pytest tests/test_features.py tests/test_evaluate.py -q -p no:cacheprovider --tb=short --junitxml=data/v2/stage3/implementation_20261102/v1_regression_results.xml
```

These are scoped regression results, not a new full repository-suite claim.
The source metadata/configuration was inspected to pin the pilot; no real target
rows were decoded or authenticated. Source costs remain proposed and unmeasured.

Final affected-path validation after row-level target/availability metadata: 12 passed in 17.37s. These overlap the 38 distinct focused checks and are not summed. All 365 preexisting non-secret Git-visible files remain; only the four expected existing handoff/plan/log documents changed. Accepted Stage 2 budget SHA matches its closed receipt. `git diff --check` passed with existing line-ending warnings; branch/HEAD unchanged and index empty.


## Latest authentic Stage 3 pilot — 2026-11-02

The owner approved the consolidated policy and numeric pilot limits. One fixed
pilot completed with PASS_PILOT_ONLY: 96 directional origin-feature rows and
2,304 leads. A zero-source-reparse cache check passed. Charged reservations:
3,504,000 physical input rows; 12,942,422 source-file bytes; 61,416 derived rows;
728,161 authenticated bytes (including control/output files). Prior valid byte
proofs were reused with continuity checks, not described as fresh source hashing.
The scoped projection contains 478 rows; actual physical decoder visits were
not separately instrumented. Stage 2 accounting remains closed/read-only.

See artifacts/v2/stage3/pilot_report.json and the private pilot_validation.json.
Two fixed origin examples await human review in
`data/v2/stage3/pilot_20261102_v1/two_origin_review.json` (full trajectories remain
in the accepted pilot Parquet). Full Stage 3 is IN_PROGRESS, not PASS.
No further data scope is authorized. The next expansion proposal is separate;
no Stage 4, downloads, training, database/dependency/Git changes or cleanup.

Production invocation: Stage3Guard plus execute_partition; normal read_result validated both outputs, then the same accepted partition was reused. Process exit 0; exact publication verification passed. No synthetic tests were repeated for the unchanged production code.


## Latest all-ID Stage 3 expansion — 2026-11-02

The separately approved all-100-ID, one-day expansion completed:
PASS_BOUNDED_EXPANSION_ONLY. It produced 4,800 features and 115,200 leads,
with exact publication and zero-source-reparse cache checks. Runtime 34.23s;
peak aggregate RSS 538,574,848 bytes; peak new disk 7,111,420 bytes.
Charged source rows 3,504,000; derived reservations 3,300,000; authenticated bytes
7,007,051. Pilot and Stage 2 artifacts/accounting remain preserved.

Full Stage 3 remains IN_PROGRESS. The measured full-stage proposal is
`artifacts/v2/stage3/full_stage_execution_proposal.md`; it is NOT AUTHORIZED.
It recommends daily-width partitions, a separately approved 8-hour/8-GiB grant
and shared accounting/controller tests before authentic launch. No automatic
full-stage expansion. The two-origin owner review remains pending.

Executed approved execute_partition with fresh expansion authorization and separate accounting, then normal read_result on both outputs and authenticated cache reuse. Process exited 0. No code/test changes were needed; unchanged synthetic tests were not repeated.


## Full-stage clarification — 2026-11-02

Proposal and machine-readable limits/contract updated with the five review points.
No Stage 1/2 rework is indicated. Pilot overlap was intentional; cache reuse added
zero source rows. Full Stage 3 remains unfinished, with no full-stage numeric
authorization recorded and owner review still pending. Do not claim completion.

This clarification used existing receipts, contracts and code; no tests, authentic scans or benchmarks were repeated.

## 2026-12-06 - Rebalancing Batch 2/3 and owner pause

Six focused worst-order tests passed with five toy solves. Three frozen July development plans/replays completed with independent recurrence, population, conservation and accepted-reader proofs; zero source scans or identity queries. None passes the unchanged station-wise pickup/return no-worsening gate. Full outcomes, counters, retained failures and exact blocker are recorded in the resolution report (`../artifacts/v2/stage7/rebalancing_resolution_report.md`). No expansion or Page 3/4 work started. Owner stopped further work; goal paused, not complete.


## 2026-12-05 - Rebalancing resolution Batch 1 diagnostic

Seven focused zero-native tests passed through `python -B -m scripts.stage7_stock_frontier`. One accepted stock-10 planning payload authenticated in one read. Production and independent recurrence agreed on 735 stock states and 1,470 complete trajectories; current primary lower bound equals NO_MOVE at 10,157. No native solves, source/graph reads, identity queries or replay. See diagnostic results (`../artifacts/v2/stage7/rebalancing_resolution_report.md`) and versioned private accounting/closure. This is forecast-only diagnostic evidence, not service improvement or Stage 7 PASS.



## Stage 3 full research-scope acceptance - 2026-11-02

577 members authenticated and checked for schedule, unique leads, target boundaries
and feature cutoffs. Exact per-member projection receipts are preserved. The
pooled baseline comparison has 194 matched common-population groups and zero
denominator mismatches. Focused tests: 15 passed; collection reader test: 1 passed.
The owner accepted the two-origin review. The accepted reader passed before and
after exact-path cleanup of the owned 247,199-byte reader trial. Full evidence,
resource accounting and limitations: `artifacts/v2/stage3/full_stage_report.json`.
No Stage 4 or Git mutation was performed.


## Stage 4 consumer foundation - 2026-11-02

Implemented separate consumer grants, durable physical-read reservations and
accepted-member authentication outside the frozen Stage 3 package. RED checks
observed missing implementation, missing read accounting and missing member
refusal; the final focused run passed 8 tests in 13.08 seconds. Synthetic producer
bytes/counters remained unchanged. Existing Stage 3 code hashes match its executed
revision. No authentic Stage 4 rows, fitting, downloads or Git mutations.
Next policies and numeric pilot proposal: artifacts/v2/stage4/next_pilot_proposal.md.


Stage 4 synthetic continuation: model-contract, calibration, consumer and collection
checks passed together (21 tests, 14.11 seconds). Origin-frozen history and mature
training labels are enforced; unavailable finite-sample ranks remain insufficient.
No authentic reads/fits or holdout access. Publication/comparison/recovery integration
and the proposed authentic numeric grant remain pending.


Stage 4 publication/comparison foundation: 30 focused tests passed in 18.73 seconds
and one end-to-end synthetic integration test passed in 4.20 seconds. Abrupt-exit
checkpoint recovery and separate-grant bundle reading are verified on fixtures.
Artifact acceptance is not scientific Stage 4 acceptance. The authentic pilot
runner, exact Grant A approval and real-data evidence remain pending.


Stage 4 monitor correction: regression tests exposed a stopped watchdog on
subsequent reads and unintended stopping of a caller-owned watchdog. Consumer
monitor restart/ownership is now corrected. The combined affected synthetic suite
passed 33 tests in 24.84 seconds. No authentic processing occurred. Numeric Grant A
and proposed scientific choices still require explicit owner approval.


## Stage 4 Grant A completed - 2026-11-02

Current verdict: IN_PROGRESS_RESOURCE_PILOT_PASS, not full Stage 4 PASS. Owner-approved
Grant A consumed exactly 240,000 source rows, fitted two models on 40,000 samples
and produced 115,200 available predictions. Exact metric reconciliation and
zero-source-reparse/zero-refit cache verification passed. Stage 3 code/accounting
are unchanged. The duplicate recent_average join defect was fixed through a linked
revision using retained authenticated input; the initial failure and all charges
remain. A standalone verifier omission is also recorded. No calibration/test access,
cleanup or Git mutation occurred. Grant A is now closed. Earlier unapproved-pilot
statements below are historical. The next proposal is
`artifacts/v2/stage4/remaining_stage_proposal.md`; it requires explicit approval.
Full evidence: `artifacts/v2/stage4/pilot_report.json`.


Remaining Stage 4 proposal amended after review: per-direction validation
selection, fold-specific label maturity, explicit read accounting, unproven
four-hour ceiling, and proposed practical calibration support gates. Proposed
recovery caps are now 10 fits, 2,000,000 training samples and 33,448,320 prediction
cells; other proposed caps are unchanged. None of these limits is authorized.
Synthetic workload/holdout primitives passed 18 affected checks in 1.24 seconds.
Full controller integration remains pending; Grant A stays closed and unchanged.
No authentic expansion, test/calibration access, cleanup or Git mutation occurred.


Stage 4 calibration support preparation: explicitly supplied pair/origin/day/ID
thresholds now gate finite interval use independently of mathematical rank
availability. Affected synthetic checks passed (19 tests, 4.57 seconds). Proposed
production thresholds remain unapproved and no authentic calibration/test labels
were accessed. Full-stage integration and numeric/scientific approval are pending.


## Stage 4 full grant approved conditionally - 2026-11-02

Owner approved the amended policies and full-stage limits. The new grant is
`data/v2/stage4/full_stage_20261102_v1/authorization.json`. Its four-hour clock
starts at authorization creation and includes remaining integration/tests and
all later execution/recovery/cleanup. Authentic expansion has NOT launched;
synthetic full-controller/holdout integration and preflight remain required.
Grant A stays closed. Earlier pending-approval entries below are historical.

## Stage 4 live-state correction - 2026-11-04

Direct process inspection found no PID 31476 or Python worker. Last checkpoint:
138/577 development partitions. Termination reason NOT_VERIFIED. The original
wall-clock authorization has expired. No restart, source reads, cleanup or
counter resets performed. Stage 4 BLOCKED_RUNTIME_AUTHORITY; a versioned runtime
recovery grant and authenticated checkpoint review are required. Preserve all
prior evidence. See artifacts/v2/stage4/recovery_observation_20261104.json.
Earlier worker-live statements are historical.


## Stage 4 resource-stop diagnosis - 2026-11-04

The durable resource_stop.json identifies the stop: additional disk ceiling.
Peak owned disk was 12,868,880,383 bytes against 12 GiB; peak RSS 964,763,648
bytes. samples.duckdb occupies 12,859,224,064 bytes plus a 9,044,354-byte WAL.
The last progress marker remains 138/577; part_0138 has an unfinished intent.
Repeated persistent sample-table replacement is a suspected growth mechanism,
not yet independently profiled. No database opened, repaired, deleted or copied.
Recovery requires both disk-stop resolution and a new versioned runtime grant;
no source reread or counter reset is authorized. Earlier unknown-cause wording
is superseded by this recorded stop evidence. Full Stage 4 remains incomplete.


## Stage 4 recovery replay running - 2026-11-04

Recovery uses the linked grant in `data/v2/stage4/recovery_20261104_v1/`.
The resource-monitor file race was fixed; interrupted part_0025 evidence and
locks were retained under interrupted_* filenames. Prior charges remain.
Current observed replay progress: 47/138 committed members.
Worker PID 34136 (launcher 31668), session 55886. Exact comparison is pending;
Stage 4 is IN_PROGRESS_RECOVERY_REPLAY, not PASS. Earlier blocked entries
are historical. No Git mutations or Stage 5 work.


## Exact Stage 4 sample recovery verified - 2026-11-04

recovery_20261104_v1/recovery_verified.json records PASS_EXACT_MIGRATION.
The 138 committed-prefix members were replayed under the linked recovery
grant and their full sample tables and checkpoint markers compared exactly
against the preserved original DuckDB/WAL. The compact replay database is
now continuing remaining development, with no second sample copy.
Worker session 55886 remains active. Stage 4 is IN_PROGRESS_FULL_AUTHENTIC;
validation, calibration, frozen test, scientific acceptance and cleanup remain.
Original and failed-attempt accounting remain retained.


## Current Stage 4 checkpoint - 2026-11-05

The recovery worker exited at its approved runtime ceiling. All 577 development partitions, rolling validation, and frozen selection and final predictors were recorded. The pending failure receipt data/v2/stage4/recovery_20261104_v1/failed_full_1793832171907423300.json.pending records the ceiling and counters; preserve it. Calibration, frozen test, scientific acceptance and post-acceptance cleanup remain incomplete. The recovery grant expired; verify checkpoint compatibility and obtain a separate numeric authorization before authentic processing. Earlier live-worker entries below are historical.


## Stage 4 linked holdout continuation - 2026-11-05

Owner-approved continuation recorded separately from the expired recovery grant; inherited counters and failure evidence are preserved. Frozen modeling snapshots match current modeling code hashes. Focused checks: test_stage4_integration.py: 1 passed (15.18 s); test_stage4_full_stage.py, test_stage4_holdout.py and test_stage4_recovery_grant.py: 10 passed (29.98 s); test_stage4_holdout_continuation.py: 5 passed (3.28 s). New authority tests cover unchanged physical/source limits, inherited charges, anchor tampering, expired authority and excess runtime refusal. Authentic holdout execution is ongoing; these tests do not establish Stage 4 scientific acceptance.

## Stage 4 acceptance preparation - 2026-11-05

Added bounded exact projection checks and pooled metrics by direction/lead, source ID, frozen training-volume band, UTC month and meteorological season. Intervals report their own label/prediction support, separately from the common all-baselines population. The accepted logical reader attaches authenticated model/data/collection/cohort/feature hashes to each row without duplicating prediction files. A pinned scientific acceptance receipt gates that reader. New synthetic full-controller-to-acceptance integration passed (1 test, 50.71 seconds); projection/reader/comparability checks passed (8 tests, 6.75 seconds). Original worker code is unchanged. Versioned code/test evidence is in continuation_20261105_v1/acceptance_preparation_v1.json. Authentic acceptance remains pending completion of calibration and frozen test.

Stage 4 acceptance revision v3: nine focused acceptance tests passed in 49.62 seconds, including synthetic full controller, repeat accepted-cache reuse, exact projections, immutable reports, and a separately authorized consumer. Fixed mutable receipt-counter aliasing discovered by the recovery test. Durable report intent preserves the original report snapshot; accepted receipts remain versioned. Frozen code and test evidence: continuation_20261105_v1/acceptance_preparation_v3.json. No authentic acceptance executed and no active worker modules changed.

Stage 4 evening boundary: process inspection confirmed PID 8472 absent; session 6961 returned exit code 1. A stale monitor-host generation is observed, but no causal worker traceback is available. Metadata confirms 61 calibration and 69 test materialization/export descriptors; no next-partition source intent. Current counters equal the last completed progress receipt. The 28,800-second continuation grant has expired. No worker restart, authentic scan or new test was run after this boundary. Proposed recovery: 14,400 seconds only, with unchanged physical and cumulative limits. Evidence and proposal are under artifacts/v2/stage4/.

Stage 4 linked completion approved and launched: 14,400 seconds, zero extra authentication/processing allowance. Eight focused continuation tests passed in 2.96 seconds. New linked-parent validation and unique dead-lock retirement preserve prior evidence; source/fit counters were unchanged at preflight. Hidden worker PID 13516 has durable stdout/stderr and worker_state.json, independent of the observation tool host. Frozen execution revision and launcher hashes are recorded before launch. Authentic acceptance and cleanup remain pending.

## Stage 4 final closure - 2026-11-06

PASS_RESEARCH_SCOPE supported by the accepted bundle, exact 92-partition projection audit, 48 calibration support/rank groups, eight mature fits, matched metrics and normal-reader/cache evidence. Post-cleanup review checked 215 protected paths and read 1,024 accepted rows with zero source reparse. No deletion qualified; explicit old DB/WAL proof anchors remain. Completion grant source/prediction deltas equal exactly 23 remaining partitions; no fit was repeated. Current verdict/status/handoff now agree. Detailed counts, limits, metrics, tests, limitations and file changes: artifacts/v2/stage4/completion_report.md; immutable local closure: continuation_20261105_v2/execution_closure.json. No Stage 5 or Git mutations.

## Current Stage 5 Batch 1 completion - 2026-11-06

Stage 5 is IN_PROGRESS. Batch 1 synthetic implementation is complete: 37 focused tests passed; two immutable toy replay traces passed independent conservation/capacity validation and accepted-cache checks. The 24-month compatibility audit used JSON metadata and file sizes only; all months matched the examined contracts. Trip-level correctness, current payload integrity and all-month replay remain NOT_VERIFIED by that audit. Authentic trip rows/bytes and identity queries are zero. Owner trace review is pending. Batch 2, Batch 3 and Stage 6 have not started. Stage 4 remains PASS_RESEARCH_SCOPE.

Read artifacts/v2/stage5/batch1_report.md, batch1_closure.json, stage5_verdict.json and metadata_compatibility.json; review artifacts/v2/simulations/two_trace_review.md. The approved amended kickoff is preserved in data/v2/stage5/batch1_synthetic_v1/approved_kickoff.txt. Runtime/failure accounting and accepted toy manifests remain local and retained. No cleanup or Git mutations occurred. Earlier sections describing Stage 5 as NOT_STARTED are historical and superseded by this entry.

Focused verification: 37 passed in 7.79 seconds; final fresh read-only code review found no important gaps. Exact commands, charges and resource telemetry are in batch1_closure.json. No authentic scans or broader suite reruns.

Stage 5 owner review, 2026-11-06: owner accepted both synthetic traces. Acceptance receipt binds the reviewed document hash. Batch 2 remains NOT_STARTED; no authentic execution authority was added. Historical Batch 1 closure remains unchanged. Documentation consistency checked; no tests or source scans rerun.

## Current Stage 5 Batch 2 completion - 2026-11-06

Stage 5 remains IN_PROGRESS. Batch 2 is PASS_RESEARCH_SCOPE: one February source scan reconciled 1,219,444 rows, 1,045 scoped records, 1,043 eligible trips and 1,055 offered events. Independent replay validation found zero conservation/capacity violations; immutable event-cache and normal accepted-cache reuse passed with zero source reparse. Both owner trace reviews remain accepted. The authentication-only guard recovery preserved completed proofs, the incomplete hash charge, original grant clock and all prior accounting. No source re-extraction occurred.

Read artifacts/v2/stage5/batch2_report.md, batch2_closure.json and next_batch3_proposal.md. The local accepted cache is under data/v2/stage5/batch2_february_v1/event_cache/. The 24-month audit is metadata-only; authentic replay scope is February source only, with provisional timezone and unverified physical identity/calendar totals. Batch 3 and Stage 6 have NOT_STARTED. No cleanup or Git mutations occurred. Earlier active-worker and pending-Batch 2 sections below are historical.

Validation: exact source/disposition and event reconciliation, pinned lookups, independent conservation/capacity, output hash authentication and zero-source-reparse accepted cache. New focused test evidence: 13 passed; guard regression run: 8 passed. Existing Batch 1 37-test evidence reused.

## Current Stage 5 completion - 2026-11-06

Stage 5 is PASS_RESEARCH_SCOPE for the approved February-source recorded-ID synthetic-inventory demonstrator. All three batches are complete: one source extraction, accepted reusable cache, 12 predeclared capacity/stock/tie cases (11 new cached replays), exact exclusions and independent conservation/capacity checks. Both owner-reviewed traces are accepted. Normal accepted-reader checks passed before and after exact-path cleanup of generated synthetic test scratch. Sources, caches, accepted results, failed charges, authorizations, executed revisions and active code remain preserved.

Accepted interface: data/v2/stage5/accepted_research_v1/manifest.json. Read artifacts/v2/stage5/completion_report.md, completion_receipt.json, stage5_verdict.json, cleanup_report.json and stage6_readiness.md. The all-month audit remains metadata-only; replay covers only February source. Physical identity/calendar totals/provider timezone remain unverified; inventory/capacity/outcomes are synthetic. Stage 6 is NOT_STARTED and needs separate execution scope/budget. Earlier Stage 5 IN_PROGRESS/worker/pending entries below are historical. No Git mutations occurred.

New tests: five passed in 1.79s. Cached run: 8.595s. Cleanup: 1412 files, 1,630,225.0 bytes. No passing source scans/tests repeated.

## Current Stage 6 Batch 1 completion - 2026-11-06

Stage6 is IN_PROGRESS; Batch1 is PASS_SYNTHETIC_ONLY. Exact C7 optimization, deterministic heuristic, independent transfer/slack proof, frozen-plan/cache/dead-writer recovery and matched Stage5 replay are implemented. Selected forecast-member/planning-column access and explicit source-month scopes are compatibility-tested. Final focused run:49 passed in16.83s. Native solver works on tiny synthetic fixtures. Authentic trip/forecast/cache rows and identity queries remain zero.

Read artifacts/v2/stage6/batch1_report.md, batch1_closure.json, stage6_verdict.json, policy_decision_receipt.json, stage7_analytical_contract.md and next_pilot_proposal.md. Geometry/cost/weight route plus the exact July grant require one consolidated approval. Coordinate bounds do not establish paired positions. Batch2/3 and Stage7 have NOT_STARTED. Stage5 remains PASS_RESEARCH_SCOPE; immutable artifacts and earlier charges are preserved. No Git mutations or cleanup occurred. Earlier Stage6 NOT_STARTED statements below are historical.

Exact commands, native status evidence, failed attempts and resource reservations are in batch1_closure.json/local accounting. No authentic scans or broader passing suites repeated.

## Current Stage6 Batch2 forecast recovery boundary - 2026-11-06

The approved July worker stopped before plans, trip extraction or identity work. The accepted prediction_status/schema mapping defect is corrected; seven reader regressions pass. The failed read reserved115,200 forecast rows; only4,800 of the original120,000 remain. One corrected read of the same one-row-group file needs a linked110,400-row increase to230,400 total. No other limit increase is requested; original continuous clock remains in force. No automatic retry was launched. Read artifacts/v2/stage6/forecast_reader_recovery.json and forecast_reader_recovery_proposal.md. Prior code, failures and all reservations are retained. Batch3 and Stage7 remain unstarted; earlier running/pending entries below are historical.


## Current Stage6 Batch2 approved row recovery - 2026-11-06

Owner approved110,400 additional forecast rows (230,400 cumulative), preserving failed115,200 reservations and every other limit/original clock. The corrected selected forecast read passed; all three RouteA plans are frozen with source_rows_at_freeze=0. The July worker is continuing identity/source authentication and the single authorized extraction/evaluation pipeline. Read artifacts/v2/stage6/batch2_activation_receipt.json and local budget/worker receipts for current state. No expansion or Stage7 is authorized. Earlier awaiting-row/failed-worker notes below are historical; the original failure remains retained.


## Current Stage6 Batch2 July completion - 2026-11-06

Stage6 remains IN_PROGRESS; Batch2 is PASS_RESEARCH_SCOPE for one July15 case. One scan reconciled4,993,137 source rows,2378 scoped records,2372 eligible trips and2400 offered events. All3 frozen policies passed independent transfer/event conservation and capacity checks, with zero source reparse/refit/replay on accepted-cache verification. RouteA optimized5 moves; rental rejections stayed100 and full-dock returns fell112 to107. Those are synthetic outcomes, not measured operational benefit.

ID5788.13 had zero offered events and no paired display coordinate in this source/window; it remained in the frozen synthetic graph and received the5 optimized bikes. The assumed capacity therefore acted as a buffer. Keep this limitation visible; do not infer real usability/closure or reselect nodes after outcomes. Two other IDs have paired source-reported display positions; all display rights/physical historical identity remain unverified. Planning used no coordinates.

Owner-approved forecast row amendment230,400 cumulative is fully charged; the failed115,200 remain preserved. Original runtime/other caps were not reset. Corrected worker took69.47s; full original-clock accounting includes preparation/recovery/wait. Read artifacts/v2/stage6/batch2_report.md, batch2_closure.json, july_node_quality.json and next_batch3_proposal.md. Source/authentication/cache proofs are anchored for future compatible reuse. Remaining17 cases, cleanup and Stage7 are NOT_STARTED and need the proposed new grant. Earlier awaiting/running sections below are historical; no Git mutations occurred.

Validation: corrected native status/schema/row-before-decode tests7 passed; paired-coordinate/checkpoint tests2 passed; live forecast/plan/source/identity/replay/cache checks accepted. Original failed read and all charges preserved. No broad passing suite reruns.


## Current Stage6 final completion - 2026-11-06

Stage6 is PASS_RESEARCH_SCOPE:18 fixed scenarios,54 policy results,51 new solves/replays and exactly two new August/September scans. July was reused. Independent transfer and replay proofs, finite analytical reader/cache, all-case denominators, configuration lineage and cleanup passed. Read artifacts/v2/stage6/batch3_report.md, batch3_closure.json, stage6_verdict.json and stage7_analytical_contract.md. Earlier Batch1/2 awaiting/running notes below are historical.

Data execution took93.286s; the continuous grant separately includes preparation/tests/review. Cleanup removed426 owned test files (2,602,116 bytes), preserving284 protected files and43 reparse fixtures. All failures/counters and accepted inputs remain. Optimized rental rejections worsened in8/18 cases and never improved; full returns fell in all18. ID5788.13 remains zero-event/unmapped in all three windows and can act as a synthetic buffer. Do not claim real operational benefit or year-round verification.

Stage7 is NOT_STARTED. Its remaining release gates include sanitized rights-cleared exports, geographic limitations, tile/hosting/accessibility/security tests and UI approval; no continuously running PostgreSQL is required by this local analytical handoff. No Git mutations occurred.

## 2026-11-27 - Phase D.3 authentic July development evaluation

The stage7_ordered_evaluate controller completed one bounded grant with zero-native stubs, three OPTIMAL authentic solves, independently verified reuse of nine comparators and no new primary replay. All three V2 plans froze before event access and selected zero transfers. All 35 nodes remained unchanged per case: 0/3 demonstrated service improvements. The 19,492-row retained candidate projection, identity decisions, 19,448 admitted trips and 21,660 ordered events reconciled exactly. Normal accepted-reader and cached-result checks added no native or primary processing. The twelve-policy report and 420-row station export retain exact denominators, suppression and limitations. See artifacts/v2/stage7/phase_d3_report.md and its worker/final-handoff closures. No old passing suite, trip-source scan, frontend edit, cleanup or Git mutation occurred.
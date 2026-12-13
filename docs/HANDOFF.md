# Citi Bike V2 handoff

Local repository cleanup (2026-12-13). Archived 26 unreferenced historical files and the generated V1 predictions CSV with SHA-256 copies and an archive manifest. Retained 276 reviewed paths with dependencies from current documentation, code, tests, proofs or existing work. Updated the V1 reference to explain CSV regeneration. Rechecked the private static package in Chrome, including both map states, all four reload positions and the April 20 replay. Public export review, Git staging, push, deployment and the post-deployment README rewrite remain pending.

Combined UI local lock (2026-12-13, review 20261213-2). Chrome verified one-page navigation at 390, 1366 and 1920 px, browser Back, reduced motion, default examples and the exact April 20 link. Rechecked chart wheel handoff at both 3h boundaries. The review server now revalidates preview HTML, with a revised Explore frame URL. At 390 and 1366 px a normal reload displayed Historical activity without the old chapter number. The street map info control started closed and opened on click or touch, with map data credits below. Repository packaging and public map-data clearance remain separate release work.

Single-scroll local preview (2026-12-12). The Stage 7 preview index now joins Overview, Explore, Scenarios and Results under one sticky header using the established chapter pages. Chrome verified smooth section navigation, keyboard focus, reduced motion, browser Back, the exact April 20 replay link and chapter sizing at 320, 390, 800, 1366 and 1920 px. Explore rendered the street map normally, and with map providers blocked it retained the local outline, station pins, charts and page wheel scrolling. The mobile calendar fit the visible viewport. Opening the preview in the Codex right panel was queued.

Earlier truck timing screen (2026-12-12). Reviewed all 73 late-stop comparisons. In 34, the late stop was only for the opposite service direction. Two cases reused prior no-pass screens, 14 had no reachable earlier appointment before the relevant peak, and one was at the earliest allowed load hour. The remaining 22 passed the route and peak prefilters. The forecast-risk screen scored 12 appointments and none passed. No matched replay qualified to run. Page 3 remains on its verified timings. [Case-level receipt](../data/v2/stage7/page3_earlier_timing_screen_20261212.json).

Four-page scope reconciliation (2026-12-12, preview 53). History covers 2,674 IDs. Forecast coverage is 2,197 IDs: the original 100 plus 2,097 additional IDs. Latest accuracy figures apply to the additional 2,097. The remaining 477 comprise 247 sparse IDs and 230 without a training-period summary. Results now summarizes the live 181-case development catalog: 53 helpful, 94 ties and 34 station-harm cases (29.3%, 51.9%, 18.8%). April 20 remains the illustrative case. Chrome verified all four pages at 1440 and 390 px, live counts, scope wording, matching green and no overflow. A Results encoding-write failure was corrected with explicit UTF-8 and rendered-page verification.

Page 3 local lock (2026-12-12, preview 45). Linked five older comparisons and verified all 181 saved selections through the live reader in Chrome. Counts across ten areas are 53 helpful, 94 ties, and 34 station-harm comparisons. The nine areas outside Lower Manhattan reconcile to 40 helpful, 80 ties, and 17 station-harm cases. All 181 rendered verified inventory and rider details. Desktop and narrow viewport overflow checks, JavaScript syntax, and git diff checks passed. The layout and featured default were retained.

Final three-area follow-up (2026-12-11). [Matched replay closure](../data/v2/stage7/last_three_area_replay_20261211_v1/matched_replay/closure.json) verifies 76 April and May cases. Scenarios preview 40 adds five North Bronx, 14 Upper Manhattan, and three South Brooklyn cases. The Area filter now covers all ten areas. The layout, July 10 default, and original 42 Lower Manhattan comparisons are retained.

Six-area May follow-up (2026-12-11). [Matched replay closure](../data/v2/stage7/six_area_replay_20261211_v1/matched_replay/closure.json) verifies 21 route-qualified cases. Scenarios preview 39 adds four completed helpful moves: Central Brooklyn May 2, Eastern Queens May 5 and 10, and Midtown Manhattan May 10. The area picker now offers seven areas. The layout and July 10 default are unchanged.

May route and area follow-up (2026-12-11). [Final area and replay audit](../data/v2/stage7/area_replay_followup_20261211_v3/final_audit.json). Three of four historical route gaps cleared. Midtown remains unresolved on Amsterdam Avenue. Two shared May passes evaluated all 39 frozen and route-ready cases in this batch. Scenarios preview 38 adds 11 completed helpful moves and an Area filter beside Comparison and Date. The July 10 default and existing replay layout are preserved.

Multi-area May follow-up (2026-12-11). [Seven matched replays](../data/v2/stage7/area_replay_followup_20261211_v1/matched_replay/closure.json) produced four helpful North Brooklyn dates: May 8, 10, 12 and 15. Page 3 preview 36 adds only these cases beside the earlier May 16 example and the 42 original Lower Manhattan comparisons. The layout and July 10 default remain intact.

North Brooklyn May 16 (2026-12-11). [Matched replay](../data/v2/stage7/north_brooklyn_may16_route_screen_20261211_v1/matched_replay/closure.json) verified one helpful bike move with no station harm. Page 3 preview 35 offers it beside the 42 original Lower Manhattan comparisons. The original default and layout are retained.

Area readiness and Results copy (2026-12-11). [Ten-area audit](../data/v2/stage7/forecast_expansion_area_readiness_20261211_v1.json) joins the 2,097-ID forecast tier to exact-start inventory. No retained route links two IDs in that tier. North Brooklyn, May 16 at 06:00 New York time, has the most station matches (200) and is a routing candidate only. Page 3 remains unchanged. Results preview 16 clarifies the evaluation dates, excluded IDs, and average hourly error.

Page 4 forecast expansion (2026-12-11). Results preview 14 on port 8767 is the updated local baseline. The 2,097-ID study appears separately from the original 100-ID benchmark. The README, detailed results, and compact receipt now carry both studies.

Forecast expansion (2026-12-11). The separate [two-week forecast manifest](../data/v2/stage7/forecast_expansion_two_week_20261211_v2/manifest.json) covers 2,097 additional IDs and 730 daily New York starts. Matched evaluation is February 1 through June 29, 2026, excluding the 14 pilot dates. Keep these results separate from Stage 4. Page 4 remains locked pending review.

Page 4 forecast scope (2026-12-11). Results preview 13 is the locked local baseline. It explains that testing more eligible IDs could change the forecast accuracy estimate while using the same source trip records.

Page 4 scope clarification (2026-12-11). Results preview 12 on port 8767 is the locked local baseline. It distinguishes the 2,674 recorded IDs from the forecast study capped at 100 IDs and summarizes the matched replay method in Evidence.

Page 4 local lock (2026-12-11). Results preview 11 on port 8767 is the final baseline. It clarifies the hourly forecast counts, summarizes held-out interval coverage, and links the 42-case Lower Manhattan replay report. The headline figures and the April 20 example are unchanged.

Pages 3 and 4 visual addendum (2026-12-11). Page 3 preview 32 and Page 4 preview 8 use warm gray and charcoal for worse simulated outcomes. Keep-in-place wording applies to the tested replay. Page 4 retains April 20 as the positive example.

Page 4 final local lock (2026-12-11). Results preview 3 on port 8767 is the baseline. The scope note explains how better data could widen testing and why broader gains require independent validation. Page 3 hashes remain unchanged.

Page 4 Results candidate (2026-12-11). Local preview runs on port 8767 at /data/v2/stage7/preview/results-candidate.html. It displays the accepted Stage 4 forecast improvements and the 42 original Lower Manhattan comparison outcomes. Page 3 remains locked, with both file hashes verified unchanged.

Page 3 final local lock (2026-12-11). Preview 31 is the baseline. The saved start is shown as plain text, with a selector for dates with multiple starts. Page 4 remains at planning only.

Page 3 final UI lock (2026-12-11). Preview 29 is the local baseline. Browse replays defaults to Featured examples. Page 4 remains at the planning handoff.

Page 3 local lock (2026-12-11). Preview 24 removes the standalone validation footer. The validation status remains in the Page 4 study-scope outline.

Page 3 local lock addendum (2026-12-11). Preview 23 adds the verified quantity-selection note. Page 4 remains at planning handoff.

Page 3 final UI lock (2026-12-11). Preview 22 supersedes the earlier local review baseline. Scope and date-filter explanations and grouped replay details verified. Page 4 remains at the planning handoff.

Page 3 final local lock (2026-12-11). Preview 20 passed browser verification. Visitor copy and the footer are finalized. Page 4 can start from the accepted forecast metrics and 42 original Lower Manhattan replay outcomes. [Lock and Page 4 handoff](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_area_expansion_plan.md#final-page-3-lock-and-page-4-handoff)

Midtown August 21 (2026-12-11). **VERIFIED TIE.** One bike delivered. Failed pickups stayed 1 of 3,000 and blocked returns stayed 0 of 2,924. No station changed. Pages 3 and 4 unchanged. [Pilot evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md#august-21-midtown-follow-up)

Midtown follow-up (2026-12-11). **AUGUST 19 DONOR DIVERGENCE VERIFIED / AUGUST 20 NO MOVE PROPOSED.** The follow-up evaluated 360 appointments and froze none. No new rider reads or replay. Pages 3 and 4 unchanged. [Trace and screen](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md#donor-pickup-trace-and-earliest-subsequent-midtown-screen)

Midtown August 19 pilot (2026-12-11). **VERIFIED RESEARCH REPLAY / STATION HARM.** The modeled one-bike move increased failed pickups from 34 to 35 of 4,497. Blocked returns stayed at 4 of 4,514. Midtown was not added to Page 3. Page 4 remains on hold. [Pilot and verification](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md#executed-august-19-midtown-research-pilot)

Page 3 original comparisons (2026-12-11). **LOCAL PREVIEW VERIFIED.** The 13 featured dates link to an all-original mode with 42 comparisons across 41 dates. Midtown August 19 at 04:00 UTC has 18 roster IDs with complete accepted forecasts and verified stock. Transfer feasibility and linked-event admission remain open. [Plan and evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md#all-saved-comparisons-and-midtown-readiness)

Page 3 decision examples (2026-12-11). **LOCAL PREVIEW VERIFIED.** The date picker shows 11 helpful moves, the May 18 tie, and the August 24 seven-bike trade-off. Both additional examples recommend keeping bikes in place and show the saved tested stops. July 10 remains the default. [Plan and checks](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md)

May larger-move pilot (2026-12-11). **TWO DATES CLOSED / ZERO QUALIFYING LARGER MOVES.** May 19 delivered two bikes from 5593.01 to 5382.07 at 17:00-18:00 New York time. Failed pickups rose from 25 to 27 of 4,041, both at the donor. Blocked returns stayed 180 of 4,185. May 21 favored one bike in the forecast screen and was not replayed. Page 3 retains its 11 verified dates and loading reasons. [Pilot results](../data/v2/stage7/larger_move_may_pilot_20261211_v1/result.json) [Closed accounting](../data/v2/stage7/larger_move_may_pilot_20261211_v1/accounting.json)

May larger-move runner (2026-12-11). **READY FOR EXACT PILOT APPROVAL.** The runner freezes both forecast decisions before opening rider events, reuses one May source projection when required, and publishes only a qualifying delivery of two or more bikes. Synthetic approval-guard and zero-rider-read checks passed. Neither May date has been scored or replayed under the new policy. [Runner](../scripts/stage7_larger_move_pilot.py) [Exact proposal](../artifacts/v2/stage7/time_aware_rebalancing_batches/larger_move_174_date_plan.md)

May larger-move selector (2026-12-11). **RANKING IMPLEMENTED AND SYNTHETICALLY VERIFIED / AUTHORIZATION PENDING.** Verified two bikes win on stronger certified benefit, one wins an equal-score tie, and the predeclared earlier appointment wins a time tie. The matched synthetic comparison passed the safe move and rejected individual station harm. No authentic forecast scores or rider-event reads ran. [Forecast selector](../scripts/stage7_larger_move_screen.py)

May larger-move pilot (2026-12-11). **EXACT INPUTS PINNED / AUTHORIZATION PENDING.** May 19 has a 12-station component and May 21 a 13-station component. Each has 36 feasible pairs and complete origin-matched weekly forecasts. Prepared 19,114 bytes of compact inputs without scoring or opening rider events. [Pilot inputs and ceilings](../artifacts/v2/stage7/time_aware_rebalancing_batches/larger_move_174_date_plan.md#predeclared-larger-move-pilot)

Page 3 loading reasons and larger-move readiness (2026-12-11). **LOCAL COPY VERIFIED / 174-DATE PAIR AUDIT COMPLETE.** Page 3 shows why the loading stop helped or held local service steady, and explains the Lower Manhattan evidence boundary. Chrome verified all 11 dates. All 174 inventory-supported starts have feasible station pairs for screening. No authentic larger-move scores or replays ran. [Audit and bounded pilot](../artifacts/v2/stage7/time_aware_rebalancing_batches/larger_move_174_date_plan.md)

Page 3 final local design (2026-12-10). **PAGE 3 LOCAL DESIGN LOCKED.** The date-only picker and group decision lead to two truck-stop cards. Each card fills its share of the desktop workspace and shows illustrated before/after bike and dock counts, with both cards stacked on narrow screens. Chrome verified all 11 dates, six replacement schedules, exact-origin links, keyboard and mobile rendering. Preserve this design during Page 4 planning. [Locked design and review](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_scenarios_ui_polish.md#local-design-lock--2026-12-10)

Older rush-hour timing batch (2026-12-10). **27 DATES CLOSED / THREE NEW TIMINGS VERIFIED AND SHOWN LOCALLY.** June 1 now shows 14:00-15:00, July 4 and August 2 show 08:00-09:00, New York time. All three prevented one blocked return without worsening service at any station. Eighteen dates had no qualifying changed time, three tied, and three caused station harm. Page 3 still offers 11 verified helpful dates, six with forecast-selected replacement times. Prior receipts and reserved starts remain intact. [Batch results](../data/v2/stage7/older_rush_timing_execution_20261210_v1/result.json) [Closed accounting](../data/v2/stage7/older_rush_timing_execution_20261210_v1/accounting.json)

Older rush-hour matched replay checks (2026-12-10). **SYNTHETIC GATE VERIFIED / AUTHORIZATION REQUIRED.** The matched replay adapter accepted a synthetic improvement, rejected station harm with identical pooled outcomes, and rejected a mismatched offered rider population. No authentic timing scores or replays ran. [Matched replay adapter](../scripts/stage7_older_rush_timing_match.py)

Older rush-hour baseline receipts (2026-12-10). **26 ORIGINAL PLAN KEYS REPRODUCED / EXECUTION AUTHORITY PENDING.** Rebuilt the original schedule and empty comparator keys from the saved scenario and planning inputs for 26 of 27 cases. August 19 retains the original admission proof and standalone baseline receipt. Its original planning input key is unresolved and needs recovery before any changed timing can enter replay. No replay payloads, source rows or timing scores were opened or run. [Case bindings](../data/v2/stage7/older_rush_timing_baseline_binding_20261210_v1.json)

Older rush-hour screening adapter (2026-12-10). **SCREENING CODE READY / EXECUTION AUTHORITY PENDING.** Missing and mismatched approvals were rejected. Synthetic early and late peaks selected different changed appointments and a no-risk fixture returned no action. The adapter binds the 27-case proposal and planning hash before reading pinned inputs. No authentic forecast scores or replays ran. [Screening adapter](../scripts/stage7_older_rush_timing_screen.py)

Older rush-hour planning bundle (2026-12-10). **27 EXACT INPUTS PREPARED / EXECUTION AUTHORITY PENDING.** Verified that every saved pair has a feasible changed truck appointment and pinned 567 possible time slots in total. The 64,856-byte planning bundle contains only forecast and geometry inputs and baseline references. No rider events, timing scores or replays were opened or run. [Planning inputs](../data/v2/stage7/older_rush_timing_planning_inputs_20261210_v1.json)

Older rush-hour forecasts (2026-12-10). **ALL 27 ORIGIN-MATCHED ENDPOINT FORECASTS VERIFIED.** Seven cases reuse saved curves. The other 20 use 38 accepted Stage 4 packs bound to exact starts, reducing forecast payload to 36,167,159 bytes. The proposal retains the frozen-date scope and conditional admission recovery. No scores or replays ran. [Updated input pins and limits](../artifacts/v2/stage7/time_aware_rebalancing_batches/older_rush_timing_preflight.md)

Older rush-hour timing cases (2026-12-10). **27-CASE DESCRIPTOR AUDIT COMPLETE / EXECUTION SCOPE PROPOSED.** Seven cases carry original forecast leads and 20 have local Stage 4 descriptors for exact-origin verification. The older replay receipts preserve the baselines, but their admitted trip records or reusable occurrence projections were not located. The consolidated proposal recovers only frozen witnesses, in one shared projection per required month where necessary. No new timing scores or replays ran. [Older-case preflight and limits](../artifacts/v2/stage7/time_aware_rebalancing_batches/older_rush_timing_preflight.md)

Rush-hour timing follow-up (2026-12-10). **14 DATES CLOSED / TWO TIMINGS VERIFIED AND SHOWN LOCALLY.** April 29 now shows 09:00-10:00 New York time and June 6 shows 08:00-09:00. Both helped without station harm. Two candidates tied, two caused station harm, and eight had no qualifying changed time. The rejected candidates remain in the evidence. The date-only picker still offers 11 dates and shows both stops. [Batch results](../data/v2/stage7/rush_timing_followup_20261210_v1/result.json) [Closed accounting](../data/v2/stage7/rush_timing_followup_20261210_v1/accounting.json)

Page 3 date-only preview and timing follow-up (2026-12-10). **LOCAL PREVIEW VERIFIED / FOLLOW-UP GRANT PROPOSED.** The date picker exposes 11 verified helpful moves and automatically shows both truck stops. June 24 uses the forecast-selected 08:00–09:00 replay. Desktop and narrow Chrome checks exercised all 11 dates, hidden harmful and tied cases, and exact-origin matching. Fourteen other dates have pinned inputs for a proposed single follow-up batch. No new forecast screens or replays ran. [Follow-up roster and limits](../artifacts/v2/stage7/time_aware_rebalancing_batches/rush_timing_followup.md)

June 24 replay-only continuation (2026-12-10). **VERIFIED IMPROVEMENT / LOCAL PAGE 3 UPDATED.** The frozen 08:00 load and 09:00 unload reduced failed pickups from 13 to 12 of 3,797. Blocked returns stayed at 11 of 3,818, with zero station-wise worsening. Page 3 uses the later verified replay for this exact case. The previously verified 07:00-08:00 replay remains in the accepted v6 handoff and showed the same service result. [Replay evidence](../data/v2/stage7/june24_rush_timing_replay_20261210_v1/result.json) [Closed accounting](../data/v2/stage7/june24_rush_timing_replay_20261210_v1/accounting.json)

June 24 replay-only continuation (2026-12-10). **ADAPTER PREPARED / AWAITING REPLAY-ONLY AUTHORITY.** The adapter binds the frozen 08:00–09:00 plan and exact proposal limits, restores the matched rider population from retained evidence, and independently checks the saved baseline and one candidate. Missing and mismatched approval checks passed with no authentic reads. [Replay proposal](../artifacts/v2/stage7/time_aware_rebalancing_batches/station_rush_timing_pilot.md#proposed-replay-only-continuation) · [Adapter](../scripts/stage7_june24_timing_replay.py)

June 24 station-specific timing pilot (2026-12-10). **FORECAST WITNESS FROZEN / REPLAY INPUT BLOCKED.** The forecast screen selected 08:00–09:00 New York time. The existing verifier requires admission records absent from the retained comparison format. A pinned case-local projection is available, with identity lookups outside this grant. Page 3 retains the verified 07:00–08:00 result. [Pilot outcome and receipts](../artifacts/v2/stage7/time_aware_rebalancing_batches/station_rush_timing_pilot.md#june-24-execution-outcome)

Page 3 Scenarios candidate (2026-12-10). **LOCAL DESIGN REVIEW.** The standalone preview reads the verified v6 handoff and opens the July 10 saved comparison by default. Exact Explore query parameters can open supported selections. The working navigation and independent validation remain as recorded. [Scenarios candidate](../data/v2/stage7/preview/scenarios-candidate.html)

Page 3 full replay handoff (2026-12-09). **PAGE3_DATA_READY.** All 73 outstanding components have terminal decisions. The normal reader retains 42 verified comparisons and 148 forecast-only screens over the 730-date roster. Independent validation and UI work remain deferred. [Full replay completion](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_completion.md)

Full Page 3 replay continuation (2026-12-09). **COMPONENT PREFLIGHT VERIFIED / ONE GRANT PROPOSED.** Scope covers all 730 dates and 2,846 exact starts. There are 73 new components across 72 starts. Reuse 27 comparisons and 90 screens. The single proposed grant includes June 2–3 and all other evidenced outstanding starts. No authentic trip body or replay work began. [Full replay preflight](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_preflight.md)

June 1 replay (2026-12-09). **VERIFIED IMPROVEMENT / PUBLISHED.** At 10:00 UTC the single frozen move reduced blocked returns from 12 to 11 of 2,883 with failed pickups unchanged at 335 of 3,263 and no station harm. The exact lookup now retains 27 comparisons and 90 saved screens. June 2 and 3 have one proposed grant. UI and reserved validation remain deferred. [June replay and handoff](../artifacts/v2/stage7/time_aware_rebalancing_batches/june_01_verified_replay.md)

June replay continuation (2026-12-09). **AUTHORIZED / WAITING FOR RAM.** The exact conditional grant is bound and its clock remains unstarted. Available RAM measured 181,993,472 bytes against 1 GiB required. The supplemental readiness index covers 730 dates, 2,846 exact starts, 26 retained comparisons and 90 saved screens. It identifies 61 other starts with connected inputs pending linked-event preflight. No new trips, screens, replays or UI work. [Readiness index](../data/v2/stage7/page3_replay_readiness_20261209_v1/readiness.json) [Authorization receipt](../data/v2/stage7/page3_replay_readiness_20261209_v1/june_authorization_receipt.json)

June replay readiness (2026-12-09). **JUNE 1 EXECUTION BLOCKED.** The conditional grant is still proposed and launch RAM measured 86,204,416 bytes against the 1 GiB requirement. Verified 28 later June exact starts with connected forecast and inventory support and a single June source month. June 2 and 3 at 10:00 UTC are the provisional next pair, pending June 1 measurements. June 30 crosses into July. All retained replays, screens and reserved dates remain intact. [Candidate readiness receipt](../data/v2/stage7/june_replay_readiness_20261209_v1/readiness.json) [Conditional June grant](../data/v2/stage7/page3_data_handoff_20261209_v4/june_01_replay_grant_proposed.json)

Page 3 seven-date data audit (2026-12-09). **PAGE3_DATA_READY.** Normal reader reconciled 2,674 IDs per fixed date and all 66 station rows across five retained comparisons. July 10 improved from 6 to 5 failed pickups out of 3,291 with no station harm. August 24’s 04:00 UTC request could not borrow the saved 10:00 UTC case. June 1 remains comparison-unavailable. UI remains deferred. [Seven-date audit](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_seven_date_audit.md)

Page 3 data handoff (2026-12-09). **VERIFIED / PUBLISHED.** Exact-date and origin lookup links forecast, inventory, all 26 retained replays and 90 forecast-only screens. June 1 inputs verified. Forecast screening waits for RAM headroom and a conditional replay grant is proposed. HTML and calendar work remain deferred. [Verified Page 3 data handoff](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_data_handoff.md)

24-month inventory-only handoff (2026-12-09). **VERIFIED / PUBLISHED.** Accounted for 730 local dates and 2,674 IDs, with verified inventory at 174 daily origins plus four retained exact replay origins. All 26 replay results remain pinned. The next proposal is a metadata-only June 1 replay preflight on an 11-station frozen component. New replay and Page 3 calendar work remain deferred. [Inventory handoff](../artifacts/v2/stage7/time_aware_rebalancing_batches/inventory_24_month_handoff.md)

24-month forecast-only handoff (2026-12-08). **VERIFIED / PUBLISHED.** Normal reader resolves all 730 New York dates and all 2,674 recorded IDs by exact origin and forecast tier. The weekly tier has 1,578,186 complete trajectories. The accepted Stage 4 tier, June pilot, May replay evidence and both reserved validation origins remain pinned. Inventory, replay and Page 3 calendar are later work. [Forecast handoff and metrics](../artifacts/v2/stage7/time_aware_rebalancing_batches/forecast_24_month_handoff.md)

24-month forecast handoff (2026-12-08). **JUNE PREFLIGHT VERIFIED / PILOT GRANT PROPOSED.** Forecast-only Goal mode is active. The pinned June grant covers 30 origins, 304 history packs and exact parity with the existing 35-ID weekly tier. Wait for approval of the grant before payload reads. Inventory, replay and Page 3 calendar remain deferred. [June preflight and grant](../artifacts/v2/stage7/time_aware_rebalancing_batches/forecast_24_month_june_preflight.md)

May follow-up (2026-12-08). **CLOSED / FOUR VERIFIED TIES.** The frozen May 18, 20, 26 and 28 transfers executed with unchanged pickup and return failures at all 55 station-case pairs. The two earlier harmful comparisons remain retained. All six saved May moves are now accounted for. Use the two versioned May bundles alongside the 20-case historical catalog. Other months, the reserved validation dates and Page 3 UI remain paused. [Follow-up results and evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_followup.md)

May weekly pilot (2026-12-08). **CLOSED / SERVICE GATE REJECTED.** Both frozen case results are retained. May 23 and May 16 each added one blocked return at the receiving station and had unchanged failed pickups. Use the versioned May data supplement alongside the existing 20-case catalog. Proposed next checkpoint is June forecast and inventory readiness. Replay expansion stays closed. Page 3 UI stays paused. August 8 and September 8 remain reserved at 04:00 UTC. [Result and next wave](../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_pilot_result.md)

May weekly-forecast pilot (2026-12-08). **PREFLIGHT CLOSED / GRANT PROPOSED.** Forecast-only screening froze May 23 and May 16 at 10:00 UTC. No trip rows decoded or rider outcomes opened. Page 3 UI and reserved windows unchanged. [Pinned handoff and limits](../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_pilot_preflight.md)

Historical forecast and Page 3 data (2026-12-08). **CLOSED / 730 DATE ROWS.** Weekly research forecasts completed on 629 earlier dates, 85 have compatible starting inventory, and 20 verified replays are indexed for Page 3. Independent validation remains reserved. [Plan and executed closeout](../artifacts/v2/stage7/time_aware_rebalancing_batches/historical_forecast_page3_expansion.md)

Minimum-transfer replay follow-up (2026-12-08). **ALL 15 VERIFIED.** Five improved without station harm, four stayed neutral, and six worsened service somewhere. Page 3 has positive historical examples; wider policy promotion remains gated. [Complete replay results](../artifacts/v2/stage7/time_aware_rebalancing_batches/minimum_transfer_screen.md#remaining-13-frozen-moves)

Minimum-transfer screen (2026-12-08). **CLOSED / SERVICE GATE REJECTED.** Screened all 80 unused dates, froze 15 forecast witnesses and replayed two one-bike moves. Both added one blocked return. NO_MOVE remains default. [Forecast screen and verified results](../artifacts/v2/stage7/time_aware_rebalancing_batches/minimum_transfer_screen.md)

Rebalancing coverage (2026-12-08). **CLOSED / 730 DATES AUDITED.** Found 80 unused dates with origin-matched forecast and reconciled inventory, pending linked-trip replay. Reserved dates and rejected service gate preserved. [Coverage matrix and accounting](../artifacts/v2/stage7/time_aware_rebalancing_batches/rebalancing_coverage_24m.md)

Rush-hour dispatch experiment (2026-12-07). **CLOSED / SERVICE GATE REJECTED.** August 24 avoided one failed pickup and added three blocked returns at the receiver. August 21 had no forecast witness. Lock the research result; NO_MOVE remains default. [Verdict and Page 3 evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/rush_hour_dispatch.md)

August 29 return-protection replay (2026-12-07). **CLOSED / NEUTRAL.** Both arms had 9 failed pickups and 12 blocked returns with zero station-level changes. NO_MOVE remains the default. [Verified verdict](../artifacts/v2/stage7/time_aware_rebalancing_batches/post_unload_return_protection.md#5-august-29-replay-and-lock-decision)

Post-unload return protection (2026-12-07). **FORECAST WITNESS FROZEN.** The new guard rejects both prior August moves under their saved forecasts. The unused August 29 forecast yielded one frozen witness for a matched comparison. No new rider outcomes were opened. [Diagnosis, metrics and replay proposal](../artifacts/v2/stage7/time_aware_rebalancing_batches/post_unload_return_protection.md)

August arrival-capacity pilot (2026-12-07). **CLOSED / SERVICE GATE REJECTED.** Both matched replays verified. Station 5636.11 had more blocked returns on both dates. August expansion stopped. Independent dates remain reserved. [Verified verdict](../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_verdict.md)

August arrival-capacity pilot (2026-12-07). **CLOSED INCOMPLETE.** August 22 is frozen. August 31 stopped at the 110-dock model bound before linked trip reads or replay. [Attempt and linked recovery proposal](../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_attempt_01.md)

August 2026 rebalancing coverage (2026-12-07). **COVERAGE CLOSED · PILOT GRANT PENDING.** The 31-date coverage matrix freezes August 22 and 31 for the arrival-capacity pilot. No rider outcomes or new replays were opened. August 8 and September 8 remain reserved. [Coverage and proposed limits](../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_pilot.md)

August 19 observed-inventory development (2026-12-07). **SERVICE_GATE_REJECTED.** One frozen forecast-qualified transfer was independently replayed against NO_MOVE on 17 stations. Both arms had 156 failed pickups, 19 blocked returns and 16 suppressed returns, with no station differences. Batch 4 remains gated. [Pilot results](../artifacts/v2/stage7/time_aware_rebalancing_batches/weekday_inventory_development_plan.md#executed-result)

September observed-inventory pilot (2026-12-06). **INSUFFICIENT_RECONCILED_INVENTORY.** All 35 forecasts passed coverage. Four station records passed freshness and open-service checks, but only one reconciled all dock counts. No qualifying transfer pair or replay. [September evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/september_observed_inventory_pilot_plan.md#executed-input-check-and-closeout)

Observed July inventory extension (2026-12-06). **INSUFFICIENT_INVENTORY_EVIDENCE.** 34 of 35 archived station records passed. Station 5788.15 was stale/offline, and 33 verified usable capacities exceeded the timed model bound. No replay ran. July remains NO_MOVE and Batch 4 remains gated. [Audit and closure](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md#observed-starting-inventory-extension)

Published static comparator (2026-12-06). **CLOSED_FORECAST_STATION_HARM.** The locally adapted static route improved its inventory-and-distance objective by 11.87%, but three stations worsened expected pickup failures and seven worsened expected blocked returns. July remains NO_MOVE, and Batch 4 remains gated. [Result and receipts](../artifacts/v2/stage7/time_aware_rebalancing_batches/published_static_comparator.md#local-result)

Reciprocal variable-timing checkpoint (2026-12-06). **COMPLETE FORECAST SCREEN · NO_MOVE.** All 2,100 packages in the declared timing grid failed the unchanged forecast gates. Six synthetic checks passed, the linked recovery reconciled 2,090 new scores with ten retained results, and both attempts remain charged. Batch 4 still lacks a qualifying July replay. [Timing result and receipts](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md#complete-variable-timing-july-result)

Reciprocal synthetic and July checkpoint (2026-12-06). **SYNTHETIC PASS · JULY NO_MOVE.** The three forecast regressions passed and six unchanged checks carried forward. All ten prospective July packages exceeded both stations' cumulative forecast loss caps. No witness or matched July replay exists. Batch 4 and UI remain gated. [Results and receipts](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md#reciprocal-recovery-and-prospective-july-screen)

Reciprocal synthetic verification attempt (2026-12-06). **CLOSED_SYNTHETIC_INCOMPLETE.** The recovery controller blocked its own synthetic receipt read before running any fixture. The three forecast checks remain pending. Both prior attempts and charges are preserved. [Recovery closeout](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md#reciprocal-synthetic-verification-attempt-02)

Reciprocal synthetic attempt (2026-12-06). **CLOSED_SYNTHETIC_INCOMPLETE.** Six of nine checks passed. Three forecast cases hit one custody-index defect. The source correction is pending focused verification. The failed snapshot and charges remain preserved. [Synthetic closeout](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md#reciprocal-synthetic-attempt-01)

July population diagnostic (2026-12-06). **CLOSED_VERIFIED_DIAGNOSTIC · NO_MOVE.** The 1,680-cell comparison reconciled recorded labels and 21,660 replay offers. The populations differ in 19 pickup and 18 return cells. All four first-harm cells match on label versus offered counts. The result identifies no origin-available correction. Batch 4 and UI remain gated. [Decision and closed receipts](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md#approved-diagnostic-result)

July selector eligibility closeout (2026-12-06). **NO_MOVE.** The retained trace resolves all 854 previously unchecked timely second endpoints in unscored slots. None adds an eligible quantity. All 1,020 choices admitted by the frozen rule failed a forecast service safeguard. A qualifying July replay remains a prerequisite for Batch 4. [Coverage closeout](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_selector_coverage_closeout.md)

July skipped-choice checkpoint (2026-12-06). **CLOSED_FORECAST_ONLY_SCREEN · NO_MOVE.** The new forecast-only attempt reconciled 121 saved slots and classified 899 new quantities. All 899 exceeded a station's cumulative service-loss cap. No choice reached vehicle verification. No witness qualified, so realized pickup and return outcomes remain unevaluated and Batch 4 stays on hold. The failed first attempt and its charges remain preserved. [Screen report](../data/v2/stage7/time_aware_july_skipped_20261206_v2/report.md) · [Closure](../data/v2/stage7/time_aware_july_skipped_20261206_v2/closure.json)

July skipped-choice checkpoint (2026-12-06). **CLOSED_ADAPTER_FAILURE.** The observer stopped the first score before a result could be saved. The adapter fix passed donor and receiver synthetic checks. Authentic continuation needs a fresh one-attempt grant. NO_MOVE, replay hold and Batch 4 hold remain in effect. See the [attempt and closeout](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_skipped_choice_attempt_01.md).

July selector diagnostic checkpoint (2026-12-06). **NO_ACTION reproduced and closed.** All 121 first scoring failures were forecast service trade-offs. The trace reconciled 120 station loss cap failures and one pair directional protection failure. Vehicle reachability did not run. Retention of NO_MOVE is supported, with no justified policy correction. Batch 4 and Pages 3–4 remain on hold. See the [diagnostic and closed evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/july_no_action_diagnostic.md). The original July checkpoint follows.

Time-aware July pilot checkpoint (2026-12-06). **NO_ACTION · CLOSED.** One schedule froze empty after 121 scored appointments. Evaluation inputs remained unopened, so realized strict acceptance was not evaluated. No batch progression is supported. NO_MOVE remains the default and Pages 3–4 stay on hold. See the [July verdict and closed evidence](../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_03_july_verdict.md). The synthetic checkpoint follows.

Current time-aware research checkpoint (2026-12-06). **PASS_SYNTHETIC_IMPLEMENTATION · READY_FOR_BATCH_3_DECISION.** Batch 2 implemented and verified the fixed-origin timed policy within its approved synthetic grant. The vehicle begins empty and cannot load at the origin. All 13 distinct checks have passing evidence. The grant is closed; July remains unstarted and requires the separate proposed grant. NO_MOVE and strict station-wise pickup/return acceptance remain in force, and Pages 3–4 stay on hold. See the [Batch 2 verdict and July proposal](../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_02_verdict_and_july_proposal.md). The Batch 1 checkpoint follows.

Current time-aware research checkpoint (2026-12-06). **READY_FOR_BATCH_2_DECISION.** Batch 1 metadata, code inspection and contract drafting are complete. The overall research goal remains open. The proposed synthetic-only grant awaits the contract decision. July stock 10 is development only. Two possible validation starts have forecast descriptors and still need exact eligibility and linked replay proof. NO_MOVE and the strict station-wise pickup/return gate remain in force. All prior grants are closed. Pages 3–4 stay on hold. See the [Batch 1 decision](../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_01_decision.md). The previous checkpoint follows.

Current checkpoint (2026-12-06). The stock-10 diagnostic is closed. It verified forecast component trade-offs, timing limitations and linked return consequences. Four stations worsened under the unchanged strict pickup and return criterion. Retain NO_MOVE while distinct-window evidence for a qualifying transfer is missing. Pages 3–4 remain on hold and no experiment is authorized. See the [resolution decision](../artifacts/v2/stage7/rebalancing_resolution_report.md#stock-10-diagnostic-and-methodological-decision), [Diagnostic report](../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/report.md), [verified findings](../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/findings.json), [closed accounting](../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/accounting.json), [closure receipt](../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/closure.json).

Historical Batch 3 checkpoint (superseded current status).

Current checkpoint — 2026-12-06 (Asia/Calcutta): PAUSED_BY_OWNER_AFTER_BATCH3. The owner explicitly stopped further processing/UI work. Batch 2 worst-order experimental implementation passed six focused tests (five toy solves); Batch 3 completed three frozen July plans and replays with independent checks and normal accepted-reader reuse. No identity queries or original-source scans were needed: the retained classification cache matched accepted full event/disposition/source population hashes. All three plans improve their proxy but fail strict station-wise pickup/return no-worsening (0/3 qualify). No operational policy promotion, distinct-window expansion, Page 3/4 previsual or UI change occurred. All new grants are closed; prior evidence and charges remain protected. See `artifacts/v2/stage7/rebalancing_resolution_report.md` and the versioned Batch 2/3 namespaces. On explicit resume, reuse these proofs and do not repeat July or silently relax the gate. The service-improvement goal and Stage 7 remain incomplete; goal is paused, not complete. Historical notes below remain preserved.

Historical preparation note (superseded current-state wording): Prepared continuation — 2026-12-05: `artifacts/v2/stage7/rebalancing_resolution_kickoff.md` is the canonical four-batch remaining-work prompt. Goal-mode execution has not started. Its first step is metadata/code preflight and a consolidated numeric request; changing forecast-risk policy or realized acceptance requires explicit approval. D.3 completion/closed charges below remain unchanged. No repeated processing, new policy, frontend change, cleanup or Git operation occurred while preparing it.

## Current Stage 7 Phase D.3 complete; stop before further work — 2026-11-27

Resume from `artifacts/v2/stage7/phase_d3_report.md` and `data/v2/stage7/lower_manhattan_phase_d3_20261127_v1/final_handoff_closure.json`. Reuse the completed three-solve evaluation and all nine comparator proofs. V2 chose zero transfers for stocks 6/10/14, so matching accepted NO_MOVE replays were independently checked and reused. There were zero new primary replays. All 35 stations remained unchanged in all three cases, with no demonstrated service improvement (0/3).

Do not repeat authentication, classification, source reads, planning or passing verification. Candidate classification was regenerated only because its old cache lacked an accepted pin; the exact 19,492-row projection and identity chain reconciled to the old populations. All grants, source/correction vintage and failure evidence remain preserved. The original worker closure and the final documentation-only closure are linked, with additive charges and the same continuous deadline.

The four V2 forecast protections pin 34 stations to original inventory; conservation pins the sole otherwise flexible station. A faster/larger solve cannot create a useful redistribution under that formulation. No geographic expansion, new window, protection relaxation, frontend/Page 3 implementation or cleanup is authorized. Recommend closing this development branch of the investigation and presenting the conservative no-move finding honestly if Page 3 work is approved. Earlier D.3-unstarted proposals below are historical.

## Current Stage 7 Phase D.2 synthetic implementation verified — 2026-11-27

Resume from `artifacts/v2/stage7/phase_d2_report.md`, its separately proposed D.3 grant and the fresh D.2 namespace `closure.json`. D.2 implemented `ZONE_ORDERED_HOURLY_V2` in separate policy/independent-validation modules without changing V1 or event replay. Reuse the passing 45-test run, eight focused controller/domain/cache checks and six legacy checks rerun under complete frozen lineage. Do not repeat the large 100-node table fixture or reactivate the closed D.2 grant.

No authentic V2 forecast, candidate or event payload was decoded. The next decision is the exact July three-stock D.3 development proposal, not a claim that rebalancing is solved. The original classified-candidate cache lacks an accepted descriptor; require a valid historical derivation proof or separately granted bounded reclassification, never a newly computed hash alone. Preserve all accepted/rejected results, early D.2 failures, native intents, code snapshots and cumulative charges. No automatic D.3, expansion, Page 3, cleanup or Git work follows. Earlier audit-only/unstarted D.2 statements below are historical.

## Current Stage 7 Phase D.1b temporal diagnosis completed — 2026-11-27

Resume from `artifacts/v2/stage7/phase_d1b_temporal_diagnosis.md`. The five approved inputs were authenticated before interpretation and read once;21,660 event pairs/order matched,24 outcomes differed and22 occurrence keys supported the recorded chains. Private findings/traces, authentication, launcher failure evidence and closure are retained in `lower_manhattan_phase_d1b_20261127_v1`. Do not reread those payloads or reactivate closed grants by default.

The empty donor's first pickup fails, the full receiver's first return fails, and a changed linked departure at5805.07 creates the later extra arrival/full-return chain at6072.06. Donor-induced suppression elsewhere explains the offsetting saved full return at5989.02. C7's same-hour cancellation and actual discretionary slack use are verified; no new transition rules were executed. Forecast error against the original endpoint target remains unmeasured and cannot be inferred from replay-count differences.

Next requires a separate owner decision on the precise D.2 scientific contract and synthetic-only resource package in the report: two deterministic hourly orders, finite stock-score tables, analytic V2 references, all four per-node scenario bounds and exact10,001 objective dominance. Proposed1,800s/60 native synthetic solves/20M derived work; no authentic payload read or D.3 evaluation is included. Old policies/simulator/models/frontend remain unchanged. No future service improvement is demonstrated or guaranteed, and Page3/expansion stays separately scoped.

## Current Stage 7 Phase D.1a compact diagnosis completed — 2026-11-27

Read `artifacts/v2/stage7/phase_d1a_diagnosis.md` and the amended `phase_d_kickoff.md`. D.1a completed315-row reconciliation and a code/contract audit using compact evidence only. The private `lower_manhattan_phase_d1a_20261127_v1` namespace retains exact input hashes, frozen diagnostic script, findings, baseline-alignment check and the SHA-bound five-file `proposed_d1b_grant.json`. Do not rerun the valid compact checks.

Do not implement reserves or a new recurrence yet. Temporal attribution for donor5763.03, receiver5805.07 and unmoved6072.06 is unresolved; early net replenishment, within-hour ordering, slack allocation, target mismatch and linked returns remain competing explanations. No new event/forecast payload reads, identity queries, solver/admission/replay calls, production edits, cleanup, frontend, dependency or Git changes occurred.

Next requires one fresh owner grant for the exact D.1b proposal:900 seconds, five payload files once each (35,271,732 actual bytes within48MiB),43,320 saved ledger rows,1,680 saved surrogate rows,1,680 forecast cells,2M derived units,512 supporting trace keys,128MiB authentication,8MiB metadata,2GiB RAM/64MiB new disk and existing free/RAM reserves. All native processing categories are zero. Stop after targeted temporal evidence, then specify and seek separate D.2/D.3 grants. Preserve PhaseC accepted evidence and all charges. Page3 may separately present existing negative results; broader coverage is not a prerequisite or automatically authorized.

## Current Stage 7 Lower Manhattan Phase C completed — 2026-11-27

Resume from `artifacts/v2/stage7/lower_manhattan_phase_c_report.md`. Phase C completed all three cases and nine policies; accepted.json and independent/reader/cache evidence are retained in `data/v2/stage7/lower_manhattan_phase_c_20261127_v1`. The grant is closed and no worker is active. Do not rerun its source/candidate work, identity lookups, plans or replay. A 315-row per-station export links exact inventory, surrogate/reference and outcome data to accepted outputs.

**No tested transfer plan met the station-level realized no-worsening criterion (0/6).** All nine solves were OPTIMAL; every optimized forecast-surrogate safeguard passed. Stock6 optimized had three fewer failed pickups but one more full return; stocks10/14 worsened both aggregate failure totals slightly. Retain the rejected results and use the exact failure wording from the report. Do not convert retrospective rejection into a prospective fallback or advertise service/revenue improvements.

No automatic next experiment, coverage expansion, refit, cleanup, frontend/Page 3 implementation, dependency or Git work is authorized. Scientific execution integrity is verified; demonstrated operational effectiveness is not. Broader claims need a separately approved methodology/validation decision and independent evaluation windows. The previous unapproved/unstarted Phase C sections below are historical. Reuse closure, code pins and accepted-reader proofs; do not repeat valid tests or processing.

## Current Stage 7 Lower Manhattan Phase B synthetic verification completed — 2026-11-27

Resume from `artifacts/v2/stage7/lower_manhattan_phase_b_report.md`. Phase B is complete; do not reactivate its grant or rerun its valid tests. Phase C is unapproved/unstarted. The private Phase B namespace preserves every synthetic attempt, counters, final code snapshots, frozen network and `proposed_phase_c_cases.json`. `zone_policy.py` implements the versioned constraints, independently checked reference/objective, loaders, immutable plans, three-case freeze barrier, matched replay evaluation and complete-node retrospective qualifier. The default heuristic remains unchanged.

Use 408 directed arcs for the exact 35-ID graph, with the original graph hash. The older 410 was a full-zone count; no graph rule or membership changed. Proposed Phase C remains the July development origin with synthetic capacity20, stocks6/10/14 and shared move budget10 per case. It requires a new exact grant: proposed 1,800 seconds, 12 GiB authentication, separate 10 GiB identity input descriptors, 500k probes/1,000 SELECTs, 15M derived units, nine authentic solves/replays and unchanged RAM/disk safeguards, plus the detailed read/admission limits in the report. The old combined 3,600-second grant was never approved.

All authentic Phase A forecast/candidate payloads and identity databases stayed unopened during Phase B; only bounded closure/graph metadata was read. Reuse passing native test and Phase A proof evidence. No original source/forecast scan, model work, frontend, cleanup, dependencies or Git mutation is authorized by this handoff. Obtain one owner decision on the full Phase C package, bind/check the authentic controller/counters before reads, freeze every case's plans before candidate decoding, preserve uncertainty/exclusions, and stop on any genuine proof/resource failure. No effectiveness or public-release PASS is established yet.

## Current Stage 7 Lower Manhattan Phase A completed — 2026-11-27

Phase A is complete and its grant is closed; no worker is active. Resume from `artifacts/v2/stage7/lower_manhattan_phase_a_report.md` and the **current consolidated Phase B/C proposal** appended to `lower_manhattan_pilot_proposal.md`. The earlier approval request for Phase A has been satisfied; do not reactivate it or repeat its source scan. The private namespace `data/v2/stage7/lower_manhattan_phase_a_20261127_v1` retains the complete 19,492-record candidate projection, 1,680 validated planning cells, executed-code snapshots, authentication checkpoint, exact reconciliation, closure and all charges. Reuse those pinned outputs/proofs after compatibility checks.

No admission-cap extension is required for this population (508-record margin); final eligibility still needs separately authorized identity/admission work. Zero identity queries/admissions/solves/replays ran. The proposed graph remains retrospective monthly geometry, not historically available road/truck planning. Proposed Phase B/C: a fresh 3,600-second clock, at most 1,800 synthetic-preparation seconds, 12 GiB authentication, 2 GiB new disk/RSS, unchanged reserves, 19,492 identity keys, 500,000 probes/1,000 SELECTs, three capacity-20 stock-6/10/14 cases with ten total moved bikes each, and nine authentic policy evaluations. Read the proposal for all read/derived/solver caps and the exact new scientific policy. None is approved yet.

Do not reprocess original source/forecast Parquet, expand nodes/windows, implement Page 3, clean files, mutate Git or train under the closed Phase A grant. Authentic Phase B/C is conditional on a single owner decision, synthetic proof and preflight. Preserve all accepted Stage 1–6 artifacts and locked frontend pages. No broad tests were rerun because code did not change.

## Current Stage 7 Lower Manhattan Phase A preparation — 2026-11-26

Resume from `artifacts/v2/stage7/lower_manhattan_pilot_proposal.md` and `lower_manhattan_phase_a_preflight_v2.json`. Six audit amendments and the bounded profiling adapter are implemented. Eight focused synthetic tests pass; 14 combined profile/readiness tests passed before the final producer-metadata accounting addition, followed by eight affected tests passing. Reuse that evidence; no additional broad test run is needed.

Before authentic execution obtain the consolidated exact Phase A grant: 1,800 seconds, one worker, 5.1M source rows, 10.2M endpoint checks, 50M derived reservations, 115,200 forecast cells, 2 GiB source bytes, 4 GiB authentication/proof reads, 8 MiB forecast-input bytes, 2 GiB aggregate RSS/new disk, 10 GiB free disk and existing RAM safeguards. Identity examinations/queries, solves and replays remain zero. Initialize a fresh linked authorization/accounting namespace with the preflight/code hashes; never reactivate an old grant. The runner refuses existing source intents/locks and does not retry interrupted extraction automatically. Partial files and all reservations remain preserved.

Preflight read metadata and two footers only, not authentic rows. Accepted Stage 1–6 data and locked Pages 1–2 remain intact. The current graph is retrospective and not approved planning geometry. Report candidate volume/costs, then stop for the Phase B/C population, surrogate no-worsening policy, geometry and numeric decision. No authentic pilot expansion, frontend work, cleanup, downloads, dependency or Git changes occurred.

## Current Stage 7 coverage and synthetic preparation — 2026-11-24

Resume from `artifacts/v2/stage7/forecast_zone_readiness.md` and its `zone_readiness_v1.json` matrix. The authorized preparation adds `scripts/stage7_zone_readiness.py` and six synthetic checks. Nine readiness/export regressions passed. The existing cohort can support a connected research pilot, subject to explicit planning geometry and replay-volume preflight. Prefer reuse over forecast expansion. The proposed Lower Manhattan July component contains 35 IDs under a candidate 1 km rule. This is metadata connectivity, not a new accepted transfer plan.

Future authentic profiling requires a new numeric grant. The proposal covers one forecast input and one projected source scope, with zero fitting/solving/replay; its figures remain proposed. Preserve the existing 100-node/20,000-trip bounds until separately amended. All-node no-worsening is a retrospective diagnostic, never a held-out candidate selector. Ten of the 18 saved optimized configurations satisfy it, under the original synthetic-buffer limitations. Existing Page 3 station outcomes are already available through the accepted reader. Shared station/date state and a public scenario export still need implementation. Pages 1–2 and accepted Stage 1–6 objects were not edited. Earlier Stage 7 NOT_STARTED notes below describe the historical Stage 6 handoff.

## Current Stage6 final completion - 2026-11-06

Stage6 is PASS_RESEARCH_SCOPE:18 fixed scenarios,54 policy results,51 new solves/replays and exactly two new August/September scans. July was reused. Independent transfer and replay proofs, finite analytical reader/cache, all-case denominators, configuration lineage and cleanup passed. Read artifacts/v2/stage6/batch3_report.md, batch3_closure.json, stage6_verdict.json and stage7_analytical_contract.md. Earlier Batch1/2 awaiting/running notes below are historical.

Data execution took93.286s; the continuous grant separately includes preparation/tests/review. Cleanup removed426 owned test files (2,602,116 bytes), preserving284 protected files and43 reparse fixtures. All failures/counters and accepted inputs remain. Optimized rental rejections worsened in8/18 cases and never improved; full returns fell in all18. ID5788.13 remains zero-event/unmapped in all three windows and can act as a synthetic buffer. Do not claim real operational benefit or year-round verification.

Stage7 is NOT_STARTED. Its remaining release gates include sanitized rights-cleared exports, geographic limitations, tile/hosting/accessibility/security tests and UI approval; no continuously running PostgreSQL is required by this local analytical handoff. No Git mutations occurred.

## Current Stage6 Batch2 July completion - 2026-11-06

Stage6 remains IN_PROGRESS; Batch2 is PASS_RESEARCH_SCOPE for one July15 case. One scan reconciled4,993,137 source rows,2378 scoped records,2372 eligible trips and2400 offered events. All3 frozen policies passed independent transfer/event conservation and capacity checks, with zero source reparse/refit/replay on accepted-cache verification. RouteA optimized5 moves; rental rejections stayed100 and full-dock returns fell112 to107. Those are synthetic outcomes, not measured operational benefit.

ID5788.13 had zero offered events and no paired display coordinate in this source/window; it remained in the frozen synthetic graph and received the5 optimized bikes. The assumed capacity therefore acted as a buffer. Keep this limitation visible; do not infer real usability/closure or reselect nodes after outcomes. Two other IDs have paired source-reported display positions; all display rights/physical historical identity remain unverified. Planning used no coordinates.

Owner-approved forecast row amendment230,400 cumulative is fully charged; the failed115,200 remain preserved. Original runtime/other caps were not reset. Corrected worker took69.47s; full original-clock accounting includes preparation/recovery/wait. Read artifacts/v2/stage6/batch2_report.md, batch2_closure.json, july_node_quality.json and next_batch3_proposal.md. Source/authentication/cache proofs are anchored for future compatible reuse. Remaining17 cases, cleanup and Stage7 are NOT_STARTED and need the proposed new grant. Earlier awaiting/running sections below are historical; no Git mutations occurred.


## Current Stage6 Batch2 approved row recovery - 2026-11-06

Owner approved110,400 additional forecast rows (230,400 cumulative), preserving failed115,200 reservations and every other limit/original clock. The corrected selected forecast read passed; all three RouteA plans are frozen with source_rows_at_freeze=0. The July worker is continuing identity/source authentication and the single authorized extraction/evaluation pipeline. Read artifacts/v2/stage6/batch2_activation_receipt.json and local budget/worker receipts for current state. No expansion or Stage7 is authorized. Earlier awaiting-row/failed-worker notes below are historical; the original failure remains retained.


## Current Stage6 Batch2 forecast recovery boundary - 2026-11-06

The approved July worker stopped before plans, trip extraction or identity work. The accepted prediction_status/schema mapping defect is corrected; seven reader regressions pass. The failed read reserved115,200 forecast rows; only4,800 of the original120,000 remain. One corrected read of the same one-row-group file needs a linked110,400-row increase to230,400 total. No other limit increase is requested; original continuous clock remains in force. No automatic retry was launched. Read artifacts/v2/stage6/forecast_reader_recovery.json and forecast_reader_recovery_proposal.md. Prior code, failures and all reservations are retained. Batch3 and Stage7 remain unstarted; earlier running/pending entries below are historical.


## Current Stage 6 Batch 1 completion - 2026-11-06

Stage6 is IN_PROGRESS; Batch1 is PASS_SYNTHETIC_ONLY. Exact C7 optimization, deterministic heuristic, independent transfer/slack proof, frozen-plan/cache/dead-writer recovery and matched Stage5 replay are implemented. Selected forecast-member/planning-column access and explicit source-month scopes are compatibility-tested. Final focused run:49 passed in16.83s. Native solver works on tiny synthetic fixtures. Authentic trip/forecast/cache rows and identity queries remain zero.

Read artifacts/v2/stage6/batch1_report.md, batch1_closure.json, stage6_verdict.json, policy_decision_receipt.json, stage7_analytical_contract.md and next_pilot_proposal.md. Geometry/cost/weight route plus the exact July grant require one consolidated approval. Coordinate bounds do not establish paired positions. Batch2/3 and Stage7 have NOT_STARTED. Stage5 remains PASS_RESEARCH_SCOPE; immutable artifacts and earlier charges are preserved. No Git mutations or cleanup occurred. Earlier Stage6 NOT_STARTED statements below are historical.


## Current Stage 5 completion - 2026-11-06

Stage 5 is PASS_RESEARCH_SCOPE for the approved February-source recorded-ID synthetic-inventory demonstrator. All three batches are complete: one source extraction, accepted reusable cache, 12 predeclared capacity/stock/tie cases (11 new cached replays), exact exclusions and independent conservation/capacity checks. Both owner-reviewed traces are accepted. Normal accepted-reader checks passed before and after exact-path cleanup of generated synthetic test scratch. Sources, caches, accepted results, failed charges, authorizations, executed revisions and active code remain preserved.

Accepted interface: data/v2/stage5/accepted_research_v1/manifest.json. Read artifacts/v2/stage5/completion_report.md, completion_receipt.json, stage5_verdict.json, cleanup_report.json and stage6_readiness.md. The all-month audit remains metadata-only; replay covers only February source. Physical identity/calendar totals/provider timezone remain unverified; inventory/capacity/outcomes are synthetic. Stage 6 is NOT_STARTED and needs separate execution scope/budget. Earlier Stage 5 IN_PROGRESS/worker/pending entries below are historical. No Git mutations occurred.


## Current Stage 5 Batch 2 completion - 2026-11-06

Stage 5 remains IN_PROGRESS. Batch 2 is PASS_RESEARCH_SCOPE: one February source scan reconciled 1,219,444 rows, 1,045 scoped records, 1,043 eligible trips and 1,055 offered events. Independent replay validation found zero conservation/capacity violations; immutable event-cache and normal accepted-cache reuse passed with zero source reparse. Both owner trace reviews remain accepted. The authentication-only guard recovery preserved completed proofs, the incomplete hash charge, original grant clock and all prior accounting. No source re-extraction occurred.

Read artifacts/v2/stage5/batch2_report.md, batch2_closure.json and next_batch3_proposal.md. The local accepted cache is under data/v2/stage5/batch2_february_v1/event_cache/. The 24-month audit is metadata-only; authentic replay scope is February source only, with provisional timezone and unverified physical identity/calendar totals. Batch 3 and Stage 6 have NOT_STARTED. No cleanup or Git mutations occurred. Earlier active-worker and pending-Batch 2 sections below are historical.


## Current Stage 5 Batch 2 activation - 2026-11-06

Owner authorized the conditional February pilot. Metadata preflight and 13 focused adapter/publication tests passed; reuse the 37-test Batch 1 evidence and recorded owner acceptance of both traces. One sequential worker is authenticating pinned source/identity inputs under a separate 3,600-second continuous grant. Fixed origin: 2026-02-15T05:00Z; three ordered frozen IDs: 6140.05, 5788.13, 6233.04; capacity 20 and stock 10 each. No repeat extraction is authorized. Read artifacts/v2/stage5/batch2_activation.json and local data/v2/stage5/batch2_february_v1/budget.json. Batch 3 and Stage 6 remain unstarted. Earlier Stage 5 NOT_STARTED/Batch 2 pending entries below are historical.


## Current Stage 5 Batch 1 completion - 2026-11-06

Stage 5 is IN_PROGRESS. Batch 1 synthetic implementation is complete: 37 focused tests passed; two immutable toy replay traces passed independent conservation/capacity validation and accepted-cache checks. The 24-month compatibility audit used JSON metadata and file sizes only; all months matched the examined contracts. Trip-level correctness, current payload integrity and all-month replay remain NOT_VERIFIED by that audit. Authentic trip rows/bytes and identity queries are zero. Owner accepted both traces on 2026-11-06; see artifacts/v2/stage5/owner_trace_acceptance.json. Batch 2, Batch 3 and Stage 6 have not started. Stage 4 remains PASS_RESEARCH_SCOPE.

Read artifacts/v2/stage5/batch1_report.md, batch1_closure.json, stage5_verdict.json and metadata_compatibility.json; review artifacts/v2/simulations/two_trace_review.md. The approved amended kickoff is preserved in data/v2/stage5/batch1_synthetic_v1/approved_kickoff.txt. Runtime/failure accounting and accepted toy manifests remain local and retained. No cleanup or Git mutations occurred. Earlier sections describing Stage 5 as NOT_STARTED are historical and superseded by this entry.


## Current Stage 4 completion - 2026-11-06

## Current Stage 7 local Explore review — 2026-11-09

The September pilot and separately approved 24-month coordinate catalog passed. The map-first Explore candidate passed local desktop and narrow-screen verification and is ready for design review. Of 2,674 searchable IDs, 2,635 have a point inside the local NYC map in at least one month. See the [local closeout](../artifacts/v2/stage7/explore_local_closeout.md) for evidence and startup instructions. Public release and display rights remain open.

The owner-approved all-station export and Explore candidate are ready for local design review. See the [local closeout](../artifacts/v2/stage7/explore_local_closeout.md) for the review URL, restart command, resource accounting and validation. Keep the working pages until design approval. Historical identity and public geometry rights remain unverified.

Stage 4 is PASS_RESEARCH_SCOPE for SOURCE_SNAPSHOT_RECORDED_IDS_V1. All 577 development, 61 calibration and 92 test partitions are accepted. The 48 interval groups passed support/rank checks; 10,598,400 test forecast cells were checked exactly, with 10,543,200 eligible labels and 55,200 declared boundary exclusions. Test MAE: arrivals 5.2274 and departures 5.2027; empirical interval coverage 79.807% and 79.892%. Normal accepted-reader/cache checks passed with zero source reparse. Cleanup review is complete: zero eligible deletions; required original DB/WAL proof anchors retained. No worker remains active. Stage 5 is NOT_STARTED and requires separate authorization.

Accepted manifest: data/v2/stage4/recovery_20261104_v1/accepted_research_v1/manifest.json (SHA-256 53b8bd47f54a11a064066d3d14887950ea797247da217b2e48ac5126c6efdbd2). Closure: continuation_20261105_v2/execution_closure.json. Read artifacts/v2/stage4/completion_report.md, completion_audit.json and cleanup_report.json. Earlier current/stopped/live sections below are historical. V1, accepted Stages 1-3, all prior charges and local work remain preserved; no Git mutations occurred.


## Current Stage 4 linked completion - 2026-11-05 night

Owner approved 14,400 additional seconds only. Versioned authorization, prior accounting, frozen code and launch evidence are in data/v2/stage4/recovery_20261104_v1/continuation_20261105_v2/. Worker PID 13516 was observed live. Reuse 61 calibration and 69 test checkpoints, then complete the remaining 23 tests and authentic scientific acceptance. All cumulative processing/authentication and physical limits remain unchanged. Cleanup and final handoff remain pending. Earlier stopped/live entries below are historical.


## Current Stage 4 boundary - 2026-11-05 evening

The holdout continuation grant expired at 19:20:33 IST. Worker PID 8472 is no longer present and session 6961 returned exit code 1; the exit cause is not verified. Calibration completed all 61 partitions and 48 support groups. Test has 69 complete partitions through September 7 at 04:00Z, with no September 8 source intent. Scientific acceptance and cleanup remain pending. No restart is authorized under the expired grant. The consolidated proposal requests 14,400 additional seconds only; physical and cumulative processing/authentication limits remain unchanged. See artifacts/v2/stage4/holdout_recovery_20261105.json and holdout_completion_recovery_proposal.md. Earlier live-worker entries below are historical.


## Current Stage 4 holdout continuation - 2026-11-05

The owner approved the linked continuation grant: 28,800 additional seconds and 8 GiB additional authentication, with unchanged processing and physical ceilings. Authorization and preserved prior accounting are in data/v2/stage4/recovery_20261104_v1/continuation_20261105_v1/. Worker PID 8472 was observed active at this update. Development, validation selection and final models are reused; no refits or development replay are authorized. Calibration, frozen test, scientific acceptance and authorized post-acceptance cleanup remain incomplete. Earlier checkpoints below are historical.


## Current Stage 4 checkpoint - 2026-11-05

The recovery worker exited at its approved runtime ceiling. All 577 development partitions, rolling validation, and frozen selection and final predictors were recorded. The pending failure receipt data/v2/stage4/recovery_20261104_v1/failed_full_1793832171907423300.json.pending records the ceiling and counters; preserve it. Calibration, frozen test, scientific acceptance and post-acceptance cleanup remain incomplete. The recovery grant expired; verify checkpoint compatibility and obtain a separate numeric authorization before authentic processing. Earlier live-worker entries below are historical.


## Exact Stage 4 sample recovery verified - 2026-11-04

recovery_20261104_v1/recovery_verified.json records PASS_EXACT_MIGRATION.
The 138 committed-prefix members were replayed under the linked recovery
grant and their full sample tables and checkpoint markers compared exactly
against the preserved original DuckDB/WAL. The compact replay database is
now continuing remaining development, with no second sample copy.
Worker session 55886 remains active. Stage 4 is IN_PROGRESS_FULL_AUTHENTIC;
validation, calibration, frozen test, scientific acceptance and cleanup remain.
Original and failed-attempt accounting remain retained.


## Stage 4 recovery replay running - 2026-11-04

Recovery uses the linked grant in `data/v2/stage4/recovery_20261104_v1/`.
The resource-monitor file race was fixed; interrupted part_0025 evidence and
locks were retained under interrupted_* filenames. Prior charges remain.
Current observed replay progress: 47/138 committed members.
Worker PID 34136 (launcher 31668), session 55886. Exact comparison is pending;
Stage 4 is IN_PROGRESS_RECOVERY_REPLAY, not PASS. Earlier blocked entries
are historical. No Git mutations or Stage 5 work.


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


## Stage 4 live-state correction - 2026-11-04

Direct process inspection found no PID 31476 or Python worker. Last checkpoint:
138/577 development partitions. Termination reason NOT_VERIFIED. The original
wall-clock authorization has expired. No restart, source reads, cleanup or
counter resets performed. Stage 4 BLOCKED_RUNTIME_AUTHORITY; a versioned runtime
recovery grant and authenticated checkpoint review are required. Preserve all
prior evidence. See artifacts/v2/stage4/recovery_observation_20261104.json.
Earlier worker-live statements are historical.


## Full Stage 4 worker started - 2026-11-02

The frozen, authorized full-stage worker is live (PID 31476; execution session
66716). Preflight passed after 52 affected integration checks and two final
lineage checks. Development processing has started under the original four-hour
clock; approximately 11,905 seconds remained at launch. Root:
`data/v2/stage4/full_stage_20261102_v1/`. No parallel worker or counter reset.
Monitor approximately every 20 minutes or on a material failure/completion.
Candidate completion is not acceptance; final audit and scoped cleanup remain.
Earlier not-started statements below are historical.


## Stage 4 full grant approved conditionally - 2026-11-02

Owner approved the amended policies and full-stage limits. The new grant is
`data/v2/stage4/full_stage_20261102_v1/authorization.json`. Its four-hour clock
starts at authorization creation and includes remaining integration/tests and
all later execution/recovery/cleanup. Authentic expansion has NOT launched;
synthetic full-controller/holdout integration and preflight remain required.
Grant A stays closed. Earlier pending-approval entries below are historical.


Stage 4 calibration support preparation: explicitly supplied pair/origin/day/ID
thresholds now gate finite interval use independently of mathematical rank
availability. Affected synthetic checks passed (19 tests, 4.57 seconds). Proposed
production thresholds remain unapproved and no authentic calibration/test labels
were accessed. Full-stage integration and numeric/scientific approval are pending.


Remaining Stage 4 proposal amended after review: per-direction validation
selection, fold-specific label maturity, explicit read accounting, unproven
four-hour ceiling, and proposed practical calibration support gates. Proposed
recovery caps are now 10 fits, 2,000,000 training samples and 33,448,320 prediction
cells; other proposed caps are unchanged. None of these limits is authorized.
Synthetic workload/holdout primitives passed 18 affected checks in 1.24 seconds.
Full controller integration remains pending; Grant A stays closed and unchanged.
No authentic expansion, test/calibration access, cleanup or Git mutation occurred.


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

## Current Stage 4 implementation - 2026-11-02

Stage 4 monitor correction: regression tests exposed a stopped watchdog on
subsequent reads and unintended stopping of a caller-owned watchdog. Consumer
monitor restart/ownership is now corrected. The combined affected synthetic suite
passed 33 tests in 24.84 seconds. No authentic processing occurred. Numeric Grant A
and proposed scientific choices still require explicit owner approval.


Stage 4 publication/comparison foundation: 30 focused tests passed in 18.73 seconds
and one end-to-end synthetic integration test passed in 4.20 seconds. Abrupt-exit
checkpoint recovery and separate-grant bundle reading are verified on fixtures.
Artifact acceptance is not scientific Stage 4 acceptance. The authentic pilot
runner, exact Grant A approval and real-data evidence remain pending.


Stage 4 synthetic continuation: model-contract, calibration, consumer and collection
checks passed together (21 tests, 14.11 seconds). Origin-frozen history and mature
training labels are enforced; unavailable finite-sample ranks remain insufficient.
No authentic reads/fits or holdout access. Publication/comparison/recovery integration
and the proposed authentic numeric grant remain pending.


Stage 4 is IN_PROGRESS_SYNTHETIC_FOUNDATION under the owner-approved kickoff.
The separate consumer-accounting path passed focused synthetic tests (8 passed
including the existing collection-reader check). Frozen Stage 3 code is unchanged.
No authentic Stage 4 payload reads, fits or holdout execution have occurred.
Policies and exact Grant A limits are proposed in
`artifacts/v2/stage4/next_pilot_proposal.md`; authentic execution requires approval.
The active goal covers full Stage 4 acceptance and scoped cleanup; it is not complete.
Earlier stage-status and authorization statements below are historical.


## Current Stage 3 verdict - 2026-11-02

Stage 3 is **PASS_RESEARCH_SCOPE**: all 577 development partitions are accepted,
with 2,769,600 feature rows and 66,470,400 candidate leads. The owner accepted
the two-origin review. Common-population baseline denominators reconcile across
all 194 groups. Calibration and test outcomes remain withheld.

The accepted, pinned logical collection and evidence are recorded in
`artifacts/v2/stage3/full_stage_report.json`. Post-acceptance cleanup removed
only the owned reader trial (247,199 bytes); source data, accepted outputs,
proofs, accounting and recovery dependencies remain. Physical-station identity,
calendar totals and provider timezone remain unverified. Stage 4 is NOT STARTED
and requires separate authorization. Historical status sections follow.
## Historical: Full Stage 3 execution authorized � 2026-11-02

Owner approved the full contract and limits. The original eight-hour clock includes
controller tests and is not reset at launch. Controller preflight: 13 passed.
One sequential 577-partition worker is launching; no parallel processing.
Evidence and shared accounting: data/v2/stage3/full_stage_20261102_v1/.
Stage 3 remains IN_PROGRESS; human review and post-acceptance dependency-checked
cleanup remain closure gates. Earlier missing-grant statements below are historical.


## Historical: Full-stage clarification � 2026-11-02

Proposal and machine-readable limits/contract updated with the five review points.
No Stage 1/2 rework is indicated. Pilot overlap was intentional; cache reuse added
zero source rows. Full Stage 3 remains unfinished, with no full-stage numeric
authorization recorded and owner review still pending. Do not claim completion.


## Latest all-ID Stage 3 expansion � 2026-11-02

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

## Earlier execution checkpoints

## Latest authentic Stage 3 pilot � 2026-11-02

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

## Historical implementation checkpoint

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
passed separately in the original environment. The final 12 affected feature/artifact
checks passed after row-level lineage additions; these overlap the 38. Tests
are synthetic only.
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


## Accepted Stage 2 historical checkpoint — 2026-11-01: PASS_RESEARCH_SCOPE (V3)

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

## Historical checkpoints — superseded by the V3 acceptance above

## Historical authorized V3 execution — 2026-11-01

The owner approved one bounded authentic repair and post-PASS cleanup. Numeric
authorization, fresh accounting and metadata-only preflight are under
`data/v2/stage2/full_stage_20261101_v3/`. Preflight passed bounded feasibility:
150,844,846 nominal source reservations and 3,957,038,552 leading derived
reservations fit the grant. Estimated peak new storage is 13,076,727,144 bytes;
this is not measured output sufficiency. Caps remain unchanged, with 60 seconds
conservatively reserved for prelaunch work and no refunds. Prior v1/v2 artifacts
and charges remain intact. Stage 2 is IN_PROGRESS_REPAIR; no Stage 3 authority.
The synthetic-only authorization statements in earlier entries are historical.

## Historical repair boundary — 2026-11-01

Stage 2 is **IN_PROGRESS_REPAIR**. Full-stage v1/v2 PASS claims below are historical
and withdrawn; do not use their cohort/panel files without compatibility proof.
Preserve accepted Stage 1, valid limited pilot/benchmark proofs, prior failures,
executed-code evidence and every reservation. Known v1/v2 source reservations:
318,441,533; actual historical reads remain uncertain. No closed allowance is
active authority. Implement/test the versioned production path with synthetic
fixtures only, then request a separate authentic numeric grant. No Stage 3.

V3 implementation is ready for bounded authentic preflight, not execution.
Entry point: `scripts/stage2_repair_v3.py`; reducer:
`src/v2/data/stage2_repair.py`. Legacy CLI launches are retired. Do not initialize
authorization/accounting until a new numeric grant is explicitly approved.
Fresh verification: 69 focused tests passed in 45.23 seconds, including exact
Python-reference cell/cohort comparisons, independent endpoints, bounded/unbounded
time masks, incomplete-source NULLs, future mutations, SQLite pinned decisions,
abrupt process exits, accounting-preserving recovery and stale-code refusal.
Training recovery is keyed to its actual transformation; final lookup uses an
exhaustive, per-generation checkpointed exceptional-key scan, not a sample.
Normal accepted reads can stream batches rather than materializing the full panel.
All v1/v2 accounting and artifacts remain historical; no authentic V3 run occurred.


## Stage 2 audit and repair complete: authentic research scope panel accepted (v2) — 2026-11-01

Stage 2 research scope is verified and complete with verdict PASS_RESEARCH_SCOPE.
Prior attempt full_stage_20261031_v1/ is marked SUPERSEDED; full_stage_20261101_v2/ is the authentic accepted version:

- Accepted manifest: data/v2/stage2/full_stage_20261101_v2/accepted_research_v2/manifest.json (SHA-256 ed7b823794de09807075a1e4d68a57d986863daa8c3f2858b9e102b5b4189a79)
- Accepted panel: data/v2/stage2/full_stage_20261101_v2/accepted_research_v2/station_hours.parquet (3,504,000 rows, 17 columns)
- Quality summary: data/v2/stage2/full_stage_20261101_v2/accepted_research_v2/quality_summary.json (directional breakdown summing to 92,085,994 departures and arrivals)
- Validation receipt: data/v2/stage2/full_stage_20261101_v2/stage2_validation.json (SHA-256 6fdd62afbf84b6320e9282a5f033a67380b06a07acbdb968a135c2bba3809afa)
- Quality ledger: data/v2/stage2/full_stage_20261101_v2/quality_ledger.json (monthly directional counts and collection root binding)
- Budget & accounting: data/v2/stage2/full_stage_20261101_v2/budget.json (status PASS_RESEARCH_SCOPE)
- Frozen training cohort: data/v2/stage2/full_stage_20261101_v2/training_cohort.json (100 stations, hash 1034ae4d3d0f17e1483408cce634c904f9597cabd8849984794a1428f63a9f73)
- Lineage binding: Collection root SHA-256 44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc
- Verification: 56 distinct Stage 2 tests pass (tests/v2/). Cache reader tested and verified.

Handoff Boundary:
Stage 2 research processing is fully closed. Do NOT rerun completed passes or reparse raw ZIP/CSV data.
Do NOT start Stage 3 work without explicit owner authorization.
Preserve all uncommitted files, branches, accounting receipts and failure logs.

Documentation clarification, 2026-10-30: both benchmark paths share reducers, so
their matching outputs prove equivalence. Reference tests independently support
only the cases covered; full-history correctness remains unverified. April/May
pilot grant/accounting/scope pointers and dated instructions below are historical,
not active execution authority. Full-stage limits remain proposed, Stage 2 remains
IN_PROGRESS and full-history execution remains unstarted. Preserve all receipts
and counters; this clarification authorizes no execution.

## Benchmark complete; stop before full Stage 2 execution — 2026-10-29

Read `artifacts/v2/stage2/native_benchmark_report.md`, its validation JSON and
the revised `full_stage_execution_proposal.md`. The approved benchmark grant is
closed under `data/v2/stage2/native_benchmark_20261029_v1/`; do not relaunch its
source phases. The worker exited 0 and all A/B summary comparisons passed.

Prefer native two-pass aggregation: 26.611 versus 32.433 core seconds on the
fixed sample. Reuse valid byte proofs and compact reconciliation outputs.
Production must use bounded training partitions and prove complete pinned label
decisions; the benchmark's final identity population was only 2,000 selected keys.
No real cohort, full-snapshot eligibility or forecast result was established.

The corrected authority is budget.json plus accounting_correction.json: 78 SELECTs,
not the historical result's 74. Original execution files and failed charges are
preserved. Five affected regression cases passed after the fix; independent
recheck was unavailable because the reviewer hit its usage limit. No authentic
query/source scan was repeated to fix accounting. Reporting resumed after the
closed grant without starting another job or extending resource authority.

Full-stage source reads reduce to nominal 150,844,846. Proposed limits are now
eight total hours, 2-GiB aggregate RSS, 16-GiB new disk, 165-million source
reservations, 330-million endpoint projections, 500-million derived-row reads
and 16-GiB hashes; remaining exact safeguards are in the proposal. These limits
are NOT approved by benchmark acceptance. Stop here pending a full-stage grant.

## Stage 2 completion approved in scope; consolidate new resource authority — 2026-10-29

The owner has approved completing the research stage. Read
`artifacts/v2/stage2/full_stage_execution_proposal.md` for the concrete new grant
and predeclared training policy. Do not interpret the older pilot-only boundary
as revoking this new scope approval; do not interpret that approval as permission
to reset closed counters or invent numeric resource increases.

Full-history sizing used manifests, file sizes and Parquet footers only. No
authentic source or identity rows were processed and no new worker started.
Stage 2 remains IN_PROGRESS. The remaining launch decision is the single proposed
numeric grant/policy table. After approval, implement the bounded native training
and label-decision paths, pass focused equivalence/recovery tests, then execute
and publish only under that separate immutable grant. Do not begin Stage 3.

## Single research pilot closed successfully; no expansion — 2026-10-29

Read `artifacts/v2/stage2/research_pilot_report.md`, its JSON validation summary
and the current verdict. The private final budget is
`data/v2/stage2/research_pilot_20261028_v1/budget.json`, status
PASS_RESEARCH_PILOT_ONLY. Worker PID 38556 exited 0; its ownership record and all
checkpoints remain preserved. Do not restart the source scan or reuse its row
allowance: all 8,555,249 authorized physical reservations are consumed.

Accepted manifest SHA-256 is
`3a5735848e0e2a4554a31e59862129db807383f70fc010eca31874b2b64b19db`.
Eight typed research cells passed exact scoped reconciliation, authenticated
cache reuse and a normal post-acceptance public read. There were 98 scoped
occurrences, 196 endpoints, 47 SELECTs and 2,332 key-generation probes. No original
physical-station/calendar-total count became verified; all eight remain NULL.

Stage 2 is IN_PROGRESS. Next, propose measured full-stage resources and bounded
training-only reconciliation/compact-ledger storage. Training-source membership
and its projection/correction vintage must remain independent of final global
label decisions. The fixture proof is complete; no authentic cohort was frozen.
The full panel and full-scope reconciliation remain unexecuted. The pilot's
4-hour/6-GiB limits are not a proven full-stage envelope. No further processing,
cleanup, dependency/Git/database change or Stage 3 is authorized. Earlier entries
are historical; they do not reinstate the old provider-only research blocker.

## Historical: research contract and conditional April/May pilot — 2026-10-29

Use ADR-0011, the current non-historical section of `next_pilot_proposal.md` and
`data/v2/stage2/research_pilot_20261028_v1/authorization.json`. The latest owner
instruction authorizes the single pilot once amendments and focused synthetic
gates pass. No provider identity/partition proof is needed to claim this narrower
research count; the original target remains unverified/NULL. Closed source and
metadata grants remain closed, with unchanged failures and counters.

Source scope pins selected April/May objects and the final collection's correction
vintage. Training membership must use predeclared training-source objects, project
own endpoints before the cutoff, then reconcile only that training projection.
Never feed final/global conflict decisions or later activity into cohort selection.
Real cohort freezing and full Stage 2 expansion remain unstarted. The pilot uses
the predeclared raw ID and windows, all final pinned identities for label decisions,
reason-specific independent endpoints and the exact current caps. Prove synthetic
leakage/scoping/recovery controls before launch; do not reread completed sources
or reset reservations after failure. Report research-pilot evidence only.

## Ready-to-review ADR-0011 and Stage 2 resume sequence — 2026-10-28

Read proposed `docs/adr/0011-snapshot-scoped-recorded-id-research-target.md`
and the top of `artifacts/v2/stage2/next_pilot_proposal.md`. The owner requested
this concrete package; it is not an accepted target/grant. One consolidated
approval is needed for the precise contract, training choices and bounded
implementation/pilot sequence. Do not restart research or create another roadmap.

On acceptance: apply the named canonical amendments, implement the research
schema/quality/cohort/scoped lookup seams, run focused fixtures, then one April/May
pilot within the stated caps. Keep old known-ID production counts NULL where
unsupported; new snapshot counts require their own target/scope lineage.
No physical-station, calendar-total, live-inventory or measured-impact claims.
No full Stage 2 PASS from a small pilot; no unbudgeted full-history expansion.

Existing code still uses the original target and blanket unresolved quarantine
branch; implementation has not been relabelled or silently switched. Prior 35
tests remain historical foundation evidence, not new-target validation. V1,
Stage 1, all failures/counters and closed acquisition receipts are preserved.
Status remains BLOCKED pending the contract/grant decision. No provider message,
network request, data scan, dependency/database/Git change or Stage 3 occurred.

## Scoped lookup recommendation and corrected acquisition history — 2026-10-28

Read `artifacts/v2/stage2/lookup_and_evidence_routes_review.md` for the current
lookup/evidence-route recommendation. Acquisition proposal text is historical;
its completed receipt remains unchanged. Stage 2 is BLOCKED; no new target,
contact, metadata request or pilot is authorized.

The 205-million key-probe number was an all-input worst-case bound. Prefer a
conservative pilot scope filter before existing `_classify`/`_lookup`, with all
final pinned generations still included for late conflicts. Proposed limits:
50,000 scoped occurrences, 1.2 million probes, 2,400 SELECTs. Owner must approve
this scoped reporting basis; it is not full-month Section G reconciliation.
Authentication remains expensive: unchanged `_chain` hashes 26.74 GB once.
No actual throughput/selectivity is measured, and four hours is not guaranteed.

Recommend one focused provider evidence request/assessment, with no message sent
here. An explicitly amended research target is a fallback requiring changes to
forecast/cohort/map/simulator/acceptance claims and an owner-approved ADR. Both
routes and necessary decisions are consolidated in the review; neither is adopted.

## Metadata acquisition finished; evidence route decision needed — 2026-10-28

The separately approved metadata grant is CLOSED_NO_MATCHING_CAPTURES. One CDX
request returned HTTP 200 / zero entries / 3 bytes, index hash
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570.
No captures, retries, access bypasses or new trip reads. This result covers only
the exact queried URL/date range, not all possible historical archives. Read
`artifacts/v2/stage2/historical_metadata_acquisition_v1.json` and the current
section of `historical_evidence_review.md`; prior 429 attempts remain intact.

No admissible mapping/interval for `5276.04` or archive cross-month contract was
obtained. Production counts remain NULL/ineligible and Stage 2 remains BLOCKED.
Recommend obtaining the two provider documents using the unsent questions.
If unavailable, the owner may authorize drafting an explicit source-snapshot
research-target amendment; it would change target/gate claims, not prove the
existing contract. Do not implement it, send messages or launch a pilot without
the appropriate separate approval. No real cohort freeze, Stage 3 or Git action.

## Owner-amended Stage 2 proposal; no pilot — 2026-10-28

Use the current amended `artifacts/v2/stage2/next_pilot_proposal.md`. Full-hour
eligibility is approved; partial hours retain diagnostics/NULL targets. Quarantine
must be reconciled by reason against independent endpoints, not by row status.
Foundation code is unchanged and its blanket unresolved-row branch is explicitly
not production policy. Training values are provisional; mapped relocations must
not be excluded merely for having multiple station versions. No cohort freeze.

Exact pilot counts refer to 8,555,249 physical source occurrences, not eligible
canonical rows. The conditional grant now specifies durable physical-read and
identity-query accounting; unused/failed reservations remain charged. It still
requires explicit numeric approval after evidence passes.

Two bounded metadata-only Wayback queries failed HTTP 429, recorded in
`targeted_evidence_discovery.json`. No capture payload, historical mapping or
archive contribution contract was obtained. Follow only the narrow acquisition
proposal in `historical_evidence_review.md`; no broad research, retry bypass,
provider message or authentic pilot is authorized. Stage 2 remains BLOCKED.

## Stage 2 continuation: evidence and conditional approval pending — 2026-10-28

Current verdict: **BLOCKED**, with the synthetic foundation complete. Read
`artifacts/v2/stage2/historical_evidence_review.md` and the consolidated decision
section of `next_pilot_proposal.md`. Primary documentation inspection did not
produce a time-valid identity registry for `5276.04` or an archive-partition
contract sufficient to prove contributing-event coverage. Do not infer either
from current GBFS, trip extrema, names, coordinates or archive names.

One approval request now combines conservative scientific policies, proposed
training thresholds and the conditional 14,400-second / 2-GiB-RSS / 6-GiB-disk
pilot grant. The proposal retains exact row/authentication caps and fresh Stage 2
accounting. It authorizes no full-history expansion by itself. Even after budget
approval, do not scan until historical mapping and partition evidence is accepted.
If absent, report the missing document rather than repeatedly parsing data.

No real-data work or tests were repeated. Prior 35 focused foundation tests remain
historical passing evidence; no fresh pass is claimed. Source-safe documentation
was updated, with pre-change copies in ignored
`data/v2/stage2/evidence_review_20261028/`. V1, accepted Stage 1 objects and all
old accounting remain untouched. No downloads, ZIP reparsing, cleanup, dependencies,
PostgreSQL/Git mutations, provider messages or Stage 3.

## Stage 2 synthetic foundation; authentic pilot not authorized — 2026-10-28

Continue from `docs/superpowers/plans/2026-10-28-stage2-foundation.md`, updated
with all seven audit recommendations. `docs/STAGE2_FOUNDATION.md` maps contracts
to code and records unresolved science; the single next-pilot proposal is
`artifacts/v2/stage2/next_pilot_proposal.md`. Stage 2 remains IN_PROGRESS.

Fresh focused validation: 35 passed in 3.52s, new Stage 2 fixtures plus existing
DST tests. Publication tests cover abrupt process exit, descriptor recovery,
unknown/live-writer refusal, immutable cache inputs and exact projection checks.
Independent review found an empty-stream identity-overlap defect; it was fixed
with an unaffected-hour regression. Final focused review has no outstanding
Critical/Important findings. Results and sampled costs are recorded in
`artifacts/v2/stage2/stage2_verdict.json` and the ignored foundation workspace.
Do not rerun successful Stage 1 full-data checks or old regression suites just
to refresh their dates. V1 and accepted Stage 1 artifacts/counters are preserved.

No real reader was invoked. Metadata-only inspection found 24 manifests and
26,740,230,118 declared payload bytes; all identity deltas declare
10,421,243,904 bytes. Existing `read_collection` authenticates the whole chain
before yielding. The proposed selected-object adapter and authentic budget are
not implemented/approved by this foundation. A small output window does not
authorize an unlimited authentication/scan.

Next consolidate decisions on historical evidence/partial hours, quarantined
counterparts, real cohort policy and archive-partition coverage, then approve
one numeric pilot grant. If evidence is unavailable, stop before scans. Keep
Stage 0 CONDITIONAL_PASS, Stage 1 source-ingestion PASS, provisional timezone and
NULL production counts; no Stage 3 admission is implied. No downloads, cleanup,
dependencies, PostgreSQL or Git operations are authorized here.

## Stage 1 closed; Stage 2 proposal only — 2026-10-28

**Stage 1 PASS** applies to canonical-source ingestion under master Section F.
All 24 source months and 92,085,994 occurrences are admitted SOURCE_SNAPSHOT_ONLY.
The final collection SHA remains
44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc;
cumulative reservations remain 100,743,000. No accepted bytes, manifests, old
grants or failure counters were changed.

The remaining CLI gap is closed by a read-only, pinned `verify-ingest` receipt
mode. It authenticated the existing 24-month proofs and 48 payload descriptors;
zero payload bytes rehashed, zero source rows scanned/parsed, no identity query
or rebuild. It rejects changed payload metadata, incompatible proofs and legacy
ingestion options. See `STAGE1_INGESTION.md` for the exact command.

Fresh focused tests: 42 passed in 1.96s (CLI/archive/DST). Prior 336 V2 / 113 V1
tests and full integrity/identity proofs were reused for unchanged code. Do not
rerun those successful data checks for another timestamp. Read
`artifacts/v2/ingest/stage1_closure_report.md` and `stage1_closure_validation.json`
for requirement ownership, exact evidence and execution limitations.

Stage 0 remains CONDITIONAL_PASS; Stage 2 NOT_STARTED. The next owner proposal
should cover historical identity and contributing-event-window evidence with
quality-aware station-hours. Current IDs are not historical validity proof;
unknown coverage is NULL, not zero. Production labels and affected Stage 3/4
artifacts remain ineligible where evidence is missing. No gate was weakened.

Canonical/derived analytics stay local and versioned. PostgreSQL remains V1's
unchanged store and an optional local V2 serving mirror only when justified.
No full canonical-trip duplication or always-on public backend is required.
Later static exports need rights, lineage, size and hosting checks. No database
write, download, cleanup, migration, new dependency, Git change or Stage 2 work
was authorized or executed by closure. Earlier entries below remain historical.

## Final Batch 3 handoff — 2026-10-28

Batch 3 is complete as **SOURCE_SNAPSHOT_ONLY**. All 24 target months are accepted
and closed, final source rows 92,085,994, reservations 100,743,000. Final manifest
SHA 44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc.
Fresh V2 regression 336 passed; V1 compatibility 113 passed. Independent review
has no Critical/Important issues. Post-test authentication passed for all 24
generations, with zero source CSV rows and unchanged counters. Registered
cleanup passed with no eligible files; required provenance and failed evidence
were retained. No active ingestion worker or automatic continuation is needed.

Read `artifacts/v2/ingest/batch3_validation.json`, `batch3_inventory.json`,
`batch3_execution_report.md` and `batch3_final_review.md`. The small validation
record links exact private proofs and receipts; do not rerun completed ingestion,
identity builds or independent comparisons. The one-line all-closed guard fix
is tested. Original executed-code capsules and failure accounting remain intact.

The older `docs/STAGE1_INGESTION.md` checkpoint is historical; it is outside
Batch 3's approved companion list and was left unchanged. This handoff, project
status and verdict describe the current checkpoint.

Stage 0 stays CONDITIONAL_PASS; Stage 1 stays IN_PROGRESS pending its remaining
admission work. Historical station identity and calendar completeness remain
NOT_VERIFIED, production eligibility NULL, provider timezone unconfirmed. Do
not treat snapshot counts as production labels or forecasting skill. Stage 2,
further data experiments, Git changes and publication need their own scope.
No later-stage execution was started by this goal.

## All 24 months closed; batch closeout only — 2026-10-28 16:07 IST

September recovery accepted and closed at epoch 1793183003.5930765, manifest
44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc.
Charged recovery 8,646.134s, zero downloads/new CSV rows. Cleanup/24-generation
reader checks passed in 2,179.291s. Source rows 92,085,994; reservations
100,743,000 including all failures. All 24 snapshots are SOURCE_SNAPSHOT_ONLY.

The worker exited after acceptance because execute() used the last monthly raw
variable when all months had been skipped as already closed. This UnboundLocalError
is preserved in failures/logs; no data integrity failure occurred. Focused RED
reproduced it, then the root guard was changed to BatchGuard(ledger, work_root,
[]). Relevant batch regressions: 53 passed in 3.36s. The new close_batch.py
preflights every closed handoff and freezes v4 -> v5, then invokes only the
all-closed path. Actual processing PID 4264 (launcher 20284) started 16:05:16;
16:07 live, empty stderr. Do not restart monthly ingestion or edit frozen v5.

After result.json and process termination, complete fresh final regression tests,
one read-only independent review, post-test exact registered cleanup/authentication,
final reporter and requirement-by-requirement goal audit. Root cleanup is not yet
complete. Original aggregate/physical limits and Stage 2 stop remain unchanged.

## September replacement approved and launched — 2026-10-28 13:36 IST

Owner closed WinZip Background Tools; available RAM measured 8,383,770,624 bytes
(7.81 GiB), and no WzBGTools64 process remained. Owner explicitly approved the
one replacement build and dependency-checked end cleanup. Grant
month_recovery_202609_v1.json is 1,906 bytes, SHA
ffbb362be8d3bdf4f4fdd20c149578171a7e715118907613e105886eb1b93a3d:
14,400 seconds including preparation since conservative epoch 1793174358,
deadline 1793188758 (17:29:18 IST), zero new source rows/downloads, unchanged
original aggregate and physical limits. Original failed budget and identity
remain pinned; no counter resets or failed-work refunds.

Focused synthetic recovery validation: 28 passed in 1.78s, receipt
september-recovery-green-v2.json. The prior collection failure exposed a launcher
syntax error; it was fixed before real-data launch and its receipt is retained.
The producer and original library are unchanged. Existing July recovery flow is
reused with September scope, v3-to-v4 executed-code lineage and retained August
parent. One launcher PID 19000 has one actual processing child PID 39688, started
13:34:42 IST. At 13:36 it was live in input authentication with empty stderr.
Do not launch another worker. Source parse and ordering will not be repeated.
End cleanup remains limited to dependency-checked disposable owned artifacts;
required source objects, provenance, failed identities and accounting remain.

## September resource stop after successful resume — 2026-10-28 13:25 IST

Actual worker 37540 is now absent; no other Python worker was observed. The
durable September resource_stop.json reports available-RAM reserve exhaustion
at 13:16:27 IST (475,430,912 bytes available, below the 536,870,912-byte floor),
not a timestamp or data-integrity failure. Guard sampled peak processing RSS
571,215,872 bytes and minimum free disk 75,859,423,232 bytes; these are sampled
measurements, not continuous guarantees. It exits via os._exit(124), explaining
the empty stderr and lack of an outer failure-log entry. Preserve that receipt.

All five September members reached EOF with valid CRC/hash: 4,982,855 canonical
rows; 4,987,000 reservations retained. Source Parquet (880,172,595 bytes), original
source proof and ordered proof are complete. Raw wall-time parsing was
46,284.031 seconds, including the approved 45,471.691-second suspension; active
parse duration was approximately 812.340 seconds. Ordering passed in 191.091s.

The interrupted identity file is 126,140,416 bytes; last durable progress was
1,114,112 records. No identity_descriptor.json exists, and the approved library
explicitly treats a partial identity build as non-resumable. Do not reopen it
as an accepted output or silently allocate a replacement. Keep source proofs,
failed identity, stale writer locks, executed-code lineage and every charge.

At the diagnostic sample, available RAM was 165,367,808 bytes; WzBGTools64 PID
43168 used approximately 8,123 MiB working set. No applications were closed.
Next decision: release memory to the existing 1-GiB launch threshold and approve
one replacement September identity build from authenticated retained Parquet,
zero source CSV rows/downloads and unchanged aggregate/physical limits. Recheck
remaining aggregate time and phase reservations before any launch. Preserve the
original failed namespace and use a separate recovery namespace, as for July.
Accepted snapshot count remains 23; Stage 2 has not started.

## Owner-approved suspension exclusion; same worker resumed — 2026-10-28

Owner approved the September-only suspension-time amendment. The same actual
PID 37540 was resumed with NtResumeProcess status 0; no restart or source reparse.
Private september_suspension_authorization_v1.json (1,817 bytes, SHA
3711e257a5ff6ea46f6a1dd588f5d2c7d4d183d6bbe961818c5534bcb72567f4)
excludes 45,471.691115618 verified suspended seconds. The exact pre-amendment
budget is retained as september_pre_resume_budget_v1.json. Original month start
is preserved there and in original_month_start_epoch; the working timer anchor
is explicitly derived as original start plus the approved suspension interval.
No row, request, payload or failed-attempt counter changed. Original aggregate
deadline and all physical limits are unchanged. The isolated resume adapter is
pinned in that receipt; frozen producer/runner code remains unchanged. Adapter
syntax, exclusion arithmetic and unchanged counters passed pre-resume assertions.
Prior BLOCKED entries below remain historical. Continue existing worker only;
no new month, Stage 2, source rebuild, cleanup expansion or Git mutation.

## Resume blocked by expired monthly timer — 2026-10-28

Owner requested resume after the overnight pause. Actual worker 37540, original
creation epoch 1793101359.4706707, remains present with all 38 threads Suspended.
September retains 2,172,000 row reservations. At the resume audit its monthly
elapsed time was 48,003.646 seconds against the unchanged 21,600-second maximum;
aggregate allowance still had 33,029 seconds. The runner uses wall-clock time,
so unpausing without a linked time amendment would fail its guard. Do not reset
counters, alter original timestamps, reparse or launch another worker. Approval
requested for exclusion of only the verified suspension interval from September's
monthly timer, with the aggregate deadline and physical limits unchanged. No
such approval has yet been received. Prior active-phase entries below are
historical checkpoints. Native goal is blocked at this authorization boundary.

## September acquired; initial parse active — 2026-10-27 23:58 IST

Same actual PID 37540 is live; stderr empty. Acquisition PASS 2,039.760s, member
integrity PASS 2.777s. Transfer completed after one internal read timeout at
152,043,520 bytes; request 2 used the same If-Match entity and exact suffix Range.
The timeout/attempt receipts and unused 1,048,576-byte payload reservation remain.
Observed payload 972,217,392 bytes including metadata; reserved 973,265,968.
Local ZIP is 972,151,835 bytes SHA
81b5d756665ef7a69cc5189349511fb7ec973fcf20ab6ca7078732cb7e50537c;
provider checksum remains NOT_VERIFIED. Parsing advances (983,040 latest log),
reservations 1,048,000; observed cumulative reservations 96,804,000. No manual
restart, raw-source reparse, code edit, extra request grant or physical increase.
Next routine check around 00:14 IST. Accepted snapshots remain 23, not 24.

## August closed; September final-month acquisition active — 2026-10-27 23:28 IST

August closed at epoch 1793123132.3199832. Manifest 2,441 bytes SHA
d6c17b4698653df41102ef190a8f9260f83d1548001279f036118193daea22a5 matches budget/
handoff; cleanup hash matches its pin; finalized/public/cache flags true.
Cleanup PASS 1,963.849s; 23 reader probes and zero-reparse check passed; deleted
zero files/bytes because no registered disposable files were eligible. Exact
counts: 5,246,236 rows, 10,492,472 endpoints, zero affected parents; production
NULL. Source snapshots accepted 23/24, cumulative rows 87,103,139, reservations
95,756,000. The permitted slice extension to 16,200 stayed below the 21,600 max.

Same actual PID 37540 / creation time continues September with the August manifest
as pinned parent. Parent authentication PASS 121.430s, official metadata 2.566s;
PENDING acquisition, one GET/two metadata requests, zero source rows reserved at
the observed checkpoint. Frozen v3/original batch-month limits apply; no prefetch
or parallel worker. Next routine poll around 23:44 IST. September closure is not
the final goal gate: regressions, one independent review, authorized final cleanup,
post-test authentication, 24-month inventory/status/handoff still remain.

## August verification/reconciliation PASS; closeout active — 2026-10-27 22:43 IST

Same PID 37540 is live; stderr empty. Pinned identity proof freshly authenticated:
5,246,236 decisions, 32/32 partitions, reused_partitions=0, zero CSV reparsing in
verification. Combined identity/verification 9,667.436s PASS. Reconciliation:
5,246,236 rows / 10,492,472 endpoints, all CANONICAL, zero affected parents;
production NULL. Endpoint operation 320.238s, candidate cache 234.949s and public
cache 115.544s passed. Cumulative candidate source rows 87,103,139; do not count
August accepted until monthly cleanup and closed handoff finish (currently 22).

Required closeout reserved 2,700 seconds. The original grant automatically extended
the monthly slice 14,400 to 16,200 seconds using recent endpoint progress, within
the unchanged 21,600-second maximum; no new authority or physical increase.
Budget COMPLETE/finalized/public-cache verified, month_closed_epoch still absent.
Frozen v3 unchanged; next routine poll around 22:59 IST. September waits for closure.

## August identity verification active — 2026-10-27 21:58 IST

Same actual PID 37540 / creation time is live; stderr empty. Initial August
identity build completed. Verification has 18 complete partitions and 2,952,544
decisions checked at epoch 1793118565.4524832. Identity descriptor SHA-256
d6c17b4698653df41102ef190a8f9260f83d1548001279f036118193daea22a5.
Source rows remain 5,246,236, reservations 5,252,000; outer budget PENDING, initial
monthly slice 14,400 seconds under original 21,600-second maximum. July is already
closed; its separate 21:54:42 finalization deadline does not govern August.
No retry/replacement/reparse or new authority. Keep frozen v3 unchanged; next
routine check around 22:14 IST. Accepted source snapshots remain 22.

## August parsed once; initial identity build active — 2026-10-27 19:58 IST

Same actual PID 37540 is live with empty stderr. August source parse PASS 837.962s;
logical ordering PASS 190.989s. Six member proofs reached EOF/CRC PASS and reconcile
to 5,246,236 parsed rows; durable reservations 5,252,000. Local ZIP SHA-256
048ecc43853b2c3a8855a3ed22b177fd110318e3df9478b4b6d018e960215610;
one archive request. This is a local identity, not a provider-published checksum.
Initial identity build has begun (40,960 at the latest budget checkpoint), not a
replacement. Current reservations 95,756,000; closed-prefix remains 90,504,000 and
accepted count 22. Do not reparse source or restart this uncheckpointed build.
Original August budget/frozen v3 apply; next routine check around 20:13 IST.

## July closed; monitor August on PID 37540 — 2026-10-27 19:28 IST

July manifest and cleanup receipt freshly authenticate against budget/handoff.
Manifest 2,461 bytes SHA d8d7c9b431597a9b9d4697011794acfd2fe60607b53d78c16d75e64bdcdbcbba;
closed epoch 1793109281.951509. All 32 partitions passed (4,993,137 decisions,
five reused); reconciliation 4,993,137 rows / 9,986,274 endpoints; zero affected
parents. Candidate/public caches and 22 generation-reader probes passed with
zero source reparse. Cleanup eligible/deleted zero files/bytes. Closeout 1,990.448s.
July finalization_result_v1.json and month_handoff.json preserve totals/resources;
finalization added no source rows/reservations or identity builds. Source snapshot
count is 22, cumulative rows 81,856,903, closed reservations 90,504,000.

Same actual PID 37540 / creation 1793101359.4706707 continues August, no new worker.
Parent authentication passed 148.581s; official August metadata passed 2.304s;
acquisition active under original per-month/batch limits. July's extra time is
not transferred. Do not edit frozen v3 files or reparse closed sources. Next
routine poll around 19:43 IST. Preserve old failed objects/receipts/provenance;
the zero-deletion result does not authorize purging required inputs or older data.

## July independent identity verification PASS — 2026-10-27 18:41 IST

Same actual PID 37540 is live. All 32 identity partitions passed; the pinned
verification result was freshly authenticated against accounting. Exact result:
4,993,137 identity decisions, five reused complete partitions, zero source CSV
rows parsed. The resumed identity/verification operation took 5,129.853 seconds.
Endpoint reconciliation is now ACTIVE. Outer budget remains PENDING with no
month_closed_epoch, so July is not yet counted accepted; snapshots remain 21.
Keep frozen v3 unchanged and fifteen-minute checks (next around 18:57 IST).
Authentication/cache/publication and dependency-checked cleanup/closure remain.

## July authentication passed; pinned verification resumed — 2026-10-27 17:27 IST

Same actual PID 37540 is live. Retained identity/source/parent/ZIP/checkpoint
authentication passed in 122.623 seconds. Stopped-budget snapshot matches its
approved pin. Frozen v3 capsule: 655,536 bytes, SHA-256
8d99357893f62e6089770021d255e6f2479fd504b8aa1fbf569c193985a7c93f.
Do not edit its producer/runner/test files during execution. Existing five
partition proofs were reused; six partitions are now complete, with remaining
partition 6 in progress. New CSV rows remain zero; source reservations remain
4,998,000. No identity-build phase ran. Next routine poll around 17:43 IST;
fixed July deadline 21:54:42 IST. Accepted snapshots remain 21, not 22.

## Monitor finalization PID 37540 — 2026-10-27 17:12 IST

Actual Python PID 37540 / creation 1793101359.4706707, launcher 17484; child 20820
is conhost, not another ingestion worker. Logs: july-finalization-worker-v3.stdout.log
and .stderr.log under the Batch 3 root. Input/checkpoint authentication is active;
v3 capsule will be frozen only after it passes. Do not rerun finalize_july or old
recover_july, and do not poll old PID 34456. Next routine check around 17:28 IST.
New immutable authority is 1,603 bytes, SHA-256
e4816f84b122e0989fc13008407993058b0eaf09307b1324fa596dd410debaad;
deadline 1793118282 (21:54:42 IST), all preparation/failures charged. Tests: 74
focused, 333 full V2, 113 compatible V1 and two affected entry checks pass. The
first full run's Windows long fixture-path failures remain in its receipt; the
short owned fixture path passed. No source parser/verifier/engine changes.

## July time-only finalization approved; preflight — 2026-10-27

Owner approved 18,000 additional July-only seconds. Immutable
july_finalization_authorization_v1.json links the stopped budget and v2 capsule;
clock starts at first handling 16:54:42 IST, deadline 21:54:42 IST. No counters
reset/refunded and no new identity/source processing is authorized. Guard and
reporter fixes passed focused synthetic checks; final regressions are underway.
No source worker relaunched yet. Finalize the existing identity and valid partition
proofs through the separately tested finalize_july.py, then continue the original
queue with frozen v3 only after July acceptance/cleanup. Do not rerun recover_july.
The previous runtime blocker is resolved by this owner decision, not a gate change.

## July verification runtime stop; no active worker — 2026-10-27 15:11 IST

PID 34456 is absent. LimitExceeded('approved recovery runtime exhausted') occurred
at epoch 1793093902.5633898; no accepted July manifest exists. Reuse the completed
565,813,248-byte identity and five authenticated partition proofs (781,251
decisions). Recheck unfinished-partition work: 92,500 decisions lack a complete
proof. Budget BLOCKED, accounting PENDING, reservations 4,998,000, new CSV rows
zero. Root failure receipt preserves real sampled resources and all totals.

Proposed 18,000-second July-only finalization is NOT APPROVED. It covers a minimal
tested time-only adapter/revision, input authentication, 27 remaining partitions,
exact typed/endpoint checks, cache/publication and 2,700-second closeout reserve.
Preserve the failed budget before any state change; do not reset counters, rebuild,
restart the old runner or delete recovery inputs. August–September wait for July
acceptance/cleanup/closure. See latest batch3_proposal.md. No Stage 2 or Git work.

## July independent verification active — 2026-10-27 14:57 IST

Same worker PID 34456 / creation 1793083003.8523967 remains live. Identity build
completed; identity_descriptor.json and output_descriptor.json both match the
accounting anchor d8d7c9b431597a9b9d4697011794acfd2fe60607b53d78c16d75e64bdcdbcbba.
The retained identity is 565,813,248 bytes. Independent verification has checked
553,483 decisions with 3/32 partition proofs complete; no acceptance yet.
Keep roughly fifteen-minute monitoring (next around 15:12 IST). Do not rebuild
identity or reparse CSVs. Runtime remains fixed; a terminal budget refusal must
preserve checkpoints and be assessed from its actual stopping point. Existing
exact-file cleanup stays after acceptance, before the next month; no cleanup yet.

## July recovery authenticated; monitor PID 34456 — 2026-10-27

Input authentication passed in 109.095 seconds; ordering reused in 0.011 seconds.
Recovery namespace batch3_202607_recovery1 references retained source.parquet
without a copy and preserves 4,998,000 source reservations / zero newly parsed
CSV rows. Original July budget pin remains unchanged. Frozen v2 capsule SHA-256
4df1a801f6f590903a5638b8eed2c170dad1f9a7f0870210991a4cade5bf94d1;
execution_preflight-v2.json and launch-july-recovery-1793083130932897200.json
pin tested execution/authority. Do not edit runner/producer/tests during execution.
Same actual PID 34456 / creation 1793083003.8523967. Use retained log tails and
process identity, not old terminal 96090. Twenty-one snapshots remain accepted.


## Monitor the new July recovery worker, not session 96090 — 2026-10-27

Actual worker PID 34456, creation 1793083003.8523967; launcher PID 28200 is not
a second ingestion worker. It launched hidden at 12:06:43 IST with retained
july-recovery-worker-v2.stdout.log / .stderr.log in the Batch 3 workspace.
Check process identity and logs, not the removed original terminal session.
Retained-input authentication is ACTIVE; allocation follows authenticated
sources/parent, known dead lock handoff and frozen execution_preflight-v2.json.
Do not relaunch this runner merely because console output is quiet.

Validation: 66 focused, 320 V2 and 113 compatible original tests passed. Preserve
the failed bare V1 command receipt (nine V2 import collection errors); no package
changes. Recovery deadline 1793094779 (15:22:59 IST), including all preparation
since 1793082179. Twenty-one accepted snapshots remain; zero new source rows or
downloads are allowed for July. August–September follow only after July closes.


## Owner-approved July recovery preflight — 2026-10-27

Owner's approed reply approves the proposed one replacement July build plus
12,600 seconds, zero CSV/downloads, unchanged aggregate/RAM/disk limits, then
August–September under existing authority. Linked private receipt:
data/v2/stage1/batch3_202511_202609/month_recovery_202607_v1.json.
Recovery deadline epoch 1793094779; all preparation since 1793082179 is charged.
Original July budget pin e2d1b6685a89197234a95c96183dbb74d39dd2fb9a7ab52b4a468c1f9b105152
and partial identity are preserved. The new private recover_july.py uses existing
activation/guard/lock/publication helpers; original producer code is unchanged.
Five tests RED, focused suite 66 passed. Full V2 validation precedes launch.
Do not start another worker or invoke the historical launch.py, which would
restore a stale execution summary. Twenty-one accepted snapshots remain.


## July recovery requires new authority; worker is stopped — 2026-10-27

Do not poll/restart PID 2652 as if still running: it is absent, session 96090
returns Unknown process id, and no replacement worker was observed. July stopped
with non-resumable identity progress 2,822,144 / 4,993,137; no identity descriptor
or verification proof exists. Preserve the partial identity, writer locks,
executed-code capsule, every budget and prior accepted manifest. Small March
manifest/source-proof/authorization/code pins authenticated; large source objects
were not rehashed during this diagnosis. Exact termination cause is NOT_VERIFIED.

Twenty-one accepted snapshots remain; cumulative charged reservations 90,504,000.
Do not refund the gap or reset July's elapsed clock. Proposed owner approval:
one replacement July build in a separate namespace plus up to 12,600 recovery
seconds, within the existing aggregate and physical limits; zero CSV reparsing
or downloads. This is not approved. After July closure, August–September retain
their existing authority. Full final Batch 3 gates and handoff still remain.
Private interruption_observation_v1.json records the fresh diagnosis.


## March closed; continue July automatically — 2026-10-27

Authenticated March's closed budget and month_handoff.json; accepted manifest
SHA-256 64ea87ba7a85285b8546caf77d7360cd98e58b1c44c8c61754b9cf2fff70ffc2.
Closeout passed in 1,610.335 seconds, twenty-one pinned-reader probes/cache reuse,
zero deletions. Count twenty-one snapshots, 76,863,766 cumulative occurrences,
85,506,000 charged reservations. Same PID 2652/session 96090 continues July;
April–June were accepted earlier. Do not restart. July–September and full final
Batch 3 gates remain outstanding, with production completeness still unresolved.


## March exact checks passed; monitor closeout — 2026-10-27

Keep PID 2652/session 96090. March identity proof authenticated, SHA-256
e3cc51daad888faf40961a9ae63d29497129dc29c11d52884504c53adb75e54e:
2,945,753 identity rows, all partitions complete, zero CSV reparse. Exact endpoint
reconciliation passed in 179.481 seconds for 5,891,506 endpoints, no parent changes.
Both caches passed (182.524 / 107.239 seconds). Closeout is active with 2,700 seconds
reserved; no closed March handoff yet. Keep twenty accepted snapshots.
Candidate cumulative occurrences 76,863,766; production counts remain NULL.


## February closed; continue March automatically — 2026-10-27

Authenticated February's closed budget and month_handoff.json; accepted manifest
SHA-256 d13a3eb9b995a605b857502ec018758fce3cdbdff9a7474b1a1a4a1aa326b9f8.
Closeout passed in 1,562.378 seconds, twenty pinned-reader probes/cache reuse,
zero deletions. Count twenty snapshots, 73,918,013 cumulative occurrences,
82,558,000 charged reservations. Same PID 2652/session 96090 continues March;
do not restart. Four months and full final Batch 3 gates remain outstanding.


## February exact checks passed; monitor closeout — 2026-10-27

Keep PID 2652/session 96090. February identity proof authenticated, SHA-256
a977a67737f95df2cda3436a1fc4417d44d768c1ea745b117e0e8254c8fd0765:
1,219,444 identity rows, all partitions complete, zero CSV reparse. Exact endpoint
reconciliation passed in 65.192 seconds for 2,438,888 endpoints, no parent changes.
Both caches passed (212.586 / 85.701 seconds). Closeout is active with 2,700 seconds
reserved; no closed February handoff yet. Keep nineteen accepted snapshots.
Candidate cumulative occurrences 73,918,013; production counts remain NULL.


## January closed; continue February automatically — 2026-10-27

Authenticated January's closed budget and month_handoff.json; accepted manifest
SHA-256 1006a8e829c23e0ddccd2a9ea4cace025422bc40b35e10664c4b28ce207e89f6.
Closeout passed in 1,391.992 seconds, nineteen pinned-reader probes/cache reuse,
zero deletions. Count nineteen snapshots, 72,698,569 cumulative occurrences,
81,337,000 charged reservations. Same PID 2652/session 96090 continues February;
do not restart. Five months and full final Batch 3 gates remain outstanding.


## January exact checks passed; monitor closeout — 2026-10-27

Keep PID 2652/session 96090. January identity proof authenticated, SHA-256
ad0c8028cc42d5b192577665db34bc2e706afc47c22ca5ae262a7e55e577d13b:
1,816,391 identity rows, all partitions complete, zero CSV reparse. Exact endpoint
reconciliation passed in 124.130 seconds for 3,632,782 endpoints, no parent changes.
Both caches passed (176.525 / 90.391 seconds). Closeout started with 2,700 seconds
reserved; no closed January handoff yet. Keep eighteen accepted snapshots.
Candidate cumulative occurrences 72,698,569; production counts remain NULL.


## December closed; continue January automatically — 2026-10-27

Authenticated December month_handoff.json and closed budget; accepted manifest
SHA-256 bf8bbd17d8124174d0150a532289a4c72ccc927e4700fcdf23c9088fbb883d7a.
All eighteen pinned readers/cache checks passed; closeout 1,236.877 seconds,
zero deleted files. Count eighteen accepted snapshots, 70,882,178 occurrences,
79,519,000 cumulative reservations. Same PID 2652/session 96090 continues January;
do not restart it. Six months and final Batch 3 tests/review/handoff remain.


## December verified; wait for current closeout — 2026-10-27

Keep PID 2652/session 96090. December identity/independent verification passed
in 2,694.200 seconds; endpoint reconciliation passed in 134.313 seconds for
4,183,240 endpoints. Candidate/public cache checks passed in 170.805 / 83.058
seconds, zero CSV reparse. Closeout is active with the 2,700-second reservation;
do not restart or count December until month_handoff.json and closure exist.
Seventeen snapshots remain counted accepted. Candidate cumulative occurrences
are 70,882,178; station validity/calendar completeness remain NOT_VERIFIED.


## November closed; continue existing December worker — 2026-10-26

November month_handoff.json is present: accepted manifest SHA-256
407adc5973fcb2b05eb2e15d2e9265961bc9f809d2edcacedd4c2eff3f99e46f,
all seventeen pinned readers and zero-source cache checks passed. Closeout took
1,156.961 seconds; zero files were deleted. Cumulative reservations: 77,425,000.
Seventeen snapshots are accepted; seven remain. PID 2652/session 96090 continued
December automatically. Preserve the running frozen producer and grant. Final
batch tests/review/cleanup/authentication/handoff still follow all eight months.


## November verified; wait for existing monthly closeout — 2026-10-26

Keep the same actual PID 2652 / creation 1793032577.1431515 / session 96090.
November scan, logical ordering, independent identity, exact endpoints and both
zero-source caches passed. Source population 3,417,052; charged rows 3,421,000;
endpoint rows 6,834,104. Source/member EOF/CRC and small verification/reconciliation
proof pins were freshly checked. Completed manifest SHA-256
407adc5973fcb2b05eb2e15d2e9265961bc9f809d2edcacedd4c2eff3f99e46f.

The shared guard durably reserved 2,700 seconds for monthly closeout. That phase
is still active; no month_closed_epoch or month_handoff was present at this
checkpoint. Do not repeat completed parsing/build/verification or count a new
snapshot prematurely. The existing worker will continue December automatically
after closure within the same grant. Sixteen counted accepted snapshots remain.
Full objective includes all eight plus final tests/review/cleanup/handoff; no
Stage 2, resource expansion or replacement build is authorized.

## Batch 3 launched; monitor the existing worker — 2026-10-26

All required preflight checks passed: 315 V2, 113 compatible V1/Stage 0 and 77
focused tests, with authenticated 16-generation parent and inherited 74,004,000
reservations. The 19 exact historical review chats returned archived=true; keep
the main V2 coordinator open. The earlier execution hold was explicitly lifted.

Actual worker PID 2652 / creation epoch 1793032577.1431515 / session 96090.
PID 27156 is its Python launcher, not parallel ingestion. The frozen capsule
is `data/v2/stage1/batch3_202511_202609/executed-code-v1.json`, SHA-256
4dbe01e5277dd8e899b48bec929ae656b221fcb03845836197314844087ccdbc.
November parent authentication (74.670 seconds), official metadata (7.581
seconds), archive acquisition (238.015 seconds, request 1) and four-member
integrity (1.498 seconds) passed. The one initial parse is active; no November
admission is claimed. Retained ZIP SHA-256:
279fc68f6ebc06dec938c7574f843707b2e86c590b3126050672938ad0a8345f.
Inspect its durable PID/creation identity and monthly budget/operation receipts
before any recovery. Missing console output is not permission to restart.

Continue through the eight named months within the same grant, then finish
cleanup/final tests/review/authentication/inventory/handoff before completing
the native goal. The current reporter needs only its final Batch 3 label/receipt
generalization after the source worker is terminal; do not edit live source or
reprocess accepted data for that reporting change. No Stage 2 or limit expansion.

## Batch 3 owner start received; preflight active — 2026-10-26

The latest explicit owner request lifts the prior hold: archive the 19 listed
historical review chats first, then start Batch 3. All 19 archive receipts returned
archived=true; main session 01a15612-c63f-7302-a791-587dae4939fd remains open.
Native goal: final-eight-month Stage 1 acceptance and complete handoff, stopping
before Stage 2. Grant: `artifacts/v2/ingest/batch3_authorization_v1.json`.
Workspace/ledger: `data/v2/stage1/batch3_202511_202609/progress.md`.

Preparation authenticated the 16-generation parent chain and inherited 74,004,000
reservations with zero source rows. The shared guard now enforces the grant's
2,700-second monthly closeout minimum while preserving legacy behavior. Six
expected RED failures were followed by 77 passing focused regressions. Full V2
preflight is running; original V1/Stage 0 compatible regressions follow. Source
launch requires both to pass and a frozen execution capsule. No download or CSV
parse has occurred at this checkpoint; do not launch a second preflight/worker.

Retain sequential execution and all hard limits; no SQLite reuse benchmark,
verifier redesign, prefetch, additional build/request authority or Stage 2.
Older hold statements below are historical and do not revoke the latest start.

## Batch 3 plan updated; execution explicitly held — 2026-10-26

The owner approved the exact sequential Batch 3 numeric scope but instructed the
agent not to execute yet, then requested plan updates. The supplied approval
wording is recorded in `artifacts/v2/ingest/batch3_proposal.md`; it does not
override that hold. Wait for the owner's start instruction before preflight,
code/test execution, grant activation, downloads or source processing.

The plan now includes the measured sequential-versus-overlap decision, all
identified Batch 2 blocker safeguards, shared aggregate limits, bounded automatic
continuation, and required 2,700-second closeout reservation/refusal fixtures.
The reservation is still a planned code change, not an implemented/tested one.
Numeric ceilings remain unchanged; no fourth request, replacement build,
unlimited runtime or physical-limit increase is silently authorized.

Batch 2 remains PASS_SOURCE_SNAPSHOT_ONLY, with 16/24 snapshots accepted.
Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. This update changed documentation only.
Older handoff entries and immutable Batch 2 final receipts remain historical.

## Batch 2 closed; final eight months proposal only — 2026-10-26

Current decision: **BATCH_2_PASS_SOURCE_SNAPSHOT_ONLY**. The March–October 2025
queue exited 0; all eight monthly and final verification gates passed. No worker
or writer lock remains. Do not restart this closed queue or reparse its CSVs.
The historical root result's MONTHS_ACCEPTED_PENDING_FINAL_HANDOFF describes the
source worker's terminal boundary; final validation and handoff supersede that
pending status without rewriting its immutable receipt.

Accepted inventory: 16/24 months, 65,373,506 occurrences. New batch occurrences
36,106,698; reservations 36,143,000; cumulative 74,004,000. Final October manifest
SHA-256 e26936ef32936f9d53233a8485ea3b359714269e8209c1d69a78e70f8487a259.
Tests: 307 V2, 113 V1/Stage 0, 75 focused regressions. Review: no unresolved
finding. Final 16-generation authentication/cache check passed with zero source
rows. Cleanup deleted only 2,875 registered fixtures / 45,583,835 bytes; all
required data, original code lineage, failure evidence and counters remain.

Read `artifacts/v2/ingest/batch2_execution_report.md`, `batch2_validation.json`,
`batch2_inventory.json` and `batch3_proposal.md`. The final eight months are
2025-11/12, 2026-01/02/03 and 2026-07/08/09. Their proposed exact limits are not
an execution grant. No prefetch, extra source processing or Stage 2 occurred.
Do not infer Stage 0 or full Stage 1 PASS: historical station identity and
calendar completeness remain NOT_VERIFIED, production counts NULL.

Keep branch stage/0-admission and HEAD f8b86c7141642e7b3f51451bd76b1e5b291ab07b;
all work remains unstaged/uncommitted. Continuous peak compliance is not proven,
especially the missing August heavy-phase telemetry; retain that limitation.
Earlier progress entries below are historical and must not trigger a restart.

## All eight Batch 2 months closed; shared closeout active — 2026-10-26

October closed at epoch 1793018086.8238432. Its manifest SHA-256
e26936ef32936f9d53233a8485ea3b359714269e8209c1d69a78e70f8487a259
freshly matches budget and month handoff. Monthly closeout passed in 1,093.066
seconds: all 16 reader probes passed, zero files/bytes deleted. All March–October
months are individually closed; sixteen of 24 source snapshots / 65,373,506
occurrences are accepted. Batch source occurrences 36,106,698; reservations
36,143,000; cumulative reservations 74,004,000; payload reservations 7,058,573,524
bytes including failed transfers. Historical station/calendar completeness remain
unverified and production counts NULL.

Same v7 worker PID 44852 / creation epoch 1793002908.0454693 / session 67919 is
performing shared-root closeout; root result.json does not exist yet. No further
source month is authorized. Await terminal success and authenticated result.json
before final reporting. Do not restart or touch its frozen source while live.

Remaining full-goal work: inspect final source result and closed receipts; apply
necessary reporting fixes identified in private progress.md with focused RED/GREEN
tests; run fresh guarded final V2/compatible V1 regressions; create one fresh-context
whole-change review package covering untracked source; complete post-test artifact
authentication/cleanup checks; reconcile exact 24/16/8 inventory; write final
Batch 2 evidence/status/handoff and realistic proposal-only Batch 3 budgets.
Keep all failed evidence, original code lineage, V1 and Git state unchanged.

## October exact/caches PASS; final month closeout active — 2026-10-26

Same v7 worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
Exact endpoint reconciliation passed in 255.668 seconds: 4,731,900 canonical
monthly occurrences, 9,463,800 endpoint rows and no affected parent decisions.
Candidate/public zero-source caches passed in 185.782 / 82.316 seconds.
Registered October closeout is active. Await its closed month handoff, then the
queue's existing shared-root closeout/result. Do not restart or repeat successful
source, build, verification or reconciliation. Fifteen snapshots remain counted
accepted until month closure; candidate cumulative occurrences are 65,373,506.

After the same worker exits successfully, perform final guarded regressions,
fresh whole-change review, proof authentication, exact 24/16/8 inventory and final
reports. The native goal remains incomplete until those gates and the proposal-only
Batch 3 plan are ready. No further source month or Stage 2 is authorized.

## October independent verification PASS; endpoints active — 2026-10-26

Same v7 worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
The one ride-identity build completed. Its descriptor freshly matches accounting
SHA-256 e26936ef32936f9d53233a8485ea3b359714269e8209c1d69a78e70f8487a259,
pins accepted September and describes 65,373,506 candidate occurrences. Identity
SQLite is 535,023,616 bytes with recorded SHA-256
f0ce2f3fd6b6c3b0f9a838b20c40ccc657a625f7ac485b2b7deb57bdfbc9538c.
The observer authenticated the small descriptor, not the full identity again.

All 32 independent partitions passed. Verification proof freshly matches its
accounting hash and reports 4,731,900 identity rows, zero reused partitions and
zero source CSV rows reparsed. Combined build/verification took 4,965.013 seconds.
Exact endpoint reconciliation is active. Do not repeat complete source, build or
verification work. Fifteen snapshots remain accepted; October is not closed yet.

## October one initial identity build active — 2026-10-26

Same single v7 worker PID 44852 / creation epoch 1793002908.0454693 / session
67919. Logical ordering passed in 166.492 seconds. Its one authorized initial
ride-ID/conflict identity build has started and reported 36,864 occurrences at
epoch 1793011823.9105668. Partial identity is explicitly not resumable: do not
interrupt, restart or reset the consumed build allowance. The complete October
source proof remains 4,731,900 rows / 4,736,000 reservations, with five members
EOF/CRC PASS. Fifteen snapshots remain accepted. Full October verification,
reconciliation, caches, closeout and final Batch 2 handoff remain outstanding.

## October one-pass source proof complete; ordering active — 2026-10-26

Same single v7 worker PID 44852 / creation epoch 1793002908.0454693 / session
67919. October's initial parse passed in 717.952 seconds: 4,731,900 occurrences,
five members EOF/CRC PASS, source_snapshot_complete=true and 4,736,000 durable
reservations. First source record index is 60,641,607. Cumulative reservation
debt is 74,004,000 including unaccepted October; accepted occurrences remain
60,641,606 across fifteen snapshots. Logical ordering is active. Reuse the complete
source proof; do not reparse. Identity verification/reconciliation/cache/closeout
remain pending, followed by the full final Batch 2 handoff and proposal-only Batch 3.

## October source acquired; one initial parse active — 2026-10-26

Same single v7 worker PID 44852 / creation epoch 1793002908.0454693 / session
67919. October acquisition passed on request 1 in 279.658 seconds. Retained ZIP
is 924,115,389 bytes, SHA-256
`6a8ea3a973ed92caa6129795ff5e0cc758aa9d42c81af579b8f1ebf9f555a6be`.
All-member integrity passed in 12.881 seconds for five admitted members. One
initial parse is active, with first observed progress 16,384 occurrences.
Do not reparse, restart or count October accepted before its complete gates.
Fifteen snapshots remain accepted. Provider checksum and independently published
member-list evidence remain NOT_VERIFIED. After October, no further source month
is authorized; complete final Batch 2 verification/handoff and the Batch 3 proposal.

## September closed; final October month active — 2026-10-26

September is accepted and closed as SOURCE_SNAPSHOT_ONLY. Its manifest SHA-256
e315243001c1e17d36a281f43439371c9196d0466375fd5fe02049dcf788b584
freshly matches budget and month handoff. Closeout passed in 946.805 seconds:
all 15 pinned generation reader probes passed, zero files/bytes deleted.
Fifteen of 24 snapshots / 60,641,606 occurrences are accepted. Cumulative source
reservations are 69,268,000; batch reservations 31,407,000 and payload reservations
6,134,392,578 bytes, including failed transfers. No successful phase was repeated.

Same single v7 worker PID 44852 / creation epoch 1793002908.0454693 / session
67919 automatically opened October, the final authorized source month in Batch 2.
Its parent authentication passed in 90.404 seconds and official metadata in
2.182 seconds. October is not accepted or parsed yet. Poll the same handle;
do not launch another worker. After October closes, finish all Batch 2 final
regressions/review/authentication/cleanup/reporting and propose Batch 3 only.
Historical station validity/calendar completeness remain NOT_VERIFIED, production
counts NULL and Stage 2 NOT_STARTED. No Git mutations or scope expansion.

## September closeout active after cache PASS — 2026-10-26

Same live worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
Candidate zero-source cache passed in 153.673 seconds; public cache passed in
76.092 seconds. Budget is COMPLETE/finalized/public-cache verified, but has no
month_closed_epoch yet. Existing registered closeout is active; the dependency
plan checked 130 dependencies and found zero deletable files. Await cleanup_result
and the closed month_handoff before counting September or launching another worker.
All 32 identity proofs and exact endpoint reconciliation remain valid; do not
repeat them. October follows automatically after September closes.

## September exact verification/reconciliation PASS; cache checks active — 2026-10-26

Same worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
All 32 independent partition proofs completed; verification.json freshly matches
its accounting pin and reports 5,287,447 identity rows, zero reused partitions
and zero source CSV rows reparsed. Build plus independent verification passed
in 4,252.760 seconds. Exact endpoint reconciliation passed in 276.135 seconds:
5,287,447 canonical monthly occurrences, 10,574,894 endpoint rows, no affected
parent decisions, production eligible counts NULL. Candidate cache checks are
active. Do not repeat completed source/build/verification/reconciliation phases.
September is not closed or accepted yet; fourteen snapshots remain accepted.

## September complete identity checkpoint; independent verification active — 2026-10-26

Same live worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
The one September ride-ID/conflict identity build completed. Fresh small-file
authentication confirmed descriptor SHA-256
`e315243001c1e17d36a281f43439371c9196d0466375fd5fe02049dcf788b584`
matches accounting.identity_descriptor_sha256. It pins the unchanged accepted
August parent and 60,641,606 total occurrences, including unaccepted September.
Identity SQLite is 597,942,272 bytes, with recorded SHA-256
`ca4f8c947bfe09d104ad22b3eaa21cdb9ea13258b4974cb8e1ff32bb403e4eda`.
The full identity was not rehashed by the observer; the running publisher owns
its byte authentication. Two of 32 independent partitions were checkpointed at
the latest inspection. Reuse complete descriptors/proofs; never rebuild identity.
This is ride identity, not verified historical station identity. September remains
unaccepted; endpoint reconciliation, caches and closeout still follow verification.

## September one initial identity build active — 2026-10-26

Same authenticated worker PID 44852 / creation epoch 1793002908.0454693 / session
67919. Logical ordering passed in 140.589 seconds. The one initial identity build
entered its reserved 3,600-second estimate and reported 4,096 occurrences at
epoch 1793004641.8877428. Partial identity is explicitly not resumable; do not
interrupt it, launch another worker or reset its consumed build allowance.
The source proof remains complete at 5,287,447 occurrences / 5,293,000 reservations.
September is not accepted. Await its complete descriptor and exact independent
verification before later gates. October follows only after closed acceptance.

## September initial parse complete; ordering active — 2026-10-26

Same live worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
September's one initial parse passed in 680.385 seconds: 5,287,447 rows, six
members EOF/CRC PASS, source_snapshot_complete=true and 5,293,000 durable row
reservations. First occurrence index is 55,354,160. Cumulative reservations are
69,268,000 including unaccepted September; accepted occurrences remain 55,354,159.
Logical ordering is active. Do not reparse or count September accepted before
identity verification, reconciliation, caches and closed handoff pass. October
still waits for September closure. All failed transfer charges remain preserved.

## September source acquired; one initial parse active — 2026-10-26

Same worker PID 44852 / creation epoch 1793002908.0454693 / session 67919.
September acquisition passed in 554.036 seconds on request 3; two read-timeout
receipts and all failed payload reservations are preserved. The resumed entity
and prefix checks passed without restarting from zero. The retained ZIP is
1,032,411,368 bytes, SHA-256
`b1721f1f9306daf2ca5aa358efe64c70da7c58cda82ae595692bb2d7cf2d5e46`.
All-member integrity passed in 2.438 seconds. The single initial source parse is
active; do not launch another parse or worker. Provider-published checksum and
independent published member list remain NOT_VERIFIED. Fourteen snapshots remain
accepted. October follows only after September genuinely closes.

## Resume point: September queue active — 2026-10-26

August closed successfully. The authenticated month_handoff.json in
data/v2/stage1/batch2_202508_recovery1 pins manifest SHA-256
`02d0ac93e3518b024f095b2fdbd8850d3a83bcb2f76265e85a64ebbc6462e6ba`.
Closeout took 837.816 seconds, deleted zero files and passed all 14 reader probes.
Reuse this closure; do not run any August build, parse or closeout entry again.
All failed attempts, original/replacement files and v3–v7 code lineage remain.

The existing September–October queue is now running as one worker PID 44852,
creation epoch 1793002908.0454693, terminal session 67919. Command:
`.venv-v2/Scripts/python.exe -B -u -m scripts.stage1_batch1 --execute --preflight execution_preflight-v7.json --authorization artifacts/v2/ingest/batch2_authorization_v1.json`.
Poll that same handle/process. Do not restart on quiet output or an observation
timeout. September accounting is data/v2/stage1/batch2_202509/budget.json.

Fourteen snapshots / 55,354,159 occurrences are accepted. Cumulative reservations
were 63,975,000 before September processing. Continue sequentially within the
original aggregate, monthly, RAM/disk and acquisition limits, then complete the
Batch 2 final verification/review/handoff and Batch 3 proposal only. Do not borrow
August's expired extension, execute Batch 3, mutate Git or start Stage 2.

## Active closeout-only worker — 2026-10-26

The owner approved the recommended 1,200 seconds. PID 21892 / creation epoch
1793002038.4395993 / session 68158 is executing only existing no-deletion
closeout/cache/manifest-bound reader checks. The 900-second reservation fits.
Do not start another worker. Its v7 capsule SHA-256 is
`5a5f98255039794cdd6994cc3876671ba96b3e921e46ddb312985017f92925d2`.
All original grants, budgets, failure evidence and v3–v6 lineage remain intact.
After genuine August closure, September–October can resume under their original
scope and limits; the extra August time cannot be borrowed for those months.

## Latest: closeout-only authority needed — 2026-10-26

PID 22372 and checkpoint-recovery PID 4232 are terminal. Reuse the completed
32-partition verification, exact endpoint reconciliation and both zero-source
cache proofs; no build, CSV parsing or data comparison is needed. The outer
budget remains BLOCKED because closeout could not reserve 900 seconds when only
433.382 remained. Thirteen snapshots remain accepted. Do not rerun `--finalize`
or `--finish-candidate`: their expensive phases have completed.

Read private august_finalization_stop_v1.json and august_closeout_proposal_v1.md
for pins and the proposed separate 1,200-second closeout-only scope. This is not
new authorization. Preserve all original failures, accounting and v3–v6 capsules.
The final v6 revision fixes producer-state reopening without relaxing public
reader gates. The replacement scratch registration remains empty; delete nothing.
September–October wait for genuine August closure.

## Active August-only finalization — 2026-10-26

Owner approval adds up to 2,400 seconds through the separate immutable
august_finalization_authorization_v1.json, without source rows, downloads,
identity rebuilds or physical-limit changes. Worker PID 22372 / creation epoch
1792996530.2317731 / session 57456 is authenticating retained checkpoints.
Do not launch another worker or rebuild the identity. The new entry point is
`scripts.stage1_batch2_august_recovery --finalize`; it preserves original receipts,
authenticates completed partition proofs and stops after August closeout.
Thirteen snapshots remain accepted until fresh acceptance evidence exists.
The original September–October scope is not executed by this time-only helper.

## Latest August recovery boundary — 2026-10-26

Recovery worker PID 33204 exited with `approved recovery runtime exhausted`;
the process is absent. The replacement identity is complete, with 31 of 32
independent verification partitions checkpointed. August is not accepted:
final reconciliation, cache verification and publication remain outstanding.
Do not rebuild the identity or reparse CSVs. The unfinished partition must be
replayed after authenticating the completed checkpoint scope. The latest
resume request does not extend the immutable 9,000-second recovery grant.
Request a separately recorded, time-only finalization extension before launch.
The owner-requested pause remains charged; no counters or failures are refunded.
Thirteen snapshots remain accepted. September–October wait for August acceptance.
Earlier live-worker descriptions below are historical observations.

## Active Batch 2 implementation — 2026-10-25

Owner approval — 2026-10-26: execute one replacement August identity build with
9,000 recovery execution seconds, within unchanged aggregate/physical limits.
month_recovery_202508_v1.json is the separate immutable authority; all prior
charges remain linked and unchanged. The replacement uses sibling namespace
batch2_202508_recovery1 and references original canonical objects without copying.
Reader redirection activates only after durable authenticated setup; incomplete
replacement builds cannot reset their consumed allowance. Both old and replacement
storage count toward the original monthly/batch limits. All 290 V2 tests passed;
single worker PID 33204 / creation epoch 1792988448.5399015 / session 46369 is
live. Retained-input authentication passed in 77.876 seconds; ordering was reused
in 0.014 seconds, without source-row parsing or a Parquet copy. Replacement
identity build completed. Its durable descriptor matches accounting and pins the
unchanged July parent. Independent partition verification is active; do not repeat
the completed build. The v4 capsule SHA-256 is
`accc99fc0bb16f14660366a8275c1a3ba55103831f5f151d91381b2d5a629037`.
The failed identity and original budget are pinned unchanged. After August closes, continue only
September–October under the original grant. Earlier approval requests are historical.

Current boundary — 2026-10-26: August stopped at `monthly maximum runtime`;
v3 PID 17512 is absent, no matching queue workers remain, and session 83207
returned exit code 1. Do not relaunch resume_april.py. The one initial August
identity build is consumed and unfinished (last counter 3,747,840 / 5,121,533).
Its partial identity is not resumable and has no completed descriptor/proof.
Preserve it, all failed counters and original v3 lineage. Retained ordered-source
proof and July parent manifest freshly match accounting pins. No source reparse
or new build was attempted. Thirteen snapshots remain accepted; August is not.

The 16,761.689-second progress gap is observed, but its cause is NOT_VERIFIED.
The worker recorded 21,307.698 monthly seconds before refusing a 900-second
reservation against the 21,600-second maximum. Original accounting stays closed
and charged: 5,127,000 August reservations, 63,975,000 cumulative. The private
august_runtime_stop_v1.json preserves small-evidence hashes. The proposed
august_recovery_proposal_v1.md requests 9,000 new recovery execution seconds and
one separately authorized replacement identity build from retained Parquet, in
a separate namespace with unchanged physical/aggregate ceilings and zero CSV
rows/downloads. Do not execute it without owner approval. After recovery,
September–October remain within the original scope only; no Stage 2 or Batch 3.
Earlier statements that the worker was live are historical observations.

Latest: August's one initial parse completed: all six source members EOF/CRC
PASS, 5,121,533 rows and 5,127,000 reservations. Cumulative reservations are
63,975,000 with no refunds. Acquisition passed on request 1 (288.849 s),
member-byte integrity in 22.912 s and parsing in 705.994 s. Logical ordering
passed in 151.585 s. The one initial identity build is active in the same
v3 worker PID 17512/session 83207. Reuse this completed
source proof; do not reparse. August remains unaccepted; 13/24 snapshots are
accepted and only August–October execution remains authorized.

Latest: July is accepted and closed; August has been registered automatically
in the same v3 worker PID 17512 / creation epoch 1792940468.7896187 / session 83207.
Thirteen of 24 snapshots are accepted; only August–October remain in this grant.
July manifest SHA-256:
`844f1bf6893e50ee3d03d026d816390849ea582f136d62346f9c21d83c1cbef6`
freshly matches its finalized budget and closed handoff. Exact source/endpoint
reconciliation, independent verification and both zero-reparse caches passed.
Registered closeout took 686.408 seconds; all 13 reader probes passed and zero
files were deleted. Cumulative reservations are 58,848,000 without refunds.
Do not repeat completed July parsing/builds or start the final eight months.
Historical station validity/calendar completeness remain NOT_VERIFIED; all
production counts remain NULL. Earlier observations below are historical.

Latest: June is accepted and closed. The internal March–June checkpoint passed
SOURCE_SNAPSHOT_ONLY; twelve of 24 months are accepted, with four Batch 2 months
remaining. Private june_internal_checkpoint_v1.json records four freshly
authenticated manifest pins, closed-budget/cache flags and unchanged debt.
June manifest SHA-256:
`0d1bc8d39d94f2a7de38e2a4d36d1dfc79f707b2e5aa10155842150b63666d6e`.
Closeout passed (598.327 s), all 12 reader probes passed and zero files were
deleted. The same v3 worker PID 17512 / creation epoch 1792940468.7896187 /
session 83207 automatically started July. Parent authentication passed in
65.872 s and metadata in 2.029 s. The first July request completed the
973,875,638-byte archive, SHA-256
`5c336f33986e229203308f1e177f42d46bce3c6a3a85aac7d412cd7109b3253b`.
Acquisition passed in 398.290 seconds and member-byte integrity in 2.701 seconds.
July's initial parse passed in 671.577 seconds: all five members reached EOF/CRC
PASS, with 4,988,053 source rows and 4,993,000 reservations. Cumulative reservations
are 58,848,000; no refunds. Logical ordering passed in 119.237 seconds. The
single authorized identity build completed. Its durable descriptor matches the
accounting hash and pins the unchanged June parent; do not repeat the build.
Independent partition verification is active; no July acceptance is claimed.
Continue only July–October under the existing
grant; do not restart June, prefetch or infer Stage 1/full production PASS.

Latest: May is accepted and closed; June registered cleanup/closeout is active in
the existing v3 worker PID 17512 / creation epoch 1792940468.7896187 / session
83207. Eleven of 24 months are accepted and closed. May manifest SHA-256
`4e2cdb00add7bc4ce7cba2c85a6a8ec39455f419c4905340ab8481bb29ec88b5`
freshly matches its budget and handoff. Exact rows/endpoints, independent proof,
candidate/public caches and all 11 reader probes passed. Registered closeout
took 636.390 seconds, deleted zero files and preserved original reservations.
June remains subject to its existing three-request cap and separate accounting;
continue through October only within the original grant. Older checkpoints below
are historical, not reasons to restart a completed May build or parse.
June's first request completed: ZIP 929,043,436 bytes, SHA-256
`fdc15ebc98ddef6ffa6825a71616e2f704def8376590881f91b0109cd2d81f9b`.
Acquisition passed in 384.751 seconds; member-byte integrity in 2.533 seconds.
The initial June parse passed in 707.379 seconds. All five members reached
EOF/CRC PASS: four million-row members plus 759,345 rows, total 4,759,345.
Reservations 4,764,000 (53,855,000 cumulative), with no refunds. Logical ordering
passed in 221.003 seconds. The one initial identity build completed; its durable
descriptor freshly matches the accounting hash and pins the unchanged May
parent. Identity build and independent verification passed in 4,626.138 seconds
combined; reuse completed proofs rather than replacing the build. Endpoint
reconciliation passed in 323.610 seconds; candidate cache in 105.042 seconds and
public cache in 67.808 seconds. Source/endpoint totals reconcile exactly, with no
affected parent decisions and production counts NULL. Registered closeout is
active; the June closed handoff and checkpoint remain pending.

Current: April accepted and closed; May identity build is active in the same
v3 worker PID 17512 / creation epoch 1792940468.7896187 / session 83207. Ten of
24 snapshots are accepted. April manifest SHA-256
`8ec7b2a71135105ea5fb90f04dda9826c796e7d10410a2fd4b3bf256c684c3fb`
freshly matches its closed handoff and accepted budget. Exact reconciliation,
candidate/public caches and cleanup/closeout passed; zero files deleted.
May acquired on its first request, with five members EOF/CRC PASS, 4,325,553
source rows, 4,330,000 reservations and 49,091,000 cumulative reservations.
May logical ordering and its one initial identity build completed. The durable
identity descriptor freshly matches the accounting hash and pins the unchanged
April parent. Identity build and independent verification passed together in
3,853.826 seconds. Endpoint reconciliation is active; do not repeat the
completed build/verification, reparse old sources or treat the older April checkpoint as
current. Continue the existing queue through October within the existing grant.

Latest recovery supersedes the terminal checkpoint below: owner approved one
additional April request, four total. archive_request_extension_202504_v1.json
is separate from the preserved March amendment; no other limits changed.
New resume_april worker PID 17512 / creation epoch 1792940468.7896187 / session
83207 uses execution_preflight-v3.json and capsule SHA-256
`d8a4c02c9c327ca3c99d91249705bc07c0336a72748d892bfaddfb59483837ce`.
The v3 capsule links v2 rather than rewriting it. Forty-eight focused and all
281 V2 tests passed. The retained prefix authenticated; March's closed handoff
was reused. Parent authentication passed (38.530 s), cached metadata passed
(0.011 s). Confirm this PID/creation pair before recovery; do not run old helpers.
Continue May–October only after April closes, with no prefetch or new resources.
April's fourth request completed successfully: archive 727,249,076 bytes, SHA-256
`5bda09477bb675e5a481a6f68acd367c2cae48e745a97011ca8a22c0073cece4`.
Acquisition passed in 307.729 seconds, member-byte integrity in 11.302 seconds.
The same worker completed the initial April parse in 445.002 seconds: all four
members EOF/CRC PASS, 3,724,596 rows, 3,728,000 reservations and 44,761,000 cumulative
reservations. Logical ordering passed in 114.821 seconds; the initial identity
build is advancing in the same worker. Do not interrupt or replace this
uncheckpointed build. No monthly acceptance yet.

Current state supersedes older live-worker details below: April exhausted its
three requests, retaining 171,966,464 authenticated-prefix bytes and zero parsed
CSV rows. PID 42392/session 79427 is terminal (exit 1); the closed-writer receipt
and all failed counters remain. March and the previous eight months are closed.
Owner-requested scoped fixes now hash prefixes before response setup and avoid
per-directory Path reconstruction in the exact census. Focused tests: 73 passed;
full V2 regression: 279 passed in 252.66 seconds. The retained prefix independently
matches its checkpoint SHA-256 and length. Do not rerun recover_guard.py against changed code.
A linked execution revision and explicit extra April request allowance are
required before further acquisition. No queue/prefetch amendment is approved.
See the latest raw-acquisition comparison in batch2_execution_report.md.

Latest live worker: PID 42392, creation epoch 1792932936.4568825, session 79427,
running `recover_guard` under `execution_preflight-v2.json`. Its capsule SHA-256
is `d7100663c4f1f167a9033f08fab4b3d92648d819dc7fc38a8d70b5fd9ce6b14a`.
The revised full suite passed 276 V2 tests; 20 current focused checks passed.
The five earlier fixture failures were Windows path length, resolved by a fresh
short basetemp, not a source/contract change. The original 113-pass V1 receipt
remains applicable and all 306 eligible baseline files passed preservation checks.
The original worker and test-failure paragraphs below are historical checkpoints.
March acceptance and monthly closeout passed; April 2025 is now PENDING in the
same worker. Continue the eight-month queue only through that worker. Nine of
24 monthly snapshots are accepted and closed; seven Batch 2 months remain.

March source parsing and logical ordering have passed: 4 members EOF/CRC PASS,
3,168,271 parsed rows, 3,172,000 reserved rows, 41,033,000 cumulative reservations.
Identity build and independent verification passed in 2,032.143 seconds. The
live worker completed endpoint reconciliation in 176.940 seconds, candidate cache
verification in 86.474 seconds and public cache verification in 49.131 seconds.
The accepted March manifest SHA-256 is
`e6065c72f55e16921ac75f9caf020b9ec0bf9b583af72cc04a82d9b45f6fb764`.
Its current bytes independently match that pin. Registered cleanup and monthly
closeout passed in 418.673 seconds, with zero deleted files/bytes and nine
successful manifest-bound representative reader probes. The April budget pins
March as its parent; do not restart or advance a separate writer.

Current recovery: worker 12552/session 27543 was stopped only after its exact
297,795,584-byte prefix authenticated; zero CSV rows and no identity build had
started. The owner approved the resource-guard fix and a fourth March request
only. `archive_request_extension_v1.json` preserves the original immutable grant
and all counters/caps; other months still have three requests. The old worker
is no longer live. Fifty-six focused checks passed; the revised full V2 suite
is running. Freeze a linked v2 execution capsule before prefix recovery; do not
restart the original v1 launch script against modified code.

Preflight suites passed (273 V2 / 113 original V1/Stage 0). The queue is running
in session 27543, body PID 12552, creation epoch 1792930544.3324988. Authenticate
that exact process against the private launch receipt before polling/recovery;
quiet output is not proof of death. The v1 execution capsule SHA-256 is
`c7a74472dfd761a462d9eadf8f969cd5f07a2adcba8576c74f23a856cc92f04d`.
March's first phase authenticates the accepted parent chain. No new month is
accepted merely because the worker launched. Preserve the first failed bootstrap
receipt/source; its optional-pin format issue was fixed without changing gates.

Resume `docs/superpowers/plans/2026-10-25-stage1-batch2-eight-month-kickoff.md`
under `artifacts/v2/ingest/batch2_authorization_v1.json`. The active goal authorizes
March–October 2025 only, sequentially, including the internal June checkpoint.
Private progress, pre-change fingerprints, original driver backups and test
receipts are in `data/v2/stage1/batch2_202503_202510/`. Preserve that lineage;
do not restart Batch 1 or reset inherited 37,861,000 row reservations.

Queue routing/accounting implementation is in progress; authenticate current
worker/receipts before continuing. At this checkpoint no new raw requests or
source rows have been consumed. Eight of 24 months are accepted. Final eight
months require their own grant. No Git mutations or Stage 2.

## Final Batch 1 handoff — 2026-10-25

Final closeout tests: 262 V2 and 113 original V1/Stage 0 passed in separate
environments. Independent review's reporting pin gap and the public command's
own-launcher refusal are fixed. Fresh post-test authentication passed all eight
generations with zero CSV rows; post-test cleanup eligibility remains zero.

**BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY.** All four months and monthly/shared cleanup
passed. Worker 25824/session 29663 exited with code 0; do not restart it.
Final manifest: `data/v2/stage1/batch1_202502/accepted/manifest.json`, SHA-256
`284a8ab3ece9df0912d35c4c6a263e151cd6228d27367c0ab6b0fc28af22040f`.
Eight of exactly 24 source months are accepted; sixteen remain. March–June 2025
is proposed in `artifacts/v2/ingest/batch2_202503_202506_proposal.md`, not authorized.

Evidence: `batch1_execution_report.md`, `batch1_validation.json` and
`batch1_inventory.json` under `artifacts/v2/ingest/`. Cumulative row debt is
37,861,000. Preserve all original failures, reservations and code capsules.
February recovery used no CSV rows/downloads and unchanged physical ceilings.
The closure defect is fixed; 73 relevant tests passed. Registered cleanup found
no safely disposable files; zero deletions does not authorize broader cleanup.
No legacy files or Git state were mutated. Stage 0 CONDITIONAL_PASS; Stage 1
IN_PROGRESS; Stage 2 NOT_STARTED. Historical identity/calendar completeness and
production eligibility remain unresolved. Prior checkpoints below are historical.

## Owner-approved February recovery — 2026-10-25

The owner approved continuation after the runtime-boundary report. A separate
four-hour February-only authorization is pinned in
`data/v2/stage1/batch1_202411_202502/february_recovery_authorization_v1.json`.
Issued epoch 1792907247.0060308; deadline 1792921647.0060308. The original
72,000-second batch ceiling, 7,200-second closeout reserve and all physical limits
remain unchanged. Earlier elapsed time and 37,861,000 cumulative reservations
remain charged. No additional source rows, requests or downloads are permitted.

Windows System events establish Modern Standby entry at 05:07:34 and exit at
11:07:57 local, immediately preceding the resource-stop receipt. This supports
standby, not six hours of active parsing, as the elapsed-time failure mechanism.
No system power settings were changed. The original stop receipt was preserved
as `batch1_202502/resource_stop_before_recovery_v1.json` before resumed admission.

The v3 code capsule preserves the original v2 capsule and freezes the minimal
closure fix, shared retained-source finalization and February-only recovery
entry point. Focused driver/recovery tests: 27 passed in 7.56 seconds. Relevant
driver/recovery/collections/fresh/acquisition/cleanup regressions: 73 passed in
55.11 seconds. Three previously pending closure tests are now green.

Recovery launched in session 29663, body PID 25824 / creation epoch
1792907278.243391. Authenticate that process and its launch receipt before
polling or recovery; never infer death from quiet output. Do not restart accepted
November–January or reparse February. Stop after February, registered cleanup
and final Batch 1 handoff. The remaining sixteen months and Stage 2 are not approved.

## Resume inspection — 2026-10-25: February runtime boundary

Terminal session 90421 no longer exists; no Python worker was observed.
November, December and January budgets are COMPLETE, finalized and public-cache
verified. February remains PENDING. Its durable source proof records 2,031,257
rows across three EOF/CRC-PASS members and 2,034,000 reservations; no identity
build was reserved. These proofs were inspected, not freshly reauthenticated.

February resource_stop.json records monthly runtime expiry, 33,743.91741371155
charged batch seconds and 22,210.217835199997 guard-runtime seconds. The approved
monthly maximum is 21,600 seconds. Its logical_ordering timing entry remains
unfinished; that historical ACTIVE entry does not mean a worker is running.
Do not borrow unused aggregate time or restart blindly. A bounded February-only
runtime extension is required for checkpoint authentication, ordering diagnosis
and remaining admission checks, with zero CSV reparse/download and unchanged
physical ceilings. Preserve all counters, source proofs, original code capsules
and the stale owned lock as evidence. Do not assume partial ordering is reusable.

Seven of exactly 24 source months are accepted SOURCE_SNAPSHOT_ONLY. February,
the closure regression, final cleanup and final batch reporting remain pending.
Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.

## Latest Batch 1 checkpoint — November closeout passed

Keep polling session 90421, body PID 32624 / creation 1792874443.1852014. November
is accepted and closed; December's separate monthly budget has opened. Do not
restart the worker, reparse November or rebuild its accepted identity.
November manifest hash:
`07aa7c2f1e74bc05c4e78aab653fc8f5a6c787f387ce1e042a78f59d22f429f4`.
All 3,710,134 occurrences, 32 independent partitions, 7,420,268 directional rows,
cache and cleanup checks passed. No eligible month-owned spill remained; zero
deletions were recorded. Shared registered test bulk remains for final cleanup.
Cumulative source reservations are 31,386,000, including all inherited debt.
Use batch1_inventory.json for the current five-of-24 accepted checkpoint.
December–February and final batch checks are still pending under the same grant.
Resolve the recorded repeated-closure regression after the frozen writer exits;
do not modify running code. The goal is not complete and Stage 2 is not authorized.

## Latest Batch 1 checkpoint — November identity checkpoint saved

Continue terminal session 90421; body PID 32624, creation 1792874443.1852014,
was confirmed live. November source EOF/order checks passed and its identity
descriptor is pinned to accounting. Independent identity verification has begun;
accounting is still PENDING. Do not rebuild the identity or reparse CSVs.
No separate polling cell is active at this checkpoint; use write_stdin on the
same session. Source/identity evidence is in `data/v2/stage1/batch1_202411/`.
The four-month goal, original batch/month clocks, reserved closeout and all
failed charges remain unchanged. No new month is accepted yet.

## Active Batch 1 — 2026-10-25

November 2024–February 2025 is separately owner-approved under
`artifacts/v2/ingest/batch1_authorization_v1.json`. The reusable driver is
`scripts/stage1_batch1.py`. Focused/regression checks, frozen lineage and preflight
passed; the authentic worker launched in session 48617, body PID 19692,
creation time 1792874197.26431. November parent authentication is the first phase.
Session 48617 has now exited with a driver descriptor-shape error before metadata,
downloads or CSV rows. The authenticated parent itself is intact. A synthetic
regression reproduced the optional-byte-length mismatch; a versioned driver fix
is being validated. No source attempt/build was consumed and no new month is
accepted. Use the next explicit launch receipt rather than restarting old code.
Recovery launched in session 90421, body PID 32624, creation time
1792874443.1852014, using execution_preflight-v2.json and executed-code-v2.json.
Parent authentication passed in 12.494 s; bounded official November metadata
passed in 2.662 s: 724,347,545 archive bytes, four CSV members and 724,346,979
declared uncompressed bytes. Acquisition is the current phase at this checkpoint.
Authenticate the process/launch evidence and poll session 90421; never relaunch
because console output is temporarily absent. The worker owns all four months.
Use `data/v2/stage1/batch1_202411_202502/` for current worker/accounting evidence;
do not restart October or borrow its closed grant. No other month or Stage 2
is authorized. Historical authority statements below retain their original scope.

## Reporting clarification — 2026-10-25

Read `artifacts/v2/ingest/october_reporting_corrections.json` with the original
validation. Do not refund reservations or rewrite private completion receipts.
The original completion audit's report/proposal hashes describe their historical
versions before this explicitly dated documentation correction; the validation
and inventory remain unchanged. The next queue remains proposed, not authorized.
Use the clarified aggregate/monthly clocks and disk scopes in
`remaining20_execution_plan.md` when seeking the next execution approval.

## Historical handoff — October completed; no remaining-month execution authority

The October goal passed SOURCE_SNAPSHOT_ONLY verification and its scoped cleanup.
The source worker and both cleanup revisions exited successfully; no completed
worker should be restarted. The accepted manifest is
`data/v2/stage1/october_202410_1/accepted/manifest.json`, SHA-256
`2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`,
with the unchanged June parent `a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4`.

October contributed 5,150,054 rows from one parse, six verified EOFs and
10,300,108 directional endpoints. All 32 independent identity partitions passed.
Cumulative collection counts are 19,089,771 occurrences, 19,089,230 canonical,
483 exact duplicates and 58 conflicting occurrences. Source reservations are
27,672,000 including all inherited/unused debt; closed grants are not reusable.

Cleanup removed only 1,380 registered synthetic bulk files / 22,391,541 bytes.
The original zero-deletion receipt was retained when a scope-directory false
positive was fixed. Post-cleanup source/public caches and four monthly reader
probes passed with zero new source rows. Unregistered/non-allowlisted fixtures,
all real data/code/accounting and old protected June spills remain preserved.
Do not rebuild retired test roots as a prerequisite to reading accepted data.

Read `artifacts/v2/ingest/october_pilot_report.md` for exact commands, phase costs,
limits, tests and qualifications. `october_queue_inventory.json` is the active
24-month inventory: four cached/accepted, 20 required. The proposed next scope,
limits and consolidated approval prompt are in `remaining20_execution_plan.md`.
Do not execute that queue, prefetch another archive or start Stage 2 without its
separate approval. Keep the nine-stage roadmap, V1 and all accepted pins unchanged.

Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. Timestamp
basis remains OWNER_APPROVED_PROVISIONAL; historical identity/calendar completeness
and production eligibility remain unresolved. Source ZIPs stay in `data/raw/`.
Branch `stage/0-admission`, HEAD `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`;
changes are unstaged/uncommitted. No training, PostgreSQL or dependency changes.

## Previous handoff — cleanup verified; October required separate execution

Scoped April–June synthetic-output cleanup passed: 4,439 exact bulk files /
442,686,647 logical bytes removed, including this goal's validation fixtures.
Real accepted objects, legacy aliases, identities, required recovery/provenance,
frozen code and all accounting remain intact. Post-cleanup protected-file and
April/May/June reader checks passed; six protected June spills remain untouched.
Fresh tests: 208 V2 plus 113 separate V1/Stage 0 passed.

Read `artifacts/v2/ingest/cleanup_execution_report.md` for exact paths/evidence,
retained uncertainty, resources and scope. The final next prompt is
`artifacts/v2/ingest/october_pilot_kickoff.md`; do not execute it merely because
this handoff exists. Future registered-scratch cleanup requires the policy
approval described there; no broad retention amendment was applied.

Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. No live cleanup
worker remains after the execution receipt; verify process state before any new
job. Do not rerun the completed deletion driver or rebuild retired test fixtures
as an admission prerequisite. All historical launch notes below remain history.

## Accepted-data checkpoint — May and June accepted, 2026-10-24

Both source-once collections passed their complete exact legacy-equivalence,
independent identity, output authentication and zero-CSV-reparse cache gates.
May manifest: `eb59fd468b669b09d96a67f0946f319c43f39d694268fb96f9c98b6c70598502`.
June manifest: `a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4`.
Their outer budgets are COMPLETE with authenticated cache-reuse evidence.
The worker PID 26432 has exited; watcher 1727 is gone and the writer lock is
absent. The launch/PID notes below are historical, not restart instructions.

No source CSV reparse, download, cleanup, Git mutation or Stage 2 occurred.
Read `artifacts/v2/ingest/may_june_completion_handoff.md` for terminal counts,
timings, regression results, accounting and residual qualifications. Read
`remaining21_execution_plan.md` in the same directory for the next proposal.
Exactly 24 source months remain in scope: three cached and 21 not locally cached.
Do not execute the next pilot/queue or delete anything without its own authority.
Stage 0 is CONDITIONAL_PASS and Stage 1 remains IN_PROGRESS; historical identity
and contributing-calendar completeness still require their approved later gates.

## Historical checkpoint — May accepted; June active, 2026-10-24

May source-once integration passed, accepted manifest SHA-256
`eb59fd468b669b09d96a67f0946f319c43f39d694268fb96f9c98b6c70598502`.
Exact reconciliation: 8,555,249 occurrences, 8,554,708 canonical rows,
17,110,498 endpoint-quality rows, 483 exact duplicate occurrences and 58
conflicting occurrences. All 523 ranges and the ordered logical digest match
the accepted legacy snapshot. Output authentication and zero-CSV-reparse cache
verification passed. The original May identity was reused, not rebuilt.

June started automatically in the same session 61070 / PID 26432 (creation time
1792785878.4740849), with its separate ledger and one initial identity build
authorized. Its `launch-001.json` and current runtime/progress records are
authoritative; do not reparse accepted April/May rows or restart a live worker.
June's initial identity build and independent verification have passed; the
combined operation took 2,908.229 seconds. Exact legacy-snapshot equivalence is
active and June's outer admission gate remains PENDING. Read-only watcher cell
1727 owns terminal-session 61070
polling. Resume it with `functions.wait`; do not create concurrent session
consumers or mistake an observation timeout for worker failure.
Historical accounting remains unchanged. Stage 1 stays IN_PROGRESS; historical
identity, calendar-window completeness and later-stage production admission
remain unresolved. Source-snapshot equivalence does not prove forecast skill.

## Historical controlled performance recovery — 2026-10-24

Recovery is live in terminal session 61070, body PID 26432, creation time
1792785878.4740849 (`source_once_may_v2/launch-002.json`). Authenticate launch and
process identity before taking any action. The final focused run passed 36 tests;
the full census run had five path-length failures, all covered by the shorter-
path 11-test rerun. A Windows boot-estimate drift check was corrected with strict
elapsed-clock continuity; the same accounting origin and all failed time remain.
Recovery replays the prefix for digest/counts while skipping its 412 proven SQL
comparison ranges. It must finish May before the automatic June initial build.

PID 18564 is stopped, not a currently running worker. Its matching process was
stopped only after authenticating 412 exact ranges (6,750,208 occurrences) and
the complete independent identity proof. A tested disk-census optimization
preserves exact accounting and every physical limit/check. Full regressions
precede automatic checkpoint recovery under the same completion authority.
See `completion_census_speedup.md` and the private performance-handoff receipts.
The previous live-PID statement below is historical; all charges remain intact.

## Historical live continuation — 2026-10-24

The completion-authorized May/June worker launched in terminal session 64321.
Its body PID is 18564, creation time 1792780873.4070647; authenticate that identity
and the durable launch/closure records before recovery. May uses
`data/v2/stage1/source_once_may_v2`, reusing the original completed identity;
June is automatic only after May's acceptance. No replacement identity or source
CSV parse is authorized. The original closed ledgers remain immutable.
Fresh V2 regressions passed 187 tests, separate V1/Stage 0 regressions 113, and
the final operator alias/provenance checks 7. See `completion_v2_validation.md`.
No new monthly acceptance is claimed at launch. Runtime has bounded progress-led
slices under completion authority; all physical ceilings remain unchanged.

## Active continuation — bounded May/June source-once integration, 2026-10-23

CURRENT OWNER SUPERSESSION: completion-based May/June runtime is approved by the
latest owner message and `may_june_completion_authorization_v2.json`. The closed
grants/ledgers below stay immutable. The 300-second diagnosis passed in 24.34
seconds; batching removes demonstrated per-ID SQL overhead, and durable identity
partition recovery passed focused regressions. No real verification worker is
currently launched. The runtime/admission metadata adapter is implemented;
fresh full regressions and focused independent review precede May recovery.
Continue from `completion_v2_progress.md`. All physical/scientific
limits and the May-before-June gate remain unchanged. The following terminal
budget statements describe the now-superseded runtime authority, not a new block.

TERMINAL UPDATE: the May verification worker is stopped at its runtime boundary.
Attempt-003 closed at 14,271.560534799937 actual charged seconds, reserving the
remaining 128.43946520006284 seconds for mandatory handoff within the unchanged
14,400-second ceiling. The ledger charges the whole reservation without refunds.
Independent verification has no completed proof; exact equivalence has not
started, no source-once May result is accepted, and June has not launched.
The full authenticated identity and all original artifacts/code/counters remain
retained. Do not restart either month or reuse June's grant for May.
See `artifacts/v2/ingest/may_verification_runtime_boundary.md` and private
`source_once_may_1/attempt-003-closure.json`. Watcher 1520 only observes the stopped
session; the following recovery-launch statements are now historical.
Next proposed authority is 300 additional May-only seconds for bounded diagnosis
and synthetic proof/checkpoint tests, not another full verification run. No
additional time is currently approved. Goal objective remains incomplete.

Latest checkpoint handoff: May's complete identity descriptor and identity bytes
authenticated against library accounting, source proof and the April parent.
Descriptor SHA-256:
`b577ba8fdea5c1cb8fb390e7c1ee0604b6c2271d2ed66b0f6255c8595ac21e01`.
Identity SHA-256:
`0fce65626cb6e3051c9cb9ae010cc55d7af6b7385686ad399460fa5d30d8b9d4`.
Old PID 27872 was stopped only after authentication; attempt-002 closure retains
12,258.804357699933 charged seconds and original executed-code lineage.
The tested sampler-only guard is deployed at SHA-256
`af052eff5e2b4f95f07d03c521305b7468a7650ee1a061fe64e5db9160b30232`.
Seven focused checks and 27 relevant regression tests passed. A recovery-wrapper
ownership-path typo was reproduced before its one-character fix. All elapsed
work and extra synthetic reservations remain inside May's unchanged grant;
pre-recovery charge is 12,563.025813699933 seconds, without refunds.

Verification-only recovery is running in session 19676 using
`scripts.stage1_source_once_recover`; no second identity build is authorized.
Read-only watcher cell 1520 owns polling session 19676; resume it with
`functions.wait` rather than creating concurrent session consumers.
Authenticate current launch/closure receipts and process state before resuming.
June remains gated on May acceptance and keeps its unchanged separate grant.
OS memory at the stop was recorded; unsaved guard counters are not historical
temporary-disk peak evidence. See `sampler_checkpoint_execution.md` in ingest
artifacts. The following live-PID statements describe the superseded old launch:

The matching goal is active. The owner-approved prompt is pinned through
`artifacts/v2/ingest/may_june_source_once_authorization.json` and
`may_june_source_once_preservation.json`. Both retained monthly input preflights
passed; their private namespaces are `source_once_may_1` and `source_once_june_1`.
No real CSV parsing, download, row reservation or cleanup is authorized. The
guarded May-then-June worker is live after 167 V2 and 113 V1/Stage 0 regressions
passed. Live handle: unified execution session 82581; owner PID 27872, authenticated
against `source_once_may_1/launch-002.json`. The May logical-order proof passed in
217.14975950005464 seconds and its sole initial identity build is active.

The new existing-library adapter's execution command is
`.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.source_once_integration
--execute-approved-may-june --resume-checkpoints --preallocation-fix`. Use the recorded process handle to observe the
current launch; do not run another instance while it is live.
May must pass before automatic June continuation. Never launch a second worker
while a live handle/PID exists. Recovery uses authenticated checkpoints, retained
closures and the same grant; an uncheckpointed identity cannot be rebuilt.

The first worker was stopped before allocation to correct duplicate guard scans;
249.42170880001504 seconds remain charged and its code/closure are retained.
Synthetic reservations total 1,200 seconds, allocated from May's unchanged
14,400-second grant. The resumed launch inherited 1,483.0901624999242 charged
seconds. Do not treat this inherited value as the current live total.
Do not edit the executing module or stop/restart the active identity build merely
because it is slow. The current identity is not yet a completed recovery proof.
The Windows abrupt-exit test now hard-terminates at the same boundary with exact
exit code 83; prior native access-violation failures remain recorded. Native DLL
root cause is NOT_VERIFIED. No dependency was changed.

Read-only watcher cell 1469 owns polling of unified worker session 82581. Use
`functions.wait` for that cell rather than starting a duplicate worker or another
concurrent consumer of the same session output. It returns when an identity
descriptor/resource stop appears or the worker exits; it never stops the worker.

An isolated sampler-lock candidate passed three focused tests; see
`artifacts/v2/ingest/sampler_checkpoint_followon.md` and the private candidate
validation receipt. Production remains unchanged, and its newly added sampler
concurrency regression is intentionally red until safe deployment. Never apply
the candidate during the uncheckpointed initial identity build. A full built
identity descriptor must first authenticate against library accounting and the
identity bytes, followed by evidence-preserving execution-lineage handling.

Prepared but unexecuted real recovery entry point:
`.venv-v2/Scripts/python.exe -B -m scripts.stage1_source_once_recover
--execute-approved-may-checkpoint-recovery`. Five synthetic descriptor/identity/
parent refusal cases passed. This operator requires the tested sampler candidate,
the authenticated complete identity, a dead old owner, remaining May time and no
retained spill collision. It creates no replacement identity, preserves old code
and accounting, and continues June through the existing runner only after May
acceptance. Do not invoke it while the current writer is live or before the
sampler deployment and full checkpoint authentication are safely completed.

Preserve all previous failure and acceptance records, including April's immutable
executed code. Final handoff must include exact-path cleanup proposals only and a
remaining-21-month budget proposal. No deletion, remaining-month acquisition, Git
mutation, PostgreSQL write, dependencies or Stage 2 is authorized.

## Historical terminal result — April source-once pilot PASS, 2026-10-23

Session 93020 exited 0. Bounded logical ordering proved all ordinals and pinned a
59-group reader descriptor before the sole additional identity build. The real
path references April's original canonical object in place. Independent identity
verification passed 3,860,371 IDs; 236 durable ranges matched every accepted
canonical/occurrence/quality field and the ordered logical digest. Original
preservation, cache reuse and publication passed. No CSV row, reservation, download
or authentic Parquet copy was added.

Accepted manifest: `data/v2/stage1/source_once_april_pilot_2/accepted/manifest.json`;
SHA-256 `1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06`.
Library receipt and budget gate are COMPLETE. The old failed identity/receipts
remain in pilot 1. Both namespaces were metered together; no counter reset,
refund or cleanup occurred. Tests: 157 V2 and 113 original/Stage 0 passed.

New worker clock: 5,825.9692972999765 seconds. Pilot total charge, including all
old debt, 600 reserved synthetic seconds and twenty reserved handoff seconds:
6,644.356462600059. Stage 1 total: 28,817.628142999834 seconds. Synthetic actual
reconciles upward to 465.4419126999924 seconds, not another 600-second charge.
Unused 555.6435373999411 seconds is not another-batch authority. Source reservations
remain 22,516,000. Aggregate sampled RSS peaked at 965,898,240 bytes; shared pilot
peak 1,158,365,353 bytes; temporary peak 22,652,610 bytes. Original 21/18-GiB
aggregate and 5-GiB shared-pilot caps were respected.

No worker or lock remains; branch/HEAD stay `stage/0-admission` /
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`, with an empty index and existing dirty
work preserved. Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.
Historical identity, calendar completeness and production-target proof remain
unverified; accepted snapshots are not forecasting-skill or live-inventory evidence.

See `artifacts/v2/ingest/april_ordering_execution.md` and `april_ordering_closure.json`.
Next proposal: `april_ordering_followon_proposal.md`, May 4 hours / June 6 hours,
zero CSV/downloads, after complete retained monthly objects are authenticated.
Those budgets and larger future disk caps are not approved or executed. Do not
start May/June, download the remaining 21 months, clean up or begin Stage 2.

## Previous terminal result — April source-once pilot BLOCKED, 2026-10-23

No worker or lock remains. The original-recipe bridge passed in 5.6333358 seconds;
the one initial identity build failed after 36.0730676 seconds at a physical
Parquet ordering assumption. The affected row group is a complete permutation:
physical position 75,207 contains ordinal 75,208, with all 66,000 expected ordinals
present once. This is not evidence of missing source data. Exact full-file
logical equivalence and authentic cache/publication gates remain unverified.

Retain `data/v2/stage1/source_once_april_pilot_1/identity.sqlite` (8,581,120 bytes),
its PENDING library receipt, FAILED pilot budget, all three launches/closures and
executed-code versions. No identity descriptor or accepted manifest exists.
An automatic restart must refuse this uncheckpointed file. The owner authorized
one initial build; unused time does not authorize replacing it.

Smallest next scope: test/fix bounded logical ordering, then obtain explicit
authority for one additional initial build with evidence-preserving handoff.
Keep all old/new pilot files inside the same 5-GiB ownership allowance and original
21/18-GiB aggregate caps. At closure, 6,401.612838399946 seconds remain; old debt,
600 synthetic seconds and final preservation charges are not refunded.

Fresh tests: 147 V2, 113 V1/Stage 0, 12 latest focused passed. Synthetic checks took
223.2397366 conservatively measured seconds within the 600-second maximum;
synthetic-suite peak RSS was not continuously recorded. Authentic sampled peak RSS
was 255,324,160 bytes. Final pre-report Stage 1 retained 16,628,017,259 bytes.
All original April output hashes, receipt pins and 399-file metadata checks pass.
Stage 1 cumulative charge: 22,971.65884199983 seconds; source reservations unchanged
at 22,516,000. No CSV parsing, download, cleanup, Git mutation or Stage 2 occurred.

See `artifacts/v2/ingest/april_source_once_pilot_report.md` and
`source_once_followon_proposal.md`. May/June and remaining-21-month budgets there
are proposals, not measured fit or permission to execute. Accepted legacy
April/May/June snapshots remain valid SOURCE_SNAPSHOT_ONLY; Stage 0 stays
CONDITIONAL_PASS and Stage 1 IN_PROGRESS.

## Previous terminal result — June accepted source snapshot, 2026-10-23

Session 20917 exited 0; no Python/DuckDB worker remains. The 90-minute June-only
extension completed all 140 comparison ranges, aggregate/logical reconciliation,
typed verification, preservation checks, zero-reparse cache verification and
atomic publication. Manifest: `data/v2/stage1/june_admission_2/accepted/manifest.json`,
SHA-256 `d5d42f24c5e3a3c349f09bd6316bed8f327952b168fb4d8bad323216e3e21dde`.
It references retained Parquet in place; no source CSV was reparsed or downloaded.

New charge 2,985.67375419999 seconds including the ten-second preflight reserve.
Preserve all old debt: June cumulative 11,385.991994399927 seconds; Stage 1
22,173.271680399776 seconds. June/total reservations stay 5,390,000/22,516,000.
Unused 2,414.32624580001 seconds remains June-only and is not another-month grant.
All old stops/receipts remain intact; original V1 and accepted April/May are unchanged.

Three-month reconciliation: 13,939,717 occurrences = 13,939,176 canonical + 483
exact duplicates + 58 conflicting occurrences for 29 IDs; 27,879,434 quality rows.
This is SOURCE_SNAPSHOT_ONLY, not historically validated production labels.
Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.

Authoritative closure and measured phase costs: `june_verification_extension_closure.json`
and `june_verification_extension.md` under `artifacts/v2/ingest/`. The exact 24-month
inventory remains three cached / 21 still required. Next is the authentic
source-once bridge and April-only zero-CSV pilot proposal in
`remaining21_execution_plan.md`; separate approval is required, and it has not run.
No other months, cleanup, dependencies, Git action or Stage 2 are authorized.
Earlier running/BLOCKED sections below are preserved historical checkpoints.

## Historical authorization — June-only 90-minute verification, 2026-10-23

The owner approved 5,400 additional seconds with zero CSV reparsing/downloads
and unchanged physical caps. `june_verification_extension_authorization.json`
preserves old debt and pins the new verifier. The old 11.5M progress is not
resumable proof: comparison restarts at row 1 and persists new authenticated
range checkpoints. Reuse the old identity export without copying or rebuilding.
See `june_verification_extension.md` for estimates and fresh synthetic tests.
Current namespace: `data/v2/stage1/june_admission_2`; confirm liveness before
resuming. June remains unaccepted until all correspondence/typed/cache and
publication gates pass. No remaining-month execution or Stage 2 is authorized.

## Historical terminal checkpoint — June BLOCKED_RUNTIME, 2026-10-22

Session 64438 is terminal (reported exit 1); no Python/DuckDB worker remains.
The prospective 10-GiB grant was applied without changing the old 8-GiB receipt.
Original source/identity/code proof authentication, current output-descriptor
anchoring and the 193,446,956-byte narrow identity export passed. All-field
comparison did not finish before the approved clock expired. Last observed
stdout progress was 11,500,000 of 13,939,717 occurrences; this is not a complete
or reusable prefix proof. Typed verification, post-verification large-file
authentication, cache verification and publication were not executed.

Charge 3,062.2889724000124 seconds, including the measured 0.12999149994-second
watchdog overshoot. Preserve all debt: June 8,400.318240199937 seconds;
Stage 1 19,187.597926199785 seconds. No remaining June processing allowance.
Reservations remain 5,390,000 June / 22,516,000 cumulative; zero new CSV rows,
reservations or downloads. Preserve ACTIVE accounting, writer record, all
checkpoints and `resource_stop.json`; do not use their stale elapsed field as
a refund or overwrite them with COMPLETE. No candidate/accepted June manifest.

Authoritative closure: `artifacts/v2/ingest/june_admission_closure.json`.
Execution/tests and next decision: `june_admission_execution.md` and
`next_june_admission_proposal.md`. The remaining-21-month plan is drafted in
`remaining21_execution_plan.md`, but acquisition/ingestion is not ready or
authorized. Source-once legacy-proof and budget integration still need a pilot.
Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.
No restart, extra source verification, cleanup, dependencies, PostgreSQL, Git
mutation or later month is authorized under this exhausted grant.

## Historical authorization — June zero-CSV checkpoint admission, 2026-10-22

The owner has now explicitly approved the prospective June-only 10-GiB working
set and the remaining 3,062.1589809000725 processing seconds. The frozen new
receipt is `artifacts/v2/ingest/june_admission_authorization.json`; the earlier
8-GiB grant and overshoot remain historical evidence, not rewritten approvals.
No new rows, reservations or downloads are permitted. RSS 2 GiB, retained Stage 1
18 GiB, combined additional 14 GiB and free-space reserve 10 GiB remain binding.

The no-copy recovery operator authenticates original source/identity/finalizer
lineage, durably pins current retained output descriptors, compares every output
value and performs typed/cache/publication checks. Do not execute the old frozen
operator under changed code. Current execution evidence is
`artifacts/v2/ingest/june_admission_execution.md`. June is not accepted merely
because this authorization exists. Stop after honest June admission and the
remaining-21-month proposal; no other-month execution or Stage 2 is authorized.

Started continuation: session 64438 / worker PID 34964, namespace
`data/v2/stage1/june_admission_1`, zero CSV rows. Confirm liveness before acting;
do not launch another worker or overwrite this attempt. The output descriptor
and reused identity proof are durable; complete correspondence/typed/cache/
publication evidence is still required. Later terminal updates supersede this
running checkpoint without erasing its receipt.

## Implementation-only checkpoint — source-once safeguards, 2026-10-22

The owner authorized Stage 1 code, synthetic fixtures and ADR-0010/C2/F/P2 storage
updates only. Source-once publication and manifest-bound readers now have synthetic
fixtures; no authentic migration or source processing has been executed. Exact
validation and review outcomes are recorded in
`artifacts/v2/ingest/source_once_implementation.md` and its validation receipt.

Existing code/document versions are backed up under ignored
`data/v2/implementation/source-once-20261022/`. Historical execution grants still
pin the old code, not these new verification functions. Do not update an old grant
or rerun its command to bypass that mismatch. A future recovery must explicitly
pin the appropriate original transformation and new verification lineage.

June remains BLOCKED_DISK and unaccepted, Stage 0 CONDITIONAL_PASS, Stage 1
IN_PROGRESS and Stage 2 NOT_STARTED. Preserve 22,516,000 cumulative reservations,
all failed receipts and the unused June clock. The 10-GiB June cap, authentic
source-proof bridge, real-data pilot, acquisition queue and cleanup remain
separately unapproved. No existing raw/private artifacts were changed.

## Terminal checkpoint — June verifier disk boundary, 2026-10-22

Session 71318 is terminal, reported exit 1; no source worker remains. Source-byte
authentication, independent identity proof and full finalization completed. The
watchdog stopped typed verification because original June + new outputs + spill
exceeded the unchanged 8-GiB monthly cap. June is NOT accepted. No candidate,
completed typed proof, cache check or public manifest exists.

Charge 1,737.8410190999275 new seconds; preserve 3,600.1882486999966 prior seconds.
June cumulative: 5,338.029267799924. Unused extension: 3,062.1589809000725 seconds.
Zero CSV rows/reservations/downloads; counters stay 5,390,000 June / 22,516,000 total.
`june_finalization_closure.json` is the terminal receipt; stale ACTIVE accounting
and locks remain preserved. Do not reinterpret their age as processing time.

Approved cap 8,589,934,592 bytes; sampled peak 8,623,626,859, known post-stop
footprint 8,629,132,249. The sampled watchdog overshot during burst allocation;
strict byte-cap compliance is NOT established. Scratch retained: 347,668,480 bytes.
No cleanup, relocation to hide usage, cap increase or automatic retry was performed.

Source, identity and finalization checkpoint pins match. Completed outputs total
4,157,528,764 bytes; metrics report 13,939,717 occurrences = 13,939,176 canonical +
483 exact duplicates + 58 conflicting occurrences across 29 IDs. These are finalizer
results, not typed admission. The output hash descriptor was lost before a durable
pin; a continuation must establish output correspondence and persist its descriptor
before typed checks. Do not blindly accept or rebuild the files. Do not reparse CSV.

Proposed next decision: June working-set cap 8 -> 10 GiB only, keeping the overall
18-GiB/14-GiB caps and the existing unused clock. Reserve scratch explicitly and use
bounded verification. This is not approved here. No other month or Stage 2.
Remaining-21-month planning is in `remaining21_budget_proposal.md`; current repeated
full-history snapshots cannot fit the 18-GiB retained cap at that scale.

## Closed authorization — June checkpoint finalization

The owner approved up to 4,800 additional June-only seconds, zero CSV rows/downloads
and unchanged physical caps. The separate frozen grant is
`artifacts/v2/ingest/june_finalization_authorization.json`. Preserve June's full
3,600.1882486999966-second failed charge; the amended ceiling is
8,400.188248699997 seconds. Preserve 5,390,000 June and 22,516,000 cumulative
reservations; no refund, new reservation or May-time borrowing.

Authenticate the existing source checkpoint and byte hashes, prove the existing
identity ledger independently and reuse the unchanged finalization logic in a new
`data/v2/stage1/june_finalize_1` output namespace. The old June files, stale lock,
failed receipts and April/May accepted artifacts remain unchanged. Both original
and new June storage count against the same 8 GiB monthly cap. Record all phase
costs. Stop after June acceptance or the resource boundary; propose budgets for
the remaining 21 months but do not execute them. No dependency/Git/PostgreSQL,
training or Stage 2 changes. Approval itself is not June admission.

## Terminal handoff — May accepted, June runtime BLOCKED, 2026-10-22

Session 73596 is terminal (reported exit 1). No source worker remains. May is
accepted; June is not. June's watchdog recorded `runtime ceiling` at
3,600.1882486999966 seconds, including synchronous stop/receipt overhead. Do not
borrow unused May extension time, reset counters or restart under this exhausted
allowance. This closure is `artifacts/v2/ingest/may_verification_extension_closure.json`.

June parsed 5,384,468 rows from all six CSV members, with EOF/SHA/CRC receipts and
a durable source-checkpoint pin. Reservations are 5,390,000 for June and
22,516,000 cumulatively. No earlier source CSV was reparsed. Finalization stopped
after at least 3,670,016 of the expected 13,939,717 collection occurrences; no
candidate/accepted manifest or cache verification exists. Partial output is not
admitted and must not be treated as complete. Source-cache bytes have not been
reauthenticated after the stop; matching the small checkpoint hash is not that check.

Preserve the original ACTIVE accounting, stale writer lock, unfinished timing
record, resource-stop receipt and partial files. They are not live-worker evidence.
The combined continuation inherited an old May OOM error; that is not proof of a
June OOM. The new terminal closure governs the current status without rewriting
these historical/interrupted receipts. Do not use monotonic time since the stale
phase start as actual processing time; it includes post-stop downtime.

Measured June costs: accepted-parent authentication 108.388860499952 seconds,
cached identity reconciliation 1,135.7303667999804 seconds and CSV transformation/
writes 1,540.7707030000165 seconds. Finalization was interrupted before output
authentication, typed verification, cache checking and publication. May's extension
used 1,502.0266827000305 seconds and zero CSV rows. Its later controller measurement
sets a conservative May charge of 7,910.037829899928 seconds; the immutable accepted
receipt itself records 7,910.020591199864. No failed debt is refunded.

Further June work requires a separate runtime amendment for checkpoint-based
derived-output finalization and verification, not another CSV parse or download.
See `next_stage1_june_checkpoint_proposal.md`. Stage 0 remains CONDITIONAL_PASS,
Stage 1 IN_PROGRESS and Stage 2 NOT_STARTED. No additional month is authorized.

## Closed authorization — May extension and conditional June

May is now ACCEPTED_SOURCE_SNAPSHOT_ONLY. Session 73596 passed zero-reparse cache
verification and published manifest SHA-256
`9cdda66509fc0a768ff09b2873f30d857d5b6a0f00bee618577cd3c2aa31138e`.
The extension used approximately 1,502 seconds, with zero May CSV rows reparsed;
the accepted May receipt records 7,910.020591199864 seconds. June started
automatically and subsequently stopped as recorded above. Do not launch a writer.

The owner approved 1,800 additional May verification-only seconds, zero additional
CSV rows/downloads and unchanged physical limits. The full prior May charge of
6,408.011147199897 seconds remains charged; the amended ceiling is
8,208.011147199897 seconds. The separate frozen receipt is
`artifacts/v2/ingest/may_verification_extension-001.json`.

The source proof is reused. The previous output comparison was observed, but its
manifest/logical digest were not durably saved. Only those missing descriptors
must be reconstructed from authenticated Parquet, with new hash-bound phase
checkpoints before remaining authentication, cache checking and publication.
No May CSV reparse is authorized. June follows only after accepted May admission,
under its unchanged 6,500,000-row / 3,600-second / 8-GiB limits. The pipeline now
records phase timings including authentication and publication. All historical
failure records below remain unchanged. Read terminal receipts before resuming.

## Immediate handoff — stopped at May runtime boundary, 2026-10-22

Session 53797 is terminal, exit 1. No worker or writer lock remains. Do not resume
or start June under the exhausted grant. May source proof is complete and pinned:
`a32b0b484ed6fcd65a8bb45aead9e89e9a09d1faf72a20835487585698e4715e`.
No May CSV reparse or new download is needed or authorized. All source reservations
are charged: May 9,398,000 and cumulative Stage 1 17,126,000.

Independent comparison passed all 8,555,249 collection occurrences. Typed manifest
verification returned before the runtime stop in post-verification byte hashing.
The in-memory descriptor was not saved; candidate/accepted manifests and cache
admission are absent. Do not mistake the observed field-comparison record for a
process-issued output checkpoint or admission proof. Original failed receipts and
candidate Parquet remain unchanged. June has not started and its allowance is
unspent; do not borrow it for May.

Closed measured May charge is 6,408.011147199897 seconds, including conservative
startup/closure overhead. Preserve the full charge and every failure. The next
bounded proposal is artifacts/v2/ingest/next_stage1_verification_only_proposal.md:
zero CSV rows, unchanged physical limits, proposed 1,800 verification-only seconds
after profiling/checkpoint corrections. Explicit runtime approval is required.
After May admission, June may proceed automatically under unchanged limits.
No other month, Git mutation, PostgreSQL write, training, dependency or Stage 2.

## Previous owner approval — fresh cached-May proof and conditional June, 2026-10-22

Live checkpoint: session 29478 earned a durable all-field source proof for
4,694,878 May rows/all five members, spending exactly 4,699,000 new reservations.
Source-proof hash and current evidence are in may_comparison_execution.md.
Do not parse May CSV again. Output reconciliation/cache admission is still pending;
only checkpoint-based zero-CSV continuation within the original remaining clock
is permitted after a safely closed failure. Do not assume a running worker stopped.

Session 29478 subsequently closed FAILED after an internal DuckDB join OOM, not a
source mismatch. Its clock/resources are preserved. Scoped bounded-key correction
passed 91 V2/113 prior tests. The active checkpoint-only continuation is session
53797 with may_comparison_correction-001.json and --resume-proof-only; no new May
CSV rows are allowed. It must finish May acceptance, then June under unchanged
June limits. Read terminal receipts before deciding whether the live worker ended.

The exact budget amendment is approved. Use only the frozen fresh-comparison
entry point after synthetic validation and resource preflight; do not restart the
closed original cached-batch command. One May comparison may reserve 4,699,000
rows over old debt (May total 9,398,000), spending at most 3,600 seconds over
2,807.9408685999224 charged seconds. May disk 6 GiB and all physical guards stay.
Source proof must be durably anchored before later verification; in-place candidate
files and failed accounting remain unchanged. Only authenticated source-proof
continuation may skip CSV parsing, preserving all rows and the maximum clock debt.
June follows only after May admission, with unchanged 6,500,000/3,600 seconds/8 GiB.
No other month, source download, Git mutation, PostgreSQL write or Stage 2.
See may_comparison_authorization.json and execution report for current receipts.

## Immediate next action — resolve May provenance within an amended budget

Do not rerun ingestion or launch June. The cached May command (session 31766)
exited 1 during global hash sorting after full source parsing/output creation.
May is FAILED_NO_RETRY and unaccepted; June is NOT_STARTED. Original failed
accounting and April acceptance are immutable. Current code fixes are not the
executed version; original executable backups are pinned in the local checkpoint.

The full May cache lacks an original source-checkpoint hash in its failed receipt.
The proposed zero-CSV recovery was rejected in review, never launched, and now
fails closed before writing an addendum when that anchor is absent. Byte-only ZIP
verification or hashing the cache now would not establish source correspondence.
Duplicate verification must independently derive classes from source occurrences,
not reuse producer SQLite decisions. Launch reserve remains 1 GiB available RAM.

Remaining May capacity: 801,000 rows and 792.0591314000776 seconds after conservative
post-failure metadata charges. A full source comparison cannot fit. Request the
explicit amendment in `artifacts/v2/ingest/next_stage1_batch_proposal.md`; it is
PROPOSED only, not executable authority. No reparse/rebuild has been authorized.
Do not borrow June's allowance, refund old reservations, reset clocks or weaken
provenance checks. Continue to June automatically only after an approved May
comparison, accepted manifest, independent reconciliation and zero-reparse cache
proof pass within the amended bounds.

Latest validation: focused 10 passed (25.53s), V2 83 passed (73.94s), prior 113
passed (11.12s), in their existing compatible environments. No single-environment
full-suite pass is claimed. No dependency, download, PostgreSQL or Git mutation.
Stage 0 CONDITIONAL_PASS and all scientific/production gates remain unchanged.

## Previous authorized scope — May and June pre-launch checkpoint

The owner expanded May-only execution to include cached June after May succeeds,
without confirmation between months. The subsequent instruction authorizes the
recorded combined scope/budget and task-related fixes within its bounds. The
executable grant is `artifacts/v2/ingest/may_june_authorization.json`; the preceding
proposal remains historical, not an active accounting record.
The May-only grant remains 5,500,000 reservations/3,600 seconds/6 GiB new disk;
the proposal adds June 6,500,000/3,600 seconds/8 GiB, combined 12,000,000 new
reservations/7,200 seconds/14 GiB new disk, and raises total retained Stage 1 disk
from 10 to 18 GiB. RSS/free-disk/RAM/member safeguards stay unchanged. New cumulative
reservation ceiling would be 19,728,000; old April 7,728,000 remains immutable.

Preflight only: both ZIP hashes match prior pins; May has five members and June
six, with local central-directory metadata matching the prior byte/CRC/header
audit. Logical row counts remain unmeasured. Provider checksum, remote identity
and independent member-list evidence remain NOT_VERIFIED. No real rows parsed,
active accounting or real-source parse existed at this pre-launch checkpoint.
Minimal incremental registration/reconciliation and synthetic tests are implemented.
Perform May
admission and zero-reparse cache proof, followed automatically by June within
remaining per-month/combined capacity. Stop on integrity/contract/limit failures;
never retry or reset debt. Read April below as the last accepted checkpoint.

## Last accepted April handoff — fresh-source initial batch PASS, terminal

The separately approved single fresh April stream finished successfully: session
53618, exit 0. Do not rerun it. The exclusive workspace is
`data/v2/stage1/april_fresh_verify_1/`; its COMPLETE accounting pins accepted
manifest SHA-256 `ce1429ddac38c9506e580fa8b0adbf464623d2ed7432518e59cc6ef55f5d5cb5`.
The private candidate cache check passed before publication with zero extra CSV
rows. `artifacts/v2/ingest/fresh_verification_result.json` records full evidence.

All four members passed CRC/SHA/bytes/EOF, with 965,093 / 965,093 / 965,093 /
965,092 rows. Every fresh canonical field matched staging; independent duplicate
classification and full output/endpoint reconciliation passed. Total 3,860,371
canonical rides, zero exact/conflicting duplicates, missing ride IDs or quarantines,
and 7,720,742 endpoint-ledger records. Missing assignments remain explicitly
recorded: 1,939 departures and 10,498 arrivals. Production endpoint eligibility
remains NULL, linked-trip replay FALSE, and provider timezone verification false.

ACCOUNTING: all 3,864,000 additional reservations used; cumulative 7,728,000, no
refunds. Old failed and interrupted receipts plus recovery_closure.json remain
byte-identical. Cumulative clock is 2,877.2418560999213/3,600 seconds. This run used
863.5460578999482 seconds, 1,951,174,656-byte peak RSS and 3,123,204,864-byte aggregate
Stage 1 disk. No limit expanded except the owner's exact new row exception.

STATUS: Stage 0 CONDITIONAL_PASS unchanged; Stage 1 IN_PROGRESS — INITIAL BATCH PASS,
not full Stage 1 PASS. The old recovery remains a historical failure. Fresh pinned
source proof, not a backdated ledger hash, closes current April admission.
Historical station identity, calendar-window completeness, positive production
baseline and the remaining historical ingestion are still unverified. The source
inventory remains exactly 24 months, three cached and 21 not cached. No downloads,
other months, training, PG writes, dependency changes, Git mutations or Stage 2.

STOP: the approved one-attempt operation is complete. No automatic continuation,
reparse, new month or next stage is authorized. Future batches need a separate
bounded grant and new durable accounting; do not reopen or overwrite this snapshot.

## Previous April recovery handoff — BLOCKED, terminal

Session 92349 exited 1 after a controller fail-closed stop. Do not poll, resume,
restart or reset its receipt. No accepted manifest or cache check was reached.
The source ZIPs and failed April namespace remain unchanged. The interrupted
recovery receipt still says ACTIVE_VERIFICATION_NO_RETRY but is NOT a live worker;
the terminal handle/process check and accounting addendum are recorded in
artifacts/v2/ingest/recovery_closure.json. One attempt used; none remain authorized.

BLOCKER: the accepted full Stage 0 ledger has no acceptance-time byte/logical
fingerprint pin in the inspected evidence. Older stored ledger hashes identify
different partial/failed directories. A newly computed hash is not historical
proof. Do not assume the reference is unchanged, retrofit a current hash as old
evidence or reparse source CSVs without a new explicit grant.

The review also found COMPLETE-before-cache abrupt-exit exposure and NULL replay
flags passing a truthiness check. Both were reproduced and fixed using synthetic
fixtures only; recovery now requires an authoritative historical reference pin.
Corrected code has 63 focused tests passing (34.54s), including an actual abrupt
child-process exit. It has not rerun on authentic artifacts. Executed source is
preserved under checkpoint-20261021-recovery-executed; the original grant remains
unchanged and intentionally does not authorize this corrected version or a retry.

COUNTERS: old reservations 3,864,000/5,000,000 unchanged; zero extra CSV parses.
Conservative cumulative clock including failed ingestion, local cache audit and
stopped recovery: 2,013.6988183999201/3,600 seconds. Remaining allowance is not
permission. Three of 24 original monthly ZIPs are cached; 21 remain required.

NEXT PROPOSAL ONLY: locate an authoritative acceptance-time full-ledger pin,
or authorize fresh bounded source proof and sufficient cumulative row/runtime
budget. Full Stage 1 includes acquiring/ingesting/verifying all 24 months, but
the current grant permits no downloads or additional months. Reuse the three
cached originals rather than downloading them again. Stage 0 stays CONDITIONAL_PASS;
full Stage 1 remains BLOCKED/incomplete. No Stage 2, dependency, PG or Git action.

## Previous Stage 1 execution (failed initial attempt)

STAGE: 1 | HEAD: f8b86c7141642e7b3f51451bd76b1e5b291ab07b | BRANCH: stage/0-admission

STATUS: BLOCKED — initial cached-April session 37977 exited 1 during final
provenance verification (DuckDB 1 GB spill cap). FAILED_NO_RETRY accounting and
all candidate files are preserved. No accepted manifest exists. Do not poll the
finished worker, retry ingestion or invoke the normal accepted-cache verifier.
Reserved rows: 3,864,000; charged runtime: 1,320.6988183999201 seconds. Unused
allowance is not authorization for another attempt.

AUTHORITY: The owner submitted PLEASE IMPLEMENT THIS PLAN with the audited
kickoff. `artifacts/v2/ingest/authorization.json` records the fresh Stage 1 grant;
Stage 0 receipts/counters remain closed and unchanged. Stop at the initial-batch
handoff. No second source attempt, other month, Stage 2, dependency/PG/Git action
or public release is authorized. Historical identity/calendar/production-baseline
conditions remain unresolved before affected Stage 3/4 admission.

CODE: New src/v2 contracts, safe streaming, SQLite duplicate reconciliation,
typed Parquet and manifest-authenticated local CLI commands. The post-failure
provenance verifier uses bounded exact ordinal checks; its real-candidate behavior
remains NOT_VERIFIED. The executed original code is separately preserved under
checkpoint/executed_src and pinned by authorization.json. Do not relabel existing
outputs with a new parser hash. Current regressions cover 164 distinct tests:
51 new, 113 prior, with an overlapping 160-test V2-environment run.

PRESERVATION: All 129 preexisting nonignored files were unchanged at source
preflight. Shared documents are backed up in ignored
data/v2/stage1/checkpoint-20261021-initial/. V1 and existing Stage 0 evidence stay
unchanged. Changes remain unstaged and uncommitted.

CACHE AUDIT: The owner subsequently authorized local April–June raw-source
verification, not another ingestion. Three original ZIPs have pinned hashes,
verified local member integrity and compatible headers. All 24 target months are
listed once in artifacts/v2/ingest/source_inventory.json: three cached, 21 full
archives required. Do not redownload the pinned cached months unnecessarily.
Missing provider retrieval receipts/checksums, May/June row-level verification
and calendar completeness are explicit limitations. V1-derived tables, model
outputs, partial samples and unaccepted Stage 1 candidates are not ground truth.

NEXT PROPOSAL (NOT EXECUTED): Authorize verification-only recovery of the retained
April candidate: no source trip decoding/downloads, bounded exact reconciliation,
preserved original transformation lineage and cumulative resource debt, immutable
acceptance followed by an authenticated zero-reparse cache hit. May/June reuse in
later ingestion needs a separate bounded batch grant. Stop before Stage 2.

## Accepted Stage 0 handoff (historical execution authorization)

STAGE: 0 | BASE_SHA: 89fa8ff7f5b5b2fe4e03be536cbbb890596a9772 | BRANCH: stage/0-admission

STATUS: CONDITIONAL_PASS_SOURCE_SNAPSHOT_ONLY, not full PASS. The authorized memory-recovery run completed all four members and seven all-lead/both-direction origins. Historical identity/calendar coverage and production-target baseline remain conditions. Stage 1 has not started and is not authorized; work stays unstaged/uncommitted.

CURRENT_CHECKPOINT: Session 79656 completed with exit0/PASS_SOURCE_SNAPSHOT_ONLY. Report snapshot_memory_recovery_verification.json pins 3,860,371 unique rows, four EOF/hash/CRC checks, zero duplicates/conflicts/malformed/missing ride IDs and 336 eligible snapshot prediction-label pairs. Independent read-only SQLite, exact UTC-week arithmetic and future-label mutation checks pass. All 672 production counts remain NULL. Original failures/headers/journals remain preserved and closed; do not reopen them.

CURRENT_VALIDATION_AND_LIMITS: Post-source tests 100 focused/113 full-suite passed (8.43s/10.53s). General limit500,000 unchanged; reserved7,931,001 under8,000,000; accounted processing2,354.014568s under3,600, including a two-second independent-check charge. Last worker RSS75,059,200 bytes, runtime959.477s, cumulative source-output bound875,727,190 bytes before1MiB final-artifact margin; minimum available RAM14,158,327,808 bytes. Remaining68,999 rows/1,245.985432s are not another experiment grant. No live worker or automatic retry.

NEXT_SINGLE_ACTION: Stop after Stage0. The owner may separately authorize bounded Stage1 canonical ingestion/tooling under the declared snapshot-versus-production restrictions. Resolve historical station identity, contributing-source/calendar coverage and production-target baseline before affected Stage3/4 admission. Preserve exhaustive-history integrity/cohort, full-backfill resource/engine, actual Linux/CI and release rights/account/tile gates. Do not begin Stage1, backfill, train, publish, stage or commit automatically.

NEXT_AGENT_READ: Root AGENTS.md, ADR-0007–0009, current verdict, snapshot_memory_recovery_verification.json and admission_final_validation.json/execution.md. The completed private trajectories/grid are hash-pinned, SOURCE_SNAPSHOT_ONLY and ignored. Reuse existing bounded metadata/DST evidence; do not invent provider confirmation, historical identity, calendar completeness or real operational benefit.

MEMORY_RECOVERY_CLOSURE: Session 79656 is terminal and its receipt CLOSED_NO_RETRY.
The completed source report is immutable execution evidence. No process handle
remains to poll; no extra source row is needed for the completed snapshot proof.

## Historical checkpoints (not the active target contract)

The following paragraphs preserve earlier execution history, including the strict target superseded by ADR-0007. Their rejection counts, missing-endpoint rules and test/limit snapshots are not new-target implementation evidence. CURRENT_CHECKPOINT and NEXT_SINGLE_ACTION govern the handoff.

LATEST_OWNER_DECISION: ADR-0006 accepts `NY_WALL_PROVISIONAL_V1`, basis `OWNER_APPROVED_PROVISIONAL`, provider_timezone_verified=false. Convert unambiguous times only; preserve raw strings/provenance; quarantine ambiguous endpoints and both candidate UTC station/direction hours. Missing/unbounded assignments propagate incompleteness; normal spring 02:00 absence is not source loss. Provider confirmation is a follow-up, not the sole remaining blocker.

LATEST_EXECUTION: Existing 5,000-row November sample -> 9,976 unambiguous endpoints and 24 ambiguous endpoint fields (0.24% of 10,000 sample fields only); 46 candidate station/direction/hour keys, eight inside the provisional 20-station cohort. No assigned ambiguous offsets. Fourteen trips fail timestamp/endpoint replay eligibility; no replay was run. Parquet/DuckDB reconciled 13,440 UTC buckets over 336 physical hours and two directions. All counts stay NULL because the source sample is partial. Zero of 960 seasonal predictions are eligible; the evaluation denominator is zero. A positive eligible real-source baseline remains NOT_VERIFIED. Do not claim full PASS or use sample counts as demand.

LATEST_VALIDATION: 26 focused Stage 0 tests and 39 full-suite tests passed. V1 paths remain unchanged. Final spike processing approximately 0.955 seconds excluding imports, 166,903,808 bytes point-in-time RSS (not peak), 397,746 bytes private output, over 138 GB free disk. Evidence: `artifacts/v2/stage0/approved_execution_report.md`, `approved_timestamp_spike.json`, `stage0_verdict.json`. Tests include actual grid-builder 23/25-hour cases, partition taint, missing endpoint propagation and a fixture proving the seasonal branch ignores future values.

CURRENT_LIMITS: 340,001 / 500,000 parsed rows reserved (159,999 remaining); source reservation unchanged at 775,016,724 / 2,147,483,648 bytes. Initial spike outputs were preserved before adding an explicit ambiguity reason flag and revalidating; both 5,000-row reads are charged. No new source downloads or model training occurred.

Historical checkpoint details below remain evidence history; the status, owner decision and NEXT_SINGLE_ACTION above/below reflect the approved policy and latest verdict, not the earlier provider-only blocker.

SCOPE_EXECUTED: Applied all ten owner-approved corrections to the canonical master plan and Phase 2 amendment register. Enumerated 24 months, attempted bounded November downloads, verified a cached April ZIP and four CSV members, inspected 250,000 source rows, checked Windows dependencies, PostgreSQL read-only access, existing GitHub CI, resource slice behavior and artifact rights. No V1 application behavior was changed.

COMMANDS_AND_EXIT_CODES: `artifacts/v2/stage0/verification_commands.json`, `source_run.json`, `local_sample_run.json` and `docs/VERIFICATION_LOG.md`. A download timeout is retained as a failure, not PASS. No new CI or deployment was run.

DATA_EVIDENCE: `month_inventory.csv`, `source_schema_matrix.csv`, `zip_member_manifest.jsonl`, `source_sample_audit.json`. April cached ZIP SHA-256 fefc1fca369818baeb9206792e02a098b71b59f263064b6627b42317965e2ffb. Cached length matches official listing; provider checksum/remote byte identity remains NOT_VERIFIED. Raw/partial files and samples are ignored local files.

INVARIANTS_AND_TESTS: Original V1 regression suite retained. Stage 0 tests cover budget enforcement, ZIP safety, hypothetical DST, partial-vs-zero state, uncapped quantile and strict underway boundary. These are guard/contract tests, not completed Stage 1-6 implementations. Sample benchmark reconciles Pandas/Polars station counts and DuckDB/Parquet row count.

DECISIONS_OR_OWNER_APPROVALS: ADR-0005 records accepted corrections. Existing clean checkout used as expressly requested. Instantaneous transfers and synthetic stock remain explicit. Public pack rights and hosting account approval remain later gates.

FINAL REVIEW: A read-only reviewer found off-by-one parsing, missing cumulative row reservations, pending-write disk checks and cooperative-only deadline gaps. Corrected iterator, durable row reservations, projected disk checks and wall-clock watchdog added. Focused tests passed; the off-by-one regression was observed failing before the fix. Corrected stale transfer note and canonical-plan header. No second reviewer run was claimed.

RULINGS: Stop remote retries after timeout and retain their evidence; use cached source for limited parser proof. This leaves authentic DST/timezone proof blocked rather than weakening admission. Unreviewed source data is not committed. Reviewer declined to judge still-incomplete source/benchmark/spike evidence; final verdict explicitly marks those open rather than treating them as approvals.

FILES_CHANGED: Prior Stage 0 work is in `f8b86c7`. Current follow-up evidence, one small probe utility, focused tests and these status records are uncommitted; inspect `git diff` and `git status`.

## Latest follow-up evidence

- `dst_range_probe.json`: two pinned partial probes per archive, approximately 6.84 MiB total new source bytes. Four sample slices cover early and late members. Raw files are ignored; complete ZIP/member CRC and hashes are not claimed. Prior failures remain in `source_run.json` and `source_attempts.json`.
- `followup_spike.json`: 5,000 November rows reconcile in the columnar path; 20 provisional training-month station candidates. No March data selected stations; no cohort freeze or full-history coverage claim. Source timezone guard blocks all naive real timestamps before UTC aggregation.
- `linux_compatibility.json`: exact Python 3.13 manylinux wheels resolve; Linux runtime/CI NOT_VERIFIED. No WSL/Docker installation or remote action. Hosting account access is a release gate; exhaustive archive integrity is a pre-modeling gate, not representative admission proof.
- Focused uncertainty fixtures cover missing endpoint directional loss, candidate UTC buckets for an explicitly specified synthetic timezone, incomplete feature histories/labels and evaluation denominators. This is not a full Stage 1 quality-grid implementation.
- Remaining budgets: 315,001 / 500,000 parsed rows reserved; 775,016,724 / 2,147,483,648 source bytes reserved. Old partials were preserved, never concatenated. No further automatic archive attempt is permitted under the two-attempt follow-up cap.

Previous RULINGS about stopping retries described the earlier checkpoint; the owner subsequently authorized the bounded follow-up and ADR-0006 provisional interpretation. Provider timezone remains unconfirmed, but no longer blocks solely awaiting a response. Preserve source_month as provenance, not an event-time completeness guarantee: sampled rows can cross calendar-month boundaries. Stage 1/2 must test adjacent archive coverage. Full-history cohort, exhaustive integrity, Linux runtime execution and release gates remain unchanged.

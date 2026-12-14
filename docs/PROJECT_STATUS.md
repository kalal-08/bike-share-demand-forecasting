# Citi Bike V2 project status

> Historical references to files outside the public checkout appear as paths. The retained evidence remains in the research workspace.

## Live demo release · 14 December 2026

The verified demo is live at the Worker URL in the [current results](results/V2_RESULTS.md). Cloudflare Workers Static Assets serves the independent release package deployed through Wrangler. The [final results receipt](results/v2_final_results_receipt.json) records the release version, 2,197 forecast IDs across two studies, and 181 saved historical comparisons. Entries below retain the status and limits of each earlier checkpoint.

Combined UI locked at review 20261213-4 (2026-12-13). Chrome passed at 320, 390, 800, 1366 and 1920 px. The private package matches the locked UI. Live street tiles and the borough outline are suitable with attribution. The full package remains local pending an explicit public file manifest and clean-checkout verification. [Public release review](PUBLIC_RELEASE_REVIEW.md).

Combined UI local lock (2026-12-13, review 20261213-2). Chrome verified one-page navigation at 390, 1366 and 1920 px, browser Back, reduced motion, default examples and the exact April 20 link. Rechecked chart wheel handoff at both 3h boundaries. The review server now revalidates preview HTML, with a revised Explore frame URL. At 390 and 1366 px a normal reload displayed Historical activity without the old chapter number. The street map info control started closed and opened on click or touch, with map data credits below. Repository packaging and public map-data clearance remain separate release work.

Page 3 local lock (2026-12-12, preview 59). Added a short explanation of why some truck stops follow a forecast peak under See full replay. Chrome verified the default Lower Manhattan replay, both saved truck stops, and the new note inside the expanded section at 390 and 1366 px.

Page 3 local lock (2026-12-12, preview 45). Linked five older comparisons and verified all 181 saved selections through the live reader in Chrome. Counts across ten areas are 53 helpful, 94 ties, and 34 station-harm comparisons. The nine areas outside Lower Manhattan reconcile to 40 helpful, 80 ties, and 17 station-harm cases. All 181 rendered verified inventory and rider details. Desktop and narrow viewport overflow checks, JavaScript syntax, and git diff checks passed. The layout and featured default were retained.

Local four-page lock (2026-12-11). Overview, Explore, Scenarios, and Results are locked at local preview 43. Overview distinguishes a rider trip from a separate forecast-guided operator move. Saved analytical results and release status are unchanged.

Final three-area follow-up (2026-12-11). **SCENARIOS PREVIEW 40 VERIFIED LOCALLY.** 22 completed moves helped without station harm, 52 tied, and two had station harm. Page 3 now has 84 saved comparisons across ten areas. The forecast study, Page 4, and reserved validation starts are unchanged.

Remaining-area replays (2026-12-11). **PREVIEW 39 VERIFIED LOCALLY.** Four of 21 tested moves were completed and helpful without station harm. Eleven tied and six caused station harm. North Bronx, Upper Manhattan and South Brooklyn produced no publishable move in this batch. Scenarios contains 62 saved comparisons across seven areas; Page 4 and the original 42-case split are unchanged.

May area expansion (2026-12-11). **PREVIEW 38 VERIFIED LOCALLY.** The picker now offers Lower Manhattan, North Brooklyn, South Bronx and Western Queens. It contains 58 saved comparisons across 57 area-date selections, including the 42 original Lower Manhattan comparisons. Of the 39 new replays, 11 completed a helpful move, 18 tied, nine showed station harm, and one improved service but did not deliver the bike.

Multi-area May follow-up (2026-12-11). **FOUR ADDITIONAL NORTH BROOKLYN CASES VERIFIED AND AVAILABLE LOCALLY.** North Brooklyn May 9, Western Queens May 17 and South Bronx May 7 tied. Four other-area forecast witnesses lacked complete March truck-route designation evidence. No area rollout or operational claim was made.

North Brooklyn May 16 (2026-12-11). **VERIFIED HELPFUL / AVAILABLE IN LOCAL SCENARIOS.** The one-bike transfer reduced failed pickups from 13 to 12 of 1,695 and blocked returns from 7 of 1,630 to 6 of 1,631. Suppressed returns fell from 2 to 1. All 12 stations passed the service gate. This is one historical simulation.

Area readiness (2026-12-11). **NO REPLAY-READY START FOR THE NEW FORECAST TIER.** All ten areas have forecast and inventory matches, but none of the retained routes connects two newly forecast IDs. No screen, rider-event read, or replay ran. Results preview 16 was verified locally.

Page 4 (2026-12-11). **RESULTS PREVIEW 14 VERIFIED LOCALLY.** The expansion achieved 97.7% complete station-date forecasts and 10.8% lower pickup and 10.1% lower return error versus its matched weekly baseline. Overview labels the 100-ID study as original. Explore and Scenarios counts are unchanged.

Forecast expansion (2026-12-11). **VERIFIED LOCALLY.** The two-week method produced 1,496,108 complete forecasts out of 1,530,810 station-date selections. On matched evaluation hours, pickup MAE fell from 1.280 to 1.142 and return MAE from 1.284 to 1.155 versus the weekly baseline. The original 100-ID study and Page 4 are unchanged.

Page 4 (2026-12-11). **RESULTS PREVIEW 13 LOCKED LOCALLY.** Forecast scope and the effect of a wider evaluation are explicit. Saved results are unchanged.

Page 4 (2026-12-11). **RESULTS PREVIEW 12 LOCKED LOCALLY.** Forecast cohort selection and the replay method are explained. The headline results and April 20 example are unchanged.

Page 4 (2026-12-11). **RESULTS PREVIEW 11 LOCKED LOCALLY.** Final copy and evidence links verified. Independent rebalancing-policy validation remains pending.

Pages 3 and 4 (2026-12-11). **LOCAL BASELINES UPDATED.** Neutral outcome colors and keep-in-place explanation verified. Accepted replay and forecast data are unchanged.

Page 4 (2026-12-11). **RESULTS PREVIEW 3 LOCKED LOCALLY.** Accepted forecasts and replays reconcile. Independent rebalancing-policy validation remains pending.

Page 4 (2026-12-11). **LOCAL RESULTS CANDIDATE VERIFIED.** Forecast and replay figures reconcile to the published evidence. Independent policy validation remains pending.

Page 3 (2026-12-11). **PREVIEW 31 LOCKED LOCALLY.** Page 4 results are scoped to the verified Stage 4 forecast metrics and original Lower Manhattan comparisons.

Page 3 (2026-12-11). **PREVIEW 29 LOCKED LOCALLY.** Browse replays verified. Accepted replay evidence is unchanged.

Page 3 (2026-12-11). **PREVIEW 24 LOCKED LOCALLY.** Footer removed. Replay evidence and Page 4 implementation are unchanged.

Page 3 (2026-12-11). **PREVIEW 23 LOCKED LOCALLY.** Quantity-selection explanation verified against the saved replay roster.

Page 3 (2026-12-11). **PREVIEW 22 LOCKED LOCALLY.** All original comparisons and picker modes verified after final scope and replay-copy polish.

Page 3 (2026-12-11). **LOCAL UI LOCKED.** Preview 20 is the review baseline. Page 4 is at planning handoff. Independent policy validation remains pending.

Midtown August 21 (2026-12-11). **VERIFIED TIE.** One bike delivered. Failed pickups stayed 1 of 3,000 and blocked returns stayed 0 of 2,924. No station changed. Pages 3 and 4 unchanged. Pilot evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md`)

Midtown follow-up (2026-12-11). **AUGUST 19 DONOR DIVERGENCE VERIFIED / AUGUST 20 NO MOVE PROPOSED.** The follow-up evaluated 360 appointments and froze none. No new rider reads or replay. Pages 3 and 4 unchanged. Trace and screen (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md`)

Midtown August 19 pilot (2026-12-11). **VERIFIED RESEARCH REPLAY / STATION HARM.** The modeled one-bike move increased failed pickups from 34 to 35 of 4,497. Blocked returns stayed at 4 of 4,514. Midtown was not added to Page 3. Page 4 remains on hold. Pilot and verification (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_decision_examples_plan.md`)

Page 3 coverage (2026-12-11). **42 SAVED COMPARISONS AVAILABLE LOCALLY.** This is a presentation change using the accepted v6 handoff. Midtown has a same-origin forecast and inventory match for an initial subset. Independent validation and Page 4 are pending.

Page 3 date picker (2026-12-11). **13 LOCAL REPLAY DATES.** Added two representative keep-in-place decisions from the accepted v6 handoff. This is a presentation change using existing evidence. Independent policy validation remains pending.

May larger-move pilot (2026-12-11). **VERIFIED DEVELOPMENT PILOT / NO PUBLICATION.** All 174 inventory-supported dates were checked for feasible pairs. The two-date pilot screened 2,140 appointments, froze one larger move and rejected it on observed donor pickup harm. Do not extrapolate the pilot to the 174 dates. Prior Page 3 outcomes and reserved validation origins are preserved.

Older rush-hour timing batch (2026-12-10). **27-DATE DEVELOPMENT BATCH VERIFIED.** Three changed schedules passed the independent station-wise gate and are on the local Scenarios preview. Together with June 24 and the 14-date batch, all 42 saved comparisons have been screened for changed timing. Six qualifying replacements are shown locally. Independent policy validation remains pending.

Rush-hour timing follow-up (2026-12-10). **14-DATE DEVELOPMENT BATCH VERIFIED.** Two changed appointments passed the independent station-wise gate and are available in the local Page 3 preview. April 29 reduced blocked returns from 13 to 12 of 4,445. June 6 reduced failed pickups from 310 to 309 of 4,906. Independent validation remains pending. Batch results (`../data/v2/stage7/rush_timing_followup_20261210_v1/result.json`)

June 24 station-specific timing (2026-12-10). **VERIFIED DEVELOPMENT CASE.** The later one-bike transfer qualified against leaving bikes in place on the original offered population. It matched the earlier transfer's service totals. The local Scenarios preview shows the new timing for the exact June 24 start. Replay evidence (`../data/v2/stage7/june24_rush_timing_replay_20261210_v1/result.json`)

Full-calendar Page 3 replay coverage (2026-12-09). **VERIFIED / PUBLISHED.** New results are five improvements, four ties, six with station harm and 58 forecast no-move decisions. No eligible approved component is pending. Scope gaps remain explicit. [Full replay completion](../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_completion.md)

Full Page 3 replay continuation (2026-12-09). **FULL-CALENDAR GOAL ACTIVE.** Component and source preflight complete. The consolidated grant is proposed. Linked-event admission and execution remain pending. Calendar UI and reserved validation remain deferred. Full replay preflight (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_full_replay_preflight.md`)

June 1 matched replay (2026-12-09). **DEVELOPMENT CASE QUALIFIED.** Verified all 11 stations. Closed the grant and published the versioned handoff. No policy promotion. June replay and handoff (`../artifacts/v2/stage7/time_aware_rebalancing_batches/june_01_verified_replay.md`)

Page 3 verification (2026-12-09). **PAGE3_DATA_READY for published evidence.** Seven fixed selections verified. The proposed June 1 grant remains inactive and launch RAM is below the requirement. Seven-date audit (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_seven_date_audit.md`)

Page 3 data stage (2026-12-09). **DATA HANDOFF VERIFIED.** Covered 730 dates and 2,674 recorded IDs. All four lookup outcome states passed. June source bodies and rider outcomes remain unopened. Verified Page 3 data handoff (`../artifacts/v2/stage7/time_aware_rebalancing_batches/page3_data_handoff.md`)

24-month inventory expansion (2026-12-09). **HANDOFF VERIFIED.** Published 269,652 verified station-origin inventory rows at default starts and 6,221 at four additional origins. Explicit gaps cover unsupported selections. Reserved validation and all prior replay and forecast results remain intact. Inventory handoff (`../artifacts/v2/stage7/time_aware_rebalancing_batches/inventory_24_month_handoff.md`)

24-month forecast-only expansion (2026-12-08). **HANDOFF VERIFIED.** Accounted for 1,952,020 station-date selections. Weekly forecasts contain 75,882,823 available directional values. Stage 4 remains a separate accepted tier. No inventory, replay or Page 3 calendar work occurred. Forecast handoff and metrics (`../artifacts/v2/stage7/time_aware_rebalancing_batches/forecast_24_month_handoff.md`)

24-month forecast expansion (2026-12-08). **METADATA PREFLIGHT COMPLETE.** Reconciled 730 New York dates, 2,674 IDs, the accepted 100-ID Stage 4 model tier and 35-ID weekly tier. June pilot and full forecast handoff remain pending. June preflight and grant (`../artifacts/v2/stage7/time_aware_rebalancing_batches/forecast_24_month_june_preflight.md`)

May follow-up (2026-12-08). **MAY CLOSED / 0 OF 6 SAVED MOVES QUALIFIED.** Four ties and two cases with station harm. The retained catalogs now contain 26 verified case dates. NO_MOVE remains the research default. No policy promotion, independent validation or Page 3 UI work occurred. Follow-up results and evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_followup.md`)

May weekly pilot (2026-12-08). **2 VERIFIED COMPARISONS / 0 QUALIFIED.** One shared May source pass retained both harmful comparisons. The local evidence now covers 22 replay dates, including five improvements, six neutral cases and 11 with station harm. NO_MOVE remains the research default. Independent validation and Page 3 UI remain paused. Result and next wave (`../artifacts/v2/stage7/time_aware_rebalancing_batches/may_weekly_pilot_result.md`)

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

August 2026 rebalancing coverage (2026-12-07). **COVERAGE CLOSED · PILOT GRANT PENDING.** The 31-date coverage matrix freezes August 22 and 31 for the arrival-capacity pilot. No rider outcomes or new replays were opened. August 8 and September 8 remain reserved. Coverage and proposed limits (`../artifacts/v2/stage7/time_aware_rebalancing_batches/august_arrival_capacity_pilot.md`)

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

July skipped-choice checkpoint (2026-12-06). **CLOSED_FORECAST_ONLY_SCREEN · NO_MOVE.** The new forecast-only attempt reconciled 121 saved slots and classified 899 new quantities. All 899 exceeded a station's cumulative service-loss cap. No choice reached vehicle verification. No witness qualified, so realized pickup and return outcomes remain unevaluated and Batch 4 stays on hold. The failed first attempt and its charges remain preserved. Screen report (`../data/v2/stage7/time_aware_july_skipped_20261206_v2/report.md`) · Closure (`../data/v2/stage7/time_aware_july_skipped_20261206_v2/closure.json`)

July skipped-choice checkpoint (2026-12-06). **CLOSED_ADAPTER_FAILURE.** The observer stopped the first score before a result could be saved. The adapter fix passed donor and receiver synthetic checks. Authentic continuation needs a fresh one-attempt grant. NO_MOVE, replay hold and Batch 4 hold remain in effect. See the attempt and closeout (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_skipped_choice_attempt_01.md`).

July selector diagnostic checkpoint (2026-12-06). **NO_ACTION reproduced and closed.** All 121 first scoring failures were forecast service trade-offs. The trace reconciled 120 station loss cap failures and one pair directional protection failure. Vehicle reachability did not run. Retention of NO_MOVE is supported, with no justified policy correction. Batch 4 and Pages 3–4 remain on hold. See the diagnostic and closed evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/july_no_action_diagnostic.md`). The original July checkpoint follows.

Time-aware July pilot checkpoint (2026-12-06). **NO_ACTION · CLOSED.** One schedule froze empty after 121 scored appointments. Evaluation inputs remained unopened, so realized strict acceptance was not evaluated. No batch progression is supported. NO_MOVE remains the default and Pages 3–4 stay on hold. See the July verdict and closed evidence (`../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_03_july_verdict.md`). The synthetic checkpoint follows.

Current time-aware research checkpoint (2026-12-06). **PASS_SYNTHETIC_IMPLEMENTATION · READY_FOR_BATCH_3_DECISION.** Batch 2 implemented and verified the fixed-origin timed policy within its approved synthetic grant. The vehicle begins empty and cannot load at the origin. All 13 distinct checks have passing evidence. The grant is closed; July remains unstarted and requires the separate proposed grant. NO_MOVE and strict station-wise pickup/return acceptance remain in force, and Pages 3–4 stay on hold. See the Batch 2 verdict and July proposal (`../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_02_verdict_and_july_proposal.md`). The Batch 1 checkpoint follows.

Current time-aware research checkpoint (2026-12-06). **READY_FOR_BATCH_2_DECISION.** Batch 1 metadata, code inspection and contract drafting are complete. The overall research goal remains open. The proposed synthetic-only grant awaits the contract decision. July stock 10 is development only. Two possible validation starts have forecast descriptors and still need exact eligibility and linked replay proof. NO_MOVE and the strict station-wise pickup/return gate remain in force. All prior grants are closed. Pages 3–4 stay on hold. See the Batch 1 decision (`../artifacts/v2/stage7/time_aware_rebalancing_batches/batch_01_decision.md`). The previous checkpoint follows.

Current checkpoint (2026-12-06). The stock-10 diagnostic is closed. It verified forecast component trade-offs, timing limitations and linked return consequences. Four stations worsened under the unchanged strict pickup and return criterion. Retain NO_MOVE while distinct-window evidence for a qualifying transfer is missing. Pages 3–4 remain on hold and no experiment is authorized. See the resolution decision (`../artifacts/v2/stage7/rebalancing_resolution_report.md`), Diagnostic report (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/report.md`), verified findings (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/findings.json`), closed accounting (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/accounting.json`), closure receipt (`../data/v2/stage7/rebalancing_resolution_stock10_trace_20261206_v1/closure.json`).

Historical Batch 3 checkpoint (superseded current status).

Current checkpoint — 2026-12-06 (Asia/Calcutta): PAUSED_BY_OWNER_AFTER_BATCH3. The owner explicitly stopped further processing/UI work. Batch 2 worst-order experimental implementation passed six focused tests (five toy solves); Batch 3 completed three frozen July plans and replays with independent checks and normal accepted-reader reuse. No identity queries or original-source scans were needed: the retained classification cache matched accepted full event/disposition/source population hashes. All three plans improve their proxy but fail strict station-wise pickup/return no-worsening (0/3 qualify). No operational policy promotion, distinct-window expansion, Page 3/4 previsual or UI change occurred. All new grants are closed; prior evidence and charges remain protected. See `artifacts/v2/stage7/rebalancing_resolution_report.md` and the versioned Batch 2/3 namespaces. On explicit resume, reuse these proofs and do not repeat July or silently relax the gate. The service-improvement goal and Stage 7 remain incomplete; goal is paused, not complete. Historical notes below remain preserved.

Historical preparation note (superseded current-state wording): Prepared remaining-work prompt — 2026-12-05: `artifacts/v2/stage7/rebalancing_resolution_kickoff.md` defines four batches from targeted forecast-only feasibility through conditional Pages 3–4 integration. Status is READY_FOR_GOAL_MODE_PREFLIGHT, not execution approval or active processing. Strict realized no-worsening remains the default; all old grants stay closed. D.3's zero-move/no-improvement finding remains current until separately authorized evidence changes it.

## Current Stage 7 Phase D.3 July development evaluation complete — 2026-11-27

Read `artifacts/v2/stage7/phase_d3_report.md` and the versioned D.3 namespace's `closure.json` / `final_handoff_closure.json`. Three V2 solves were OPTIMAL; all selected zero movement. All nine accepted comparator evaluations were reused with independent compatibility verification. Three existing NO_MOVE replays were reused, with zero new primary replays. Every V2 case leaves all 35 station outcomes unchanged: 0/3 cases demonstrate service improvement.

The structural restriction is verified: 34/35 stations permit only their original inventory under the four forecast protections. Only `5788.15` permits stocks 1–19; conservation fixes its actual post-transfer stock as well. This is a method-feasibility limitation, not a performance problem. Do not expand, rerun the optimizer or relax protections automatically. July remains development evidence and full Stage 7 is not complete.

The normal accepted reader, cached results and independent event verification passed without extra native/primary processing. The report and 420-row per-station CSV retain complete twelve-policy outcomes, denominators, suppression and limitations. D.3 authority closes after its documentation handoff; older closed grants remain closed. No source-trip rescan, forecasting expansion, model training, frontend/Page 3 edit, cleanup, dependency, deployment or Git mutation occurred. The next decision is whether to present this honest result in separately authorized Page 3 work or approve a distinct methodology change; no further experiment is automatic.

## Current Stage 7 Phase D.2 synthetic implementation verified — 2026-11-27

`ZONE_ORDERED_HOURLY_V2` now has both deterministic service orders, analytical NO_MOVE references, complete finite inventory tables, joint transfer optimization, a separate independent validator and immutable planning-reader/cache checks. Read `artifacts/v2/stage7/phase_d2_report.md` and `data/v2/stage7/lower_manhattan_phase_d2_20261127_v1/closure.json` for final authority, counters and resources. Focused evidence: 45 tests passed, eight targeted checks passed, then six lineage-focused legacy rechecks passed. No authentic V2 scoring/evaluation, identity query, original source scan or frontend change occurred. V1 and all accepted/rejected historical results remain intact.

Verdict is PASS_SYNTHETIC_IMPLEMENTATION_ONLY, not service effectiveness or full Stage 7 acceptance. The report contains one separately gated three-configuration July D.3 development proposal, including explicit treatment of the unpinned classified-candidate cache. D.3, independent-window validation, expansion and Page 3 implementation remain unstarted and unauthorized. The earlier audit-only/unstarted D.2 status is historical and superseded by the owner's subsequent execution instruction.

## Current Stage 7 Phase D.1b temporal diagnosis completed — 2026-11-27

D.1b authenticated/read exactly five retained payloads once (35,271,732 bytes), verified21,660 matched ordered events and traced22 supporting occurrence keys. No solver, admission, new simulation, identity query, source scan, model or production/frontend change occurred. Read `artifacts/v2/stage7/phase_d1b_temporal_diagnosis.md` and private `lower_manhattan_phase_d1b_20261127_v1/closure.json`. All accepted/rejected results and older accounting remain unchanged.

Verified mechanisms:5763.03's first offered pickup at04:03:05.494 UTC fails after stock10→0; its ten extra failures occur before stock convergence.5805.07's first return at04:12:40.030 fails after stock10→20, with nine later pickup gains. A linked additional arrival at unmoved6072.06 leads to a later additional full return; a suppressed donor return frees space at5989.02. These exact recorded contributions reconcile stock10's network+1 failed pickup/+1 full return. At unchanged6072.06, the saved surrogate also uses different discretionary overflow schedules despite identical initial stock/forecasts. This is permitted by C7, not a contract-violating software bug.

The next proposal is D.2 synthetic-only `ZONE_ORDERED_HOURLY_V2`: uniquely determined departures-first/arrivals-first hourly scores, exact analytic NO_MOVE references and a bounded stock-score lookup table, preserving transfer constraints and old versions. No reserves/prefix/uncertainty system is combined by default. Proposed grant1,800s,60 synthetic solves≤5s,100k forecast cells,20M derived units and the report's other limits; it is NOT_APPROVED. Service effectiveness, target-aligned forecast error and D.3 validation remain unresolved/gated. No geographic expansion or Page3 work starts automatically.

## Current Stage 7 Phase D.1a compact diagnosis completed — 2026-11-27

The owner's Phase D amendments are consolidated in `artifacts/v2/stage7/phase_d_kickoff.md`. Compact diagnosis reconciled all315 station-policy records against accepted summaries, transfers, inventory arithmetic, denominators, objectives and baseline surrogate columns. See `phase_d1a_diagnosis.md` and private `lower_manhattan_phase_d1a_20261127_v1/compact_findings.json`. No event-ledger/forecast payload, original source or identity DB was opened; no native solve, admission or replay ran. No production or frontend code changed.

Verified: donor5763.03 loses6/10/5 initial bikes with6/10/5 additional pickup failures, although its surrogate shortage stays11; stock10 concentrates all ten moves into5763.03→5805.07, emptying the donor and filling the receiver. Four optimized station/cases worsen without direct transfers. C7 permits nonunique temporal slack allocation and omits within-hour ordering; those are documented structural limitations, not yet proven causes of these individual events or software-contract violations. Forecast-target versus linked-replay-population alignment must precede error metrics.

The exact next proposal is D.1b only: five retained stock10 paired-ledger/plan/forecast files totaling35,271,732 bytes, tracing5763.03/5805.07/6072.06. Proposed ceilings900s,48MiB payload input,128MiB authentication,2M derived units,2GiB RSS and64MiB new disk, with zero solves/admissions/new replay/identity queries. It is NOT_APPROVED. D.2/D.3, expansion and Page3 remain separate decisions; all existing grants/counters and accepted PhaseC negative results are preserved.

## Current Stage 7 Lower Manhattan Phase C completed — 2026-11-27

PHASE_C_RESEARCH_EVALUATION_COMPLETE, with verified immutable results and normal reader/cache evidence. This is not an operational-benefit PASS: **0/6 transfer policies qualified** under complete-station realized no-worsening. All nine solves were OPTIMAL and all 105 optimized station/case forecast-surrogate safeguards passed. At stocks6/10/14, optimized failed pickups versus NO_MOVE changed by −3/+1/+2 and full-dock returns by +1/+1/+2. No candidate was replaced based on outcomes; every predeclared case completed.

Read `artifacts/v2/stage7/lower_manhattan_phase_c_report.md`, the private `lower_manhattan_phase_c_20261127_v1/accepted.json`, verification/closure receipts and 315-row station-policy export. The 19,492 retained candidates yielded 19,448 admitted trips; 23 underway and 21 unresolved-endpoint records were excluded with provenance. Nine primary replays used 194,940 offered-event outcomes; the full independent/cache path used 24 admissions/467,808 records. No original trip/forecast Parquet was reopened, no native test/retry ran and no frontend, cleanup, model, dependency or Git change occurred. The controller and code revision are frozen.

The approved original 1,800-second clock began before controller binding. Worker execution took96.03s; accepted-result closure occurred463.58s after activation, before final charged reporting/handoff. Peak worker RAM/new disk were409,436,160/170,053,807 bytes. Use final_handoff_closure.json for final elapsed time/counters. All prior charges and accepted stages remain. The 35-ID/408-arc geometry, stock/capacity and July window remain retrospective/synthetic development scope. Stage 7/public release and Page 3 implementation are still incomplete; further methodology validation or expansion needs separate approval.

## Current Stage 7 Lower Manhattan Phase B synthetic verification completed — 2026-11-27

PHASE_B_SYNTHETIC_VERIFICATION_COMPLETE; Phase C remains NOT_APPROVED/NOT_STARTED. Read `artifacts/v2/stage7/lower_manhattan_phase_b_report.md` and the private `lower_manhattan_phase_b_20261127_v1/phase_b_closure.json`. The new version `ZONE_C7_STATION_TOTALS_V1` protects each station's two full-window surrogate totals against an independently checked OPTIMAL NO_MOVE reference, with exact 10,001/10,001/1 objective weights. Legacy heuristic/default optimizer semantics are preserved. Complete compatible plans are reused; interrupted work refuses automatic restart. A tested three-case barrier freezes all nine plans before candidate-event access.

Synthetic policy/meter tests passed 26 checks before final loader/barrier refinements; nine affected checks passed on the final revision. Affected legacy optimizer/readers/simulation/readiness regressions and resolved guard regressions passed. All failures, repeated work and code snapshots remain recorded. Before closure the cumulative grant used 98/100 native solves, 62/100 admissions and 22/100 replays; no authentic payload decoding, identity query, admission, solve, replay, refit or extraction occurred. See closure for final resources/counters. No frontend, cleanup, dependency or Git changes occurred.

Metadata correction: the authoritative pinned 35-ID graph has 408 directed arcs; 410 described the entire 37-ID zone. The graph hash and membership are unchanged. The current separate Phase C proposal replaces the old unapproved combined grant: new 1,800-second clock, 12 GiB authentication, separate 10 GiB identity-query input descriptors, 15M derived units, three fixed stock cases and nine authentic solves/replays, with all other limits specified in the report. Nothing auto-activates. Earlier AWAITING Phase A and unstarted Phase B entries below are historical. Stage 7/public release remains incomplete.

## Current Stage 7 Lower Manhattan Phase A completed — 2026-11-27

The exact owner-approved Phase A grant ran once in `data/v2/stage7/lower_manhattan_phase_a_20261127_v1` and is closed. Verdict: PHASE_A_PROFILE_COMPLETE_NOT_REPLAY_ACCEPTANCE. The normal forecast adapter validated all 1,680 selected cells for 35 IDs at July 15, 2026 04:00 UTC. One source projection reconciled 4,993,137 physical occurrences into 4,973,645 outside scope and 19,492 preserved candidates, including 2,216 with both IDs in the network and 17,276 external-or-unassigned candidates. No truncation or retry occurred. Candidates fit the unchanged 20,000-record admission-input cap; final identity eligibility/admission remains unknown.

Worker runtime was 17.4253 seconds; continuous activation-to-close time was 105.0656 seconds. Peak aggregate RSS was 848,478,208 bytes and retained namespace size is 5,065,694 bytes. Final reservations include 40,060,296 derived rows and 892,501,973 authentication/proof-read bytes. Read `artifacts/v2/stage7/lower_manhattan_phase_a_report.md` and the run's `phase_a_closure.json` for complete non-refundable accounting and limitations. No identity query, admission, solve, replay, training, frontend change, cleanup or Git mutation occurred. Existing synthetic tests were reused without reruns.

The current pending decision is the consolidated Phase B/C package in `lower_manhattan_pilot_proposal.md`: explicit retrospective synthetic geometry, per-node no-worsening surrogate policy, three fixed stock sensitivities, bounded identity work and nine policy evaluations. All Phase B/C policies/limits remain proposed, not active. Earlier AWAITING_EXACT_NUMERIC_GRANT statements below describe preparation history. Stage 7/public release and Page 3 acceptance remain open.

## Current Stage 7 Lower Manhattan Phase A preparation — 2026-11-26

The six pilot-audit amendments are consolidated in `artifacts/v2/stage7/lower_manhattan_pilot_proposal.md`. `scripts/stage7_zone_profile.py` implements a grant-gated, disk-backed candidate profile using accepted forecast planning columns and existing validation/accounting helpers. Eight focused synthetic tests pass; the combined profile/readiness run passed 14 tests. The final focused run after producer-metadata charging passed eight tests in 3.61 seconds. No accepted data or frontend was changed.

Metadata-only preflight v2 authenticates 33 small metadata inputs (1,582,299 bytes) and inspects two Parquet footers: July has 4,993,137 source occurrences (871,865,372 bytes); the forecast member has 115,200 cells (2,288,248 bytes). Its 35-ID component and critical code revision are pinned. Source and forecast payload hashes are not yet authenticated. The 20,000 admission limit applies to input records before exclusions; Phase A neither admits nor queries identities. Current state is AWAITING_EXACT_NUMERIC_GRANT for profiling, with authentic zone processing/optimization/replay unstarted. Phase B/C requires measured feasibility and separate geometry/policy/resource approval. Stage 7 release gates remain open; prior grants and every historical charge remain unchanged.

## Current Stage 7 coverage and synthetic preparation — 2026-11-24

The owner selected coverage/readiness checks and synthetic preparation. The metadata diagnostic and six synthetic checks are implemented. Nine combined readiness/export regressions passed. Accepted forecast indices support Lower Manhattan and Midtown connected candidate groups without forecast expansion. September has 37/51 mapped cohort IDs in those zones, with largest components of 35/48 under a proposed 1 km straight-line threshold. Monthly retrospective coordinates and September-derived zone cuts remain unverified for historical planning. No authentic dataset scan, forecast generation, solver or replay ran in this preparation.

Read `artifacts/v2/stage7/forecast_zone_readiness.md` and `zone_readiness_v1.json`. The recommended next action is a separately granted, bounded forecast-input/replay-volume profile for one Lower Manhattan candidate network. Scenario node and trip-admission caps remain 100 and 20,000. Existing Stage 6 case summaries retrospectively show 10 of 18 optimized cases meeting the proposed station-level no-worsening diagnostic. This is not a new held-out effectiveness claim. Pages 1–2 remain intact; shared Explore/Scenarios selection and Page 3 implementation remain pending. The earlier Stage 6-era Stage 7 NOT_STARTED statements below are historical. Stage 7 release gates remain open.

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

All-station historical export passed for 2,674 recorded IDs across 24 source months. The local Explore candidate uses 100 accepted forecast IDs and a two-station comparison. Working previews and navigation remain available. Public Stage 7 release gates remain open. See the [local closeout](../artifacts/v2/stage7/explore_local_closeout.md).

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

## Historical V3 grant — 2026-11-01

Owner authorization now permits one authentic V3 repair under the exact submitted
limits and post-PASS dependency-checked cleanup. Metadata-only preflight passed;
grant/accounting/preflight receipts are in `data/v2/stage2/full_stage_20261101_v3/`.
Stage 2 remains IN_PROGRESS_REPAIR until authentic evidence satisfies ADR-0011.
No old allowance is reused; no cleanup occurs before acceptance. Earlier
synthetic-only authority statements below are historical.

## Historical correction — 2026-11-01

Stage 2 is **IN_PROGRESS_REPAIR**, not PASS. The reported v1/v2 full-stage
cohort/panel acceptance is withdrawn: the current v2 path copies unproven v1
outputs, omits training-local reconciliation and complete final identity
classification, and loses unbounded timestamp masks. Totals and candidate-reader
success do not establish scientific correctness. Preserve all historical files.
Known v1/v2 reservations total 318,441,533; actual historical processing debt is
uncertain and must not be refunded or silently equated with those reservations.
Both historical runtime windows are closed. Only versioned repair and synthetic
tests are authorized; authentic processing requires a separate numeric grant.
Stage 1 remains accepted; Stage 0 remains CONDITIONAL_PASS; Stage 3 is unstarted.

The dated completion claims below are historical reports, not current acceptance.

The V3 native repair and synthetic handoff are implemented. Fresh focused
verification: 69 passed in 45.23 seconds (13 new production-path cases), recorded
in `data/v2/implementation/repair-v3-lineage/final_focused_results.xml`.
No authentic V3 rows, identity records or source payloads were processed.
The next step is resource preflight and separate numeric approval using
`artifacts/v2/stage2/full_stage_execution_proposal.md`; its limits are proposals.


## Stage 2 audit and repair complete: authentic research scope panel accepted (v2) — 2026-11-01

Stage 2 research scope is verified and complete with verdict PASS_RESEARCH_SCOPE.
Prior attempt under data/v2/stage2/full_stage_20261031_v1/ was audited and marked SUPERSEDED due
to deduplication filter shortcutting, empty quality summary, non-root vintage binding, and test double-counting.
The authorized repaired execution under data/v2/stage2/full_stage_20261101_v2/ resolved all findings:

1. Reused authenticated 24-month collection ending September 2026 (root SHA-256: 44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc).
2. Audited authentic collection deduplication: confirmed 0 duplicate or conflicting ride IDs across all 92,085,994 rows.
   Executed ADR-0011 training deduplication reconciliation with exact typed signatures before freezing top 100 cohort stations (cohort hash: 1034ae4d3d0f17e1483408cce634c904f9597cabd8849984794a1428f63a9f73).
3. Evaluated departures and arrivals independently across all 24 months, generating exact directional accounting in accepted_research_v2/quality_summary.json summing exactly to denominators (92,085,994 departures and arrivals).
4. Materialized dense 17,520-hour UTC panel for the 100 cohort stations (3,504,000 rows) with strict safeguards: masked hours NULL, unmasked zero-activity hours justified 0, non-negative diagnostic counts, station/calendar claims NOT_VERIFIED.
5. Bound correction vintage hash and manifest lineage to the 24-generation collection root SHA-256 (44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc).
6. Published accepted_research_v2/manifest.json (SHA-256 ed7b823794de09807075a1e4d68a57d986863daa8c3f2858b9e102b5b4189a79) with receipt stage2_validation.json (SHA-256 6fdd62afbf84b6320e9282a5f033a67380b06a07acbdb968a135c2bba3809afa).
7. Verified reader cache via read_station_hours(..., _candidate=True). Test inventory reconciled to 56 distinct passing Stage 2 tests. Peak RSS 1.61 GiB < 2.0 GiB ceiling, additional disk 226 MiB < 16 GiB ceiling.
Zero downloads, zero CSV/ZIP reparsing, zero PostgreSQL writes, zero Git mutations, no Stage 3 work started.


Documentation clarification, 2026-10-30: shared-reducer benchmark agreement proves
A/B equivalence; reference tests supply independent correctness evidence only for
the cases covered. April/May pilot grant, accounting, scope and dated entries below
are historical records of a closed execution, not current authority. Full-stage
limits remain proposed, Stage 2 remains IN_PROGRESS and full-history execution
remains unstarted. No evidence or counters changed in this clarification.

## Bounded native benchmark passed; revised full-stage proposal only — 2026-10-29

One authorized benchmark exited 0, PASS_BENCHMARK_ONLY. The same predeclared
743,916 unique occurrences produced 1,867,909 cumulative source reads. Native
two-pass core phases took 26.611 seconds versus 32.433 seconds for compact
staging/reuse; all six shared-reducer summary relations matched in both directions
as an equivalence check, not an independent correctness proof.
The worker ran 72.622 seconds, with measured RSS 928,968,704 bytes and sampled
disk peak 368,907,086 bytes. Valid authentication proofs were reused.

Corrected durable accounting records 78 identity SELECTs, including four native
sequential scans initially omitted from that counter. Original script, result,
budget and failed synthetic attempts are preserved; no authentic work was repeated.
Fourteen unique focused cases are resolved. Only 2,000 sampled ride keys had
pinned final decisions; other keys remain explicitly unverified in this benchmark.

See `artifacts/v2/stage2/native_benchmark_report.md` and its JSON summary. Prefer
two-pass native execution with bounded training partitions, not shared whole-trip
staging. The revised eight-hour/16-GiB full-stage grant is proposed, not active.
Stage 2 remains IN_PROGRESS. No full-history execution, real cohort freeze,
cleanup, downloads, dependencies, database/Git mutations or Stage 3 occurred.

## Full Stage 2 completion scope approved; numeric launch grant pending — 2026-10-29

The latest owner instruction approves completing Stage 2 under ADR-0011's
research direction. The successful pilot remains closed; its exhausted source
reservations are not reused. Current Stage 2 status is IN_PROGRESS, with a new
authentic-processing grant required before full-history execution.

Metadata-only sizing confirmed 92,085,994 source occurrences / 14,919 row groups,
including 58,758,852 training-source occurrences. No trip rows or identity contents
were scanned, and no worker was launched. The exact execution sequence, proposed
predeclared policy and consolidated numeric grant are in
`artifacts/v2/stage2/full_stage_execution_proposal.md`. The proposal explicitly
requests increased runtime/new disk while retaining 2-GiB aggregate RSS and the
existing free-space/RAM reserves. No resource increase has been applied.

## April/May research pilot passed; full Stage 2 remains in progress — 2026-10-29

The amended ADR-0011 preconditions passed and the single authorized worker exited
0 with PASS_RESEARCH_PILOT_ONLY. April/May reached EOF once: 8,555,249 physical
Parquet occurrences, 98 scoped occurrences, 196 reconciled endpoints, 47 SELECTs
and 2,332 identity probes. Eight eligible research cells contain eight departures
and eight arrivals in total. All eight original-target counts remain NULL.

Worker time was 3,885.845 seconds; final grant accounting was 6,748.236 seconds,
including pre-launch work and the public-reader check. Peak measured RSS was
478,908,416 bytes and sampled pilot disk 1,353,174 bytes. All approved caps held.
The authenticated cache and post-acceptance public reader used zero new source
rows. Stage 1 accepted root/closure hashes are unchanged; failures/counters remain.

See `artifacts/v2/stage2/research_pilot_report.md` and
`research_pilot_validation.json` for exact results, tests, costs and limitations.
Full Stage 2 remains IN_PROGRESS: authentic training-only cohort freezing,
full-source panel/quality reconciliation and a separately approved measured grant
are still required. No expansion, cleanup, download, contact, dependency/database/
Git mutation, model training or Stage 3 was executed. Earlier entries are history.

## Research contract amendments and conditional single pilot — 2026-10-29

The owner approved ADR-0011's direction and one April/May research pilot after
contract reconciliation and focused synthetic tests. Active source/vintage and
endpoint rules are amended; original provider-evidence gates remain historical
for the stricter target, whose unsupported counts stay NULL. Training source
scope/correction vintage is independent of final label vintage; later activity
cannot select a frozen cohort. No real training freeze is authorized here.

The separate conditional grant is in
`data/v2/stage2/research_pilot_20261028_v1/authorization.json`; old grants/counters
are not reused. Implementation and synthetic gates precede any real scan. Stage 2
is IN_PROGRESS, not PASS. This one pilot cannot complete full Stage 2 or authorize
expansion, downloads, contact, cleanup, dependencies, database/Git changes or Stage 3.

## Consolidated research contract/resume package prepared — 2026-10-28

The owner requested the focused contract review and a route to Stage 2 completion.
Proposed ADR-0011 and the top of `artifacts/v2/stage2/next_pilot_proposal.md`
now contain the exact target, source/NULL/zero semantics, training policy,
forecast/cohort/map/simulator claims, full research gate and bounded pilot grant.
Canonical/Phase 2 files link the proposal without activating it. The older
provider-route evidence and closed metadata grant remain historical and intact.

Stage 2 remains BLOCKED pending acceptance of that concrete contract/grant, or
the original provider evidence route. The synthetic foundation is unchanged.
No new target or PASS is adopted, no real cohort frozen and no data processed.
An accepted research route would remove provider metadata as a prerequisite for
its narrower claims, not establish the missing facts or pass the original gate.
One consolidated approval can open synthetic implementation then the bounded
pilot; full-stage expansion still needs a measured resource proposal.

## Scoped report corrections and lookup review — 2026-10-28

Executed acquisition-proposal text is now explicitly historical and links the
closed receipt. Current authority is unchanged: no more metadata requests and
no authentic pilot. Stage 2 remains BLOCKED on the two evidence gates and later
approval. Stage 1, source objects and accounting were not modified.

`artifacts/v2/stage2/lookup_and_evidence_routes_review.md` explains that 205 million
was a loose all-input key-probe bound, not measured work. It recommends existing
pinned lookup after conservative pilot-scope filtering: proposed 50,000 scoped
occurrences / 1.2 million probes / 2,400 SELECTs, with explicit approval needed
for pilot-scoped reporting. No code, query, benchmark or new index was executed.
Provider evidence is recommended first; exact snapshot-target claim changes are
documented as an unadopted alternative. No real cohort freeze is authorized.

## Bounded historical-metadata acquisition closed — 2026-10-28

The authorized CDX request returned HTTP 200 with zero matching captures for
the exact official URL/date range. Three response bytes were hashed and retained;
zero station captures were fetched. The grant is CLOSED; no retry, alternate-URL
search, trip processing or authentic pilot followed. Exact receipt:
`artifacts/v2/stage2/historical_metadata_acquisition_v1.json`.

Stage 2 remains BLOCKED on historical identity and contributing-archive evidence,
not a demonstrated dataset defect. Full-hour eligibility remains approved;
quarantine is reason-specific; training choices are provisional. No real cohort
freeze or authentic pilot grant exists. The next consolidated decision is the
provider-evidence route (recommended), or authorization to draft an explicit
snapshot-scoped research-target amendment. Neither is adopted automatically.
See `historical_evidence_review.md`. Stage 1 and all counters are preserved.

## Stage 2 proposal amended; evidence gates still blocked — 2026-10-28

Owner approved conservative full-hour eligibility with partial-hour diagnostics.
The amended proposal reconciles quarantine by explicit reason, without blanket
opposite-endpoint exclusion. Training dates/thresholds remain provisional; a
single-version restriction is not justified as a production exclusion. No real
cohort freeze or numeric execution grant is approved.

Two targeted Wayback availability checks returned HTTP 429; no station payload
or admissible historical mapping was obtained. The contributing-archive rule
also remains unverified. Exact URLs/failures and the smallest bounded acquisition
proposal are in `artifacts/v2/stage2/targeted_evidence_discovery.json` and
`historical_evidence_review.md`. Discovery links are not proof.

Pilot ceilings remain conditional. Accounting now explicitly distinguishes
physical source occurrences, durable reservations, endpoint visits, identity
queries/key probes and read-transfer telemetry. Stage 2 stays BLOCKED until
both evidence gates and the amended numeric grant are approved. Stage 1 and all
existing counters are untouched. No code or authentic analytical data changed.

## Stage 2 blocked at evidence/approval boundary — 2026-10-28

Continuation inspected the active contracts and primary public documentation.
It did not establish historical identity intervals for `5276.04` or the exact
cross-month archive contribution rule. See
`artifacts/v2/stage2/historical_evidence_review.md`. These are missing evidence,
not proof of corrupt trips. Keep unsupported station-hours NULL/ineligible.

The consolidated scientific decisions and conditional numeric pilot grant are
in `artifacts/v2/stage2/next_pilot_proposal.md`. Owner approval and admissible
evidence are both required; resources alone cannot open the gate. Full Stage 2
expansion is not authorized by this proposal. The synthetic foundation remains
complete; its prior 35 passing tests were reused and no suites were rerun.

Stage 2 is BLOCKED pending that evidence and approval. Stage 0 CONDITIONAL_PASS
and Stage 1 canonical-ingestion PASS remain unchanged. No authentic data scan,
payload hash, CSV parse, download, cleanup, dependency/database change, Git
operation or Stage 3 work occurred. Public documentation research only; no
provider message was sent. Earlier entries remain historical checkpoints.

## Stage 2 foundation in progress — 2026-10-28

Owner authorized the revised kickoff and evidence-independent implementation.
The updated kickoff includes all seven audit recommendations. New synthetic
identity, directional station-hour, training-only cohort and immutable artifact
modules pass 35 focused tests, including existing DST regressions. The authentic
pilot has not started. See `docs/STAGE2_FOUNDATION.md` and
`artifacts/v2/stage2/next_pilot_proposal.md` for exact decision/budget boundaries.

Historical identity, contributing-archive completeness and production-cohort
thresholds remain unverified/unapproved. Partial-hour and quarantined-counterpart
rules remain diagnostic pending reconciliation; no scientific gate was changed.
Stage 0 remains CONDITIONAL_PASS; Stage 1 remains canonical-ingestion PASS,
SOURCE_SNAPSHOT_ONLY. Stage 2 is IN_PROGRESS, not PASS. No authentic trip/identity
scans, payload hashes, external requests, cleanup, database writes, dependencies,
Git operations or Stage 3 work occurred. Earlier entries remain historical.

## Stage 1 canonical-source gate PASS — 2026-10-28

Stage 1 is complete for its approved canonical-source ingestion gate. All 24
source months are accepted and closed: 92,085,994 occurrences, 100,743,000
cumulative reservations. The new verification-only CLI passed the real 24-month
receipt check without payload hashing, row scans or ingestion. Fresh focused
closure tests: 42 passed; unchanged Batch 3 byte/identity proofs and prior
336 V2 / 113 V1 regressions were reused, not rerun as full closure suites.

See `artifacts/v2/ingest/stage1_closure_report.md`,
`stage1_closure_validation.json` and `docs/STAGE1_INGESTION.md`.
Stage 0 stays CONDITIONAL_PASS; Stage 2 stays NOT_STARTED. Data remains
SOURCE_SNAPSHOT_ONLY. Historical station validity, contributing-event coverage
and production eligibility are not established; production counts remain NULL.
These are Stage 2 evidence/quality responsibilities and gates before affected
Stage 3/4 production artifacts, not waived requirements. Stage 2 may be proposed
but is not authorized by this closure.

Storage ownership is clarified without redesign: local immutable Parquet and
pinned SQLite identity deltas; V1 PostgreSQL unchanged, V2 DB serving optional;
finite rights-cleared static exports later. No source/DB processing, cleanup,
dependency changes, Git mutation or later-stage implementation occurred here.
The dated IN_PROGRESS entries below are historical checkpoints.

## Batch 3 complete — 2026-10-28

**BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY:** all 24 unique source months are accepted
and closed; 92,085,994 source occurrences, zero months still required. Final
V2 tests: 336 passed. V1 compatibility tests: 113 passed. Fresh review: zero
Critical/Important findings. Post-test authentication covers all 24 generations
with a zero-reparse cache hit and unchanged accounting. Registered cleanup found
no eligible disposable files; required artifacts and failure history remain.

Final evidence is in `artifacts/v2/ingest/batch3_validation.json`,
`batch3_inventory.json` and `batch3_execution_report.md`. Cumulative reservations
100,743,000 include failed work. The closed-month cleanup bug is fixed and
regression-tested. V1, original accepted artifacts and Git state are preserved.

Stage 0: CONDITIONAL_PASS. Stage 1: IN_PROGRESS. Stage 2: NOT_STARTED. Historical
station validity and contributing-source calendar completeness remain
NOT_VERIFIED; production counts remain NULL. Those remaining admission conditions
are distinct from completed source-snapshot acquisition/ingestion. Stop here.

## All 24 source snapshots accepted; final batch checks pending — 2026-10-28

September is accepted and closed, SOURCE_SNAPSHOT_ONLY: 4,982,855 rows, final
manifest 44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc,
closed epoch 1793183003.5930765. Cumulative source rows 92,085,994; cumulative
reservations 100,743,000, including preserved failures. Recovery used no new
CSV rows or downloads. Independent verification passed all 32 partitions;
reconciliation, both caches and monthly cleanup passed. Charged recovery
8,646.134 seconds is within the 14,400-second grant. Earlier RAM stop and owner
suspension amendment remain separate preserved evidence.

The all-closed execution path then exposed an uninitialized raw-variable bug.
A focused test reproduced it; the root guard now uses the batch workspace and
no monthly raw input. Relevant regression checks passed 53 tests. Actual worker
4264 is performing only final registered batch cleanup under frozen revision v5.
Final tests, fresh review, post-test authentication and handoff remain pending.
Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED;
historical station validity/calendar completeness remain NOT_VERIFIED and
production eligibility remains NULL. No Git mutation or scientific gate change.

## August accepted/closed; final September month started — 2026-10-27 23:28 IST

Twenty-three of 24 source snapshots are accepted. August's closed manifest is
2,441 bytes SHA d6c17b4698653df41102ef190a8f9260f83d1548001279f036118193daea22a5,
closed epoch 1793123132.3199832. Exact August reconciliation: 5,246,236 rows /
10,492,472 endpoints, all CANONICAL, zero affected parents; production remains
NULL. Cumulative closed source rows 87,103,139, reservations 95,756,000.
Cleanup/closeout PASS 1,963.849s, 23 pinned-generation reader probes, zero source
reparse, no eligible/deleted disposable files. All required evidence remains.
Same worker PID 37540 has begun September acquisition under the original grant;
one archive request/two metadata requests observed. No Stage 2 or Git mutation.

## July accepted and closed; August started — 2026-10-27 19:28 IST

Twenty-two of 24 unique source months are accepted SOURCE_SNAPSHOT_ONLY. July's
closed manifest is d8d7c9b431597a9b9d4697011794acfd2fe60607b53d78c16d75e64bdcdbcbba,
2,461 bytes; month_closed_epoch 1793109281.951509. Exact July reconciliation:
4,993,137 occurrences, 9,986,274 endpoint rows, all CANONICAL, zero affected-parent
decisions. Production eligibility remains NULL. Cumulative source occurrences
81,856,903; closed-prefix reservations 90,504,000. No additional July CSV rows.

Cleanup/cache/22-generation reader closeout passed in 1,990.448 seconds. No
registered disposable files were eligible (zero files/bytes deleted); required
objects, failures and provenance were preserved. Same worker PID 37540 has begun
August metadata/acquisition under its original grant, with July as pinned parent.
September follows only after August acceptance/cleanup. No Stage 2 or Git work.

## July finalization launched under approved time extension — 2026-10-27

Owner approved 18,000 additional July-only seconds, unchanged physical/aggregate
caps and zero source rows/downloads/identity builds. Clock starts at first handling
16:54:42 IST; deadline 21:54:42 IST. Actual worker PID 37540 launched 17:12:39 IST;
retained-checkpoint/input authentication is active. Twenty-one snapshots remain
accepted. Source resumes only from complete identity and valid partition proofs.
Validation: 74 focused, 333 V2, 113 compatible V1 and two final entry checks pass.
Earlier long-path fixture failure is preserved; short-path rerun passed without
system or production changes. Parser/verifier/engine unchanged. Keep fifteen-minute
monitoring and acceptance/cleanup before August–September; no Stage 2 or Git work.

## July stopped at verification runtime boundary — 2026-10-27 15:11 IST

PID 34456 is absent. Completed identity and five authenticated partition proofs
remain; July is not accepted. The next 900-second reservation failed at 15:08:22,
before the absolute deadline. Accepted snapshots remain 21, new CSV rows zero,
cumulative reservations 90,504,000. Five proofs cover 781,251 decisions; 92,500
partially checked decisions must be repeated. Remaining: 27 partitions and all
later reconciliation/authentication/cache/publication/cleanup gates. The proposed
18,000-second July-only finalization extension is NOT APPROVED; see batch3_proposal.
No additional identity build, CSV parse, download or physical expansion is proposed.

## July identity built; independent verification active — 2026-10-27 14:57 IST

The replacement identity build completed. Its identity/output descriptor anchors
match accounting; independent verification remains active (553,483 decisions,
3/32 complete partitions at the last scheduled check). Worker PID 34456 is live.
Twenty-one snapshots remain accepted. July is not accepted; no source rows were
reparsed. The fixed July deadline remains 15:22:59 IST, with progress reservations
able to stop earlier. Reuse completed identity and authenticated partition proofs
for any separately authorized recovery. Cleanup remains after acceptance and
before advancing; active recovery inputs and preserved failure evidence stay.

## July recovery inputs authenticated; frozen v2 active — 2026-10-27

Retained July source/ordering/ZIP, failed identity and pinned March chain
authenticated in 109.095 seconds. Existing ordering proof reused in 0.011 seconds.
The authorized recovery namespace references the original Parquet without a copy;
new_source_csv_rows_parsed remains zero and source reservations remain 4,998,000.
Original July budget hash is unchanged. Frozen executed-code-v2 SHA-256:
4df1a801f6f590903a5638b8eed2c170dad1f9a7f0870210991a4cade5bf94d1.
Actual worker PID 34456 remains live. No new July acceptance is claimed; count
twenty-one until independent verification, exact reconciliation and closeout pass.

## July recovery worker launched; input authentication active — 2026-10-27

Fresh validation passed: 66 focused tests, 320 V2 tests (249.35 seconds) and
113 compatible V1/Stage 0 tests (11.93 seconds). The bare V1-environment command
failed V2 collection because that environment lacks pyarrow/duckdb; its receipt
is retained and the established environment split was used without installation.
One hidden worker launched at 12:06:43 IST: actual PID 34456, creation epoch
1793083003.8523967, launcher PID 28200. Input authentication is active; no new
identity allocation yet. Private stdout/stderr logs persist in the Batch 3 root.
Twenty-one snapshots remain accepted. Recovery deadline remains 1793094779;
original source reservations, failed artifact and aggregate ceilings are preserved.

## July recovery approved; preflight in progress — 2026-10-27

The owner approved one replacement July identity build and 12,600 July-only
recovery seconds, within unchanged aggregate/physical limits and with zero new
CSV rows or downloads. The immutable linked receipt is
month_recovery_202607_v1.json in the Batch 3 workspace. Its clock conservatively
includes preparation since epoch 1793082179; original elapsed time is not refunded.
Five interruption-validation tests were observed RED before implementation;
66 focused recovery/lock/accounting regressions passed. Full V2 validation is
running before real recovery. Twenty-one snapshots remain accepted. The old
worker is stopped; no replacement identity allocation has begun at this checkpoint.

## Blocked: July worker terminated before identity checkpoint — 2026-10-27

The original PID 2652 is absent and terminal session 96090 no longer exists;
no other task-related Python worker was observed. Last July progress was
2,822,144 identity rows. Its retained 320,880,640-byte identity file has no
completion descriptor, independent-verification proof or accepted manifest.
This partial build is not resumable under the approved contract. The precise
termination cause is NOT_VERIFIED; no later OS reboot was observed.

Twenty-one snapshots remain accepted. July's 4,993,137 parsed rows and 4,998,000
reservations are preserved; cumulative reservations are 90,504,000. No new CSV
parse, download, replacement build, cleanup or accounting reset was performed.
The original July runtime slice is exhausted and its hard cap was nearly
exhausted at diagnosis. Recovery needs explicit replacement-build and July-only
runtime authority; see the proposed addendum in batch3_proposal.md. Stage 2 remains
NOT_STARTED. Original evidence and historical checkpoints below are preserved.

## March accepted; July continuation — 2026-10-27

March's closed handoff and accepted manifest authenticated. Closeout passed in
1,610.335 seconds; all twenty-one pinned readers and zero-source cache reuse passed.
No files were deleted. Twenty-one of 24 source snapshots are accepted: 76,863,766
cumulative occurrences and 85,506,000 charged row reservations. The same sequential
worker continues July under the unchanged grant; April–June were accepted earlier.
Three months plus final Batch 3 gates remain. Production eligibility remains
unresolved; no Stage 2 is authorized.

## March verified; monthly closeout active — 2026-10-27

March scan, ordering, identity/independent verification and exact endpoint
reconciliation passed: 2,945,753 occurrences, 2,948,000 charged reservations,
5,891,506 endpoints and zero parent-decision changes. Identity/verification took
4,174.155 seconds; candidate/public zero-reparse caches passed in 182.524 / 107.239
seconds. Closeout is active with the 2,700-second reservation. Twenty snapshots
remain counted accepted until March's closed handoff. Same worker PID 2652;
production counts remain NULL and final Batch 3 gates remain outstanding.

## February accepted; March continuation — 2026-10-27

February's closed handoff and accepted manifest authenticated. Closeout passed in
1,562.378 seconds; all twenty pinned readers and zero-source cache reuse passed.
No files were deleted. Twenty of 24 source snapshots are accepted: 73,918,013
cumulative occurrences and 82,558,000 charged row reservations. The same sequential
worker continues March under the unchanged grant. Four months plus final
Batch 3 gates remain; production eligibility remains unresolved. No Stage 2.

## February verified; monthly closeout active — 2026-10-27

February scan, ordering, identity/independent verification and exact endpoint
reconciliation passed: 1,219,444 occurrences, 1,221,000 charged reservations,
2,438,888 endpoints and zero parent-decision changes. Identity/verification took
1,900.795 seconds; candidate/public zero-reparse caches passed in 212.586 / 85.701
seconds. Closeout is active with the 2,700-second reservation. Nineteen snapshots
remain counted accepted until February's closed handoff. Same worker PID 2652;
production counts remain NULL and final Batch 3 gates remain outstanding.

## January accepted; February continuation — 2026-10-27

January's closed handoff and accepted manifest authenticated. Closeout passed in
1,391.992 seconds; all nineteen pinned readers and zero-source cache reuse passed.
No files were deleted. Nineteen of 24 source snapshots are accepted: 72,698,569
cumulative occurrences and 81,337,000 charged row reservations. The same sequential
worker continues February under the unchanged grant. Five months plus final
Batch 3 gates remain; production eligibility remains unresolved. No Stage 2.

## January verified; monthly closeout active — 2026-10-27

January source, ordering, identity/independent verification and exact endpoint
reconciliation passed: 1,816,391 occurrences, 1,818,000 charged reservations,
3,632,782 endpoints and no parent-decision changes. Identity/verification took
2,636.970 seconds; candidate/public zero-reparse caches passed in 176.525 / 90.391
seconds. Closeout is active with the 2,700-second reservation. Eighteen snapshots
remain counted accepted until the closed January handoff. Same worker PID 2652;
production counts remain NULL and final Batch 3 gates remain outstanding.

## December accepted; January continuation — 2026-10-27

December's closed handoff and accepted manifest authenticated. Closeout passed
in 1,236.877 seconds; all eighteen pinned readers and zero-source cache reuse
passed. No files were deleted. Eighteen of 24 source snapshots are accepted:
70,882,178 cumulative occurrences and 79,519,000 charged row reservations.
The same sequential worker continues January under the existing grant.
Six months plus final batch gates remain. Production eligibility is unresolved;
this does not establish full Stage 1 PASS or authorize Stage 2.

## December exact checks passed; closeout active — 2026-10-27

December source scan, ordering, identity/independent verification and exact
endpoint reconciliation passed: 2,091,620 occurrences, 2,094,000 charged rows
and 4,183,240 endpoints. No parent decisions changed. Candidate/public cache
checks passed in 170.805 / 83.058 seconds with zero source reparsing. The guard
reserved 2,700 seconds before monthly closeout. Keep seventeen counted accepted
snapshots until its closed handoff exists. Production counts remain NULL.
Same worker PID 2652/session 96090; remaining queue and final batch gates apply.

## November accepted; December running — 2026-10-26

November's closed handoff authenticates the accepted manifest and all seventeen
pinned collection readers. Monthly closeout passed in 1,156.961 seconds;
no disposable files required deletion. Seventeen of 24 source snapshots are
accepted, with 68,790,558 cumulative occurrences and 77,425,000 charged row
reservations. Production eligibility remains unresolved and counts remain NULL.
The same sequential worker continued December after parent authentication.
Seven months and final batch verification remain; this is not full Stage 1 PASS.

## November exact checks passed; monthly closeout active — 2026-10-26

Same Batch 3 worker PID 2652/session 96090. All four November members reached
EOF/CRC PASS: 3,417,052 source occurrences and 3,421,000 reservations. Independent
identity verification and exact reconciliation passed for 6,834,104 endpoints,
with zero affected parent decisions. Candidate/public zero-source caches passed.
The new 2,700-second monthly closeout reservation is recorded and active.

No closed November handoff exists yet; keep sixteen counted accepted snapshots.
Candidate cumulative occurrences are 68,790,558; production counts remain NULL.
No source reparse, extra request, optimization or resource expansion occurred.
All remaining seven months and final Batch 3 gates still follow November closure.

## Batch 3 sequential worker launched — 2026-10-26

Preflight passed: 315 V2 tests in 229.50 seconds, 113 original V1/Stage 0 tests
in 19.41 seconds and 77 focused regressions. The original 16 parent generations
and inherited 74,004,000 reservations authenticated. All 19 historical review
chats were archived, without archiving the main V2 session.

Single actual worker PID 2652, creation epoch 1793032577.1431515, terminal session
96090 is running the approved queue from November 2025. The other Python PID
27156 is its launcher, not a second ingestion worker. Frozen v1 capsule SHA-256:
4dbe01e5277dd8e899b48bec929ae656b221fcb03845836197314844087ccdbc.
Latest observed phase: November's one initial parse after parent authentication,
metadata, request-1 acquisition (238.015 seconds) and four-member integrity checks
passed. No source acceptance is claimed.
Sixteen snapshots remain accepted. Do not start a duplicate worker or change
its frozen code; routine source progress will update private monthly receipts.

Use `data/v2/stage1/batch3_202511_202609/progress.md` and the new immutable grant.
The 2,700-second guard minimum is active. All original hard limits, scientific
contracts and Stage 2 exclusion remain. No optimization benchmark was run.

## Batch 3 authorized; preflight active — 2026-10-26

The owner requested archival first and then starting Batch 3. All 19 exact
historical review chats were archived successfully; this main V2 chat remains.
The previous execution hold is lifted only for the approved final eight months.
`artifacts/v2/ingest/batch3_authorization_v1.json` records the unchanged numeric
limits, new charged start epoch and closed Batch 2 predecessor accounting.

The accepted 16-generation parent chain authenticated; inherited reservations
are 74,004,000. The 2,700-second closeout fix passed 77 focused regressions after
six expected RED failures. Full preflight suites are in progress; no Batch 3
download or source parse has started at this checkpoint. No connection-reuse
optimization/benchmark, prefetch, parallel ingestion or Stage 2 is included.
Sixteen snapshots remain accepted; production eligibility remains unresolved.
Earlier hold entries below are historical, not instructions to stop this grant.

## Batch 3 plan ready; waiting for start instruction — 2026-10-26

Documentation-only revision completed in `artifacts/v2/ingest/batch3_proposal.md`.
Sequential execution and exact numeric scope are recorded, but the owner's
explicit execution hold remains. No Batch 3 grant clock, worker, preflight,
implementation/test run, download or source parse has started in this update.
The 2,700-second reservation and refusal tests are required before source launch.

The plan carries Batch 2 blocker prevention, shared aggregate safeguards and
automatic routine continuation within fixed ceilings—not unlimited increases.
No prefetch or parallel parsing is planned. Accepted snapshots remain 16/24;
Stage 0 CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.

## Batch 2 PASS_SOURCE_SNAPSHOT_ONLY — 2026-10-26

March–October 2025 and every final Batch 2 gate are complete. The source worker
exited successfully; no writer lock remains. Exactly 24 target months: 16 accepted,
8 remaining; 65,373,506 accepted occurrences. Batch 2 added 36,106,698 occurrences;
cumulative reservations remain 74,004,000, including failed debt.

Final tests: 307 V2 and 113 compatible V1/Stage 0 passed. Independent review has
no unresolved finding. All 16 generations authenticated; zero source reparsing;
2,875 registered disposable fixture files / 45,583,835 bytes removed with exact
journals. Accepted data, raw ZIPs, failures, prior grants and V1 remain preserved.
See `artifacts/v2/ingest/batch2_validation.json` and `batch2_execution_report.md`.

Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. Production
counts remain NULL pending historical station validity and calendar completeness.
The final eight-month proposal is `artifacts/v2/ingest/batch3_proposal.md`; it has
not executed. Git remains dirty/unstaged at the original branch and HEAD.
Earlier live-worker entries below are historical, not current execution state.

## Sixteen source snapshots accepted; final Batch 2 gates pending — 2026-10-26

October closed with its manifest freshly matching budget and handoff. Monthly
closeout passed in 1,093.066 seconds, all 16 reader probes passed, zero deletions.
All eight March–October months are individually accepted SOURCE_SNAPSHOT_ONLY.
Sixteen of 24 snapshots / 65,373,506 occurrences are accepted; cumulative source
reservations 74,004,000 and reserved payload 7,058,573,524 bytes retain all failures.

Same worker PID 44852/session 67919 is still doing shared-root closeout. The final
queue result is not yet written. Final regressions, fresh review, post-test
authentication/cleanup, inventory and Batch 3 proposal remain outstanding. Do not
claim Batch 2 or full Stage 1 PASS yet. No further source acquisition, Batch 3 or
Stage 2 is authorized by this continuation.

## October monthly closeout active — 2026-10-26

Independent identity and exact endpoint reconciliation passed for 4,731,900
monthly occurrences and 9,463,800 endpoints, with no affected parent decisions.
Candidate/public caches passed (185.782 / 82.316 seconds). Same worker PID 44852 /
session 67919 is completing October's registered closeout. Fifteen snapshots are
counted accepted until its closed handoff. Shared-root closeout and all final
Batch 2 regression/review/reporting gates still follow; production eligibility
remains NULL and no later source month or Stage 2 has started.

## October exact identity verification PASS — 2026-10-26

All 32 independent ride-identity partitions passed for 4,731,900 rows, with zero
source CSV rows reparsed. Descriptor and verification proof freshly match durable
accounting pins and the accepted September parent. Combined build/verification
took 4,965.013 seconds. Same worker PID 44852/session 67919 is reconciling endpoints.
Fifteen snapshots remain accepted; October caches/closeout and final Batch 2
verification/review/reporting remain pending. No new grant or later stage occurred.

## October ride-identity build active — 2026-10-26

The one initial source parse and logical ordering passed (717.952 / 166.492
seconds). Same worker PID 44852/session 67919 is executing the one authorized
initial ride-ID/conflict identity build. Last observed progress was 36,864 rows;
no complete descriptor or October admission is claimed. No reparse, retry, code
revision or resource expansion occurred. Fifteen snapshots remain accepted;
historical station validity/calendar completeness remain unverified.

## October initial source proof complete — 2026-10-26

The one initial parse passed in 717.952 seconds: 4,731,900 occurrences, five
members EOF/CRC PASS and 4,736,000 reservations. Cumulative source reservations
are 74,004,000 including this unaccepted month. Same worker PID 44852/session
67919 entered logical ordering. Fifteen snapshots remain accepted; October and
final Batch 2 validation/review/handoff are not complete. No new grant or later
stage has been introduced.

## October initial parse active — 2026-10-26

October downloaded on request 1 in 279.658 seconds; the 924,115,389-byte pinned
archive passed all-member integrity in 12.881 seconds. Same worker PID 44852 /
session 67919 started its one initial parse and reported 16,384 occurrences.
Fifteen snapshots remain accepted. No retry, source reparse, extra grant or later
stage occurred. October and the final Batch 2 verification/handoff remain pending.

## Fifteen snapshots accepted; October active — 2026-10-26

September closed at epoch 1793010147.7942536. Its manifest freshly matches the
COMPLETE/finalized/cache-verified budget and month handoff. Registered closeout
passed in 946.805 seconds, with 15 successful reader probes and zero deletions.
Accepted occurrences total 60,641,606 across 15 of 24 unique source months;
cumulative source reservations are 69,268,000 with all failed debt preserved.

Same worker PID 44852/session 67919 automatically started October, the final
authorized Batch 2 month. Parent authentication/official metadata passed
(90.404 / 2.182 seconds); October admission remains pending. Final Batch 2
verification/review/handoff and the proposal-only last-eight-month plan remain
outstanding. This is SOURCE_SNAPSHOT_ONLY, not full Stage 1 or Stage 0 PASS.

## September final closeout active — 2026-10-26

Candidate/public zero-source caches passed (153.673 / 76.092 seconds). Same
worker PID 44852/session 67919 is completing registered reader/cleanup checks.
The plan checked 130 dependencies and found zero deletable files. No closed
month handoff exists yet, so fourteen snapshots remain counted as accepted.
No successful data phase has been repeated and no resource limit was increased.

## September exact checks passed; caches pending — 2026-10-26

All 32 independent identity partitions passed and the final proof matches its
durable accounting hash. Combined build/verification took 4,252.760 seconds.
Endpoint reconciliation passed in 276.135 seconds for 5,287,447 canonical source
occurrences and 10,574,894 endpoint rows, with no affected parent decisions.
Production eligibility remains NULL. Same worker PID 44852/session 67919 is
checking zero-source caches; closeout still follows. Fourteen snapshots remain
accepted, and no Stage 2 or unapproved source month has started.

## September independent identity verification active — 2026-10-26

The one ride-ID/conflict identity build completed. Its small descriptor freshly
matches the durable accounting pin and accepted August parent, describing
60,641,606 total occurrences including unaccepted September. The same worker
PID 44852/session 67919 is independently verifying 32 partitions; two durable
partition proofs were observed. No reparse, rebuild or resource increase occurred.
Fourteen snapshots remain accepted. Historical station identity and calendar
completeness remain NOT_VERIFIED; this index does not resolve those contracts.

## September identity build active — 2026-10-26

The initial source parse and logical ordering passed (680.385 / 140.589 seconds).
Same single v7 worker PID 44852/session 67919 is executing its one initial
identity build. Last observed progress was 4,096 occurrences; partial output is
not a reusable complete identity. No source reparse, new request, code revision
or resource expansion occurred. Fourteen snapshots remain accepted. Independent
verification, endpoint reconciliation, caches and closeout remain pending.

## September source proof complete — 2026-10-26

The initial parse passed in 680.385 seconds with 5,287,447 source occurrences,
six members EOF/CRC PASS and 5,293,000 charged reservations. Cumulative source-row
reservations are 69,268,000, including this unaccepted month. The same queue
worker is validating logical ordering. Fourteen snapshots remain accepted;
September identity/reconciliation/cache/closeout gates are not yet satisfied.

## September initial parse active — 2026-10-26

The existing sequential worker (PID 44852/session 67919) acquired September on
request 3 in 554.036 seconds, retaining both timeout receipts and failed charges.
Its pinned 1,032,411,368-byte ZIP passed all-member integrity in 2.438 seconds.
One initial parse is active; September is not accepted. No extra archive request,
resource increase, restart or dependency change was needed. Fourteen snapshots
remain accepted; October and final Batch 2 verification/handoff remain pending.

## August accepted; September–October resumed — 2026-10-26

August 2025 is accepted and closed as SOURCE_SNAPSHOT_ONLY. Its existing
no-deletion closeout passed in 837.816 seconds; all 14 pinned generation reader
probes passed, with zero deletions and unchanged cumulative reservations of
63,975,000. Fourteen of 24 source months are accepted, representing 55,354,159
retained occurrences. August contributes 5,121,533 occurrences and 10,243,066
endpoint rows; no new source rows, downloads or identity builds were used by
the final closeout. Historical identity/calendar completeness remain NOT_VERIFIED.

The queue resumed September–October under the original Batch 2 authority, not
the August extension. Single worker PID 44852 / creation epoch 1793002908.0454693
/ session 67919 uses frozen v7. September is open; no new month is accepted yet.
The Batch 2 goal remains active through those months and final verification,
cleanup/handoff and the proposal-only final-eight-month plan. Stage 2 remains
NOT_STARTED. Historical August stop records below are retained, not current.

## Approved August closeout active — 2026-10-26

The owner approved the recommended 1,200-second closeout-only continuation.
The separate august_closeout_authorization_v1.json links the prior grant and
stopped-budget pin; physical/aggregate limits and all failed accounting remain
unchanged. Forty-three focused checks passed. Single worker PID 21892 / creation
epoch 1793002038.4395993 / session 68158 has reserved the existing 900-second
closeout phase. No source processing, identity rebuild, downloads or deletion is
authorized by this continuation. August is not closed yet; earlier stops below
are historical. September–October retain their separate original approval.

## Latest boundary: August closeout reservation — 2026-10-26

Both finalization workers are terminal. All 32 independent identity partitions
passed (31 reused); exact reconciliation passed for 5,121,533 monthly occurrences
and 10,243,066 endpoints. Candidate and public cache checks passed with zero
source reparsing. A recovered BLOCKED-to-PENDING producer-state defect was fixed
under linked v6 lineage; 63 focused tests passed. The closeout phase then refused
its required 900-second reservation with 433.382 seconds left in the 2,400-second
grant. Failed accounting is preserved; no resources were expanded.

The outer budget is BLOCKED, so August remains unaccepted and 13 snapshots remain
accepted. No month handoff/closure exists yet. The private
august_finalization_stop_v1.json pins the completed proofs; the separate
august_closeout_proposal_v1.md proposes 1,200 August-only seconds, not approval.
September–October, the final Batch 2 handoff and Stage 2 have not begun here.
Earlier live-worker descriptions below are historical observations.

## Approved August-only finalization — 2026-10-26

The owner approved up to 2,400 additional seconds, zero new source rows,
downloads or identity builds, with unchanged physical and aggregate limits.
The separate august_finalization_authorization_v1.json links the original
recovery receipt; all previous charges remain. Worker PID 22372 (creation epoch
1792996530.2317731, session 57456) is authenticating the completed identity and
31 partition checkpoints before finalization. August remains unaccepted.
Validation: 296 V2 tests, 41 final focused checks, and 113 V1/Stage 0 tests passed
in compatible existing environments. The broad original-environment run had
nine V2 collection errors because pyarrow/duckdb are absent there; V2 passed in
its existing environment. No dependencies were changed. Earlier stops remain
historical evidence. September–October and full Batch 2 handoff are unfinished.

## Latest checkpoint — 2026-10-26

Stage 1 Batch 2 is BLOCKED at the August recovery runtime boundary. PID 33204
is absent; the replacement identity completed and 31/32 independent verification
partitions are checkpointed. August has no accepted manifest. Thirteen snapshots
remain accepted. A separate time-only finalization extension is required; the
latest resume request does not change the existing grant. No new identity build,
CSV parsing, download or later-month execution occurred during this status check.
Stage 2 remains NOT_STARTED. Earlier live-worker notes below are historical.

## Batch 2 implementation started — 2026-10-25

Owner-approved recovery — 2026-10-26: one replacement August identity build and
9,000 additional recovery execution seconds are approved inside the unchanged
aggregate and physical limits. The immutable month_recovery_202508_v1.json links
the original grant and stopped budget. All 290 V2 tests passed. Single worker
PID 33204/session 46369 authenticated retained inputs in 77.876 seconds and
activated the sibling replacement namespace. Validated ordering was reused in
0.014 seconds, without CSV parsing, downloads or copying Parquet. Replacement
identity build completed under frozen v4 lineage. Its durable descriptor matches
accounting and the July parent pin; independent partition verification is active.
The failed namespace, counters and v3 lineage remain preserved. After August
acceptance, only September–October may continue automatically. The earlier block
and proposal below describe the historical pre-approval boundary.

Current boundary — 2026-10-26: the v3 worker exited with
`LimitExceeded: monthly maximum runtime` during August's unfinished identity
build. PID 17512 and the matching queue worker are no longer running; session
83207 returned exit code 1. Thirteen snapshots remain accepted. August's source
parse/order proofs are retained, but there is no complete identity descriptor,
independent proof or accepted manifest. Last progress was 3,747,840 occurrences.
The observed 16,761.689-second progress gap consumed runtime; its underlying
cause is NOT_VERIFIED. All failures and 63,975,000 cumulative row reservations
remain charged. Do not restart the consumed, non-resumable identity build.
The private august_runtime_stop_v1.json pins the stopped evidence;
august_recovery_proposal_v1.md requests one replacement build and 9,000 separately
bounded recovery seconds, with zero CSV rows/downloads and unchanged physical
and aggregate limits. This proposal is not approved. Earlier live-worker notes
below are historical. Stage 1 remains incomplete; Stage 2 has not started.

Latest: August's initial parse passed in 705.994 seconds: all six members reached
EOF/CRC PASS, with 5,121,533 rows and 5,127,000 reservations. Cumulative
reservations are 63,975,000. Acquisition passed on request 1 (288.849 s), and
member-byte integrity passed (22.912 s). Logical-order verification passed in
151.585 seconds. The one initial identity build is active in the same v3 worker.
Thirteen snapshots remain accepted; August is not accepted.

Latest: July 2025 is accepted and closed; August has been registered in the same
v3 worker PID 17512/session 83207. Thirteen of 24 source snapshots are accepted;
three Batch 2 months remain. July manifest SHA-256:
`844f1bf6893e50ee3d03d026d816390849ea582f136d62346f9c21d83c1cbef6`.
All 4,988,053 July rows and 9,976,106 directional ledger rows reconcile, with
zero affected parent decisions. Identity/independent verification and both
zero-reparse caches passed. Closeout passed in 686.408 seconds; all 13 pinned
reader probes passed and zero files were deleted. Cumulative reservations are
58,848,000; failed and unused reservations remain charged. Continue only
August–October under the existing grant. Earlier phase observations are historical.

Latest: June 2025 is accepted and closed; July's independent identity verification is active
in the same v3 worker PID 17512/session 83207. Twelve of 24 snapshots are accepted.
The internal March–June checkpoint is recorded in the private Batch 2 workspace;
all four manifests freshly match accepted budgets and closed handoffs. Four
Batch 2 months remain. June manifest SHA-256:
`0d1bc8d39d94f2a7de38e2a4d36d1dfc79f707b2e5aa10155842150b63666d6e`.
June closeout passed in 598.327 seconds, with all 12 reader probes passed and
zero deletions. Cumulative reservations remain 53,855,000; no failure refunds.
July parent authentication (65.872 s) and official metadata (2.029 s) passed.
July's first request acquired the 973,875,638-byte archive in 398.290 seconds;
member-byte integrity passed in 2.701 seconds. July's initial parse passed in
671.577 seconds: all five members reached EOF/CRC PASS, with 4,988,053 source
rows and 4,993,000 reservations. Cumulative reservations are now 58,848,000.
Logical-order verification passed in 119.237 seconds. The single authorized
identity build completed, with its durable descriptor matching the accounting
hash. Independent partition verification is active; no July acceptance is claimed.
No new grant, prefetch, Stage 2 or resource expansion. Older checkpoints follow.

Latest: May 2025 is accepted and closed; June registered cleanup/closeout is active in the same
v3 worker (PID 17512/session 83207). Eleven of 24 snapshots are accepted; five
Batch 2 months remain. May's manifest freshly matches its closed budget/handoff:
`4e2cdb00add7bc4ce7cba2c85a6a8ec39455f419c4905340ab8481bb29ec88b5`.
All 4,325,553 May rows and 8,651,106 directional ledger rows reconcile; both
caches, 11 pinned reader probes and cleanup/closeout passed. Zero files deleted.
Cumulative reservations 49,091,000; failures and unused reservations remain.
June has a separate monthly budget, with no reset, prefetch or resource expansion.
Its first request acquired the 929,043,436-byte ZIP; acquisition passed in 384.751
seconds and member-byte integrity in 2.533 seconds. June's initial parse passed
in 707.379 seconds: all five members EOF/CRC PASS, 4,759,345 source rows,
4,764,000 reservations and 53,855,000 cumulative reservations. June is not accepted yet.
Logical ordering passed in 221.003 seconds. The one initial identity build has
completed and its durable descriptor freshly matches the accounting hash.
Identity build and independent verification passed in 4,626.138 seconds combined;
do not repeat the completed build or verification. June acceptance remains pending.
June exact reconciliation passed (4,759,345 source rows, 9,518,690 endpoint-ledger
rows, no affected parent decisions), as did candidate/public zero-reparse caches.
Wait for the closed handoff before marking the June checkpoint complete.
Earlier month/phase observations below are historical. Stage 1 remains IN_PROGRESS.

Latest verified checkpoint: April 2025 is accepted and closed. Ten of 24 monthly
snapshots are accepted; six Batch 2 months remain. April's 3,724,596 rows and
7,449,192 directional ledger rows reconciled exactly, both caches passed and
cleanup/closeout passed with zero deletions. Its accepted manifest SHA-256 is
`8ec7b2a71135105ea5fb90f04dda9826c796e7d10410a2fd4b3bf256c684c3fb`.
The same v3 worker (PID 17512/session 83207) automatically started May 2025:
first archive request passed, all five members EOF/CRC PASS, 4,325,553 parsed
rows and 4,330,000 reservations (49,091,000 cumulative). Logical ordering and the
initial May identity build completed. Its durable identity descriptor matches
the accounting hash; identity and independent verification passed in 3,853.826
seconds combined. Endpoint reconciliation is active. No May
acceptance or full Stage 1 PASS.
Older April progress and terminal checkpoints below are historical.

Current recovery: the owner approved exactly one additional April request (four
total). A separate immutable April amendment preserves March's amendment and all
limits/counters. The linked v3 worker is live: PID 17512, creation epoch
1792940468.7896187, session 83207, module resume_april. Its capsule SHA-256 is
`d8a4c02c9c327ca3c99d91249705bc07c0336a72748d892bfaddfb59483837ce`.
Preflight passed 48 focused tests and 281 full V2 tests. Retained prefix hash,
entity/provenance and original accepted manifest pins authenticated. Parent
authentication passed in 38.530 seconds; cached metadata in 0.011 seconds.
April's fourth request completed the 727,249,076-byte archive. Acquisition passed
in 307.729 seconds; member-byte integrity in 11.302 seconds. Source parsing passed
in 445.002 seconds: 3,724,596 rows, all four members EOF/CRC PASS, 3,728,000
reservations (44,761,000 cumulative). Logical ordering passed in 114.821 seconds;
the initial identity build is active. No April
acceptance is claimed. No prefetch, extra months or physical-limit
changes. Earlier stop details follow.

Latest: March is closed; April stopped at its three-request acquisition limit.
Worker PID 42392/session 79427 exited with code 1. Its 171,966,464-byte prefix and
all failed accounting are retained; no April CSV rows were parsed. Scoped fixes
move resume hashing before response setup and reduce census path construction.
Seventy-three focused tests and all 279 V2 regression tests passed. No worker
was restarted and no additional archive request has been authorized.
Identity build and independent verification passed together in 2,032.143 seconds.
All four members reached EOF/CRC PASS (3,168,271 source rows;
3,172,000 charged reservations). Full revised V2
tests: 276 passed; 20 current focused checks passed. All 306 eligible baseline
files showed no missing files or unapproved changes. March has an authenticated
accepted snapshot, both cache checks and registered cleanup/closeout passed.
Nine of 24 monthly snapshots are accepted and closed; seven Batch 2 months
remain. March cleanup deleted zero files. Earlier statements below are historical
checkpoints. Stage 1 remains IN_PROGRESS and production counts remain NULL.

Current checkpoint: authenticated prefix retained; guard-fix validation in
progress. The original worker is stopped, not presumed live from its launch
record. The owner approved one extra March HTTP attempt (four total), with all
other ceilings unchanged. No new source rows or month acceptance yet. The
ownership-walk fix passed 56 focused checks; full revised V2 validation is active.

Preflight passed: 273 V2 and 113 original V1/Stage 0 tests. The execution capsule
and all eight accepted manifest pins authenticated, including June's legitimate
legacy optional-length pin. Worker PID 12552 / creation epoch
1792930544.3324988, terminal session 27543, launched the sequential March–October
queue. March is initially PENDING in parent authentication; consult live
accounting/checkpoints rather than treating this launch as source acceptance.
The earlier bootstrap-format failure and original code remain preserved.

The owner goal authorizes March–October 2025 only under the versioned
`batch2_authorization_v1.json` and eight-month kickoff plan. Pre-change
fingerprints and original driver backups are retained in the private Batch 2
workspace. Minimal queue configuration and synthetic regression work are in
progress; no new archive acquisition or source-row processing has begun at this
checkpoint. Eight source months remain accepted. Batch 3 is proposal-only.
All old failures and accepted artifacts remain protected. Stage 0
CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.

## Batch 1 complete — 2026-10-25

Final regression suites: 262 V2 and 113 original V1/Stage 0 passed. Independent
review and the reporting-only fix are complete. Fresh post-test byte/cache
authentication passed with zero CSV rows and unchanged accounting.

**BATCH_1_PASS_SOURCE_SNAPSHOT_ONLY.** November 2024–February 2025 passed admission,
independent verification, exact reconciliation, zero-reparse caches and registered
cleanup. Worker 25824/session 29663 exited with code 0. Eight of exactly 24 months
are accepted; sixteen remain. Batch 1 contributed 10,177,037 occurrences;
cumulative charged reservations are 37,861,000, without refunds. The collection
has 29,266,808 occurrences. Final manifest SHA-256:
`284a8ab3ece9df0912d35c4c6a263e151cd6228d27367c0ab6b0fc28af22040f`.

February recovery reused retained Parquet with zero CSV reparse/download.
Standby/failure charges remain preserved. The closure regression is fixed.
Cleanup found no safely disposable files; zero deletions is the verified outcome.
See `artifacts/v2/ingest/batch1_execution_report.md`, `batch1_validation.json`
and `batch1_inventory.json`. March–June 2025 is proposed, not authorized.
Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. Historical
identity/calendar completeness remain unverified and production counts remain
NULL/ineligible. Checkpoints below are historical, not current worker instructions.

## February-only recovery authorized and launched — 2026-10-25

The owner approved recovery. A separate 14,400-second window runs from epoch
1792907247.0060308 to 1792921647.0060308, within the original batch ceiling.
No CSV reparsing, downloads, source-row reservations or physical-limit changes.
Seven months remain accepted until February passes every remaining gate.
Windows Modern Standby events (05:07:34–11:07:57 local) explain the prior
wall-clock expiry. Original failure and elapsed charges remain preserved.
Recovery session 29663 / body PID 25824 uses the v3 frozen code capsule.
The pending month-closure defect is fixed; 73 relevant regressions passed.
Final batch validation, reporting and registered cleanup remain pending.

## Resume inspection — 2026-10-25: February runtime boundary

November 2024, December 2024 and January 2025 now have COMPLETE, finalized,
public-cache-verified monthly receipts. Seven of 24 source months overall are
accepted SOURCE_SNAPSHOT_ONLY; this is not full Stage 1 PASS.

No Python worker was observed and terminal session 90421 no longer exists.
February's retained source proof records 2,031,257 rows, three EOF/CRC-PASS
members and 2,034,000 reservations. Logical ordering remains unfinished; a
resource-stop receipt reports monthly runtime expiry. No identity build was
reserved. Require an explicit February-only runtime extension before expensive
continuation; diagnose ordering first. No reparse, downloads or counter resets.
Closure regression, final cleanup and final reporting remain open. Stage 0
CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.

## Latest Batch 1 checkpoint — November accepted; December started

November 2024 passed SOURCE_SNAPSHOT_ONLY admission, exact reconciliation,
independent verification, public/parsed cache checks and monthly cleanup/closeout.
Its manifest SHA-256 is
`07aa7c2f1e74bc05c4e78aab653fc8f5a6c787f387ce1e042a78f59d22f429f4`.
It contains 3,710,134 occurrences and 7,420,268 endpoint-quality rows; 3,714,000
row reservations are charged. Monthly cleanup found no eligible remaining spill
files, so zero deletions is the verified result. Shared test cleanup waits until
the final batch closeout. All required data and evidence remain preserved.

Session 90421 / body PID 32624 continues automatically into December. The active
inventory is `artifacts/v2/ingest/batch1_inventory.json`: exactly 24 months, five
accepted and nineteen unaccepted at this checkpoint. Three of the four approved
batch months remain. Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; no Stage 2.

## Latest Batch 1 checkpoint — November independent verification

The same worker in session 90421 / body PID 32624 (creation 1792874443.1852014)
completed November's single source parse: 3,710,134 occurrences across four members,
3,714,000 charged reservations. The logical reader and identity descriptor are
durable; the descriptor hash matches accounting. Independent identity verification
is now running. No new month is accepted yet; Stage 1 remains IN_PROGRESS.
Use the live session and monthly budget/proofs rather than earlier launch notes
for phase status. No source CSV is being reparsed, no new grant is needed, and
the other three approved months still wait for November acceptance/cleanup.

## Active Batch 1 implementation — 2026-10-25

The owner approved November 2024–February 2025 only under
`artifacts/v2/ingest/batch1_authorization_v1.json`. Setup, reusable driver and
focused tests are complete; the authentic worker launched in terminal session
48617, body PID 19692, creation time 1792874197.26431. November parent-chain
authentication stopped with a driver descriptor-shape mismatch before metadata,
downloads or CSV rows. The process exited; the fix is in focused validation,
with original executed code and the failed receipt preserved. The ledger is
`data/v2/stage1/batch1_202411_202502/progress.md`. No new month is accepted yet.
Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS and Stage 2 NOT_STARTED.
The earlier no-authority statements below refer to their historical checkpoints.

Recovery update: the scoped fix passed 22 focused and 68 relevant pipeline
regressions. Session 90421 / body PID 32624 (creation 1792874443.1852014) is live
under executed-code-v2. Parent authentication and official November metadata
passed; the four-member 724,347,545-byte archive is in acquisition preflight.
No new monthly acceptance is claimed; the original clocks/counters remain intact.

## Reporting clarification — 2026-10-25; no new execution

`artifacts/v2/ingest/october_reporting_corrections.json` distinguishes charged
request/payload reservations from observed transfers and corrects the legacy
total-Stage-1 disk field's interpretation. Original receipts/counters are intact.
STAGE1_INGESTION.md now identifies October as current; earlier checkpoints remain
historical. The remaining-20 proposal clarifies clocks, disk scopes and a
November-first sequential rollout. No queue grant is activated by these edits.

## Historical checkpoint — October pilot passed; remaining queue proposed, 2026-10-24

October 2024 passed SOURCE_SNAPSHOT_ONLY admission: 5,150,054 rows, six verified
member EOFs, one initial identity build, all 32 independent partitions, exact
endpoint/outcome reconciliation and authenticated zero-CSV-reparse caches.
Its manifest is `data/v2/stage1/october_202410_1/accepted/manifest.json`, SHA-256
`2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`.
The four-month pinned collection contains 19,089,771 source occurrences.
Source reservations are 5,156,000 new / 27,672,000 cumulative; no refund/reset.

The completed scoped cleanup removed 1,380 registered synthetic bulk files /
22,391,541 bytes. All raw archives, accepted data, required provenance/recovery,
code and accounting remain. The initial conservative zero-deletion receipt and
its corrected revision are preserved. Post-cleanup authentication and all four
monthly reader probes passed. Do not relaunch completed workers or retired fixtures.

Fresh checks: 223 broad V2, 113 separate V1/Stage 0 and 19 cleanup-focused tests
(the focused set overlaps the broad set and includes later operator regressions).
Read `artifacts/v2/ingest/october_pilot_report.md` and
`october_queue_inventory.json`. All four original ZIPs are together in `data/raw/`.
Exactly 24 target months remain in scope: four accepted/cached, 20 required.
`remaining20_execution_plan.md` is a proposal requiring separate approval.

Stage 0 remains CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.
Historical station validity/calendar completeness remain NOT_VERIFIED; production
eligibility stays NULL. The provisional timezone and scientific gates are unchanged.
No later month, training, PostgreSQL, dependencies or Git mutation was executed.

## Previous checkpoint — scoped cleanup complete, 2026-10-24

Owner-approved exact-file cleanup removed 4,439 reproducible synthetic bulk
files, totaling 442,686,647 bytes, including 296,231,292 bytes from earlier runs.
All 38,729 protected-file checks passed; accepted April, May and June pinned
readers remain accessible. Real source data, required caches, identities,
provenance, frozen code and all failure/resource accounting remain unchanged.
Six protected June spills and uncertain files were retained.

Fresh regressions: 208 V2 and 113 separate V1/Stage 0 tests passed. See
`artifacts/v2/ingest/cleanup_execution_report.md` for exact scope and evidence.
Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.
`october_pilot_kickoff.md` in that directory is ready for separate owner execution.
Future post-month cleanup policy and protected-file releases remain proposals.
No October acquisition, ingestion adapter implementation or later stage began.

## Accepted-data checkpoint — May/June source-once, 2026-10-24

Both months passed exact migration equivalence, independent identity verification,
output authentication and zero-CSV-reparse cache verification. May's collection
contains 8,555,249 occurrences; June's contains 13,939,717. June's accepted
manifest SHA-256 is `a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4`;
May's is `eb59fd468b669b09d96a67f0946f319c43f39d694268fb96f9c98b6c70598502`.
The completion worker has exited and its writer lock is absent. Do not relaunch it.

No source CSV was parsed, archive downloaded or failure counter reset in this
continuation. Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS and Stage 2
NOT_STARTED. These are SOURCE_SNAPSHOT_ONLY results, not production labels.
Historical station validity and calendar-window completeness remain NOT_VERIFIED.
Final regression results and terminal resource evidence are recorded in
`artifacts/v2/ingest/may_june_completion_handoff.md`. The remaining 21 months
and cleanup are proposed only; neither is authorized by this acceptance.

## Historical continuation checkpoints — 2026-10-24

May source-once acceptance is now PASS: all 8,555,249 occurrences and four
projections reconcile exactly; zero-CSV-reparse cache verification passed.
Manifest SHA-256: `eb59fd468b669b09d96a67f0946f319c43f39d694268fb96f9c98b6c70598502`.
June automatically started in session 61070 / PID 26432, creation time
1792785878.4740849. Its separate runtime ledger is active; no June acceptance is
claimed yet. This supersedes the earlier continuation notes below, which retain
the interrupted-launch history. V1 and accepted legacy artifacts remain intact.

Current worker supersession: terminal session 61070, body PID 26432, creation time
1792785878.4740849, resumes 412 authenticated May comparison ranges after the
tested census optimization. PID 18564 below is historical and stopped. No new
monthly acceptance is claimed. See `completion_census_speedup.md` for exact
performance probes, path-length test failures/rerun and restart-clock fix.

The owner approved completion-based runtime for May then June only in
`may_june_completion_authorization_v2.json`. This supersedes the runtime
block below, not the physical ceilings or scientific admission gates. Original
closed ledgers, failed evidence and accepted artifacts remain unchanged.
The bounded diagnosis passed; fresh V2 regressions passed 187 tests and separate
V1/Stage 0 regressions 113. Final operator checks passed 7 tests. A real worker
launched in session 64321, body PID 18564 (creation time 1792780873.4070647), with
May's immutable identity reused in place. Check live launch/closure records rather
than treating this PID as permanently current. No new monthly acceptance is
claimed at launch. Stage 1 remains IN_PROGRESS and Stage 2 NOT_STARTED.
See `artifacts/v2/ingest/completion_v2_progress.md` for current evidence;
the following execution statements are historical checkpoints.

## Historical execution — May/June source-once integration authorized, 2026-10-23

TERMINAL UPDATE: May source-once verification is BLOCKED on its runtime allowance.
The worker is stopped; all 14,400 seconds are charged including its closeout
reservation. The authenticated identity is retained, but independent verification,
exact equivalence, authentication/cache acceptance remain incomplete. June has
not started. No new May source-once manifest is accepted. Additional May time
requires owner approval; June's separate grant cannot be borrowed. Legacy
April/May/June acceptance and Stage 0 CONDITIONAL_PASS remain unchanged.

Checkpoint update: May's completed identity is authenticated, not accepted.
The old worker was stopped at this reusable checkpoint; original code and every
charge remain preserved. The tested sampler lock is deployed, seven focused
checks and 27 relevant regressions pass, and verification-only recovery runs in
session 19676. June is still gated on May acceptance. Current launch/closure
receipts supersede the historical live-PID statement below. No replacement
identity, CSV reparse, download, cleanup or resource increase is authorized.

The owner submitted the bounded May-then-June execution prompt. Separate grants
are 14,400 and 21,600 seconds, including tests and verification; disk ceilings and
zero-CSV/no-download/no-cleanup boundaries are recorded in
`artifacts/v2/ingest/may_june_source_once_authorization.json`.

Both retained monthly input hashes, accepted-manifest anchors, original recipe
files, schemas and metadata populations passed preflight. May has 4,694,878
occurrences; June has 5,384,468. Full value verification and new source-once
acceptance remain pending. The guarded May-then-June worker is live (session 82581,
PID 27872): ordering proof PASS; sole initial May identity build active. Monthly
launch/closure records and a current process check are authoritative for live state.

Admission/budget and all-four-projection fixtures passed. A repeated-Parquet-footer
regression was reproduced and fixed without changing occurrence identities or
parsed values. The final V2 run passed 167 tests and separate V1/Stage 0 regressions
passed 113 tests. Do not treat this as May/June acceptance.

Synthetic reservations total 1,200 seconds, all within May's unchanged grant;
preallocation guard-fix charges and original code remain preserved. Separate durable
preflight/attempt closures retain actual costs; the import-only failed launch is
preserved with a two-second charge. Source-row reservations remain 22,516,000. Stage 0 stays
CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED. See
`artifacts/v2/ingest/may_june_source_once_progress.md` for continuation evidence.

## Historical terminal result — April source-once pilot PASS, 2026-10-23

The owner-approved ordering correction and one additional initial build passed.
All 3,860,371 April occurrences, 7,720,742 quality rows and the original logical
digest match the accepted legacy projections; independent ID verification,
preservation, public zero-reparse cache reuse and atomic acceptance passed.
Manifest: `data/v2/stage1/source_once_april_pilot_2/accepted/manifest.json`, SHA-256
`1822faed5065670829026e6ee1aa99dcc92eb626bb486544778611982c1c4e06`.

Fresh tests: 157 V2 and 113 V1/Stage 0 passed. The source worker took
5,825.9692973 seconds. Including every inherited failure, the original 600-second
synthetic reservation and twenty seconds reserved for final handoff, the pilot
charge is 6,644.356462600059 / 7,200 seconds; Stage 1 cumulative charge is
28,817.628142999834 seconds. Synthetic actual time reconciles upward to
465.4419127 seconds; source reservations remain 22,516,000. Both pilot namespaces
share the original caps; the failed 8,581,120-byte identity and all old evidence
remain unchanged. No worker/lock or staged changes remain.

This is SOURCE_SNAPSHOT_ONLY, not full Stage 1 or production-target admission.
Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED. No CSV parsing,
downloads, cleanup, dependency changes, PostgreSQL or Git mutations occurred.
See `artifacts/v2/ingest/april_ordering_execution.md`, `april_ordering_closure.json`
and `april_ordering_followon_proposal.md`. May/June and the remaining 21 months
have not executed; follow-on budgets require separate approval.

## Previous terminal result — April source-once pilot BLOCKED, 2026-10-23

The separately authorized bridge/budget implementation and April-only pilot ran.
The bridge authenticated the original recipe and four accepted output files, but
the one initial identity build stopped on a physical-order assumption: the
examined 66,000-row group contains every expected ordinal once, yet is physically
permuted. No reusable identity descriptor or accepted pilot manifest exists.
Do not rebuild the retained partial identity without explicit additional-build
authority. Fix bounded logical ordering and add shuffled-row-group fixtures first.

V2 tests: 147 passed; V1/Stage 0: 113 passed; latest adapter-focused tests: 12 passed.
Pilot charge is 798.3871616000542 seconds including the full 600-second synthetic
reservation and all failed attempts; Stage 1 cumulative charge is
22,971.65884199983 seconds. Source reservations remain 22,516,000. All four
original April output hashes, pinned receipts and 399-file metadata checks pass.
No worker/lock remains; no CSV parsing, download, new reservation, cleanup, Git
mutation, PostgreSQL write or Stage 2 occurred.

Accepted April/May/June SOURCE_SNAPSHOT_ONLY snapshots remain unchanged.
Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS. The remaining 21-month queue is not
ready or authorized. See `artifacts/v2/ingest/april_source_once_pilot_report.md`,
`april_source_once_result.json` and `source_once_followon_proposal.md` for measured
partial costs, the ordering defect and separately proposed next authority.

## Previous terminal result — April/May/June snapshots accepted, 2026-10-23

June's authorized zero-CSV verification extension passed all correspondence,
typed, preservation, cache and atomic-publication gates. No worker remains.
Accepted manifest: `data/v2/stage1/june_admission_2/accepted/manifest.json`;
SHA-256 `d5d42f24c5e3a3c349f09bd6316bed8f327952b168fb4d8bad323216e3e21dde`.
The old 11.5M stdout prefix was not reused: all 13,939,717 occurrences were
checked from row 1, with 140 durable range checkpoints. No source reparse,
download, new reservation, whole-output copy or manual cleanup occurred.

New charge 2,985.67375419999 seconds (49.761229 minutes), under 5,400 seconds;
all prior debt retained. June total 11,385.991994399927 seconds; Stage 1 total
22,173.271680399776. Reservations remain 5,390,000 June / 22,516,000 cumulative.
RSS peak 1,692,553,216 bytes; sampled June footprint 8,825,353,119 bytes; final
retained Stage 1 16,228,129,038 bytes. All existing physical caps remain unchanged.

Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS, not full PASS; Stage 2 NOT_STARTED.
Three original archives are cached, 21 still required. Historical identity,
calendar completeness and production-target admission remain unresolved.
See `june_verification_extension.md` for causes of earlier budget failures,
measured operation costs and changes required before scaling. Next is the
source-once bridge/pilot proposal requiring separate approval, not the 21-month queue.
Old authorization, failure, counter and overshoot records below remain historical.

## Historical authorization — June verification extension, 2026-10-23

The owner granted 5,400 additional June-only verification seconds, no new CSV
rows, reservations or downloads, and unchanged physical limits. Original failed
debt remains intact. The old 11.5M comparison progress is not durable proof;
restart the full comparison with authenticated range checkpoints and reuse the
existing identity export. Evidence: `june_verification_extension.md` and its
frozen authorization. June is not yet accepted; Stage 1 IN_PROGRESS, Stage 0
CONDITIONAL_PASS and Stage 2 NOT_STARTED. No other month is authorized.

## Historical terminal result — June BLOCKED_RUNTIME, 2026-10-22

The 10-GiB checkpoint recovery used the complete remaining clock and stopped
before full output correspondence. Source/identity lineage and prospective
output descriptors passed; 11,500,000 occurrences were last observed compared,
but no complete phase proof, typed/cache result or accepted manifest exists.
This is a verification-runtime boundary, not evidence of a bad source archive.

Charged 3,062.2889724000124 new seconds; June cumulative 8,400.318240199937;
Stage 1 cumulative 19,187.597926199785. The 0.1299915-second sampling overshoot
is retained, not refunded. Zero new CSV rows/reservations/downloads. RSS peak
1,674,543,104 bytes; sampled June footprint 8,822,602,808 bytes, below the new
10-GiB cap. Retained Stage 1 after stop: 16,225,378,582 bytes. No live worker.

See `june_admission_closure.json` / `june_admission_execution.md` for exact
evidence and `next_june_admission_proposal.md` for the smallest next decision.
The 21-month execution plan is prepared but blocked on June admission and an
approved source-once pilot. Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS;
Stage 2 NOT_STARTED. Original grants, failed debt and accepted April/May remain
preserved. No processing allowance remains; do not automatically retry.

## Historical authorization — June admission continuation, 2026-10-22

The owner separately approved the prospective June-only 10-GiB working set and
the existing remaining 3,062.1589809000725-second clock, with zero new CSV rows,
reservations or downloads. `june_admission_authorization.json` preserves old
grants, all failed debt and original transformation lineage. New synthetic-tested
verification references existing outputs without copies, supports pinned phase
recovery, and fails closed on resource termination. Real admission is not yet
claimed. Stage 0 CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.
The remaining 21 months are planning-only; earlier unapproved-cap paragraphs
below preserve the previous checkpoints rather than current authority.

## Implementation-only update — source-once library, 2026-10-22

ADR-0010 and canonical C2/F/P2 now record the owner's approved Stage 1 storage
implementation scope. Code and synthetic fixtures cover bounded verification,
durable output descriptors, immutable monthly references/identity generations,
manifest-bound legacy/new readers, recovery and non-mutating cleanup proposals.
See `artifacts/v2/ingest/source_once_implementation.md` for exact validation.

This is not real-data admission: June remains BLOCKED_DISK, Stage 0 remains
CONDITIONAL_PASS, Stage 1 IN_PROGRESS and Stage 2 NOT_STARTED. No download,
authentic CSV processing, migration, cleanup, physical-limit change, dependency
change, PostgreSQL write or Git mutation occurred. Previous execution evidence
and every failed reservation remain unchanged.

## Historical terminal checkpoint — June BLOCKED_DISK, 2026-10-22

The June-only extension completed source authentication (19.918805s), independent
identity proof (493.694272s), full finalization (1,199.939312s) and output-file hash
calculation (5.522136s). Typed verification stopped at the configured June disk cap.
No final typed proof, preservation recheck, cache or accepted manifest exists.

New charge: 1,737.8410190999275 / 4,800 seconds; 3,062.1589809000725 remain unused.
June cumulative: 5,338.029267799924 seconds. Zero new CSV rows or reservations;
5,390,000 June / 22,516,000 cumulative remain charged. No source worker is active.

The 8-GiB monthly cap was exceeded during verifier spill: sampled peak
8,623,626,859 bytes, post-stop footprint 8,629,132,249. This is a documented
sampling overshoot, not compliant usage. Scratch retained 347,668,480 bytes;
total retained Stage 1 data 16,031,907,680 bytes. No file was deleted or cap raised.
Source/identity/finalization proof pins and original small receipt/code pins match.
Large post-run authentication was not reached; finalizer counts are not admission.

Current authoritative evidence: `june_finalization_closure.json` and
`june_finalization_execution.md`. Source-only April/May remain accepted; June
BLOCKED_DISK; Stage 0 CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.
The proposed June-only disk amendment and remaining-21-month budgets are not
execution authority. No downloads, dependencies, PostgreSQL, training or Git changes.

## Previous authorization — June checkpoint extension

Owner approved 4,800 additional June-only seconds, zero new CSV rows/downloads and
unchanged physical caps. Frozen receipt: `june_finalization_authorization.json`.
The prior 3,600.1882486999966-second charge and 5,390,000/22,516,000 June/cumulative
reservations remain preserved. The new derived-output namespace is
`data/v2/stage1/june_finalize_1`; original partial output and accepted April/May
remain unchanged. Stage 1 remains IN_PROGRESS and June is not accepted merely by
this approval. Stop at publication or the approved boundary; no other month or
Stage 2 is authorized. Historical stopped checkpoints follow below.

## Historical terminal checkpoint — May PASS; June BLOCKED_RUNTIME, 2026-10-22

May's verification-only extension succeeded within its 1,800-second cap, using
1,502.0266827000305 seconds and zero CSV rows. All-field comparison, typed
verification, preserved-file authentication, zero-reparse cache and atomic
publication passed. Its source-only accepted manifest remains
`9cdda66509fc0a768ff09b2873f30d857d5b6a0f00bee618577cd3c2aa31138e`.

June then consumed its existing 3,600-second allowance. Its resource-stop receipt
records 3,600.1882486999966 seconds, retained conservatively without capping or
refund. All six members and 5,384,468 rows reached verified EOF; 5,390,000
reservations remain charged. A source-cache checkpoint was durably pinned before
finalization. Cross-month output finalization did not complete; no June candidate,
accepted manifest, final output reconciliation or cache check exists.

There are no source workers. The stale June ACTIVE receipt/lock and partial files
are preserved. Use `may_verification_extension_closure.json` for the terminal
state, not the old inherited OOM error or unfinished timer's wall-clock age.
Current cumulative reservations: 22,516,000. Current retained Stage 1 disk:
11,526,329,634 bytes. No download, dependency, PostgreSQL, training or Git mutation.

Stage 0 remains CONDITIONAL_PASS; Stage 1 IN_PROGRESS with April/May source-only
snapshots accepted and June BLOCKED; Stage 2 NOT_STARTED. June's remaining work
requires a separately approved runtime amendment, with zero new CSV rows and
unchanged physical limits proposed. The 24-month inventory remains 3 cached raw
archives and 21 still required. Full Stage 1 PASS is not established.

## Previous checkpoint — May accepted; June started

May has passed comparison, typed verification, preserved-file authentication,
zero-reparse cache verification and atomic publication. Its accepted source-only
manifest is `9cdda66509fc0a768ff09b2873f30d857d5b6a0f00bee618577cd3c2aa31138e`.
The extension used approximately 1,502 seconds and zero CSV rows; cumulative May
charge in its accepted receipt is 7,910.020591199864 seconds. June then started in
session 73596 and subsequently stopped as recorded above. Historical BLOCKED
entries below remain preserved.

Owner-approved scope: 1,800 additional May verification-only seconds, zero May CSV
rows/downloads and no physical-limit increases, then June automatically only after
May acceptance under its existing limits. Separate authorization:
`artifacts/v2/ingest/may_verification_extension-001.json`. Prior May debt remains
6,408.011147199897 seconds; the new ceiling is 8,208.011147199897. Historical
closure/failure evidence is preserved. Stage 0 remains CONDITIONAL_PASS and
Stage 1 IN_PROGRESS; this approval itself is not May admission or June completion.

## Historical terminal checkpoint — May runtime BLOCKED; June NOT_STARTED, 2026-10-22

Source validation succeeded: all 4,694,878 May rows and five member EOF/hash/CRC
checks earned a durable new source proof. The corrected independent verifier
compared every field/outcome/endpoint across 8,555,249 April–May occurrences and
returned from typed manifest verification. It then reached the approved runtime
ceiling during post-verification preserved-file hashing. Session 53797 exited 1;
no worker or writer lock remains. No May candidate/accepted manifest or successful
cache receipt exists. June did not start. Do not report May admission or full PASS.

Reservations: 4,699,000 new, May cumulative 9,398,000, Stage 1 cumulative 17,126,000.
No additional CSV was parsed during checkpoint-only continuation. Full measured
May charge is 6,408.011147199897 seconds versus nominal 6,407.9408685999224; the
70 ms conservative closure excess includes startup/termination accounting and is
retained, not refunded. No further source work occurred after the runtime stop.

Measured peaks: process-tree RSS 1,466,744,832 bytes; May disk 4,535,975,681;
total retained disk 7,659,798,110. Minimum free disk 124,354,600,960 bytes. Physical
bounds did not stop this run; the blocker is the verification clock, not a newly
found source mismatch. All old failures, source proof, April acceptance and V1
remain preserved. Tests: 91 V2 and 113 prior regressions passed separately; the
known bare V2 missing-dotenv collection error remains, with no dependency change.

Stage 0 remains CONDITIONAL_PASS; Stage 1 IN_PROGRESS, April initial batch PASS,
May BLOCKED, June NOT_STARTED; Stage 2 not started. See may_comparison_closure.json,
may_comparison_execution.md and next_stage1_verification_only_proposal.md. The
next proposal requests zero new rows/downloads and a bounded verification-only
runtime amendment, not a new dataset or weaker gate. It is not approved here.

## Previous approval — fresh May comparison, then conditional June, 2026-10-22

The owner approved one fresh cached-May comparison with 4,699,000 new reservations
and 3,600 processing seconds. Old failed May debt remains charged; amended May
totals are 9,398,000 reservations and 6,407.9408685999224 seconds. May disk remains
6 GiB, June remains 6,500,000/3,600 seconds/8 GiB, RSS 2 GiB, free disk 10 GiB,
combined new disk 14 GiB and total retained disk 18 GiB. No source scan has started
at this implementation checkpoint; the older BLOCKED records below are historical.

Source-proof, counter, interruption, in-place reuse and June handoff safeguards
are implemented with focused fixtures. New proof will be earned from a fresh
all-field comparison, never backdated. Old receipts and April acceptance stay
immutable. Execution authority and subsequent terminal evidence are recorded in
artifacts/v2/ingest/may_comparison_authorization.json and may_comparison_execution.md.
No download, other month, training, PostgreSQL write, Git mutation or Stage 2.

## Historical execution — May BLOCKED; June NOT STARTED, 2026-10-21

The authorized command exited 1 after May's full parse and output construction:
the global logical-hash sort exhausted DuckDB's unchanged 1 GB spill cap. May
reserved 4,699,000 rows; cumulative April/May debt is 12,427,000. Parquet footers
show 4,694,878 retained May source rows, but no accepted May manifest or cache
proof exists. These are unaccepted output populations, not admitted evidence.
June did not start. April's accepted files and all failed receipts are unchanged.

The bounded-sort defect is fixed and tested synthetically. Recovery inspection
found no original receipt-pinned May source-cache checkpoint. Current cache hashes,
recipe identity and ZIP byte EOF cannot replace source-to-cache correspondence.
The unsafe verification-only alternative was rejected before execution; zero
additional CSV rows were parsed. Remaining May reservations are only 801,000,
insufficient for a full source comparison. No contract or resource gate changed.

Original combined charged time was 2,747.9408685999224 seconds. A separate closure
charges 60 seconds for post-failure metadata/preservation checks inside the same
May ceiling, leaving 792.0591314000776 seconds. Original receipts are not rewritten.
Failed-attempt RSS/disk peaks were not durably recorded; present footprint is not
a substitute. See `artifacts/v2/ingest/may_june_closure.json` and execution report.

Fresh tests: 10 focused, 83 V2 and 113 prior regressions passed across compatible
environments. Current Stage 0 remains CONDITIONAL_PASS; Stage 1 remains IN_PROGRESS,
April initial batch PASS, May BLOCKED, full Stage 1 not PASS. Stage 2 is not started.
The next proposal requires an explicit processing-budget amendment for one fresh
May comparison, then June only after admission. No further month is authorized.

## Previous authorization — May and June pre-launch checkpoint

The owner approved the exact May-only budget, then expanded scope to cached June
after successful May admission without intermediate confirmation. No source rows
have been parsed for either month and no active monthly accounting was created.
Both fresh ZIP hashes and central-directory metadata match the prior local audit.
The combined proposal is `artifacts/v2/ingest/may_june_budget_proposal.json`:
5,500,000 May plus 6,500,000 June reservations; 7,200 new processing seconds;
6 GiB May plus 8 GiB June new disk and 18 GiB total retained Stage 1 disk.
The owner's subsequent instruction authorizes execution within this recorded
combined scope/budget and automatic task-related fixes without routine approval.
No confirmation is required between successful months. Execution pins and closed
April links are in `artifacts/v2/ingest/may_june_authorization.json`. April's existing counters/snapshot remain closed;
provider checksum, remote-byte identity and independent member-list evidence
remain NOT_VERIFIED. Synthetic incremental fixtures and compatible regressions
passed before launch; source execution must still produce its own terminal evidence.

## Last accepted checkpoint — April fresh-source initial batch PASS, 2026-10-21

The separately authorized fresh stream completed successfully (session 53618,
exit 0). All four original cached April CSV members reached SHA-256/CRC/byte-
verified EOF. Every fresh canonical field and provenance value matched retained
staging; independently derived duplicate outcomes and all output values reconciled.
There are 3,860,371 canonical rides, no duplicate/missing ride IDs or quarantined
rows, and 7,720,742 directional quality records. Missing station assignments remain
in the ledger: 1,939 departures and 10,498 arrivals. Other nonempty IDs remain
HISTORICAL_VALIDITY_UNVERIFIED, not historically validated production endpoints.

The private candidate passed the zero-reparse cache check before publication.
The accepted manifest is anchored by COMPLETE accounting under
`data/v2/stage1/april_fresh_verify_1/`; aggregate proof is in
`artifacts/v2/ingest/fresh_verification_result.json`. This fresh source proof
resolves the current April provenance/admission blocker without retrospectively
accepting the stopped recovery or using its unpinned reference ledger.

New reservations: 3,864,000; cumulative Stage 1 reservations: 7,728,000/7,728,000.
No refunds or counter resets occurred. Old failed/interrupted receipts and closure
are byte-identical. Cumulative clock: 2,877.2418560999213/3,600 seconds. This attempt
took 863.5460578999482 seconds including two seconds of startup headroom; peak RSS
1,951,174,656 bytes and aggregate Stage 1 disk 3,123,204,864 bytes stayed within
unchanged limits. Minimum free disk was 129,840,607,232 bytes.

Decision: **STAGE 1 IN_PROGRESS — INITIAL BATCH PASS**. Stage 0 remains the accepted
CONDITIONAL_PASS, not full PASS; full Stage 1 is not complete. Historical station
identity, contributing-source/calendar completeness and positive production-target
baseline remain later admission conditions. Three of 24 source months are cached;
21 still require acquisition under separate authorization. This check downloaded
nothing, processed no other month, and started no next stage. Stop here; remaining
runtime is not authorization for another operation. No Git mutation occurred.

## Previous checkpoint — recovery BLOCKED and stopped, 2026-10-21

The single owner-approved April recovery was stopped fail-closed after static
review identified an unproven acceptance-time hash for the full Stage 0 reference
ledger. Existing ledger hashes belong to older, different partial/failed folders;
the full source report pins aggregates/path but not that ledger's original bytes.
Hashing the file now cannot establish its historical identity. No dataset corruption
is alleged. Stage 0's accepted CONDITIONAL_PASS is not retrospectively rewritten.

Session 92349 is terminal (exit 1); no source worker remains. The last printed
retained-transformation checkpoint was 3,800,000 rows. No accepted manifest,
publication or cache hit exists. Both the original FAILED_NO_RETRY receipt and
the interrupted ACTIVE_VERIFICATION_NO_RETRY recovery receipt remain unchanged.
`artifacts/v2/ingest/recovery_closure.json` records terminal liveness and a
conservative 633-second recovery charge: 2,013.6988183999201 cumulative seconds
against 3,600. CSV reservations remain 3,864,000/5,000,000; no CSV rows were decoded.
The one recovery attempt is consumed. Do not resume or retry it.

Two software gaps found in review were reproduced RED and fixed synthetically:
abrupt termination cannot leave COMPLETE/published artifacts before cache checking,
and replay flags must be exactly FALSE rather than NULL. Recovery now also refuses
a missing acceptance-time reference hash. The corrected code is NOT the executed
version; the latter is backed up and pinned by recovery_authorization.json.
Final focused tests: 63 passed in 34.54s. Bare V2 full-suite collection still fails
for the unchanged missing dotenv dependency; no dependency change was made.

Exactly 24 source months remain tracked: three full ZIPs cached, 21 not cached;
zero new downloads. Full Stage 1 remains incomplete/BLOCKED, Stage 2 not started.
The next proposal is to locate authoritative historical reference provenance or
separately authorize fresh bounded raw-source proof with adequate row/runtime
budget. A full reparse cannot fit the current remaining initial row allowance.
No such operation, other month, download or Git action is authorized here.

## Previous checkpoint — Stage 1 initial batch BLOCKED, 2026-10-21

The authorized cached-April ingestion exited 1 in final provenance verification:
an archive-wide DuckDB join exhausted its internal 1 GB spill limit. Accounting
is FAILED_NO_RETRY, with 3,864,000 reserved rows and 1,320.6988183999201 charged
seconds. No accepted manifest or successful cache-hit receipt exists. Preserve
the failed candidate and accounting; do not rerun ingestion automatically.
`artifacts/v2/ingest/execution.md` records the failure and synthetic-only fix.

The verifier now checks exact provenance in bounded ordinal ranges. A constrained
synthetic OOM regression and structured CLI error test pass. The corrected code
has NOT verified the retained authentic candidate. Fresh split regressions:
51 Stage 1 tests, 113 prior tests in the V1 environment, and 160 V2-environment
tests excluding four V1 loader tests; 164 distinct cases overall. Neither bare
single-environment full-suite collection passed. No dependency was changed.

The subsequent owner-requested local cache audit verified original April, May
and June ZIP hashes, internal integrity and 13-column schema compatibility.
`artifacts/v2/ingest/source_inventory.json` tracks exactly 24 unique months,
October 2024–September 2026: three full local caches and 21 full archives still
required. November/March partial samples are not complete cached months.
Reuse the pinned originals rather than downloading them again. May/June logical
row quality, official byte identity and calendar-window completeness remain
NOT_VERIFIED. No additional trip rows were parsed during this byte/header audit.

Stage 0 remains CONDITIONAL_PASS, not full PASS. Stage 1 remains incomplete and
blocked at initial-batch admission. No Stage 2, further ingestion, download,
dependency change, PostgreSQL write, Git mutation or release is authorized.
Branch/HEAD remain stage/0-admission/f8b86c7. The smallest next proposal is a
separately authorized verification-only recovery using the preserved April
candidate, with no source-row reparse and no reset of cumulative limits.

## Accepted Stage 0 checkpoint — CONDITIONAL_PASS, 2026-10-21

The memory-recovery scan completed all four cached-April members: **3,860,371
unique rides**, zero exact/conflicting duplicates, missing ride IDs or malformed
rows. Source SHA/CRC/bytes/EOF and private row/quality-ledger counts reconcile.
All seven April 15–21 daily 04:00Z origins have both directions and all 24 leads:
**336 eligible snapshot prediction/label pairs**, no rejected origins. Independent
UTC-week arithmetic and 336 non-vacuous future-label mutations passed. All 672
production counts remain NULL: this is SOURCE_SNAPSHOT_ONLY, not verified
KNOWN_ID_RECORDED_ENDPOINTS_V1 production activity or operational accuracy.

**Decision: CONDITIONAL_PASS under the existing ADR-0008 route, not full PASS.**
Historical station validity, contributing-source/calendar coverage and a positive
production-target baseline remain conditions before affected Stage 3/4 admission.
Other all-history integrity/cohort, full backfill engine/resource, Linux execution
and public-release gates remain at their approved later stages. No source-time
provider confirmation, historical stock, unmet demand or real ROI is claimed.

Post-source tests: **100 focused passed in 8.43s; 113 full-suite in 10.53s**.
Reservations are **7,931,001 / 8,000,000**, including 3,629 unused final-scan
reservations that remain charged. Source clock plus a two-second independent
verification charge is **2,354.014568 / 3,600 seconds**. Latest worker runtime
959.477s, peak RSS 75,059,200 bytes and cumulative source-output disk bound
875,727,190 bytes; minimum available RAM 14,158,327,808 bytes. Source report and
private trajectory/grid hashes are recorded in admission_final_validation.json.

Stage 0's conditional admission proof is complete; full production admission is
not. Stage 1 is technically conditionally ready for a separate owner-authorized
scope, but **has not started and is not authorized**. No model training, new
download, PostgreSQL/dependency/security change, Git mutation or public release.
Branch stage/0-admission, HEAD f8b86c7; all work remains unstaged/uncommitted.

## Historical memory-recovery authorization and preflight

The owner closed WinZip and requested "resume the goal then" after the explicit
request for one additional bounded cached-April scan. ADR-0009 records this narrow
new authority. Fresh available RAM is 13.357 GiB; WinZip is absent and not required
by the Python probe. One new snapshot_memory_recovery attempt is authorized,
without changing the 8,000,000-row/3,600-second ceilings or refunding prior debt.
Current debt remains 4,067,001 reservations/1,392.5372144 accounted seconds.
Focused tests passed 100 cases in 8.44 seconds; full regression is being checked.
No source success or Stage 0 admission is inferred. Stage 1 remains unauthorized.

## Historical final-check closure — superseded execution authority

The following checkpoint preserves the earlier two-attempt closure; the new
owner authorization above does not erase failed evidence or scientific gates.

Stage 0 remains **BLOCKED**, not provisionally promoted by this instruction.
ADR-0009 authorizes the final cached-April check with cumulative ceilings of
8,000,000 reserved rows and 3,600 processing seconds, including 1,906,001 rows
and 529.0489 seconds already charged. It records acceptance of the four exact
architectural directions; benchmarks, rights and deployment are not thereby passed.
The general 500,000-row limit is unchanged. All prior failed reports are retained.

Two preflight regressions first failed, then passed. Current suites pass 99
focused and 112 full tests, including separately named final-retry accounting.
The runner now completes resource preflight before activating an attempt; its
fixture isolates pytest memory without weakening the actual 128 MiB RSS cap or
64 MiB available-RAM stop guard. Current execution evidence is
`../artifacts/v2/stage0/admission_final_execution.md` and its validation JSON.
The first final-check attempt verified two members, then stopped on available
RAM 41,586,688 bytes (below the 64 MiB reserve); worker peak RSS 73,039,872 bytes.
The private interrupted ledger/journal and resource-stop evidence are retained.
Exact parsed rows were not persisted at termination and are not invented.
After the owner replied "check now", RAM preflight passed at 1,262,444,544 bytes.
The second and last source attempt then stopped after 28.339246 seconds when
available RAM fell to 16,031,744 bytes. Worker peak RSS was 58,896,384 bytes.
Both process sessions (54311, 57236) are terminal and both receipts are closed.
All seven origins remain excluded: per direction/origin, 24 historical and 24
target cells are incomplete; all 672 diagnostic and production grid counts stay
NULL. There are zero eligible pairs out of 336 potential lead/direction pairs.

Cumulative reservations are **4,067,001 / 8,000,000**, including 2,161,000 newly
charged reservations across these two attempts. Exact parsed counts/endpoint
reconciliation did not survive interruption and are NOT_VERIFIED. Accounted
processing is **1,392.537214 / 3,600 seconds**, including conservative shutdown
and derived-reconciliation charges. Remaining budget is not permission: both
ADR-0009 attempts are used, and no third attempt is authorized. Stabilize host
memory and obtain a separately scoped retry before further source processing.
No user process was stopped, security setting changed or memory guard weakened.

Full PASS still requires historical identity, calendar/source coverage and a
positive production-target baseline. ADR-0008 permits only CONDITIONAL_PASS from
a complete positive source-snapshot diagnostic after other applicable gates pass.
Stage 1, training, downloads, PostgreSQL writes and Git mutations remain outside
scope. Branch `stage/0-admission`, HEAD `f8b86c7`; changes stay unstaged/uncommitted.

## Historical writer-fix checkpoint — superseded by ADR-0009

The following records preserve the earlier authorization, limits and validation;
they are not the current execution authority or evidence of the final check.

Current stage: Phase 4 Stage 0 only, on `stage/0-admission`.

Base V1 commit: `89fa8ff7f5b5b2fe4e03be536cbbb890596a9772`.

Owner approved ADR-0005–0008 and two separately bounded source attempts, both closed. The latest instruction delegates routine implementation decisions and executes the synthetic-only writer-fix prompt without repeated pauses. It does not authorize real-source parsing, changed limits or Stage 1. Production target/time policies remain `KNOWN_ID_RECORDED_ENDPOINTS_V1` and `NY_WALL_PROVISIONAL_V1` / `OWNER_APPROVED_PROVISIONAL`, provider_timezone_verified=false.

Stage 0 decision: **BLOCKED**. Budget-writer correction is now PASS_SYNTHETIC_ONLY: 94 focused and 107 full-suite tests passed. No new real-source rows were read. The last source attempt still parsed 1,226,093 rows and verified one of four members before Windows denied authoritative-budget replacement. No complete snapshot or positive baseline exists. Current fix evidence: `../artifacts/v2/stage0/budget_writer_fix_validation.json` and `budget_writer_fix_review.md`; immutable source evidence remains `snapshot_retry_verification.json`.

The writer now preserves an exclusive pending candidate, flushes/fsyncs it and retries only the same Windows-denied replacement with bounded two-second backoff. Expected-state checking prevents cooperating stale writers rolling debt back; existing pending evidence is never overwritten. Failed reservations do not enable decoding. Real Windows held-reader tests cover 0.05/0.15/0.35-second releases. Persistent denial, uncertain commit, disk-full, malformed state and zero-batch tests pass. Independent review exposed a watchdog/report-I/O stall; a bounded emergency-writer join now makes exit independent of report completion. The exact external cause of the original real denial remains unknown; no security/permission setting changed.

Production identity guards in `scripts/stage0_followup.py` remain unchanged. `scripts/stage0_snapshot.py` uses streaming ZIP reads and private disk-backed SQLite deduplication/quality records, not invented station-validity evidence. Production counts stay NULL/ineligible; raw-ID snapshot grouping does not establish historical identity, service state, complete calendar coverage or replay eligibility. Timestamp quarantine, independent directional accounting, leakage safeguards and conservation-safe replay restrictions remain unchanged. Unknown endpoints never become external flows.

Historical strict-policy evidence: the cached-April precheck rejected all seven April 15-21 origins at 04:00Z for station `5276.04`; its 100,000 rows contained 46 missing start-station fields and 17 missing end-station fields, tainting 30 historical cells and seven target cells under the former target. Those observations remain evidence of unassigned activity, not a new-target rejection verdict or proof of source completeness. No archive scan or prediction followed. Historical artifacts remain unchanged: `../artifacts/v2/stage0/april_precheck_report.md` and `april_precheck.json`.

Preserved historical evidence: the earlier November UTC spike converted 9,976 endpoint fields and quarantined 24 ambiguous fields without assigned folds, then reconciled 13,440 partial-source buckets. Provider confirmation remains a follow-up, not the admission blocker. That successful bounded safety evidence is retained; it never established a positive eligible real-source forecast.

No routine writer-fix approval is outstanding: the scoped correction and tests are completed. Current cumulative reservations remain 1,906,001, leaving 3,093,999 under the closed 5,000,000 ceiling; the general limit remains 500,000. Prior processing time is 529.0489 seconds, leaving 1,270.95 in the shared 30-minute envelope. Existing size/rate evidence does not establish another full restart is budget-feasible. `budget_writer_fix_review.md` proposes one fresh cached-April experiment with a cumulative 6,000,000-row/40-minute amendment, not applied or authorized. Do not parse source, reset debt, infer resumability or alter limits under the current prompt.

Full PASS still requires historical validity, contributing-source coverage and a positive complete-window production baseline. A future positive snapshot diagnostic can support only CONDITIONAL_PASS after all other applicable requirements/owner decisions, including unresolved ADR-0001..0004 choices, are satisfied. Resolve production conditions before affected Stage 3 forecasting/evaluation artifacts or Stage 4 modeling. No synthetic success, partial scan or old strict-policy result establishes those conditions.

Preservation: V1 source, SQL, original tests, requirements, CI, metrics/history and all prior source artifacts remain unchanged. Latest synthetic-only checks passed 94 focused tests in `.venv-v2` and 107 full-suite tests in `.venv`; 16 new parameterized cases cover the writer and emergency-stop boundaries. Earlier 78/91 source-run checks and 77/90 original checks remain historical, not relabelled. Current executable hashes differ after this post-source fix; no claim that the new code completed a real scan is made.

Final retry resources: 458.43 seconds, peak RSS 75,612,160 bytes including processing children, new scratch/output peak 143,279,757 bytes and minimum free disk 135,786,799,104 bytes. Including the first failed run, observed processing time is 529.05 seconds and the conservative cumulative disk bound is 177,235,458 bytes. No resource ceiling was breached. The interrupted 1,226,093-row prefix has no observed duplicate/conflict/malformed/missing-ride-ID rows, 536 unassigned departures and 589 unassigned arrivals. These are prefix counts, not monthly rates or completeness proof. Ignored private output: `data/v2/stage0/snapshot_retry-20261020T154203/`; prior failed output is retained.

Twenty provisional station candidates were found from a November training-period sample only; the cohort is not frozen and full-history suitability is not established. Exhaustive source integrity and full-window resource/coverage proof remain before modeling/backfill; hosting/tile approval remains before Stage 7 release. Linux wheels resolve, but WSL is not installed and Docker is unavailable, so Linux execution remains NOT_VERIFIED before portable-runtime/CI claims. These later gates were not promoted to PASS by sample success.

Follow-up work starts at local commit `f8b86c7`. Owner's latest direction is to leave changes uncommitted. No Stage 1, commit, push, merge, infrastructure installation or remote CI trigger occurred during this follow-up.

Bounded official metadata review in `final_metadata_review.md` still does not establish station 5276.04 historical validity or archive assignment/cross-month coverage. Required ADR-0001–0004 acceptance remains unverified; execution approval does not accept proposed decisions. Full PASS is not supported, and ADR-0008 conditional admission also lacks a complete positive snapshot. Earlier `revision_review.md` and `snapshot_validation.json` retain their original scope. Stage 0 stays BLOCKED, planning is not finally locked, and Stage 1 remains unauthorized.

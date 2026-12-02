# Phase D.3 — Authentic Development Evaluation of Ordered Rebalancing V2

Execution status — 2026-11-27: this package was activated once and completed. See [phase_d3_report.md](phase_d3_report.md), the immutable accepted evaluation and the linked original-worker/final-handoff closures. All three V2 plans selected no movement; no new primary replay was necessary and service improvement was not demonstrated. The authorization wording below is historical, not reusable execution authority.

Approved. Proceed with the bounded D.3 July development evaluation using the exact methodology and numerical grant proposed in:

`artifacts/v2/stage7/phase_d2_report.md`

Follow the scientific and execution boundaries in:

`artifacts/v2/stage7/phase_d_kickoff.md`

Use Goal mode.

## 1. Objective

Determine whether `ZONE_ORDERED_HOURLY_V2` addresses the service failures identified in Phase C and the temporal mechanisms verified during D.1b.

Evaluate the revised policy against existing NO_MOVE, legacy HEURISTIC and protected V1 results.

Do not assume that synthetic correctness establishes authentic service improvement.

Do not force a positive result.

## 2. Frozen experimental scope

Use exactly the following existing network and configurations:

- Lower Manhattan 35-ID component.
- 408 directed transfer arcs.
- Graph hash: `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`
- Origin: `2026-07-15T04:00:00Z`.
- Horizon: 24 hours.
- Synthetic station capacity: 20.
- Initial stocks: 6, 10 and 14.
- Shared maximum movement budget: 10 bikes.
- Existing validated forecast projection.
- Existing recorded linked-trip population and evaluation rules.

The July window has already informed V2 development. Treat all results as development evidence, not independent effectiveness validation.

Do not change the configurations or select favorable cases after examining outcomes.

## 3. Preserve the approved V2 formulation

Use the frozen `ZONE_ORDERED_HOURLY_V2` implementation and `EXACT_ANALYTIC_REFERENCE_V2` reference contract.

Preserve:

- Deterministic departures-first and arrivals-first service recurrences.
- Existing forecast rounding.
- Complete permitted inventory-state tables.
- Separate shortage and overflow protection under both orders.
- Exact analytical NO_MOVE references.
- Existing physical transfer constraints.
- Independent reconstruction and validation.
- Objective weights 10,001 for combined service failures and 1 for movement-meter cost.
- Positive movement costs.
- Strict primary-score improvement requirement for nonzero FEASIBLE incumbents.

Do not tune the recurrence, ordering assumptions, objective, constraints or parameters during D.3.

## 4. Reuse accepted comparator evidence

Authenticate the accepted Phase C manifest:

`accb45af1b0bf23cf82ded7030a57c66d6532ed957444690f44e0bafb5e9e34e`

Reuse all nine existing NO_MOVE, HEURISTIC and V1 evaluations where compatibility is proved.

Verify:

- Source and identity lineage.
- Complete station population.
- Offered-trip and event-population hashes.
- Event ordering.
- Initial inventory and capacity.
- Planning origin and evaluation window.
- Graph and permitted transfers.
- Simulator and boundary semantics.
- Dependent-return suppression rules.
- Independent verification evidence.

Different policy hashes are expected. Establish compatibility through explicit evaluation contracts rather than requiring different policies to share an identical policy hash.

Old comparator policies receive zero new solves and zero new primary replays.

Stop if required comparator reuse cannot be established within the grant.

## 5. Resolve classification provenance safely

The retained `classified_candidates.json` is not directly pinned by the accepted Phase C manifest.

First establish a previously authenticated descriptor or derivation chain.

Do not treat a newly calculated hash as proof of historical provenance.

If no admissible historical proof exists, regenerate only the necessary classification from the authenticated 19,492-record candidate projection and pinned identity-generation chain.

Perform this conditional operation only after all three V2 plans have been frozen.

Do not rescan the original trip collection or reopen original forecast Parquet partitions.

Reuse existing authentication anchors only where the accepted proof contracts permit it.

Record whether classification was reused or regenerated and verify that the resulting admitted population matches Phase C exactly.

Stop for unexplained population differences.

## 6. Exact numerical authorization

Approve all numerical ceilings in the D.3 proposal of `phase_d2_report.md` for one fresh linked execution namespace.

This includes:

- 1,800 seconds continuous elapsed time.
- One processing worker and one solver worker.
- Three authentic V2 solves, at most five seconds each.
- 15,000 reserved native milliseconds.
- Three new primary replays.
- 65,124 primary event outcomes.
- 400,000 independent ledger-verification event visits.
- Twelve admissions and 233,904 cumulative admission-input records.
- Maximum 20,000 input records per admission.
- 19,492 candidate source rows, read at most once.
- 10,080 forecast-cell reservations.
- 20 million derived-work reservations.
- 256 MiB candidate, forecast and retained-result payload envelope.
- 20 GiB authentication/proof envelope.
- 64 MiB metadata envelope.
- All conditional identity-query and descriptor-read ceilings specified in the report.
- 2 GiB aggregate RSS.
- 256 MiB additional disk.
- Existing free-disk and available-RAM reserves.

No unused Phase B, Phase C, D.1 or D.2 authority carries forward.

The clock begins before controller integration and includes preflight, checks, authentication, processing, verification, publication and handoff.

Do not start a second clock when authentic execution begins.

## 7. Controller preflight

Before authentic processing, complete controller and result-schema integration.

Use zero-native-solve stubbed checks to demonstrate enforceable accounting.

Verify:

- Exact frozen configuration and implementation pins.
- All three native solve paths.
- Analytical reference and ordered-table computation charges.
- Direct and indirect admission reservations.
- Primary replay and independent verification accounting.
- Comparator and cached-result read multiplicities.
- Conditional identity descriptor charges.
- Authentication and payload-read reservations.
- Memory and disk headroom.
- Checkpoint, publication and failure handling.

Account for every table-building and independent verification pass.

Confirm that repeated retained-result reads fit the existing 256 MiB payload envelope.

No additional native synthetic solves are authorized.

If any required work cannot fit, stop before the affected operation and report the smallest necessary amendment.

## 8. Planning and evaluation firewall

Authenticate the retained planning-only forecast projection.

Generate the exact analytical references and permitted inventory tables for all three configurations.

Solve and independently validate all three V2 plans.

Persist and freeze the complete planning collection before accessing evaluation-only event payloads, identity classifications or realized outcomes.

The policy generator must not receive Phase C realized outcomes, event traces or retrospective station classifications.

D.1b findings informed the methodological design, but they must not become runtime planning inputs.

Do not replace any frozen plan after replay.

## 9. Evaluate V2

Execute only the three predeclared V2 evaluations.

Use identical pre-transfer inventories and matched offered-event populations for each corresponding comparison.

Apply the unchanged event-driven linked-trip simulator and independent ledger validator.

Preserve exact native statuses, objectives, bounds and independently reconstructed integer arithmetic.

A forecast-selected zero-transfer plan is a legitimate result. If its existing NO_MOVE evaluation is reused, prove full compatibility and account for the verification work; do not perform an unnecessary duplicate replay.

Zero transfers or identical realized outcomes do not establish service improvement.

## 10. Analyze whether V2 addresses the diagnosed failures

For every configuration, compare V2 against NO_MOVE, HEURISTIC and V1.

Specifically examine:

- Donor `5763.03`.
- Receiver `5805.07`.
- Unmoved station `6072.06`.
- Other stations with direct or indirect adverse outcomes.

Report whether V2 avoids the previously observed donor depletion and receiver saturation.

Report whether linked-trip effects still cause failures elsewhere.

Do not judge success only by these selected stations. Evaluate all 35 participating nodes.

Also report:

- Number of permitted inventory states per station.
- Stations restricted to their initial stock.
- Permitted donor and receiver inventory ranges.
- Actual movement concentration.
- Whether useful transfers remain possible.
- Whether the two-order constraints cause zero or very limited movement.

Use the results to assess conservatism without relaxing the policy during the experiment.

## 11. Required numerical comparison

Provide a consolidated twelve-policy comparison across the three stock configurations.

For every policy and case, report:

- Bikes transferred.
- Movement-meter cost.
- Initial and post-transfer inventory.
- Applicable forecast-surrogate scores.
- DF and AF shortage/overflow scores for V2.
- Successful and unsuccessful pickups.
- Offered pickup denominator.
- Successful returns.
- Offered and attempted return denominators.
- Full-dock returns.
- Suppressed dependent returns.
- Absolute failure-count differences.
- Relative failure reductions.
- Success-rate percentage-point changes.
- Improved, unchanged and worsened station counts.

Use N/A for undefined rates and unsupported cross-version surrogate comparisons.

Do not directly compare V1's single surrogate objective with V2's two-order objective as if they measure the same quantity.

Compare actual service outcomes using matched populations and denominators.

## 12. Retrospective acceptance

Preserve the existing complete-network criterion:

- No participating station has more unsuccessful pickups than NO_MOVE.
- No participating station has more full-dock returns than NO_MOVE.
- At least one participating station strictly improves on at least one outcome.

Report improvement magnitude even when the strict criterion passes.

Do not hide harmed stations through aggregate improvements.

Zero movement is not demonstrated improvement.

A valid rejected transfer is a legitimate research finding. Retain it and continue the remaining valid predeclared cases within the grant.

For rejected moves, use:

“This tested move fails the no-worsening criterion.”

Stop for integrity failures, invalid plans, inconsistent populations, incompatible contracts or exhausted authority.

No automatic retries or replacement solves.

## 13. Acceptance and publication

Persist complete independent verification evidence before atomic result publication.

Verify the normal result reader and cached-result path.

Cache verification must execute zero additional native solves, primary replays or original-source parsing.

Charge all independent and cached verification within the existing limits.

Preserve the accepted Phase C results, D.2 evidence and all failure/accounting receipts.

Planning acceptance must remain distinct from authentic evaluation acceptance and demonstrated service improvement.

## 14. Deliverables

Return one consolidated D.3 report containing:

1. Comparator compatibility and provenance evidence.
2. Exact V2 plans and permitted inventory-state analysis.
3. Twelve-policy numerical comparison.
4. Complete per-station service outcomes.
5. Comparison against the diagnosed Phase C failures.
6. Retrospective acceptance results.
7. Independent verification and normal-reader evidence.
8. Exact measured resource consumption and closure accounting.
9. Remaining scientific and operational limitations.
10. Recommendation for the next project decision.

If V2 demonstrates meaningful improvement, prepare a separate proposal for evaluation on distinct windows not used in rebalancing development.

Predeclare the exposure history, window-selection rules and expansion criteria before accessing their outcomes.

If V2 produces no improvement or only zero moves, preserve that conclusion and assess whether another methodological change is justified. Do not automatically propose endless optimization revisions.

Update PROJECT_STATUS and HANDOFF.

## 15. Execution boundary

Stop after this July development evaluation.

Do not expand forecasting coverage, retrain models, change movement budgets, alter the policy, run new evaluation windows, expand geographically, modify frontend pages, install dependencies, clean up evidence, mutate Git or deploy.

No claim of independent effectiveness validation follows from this experiment.

Page 3 implementation and broader validation remain separately authorized decisions.
## 16. Accepted audit clarifications

The owner's subsequent “go with it” activates this package with these clarifications. Bind the V2 accounting callback before all production/independent ordered work and prove its charging with zero-native stubs. Durable bounded prepaid work blocks are permitted only when every inner operation debits the block, exhaustion fails closed and unused reservations are never refunded.

UNKNOWN/no incumbent is unresolved and stops before evaluation payload access. Retain nonqualifying FEASIBLE incumbents without replay, replacement or automatic NO_MOVE substitution. Only independently validated qualifying plans enter the frozen collection.

Preflight must persist file sizes and read multiplicities, including comparator verification, hidden V2 publisher/reader reads and final accepted-reader work, plus retained/new/scratch coexistence. Prove fit within the unchanged 256-MiB payload and additional-disk ceilings before authentic work. An allocation is a ceiling, not a sufficiency claim.

Results describe simulated service outcomes from recorded linked trips under synthetic inventories and capacities. They do not establish actual attempted demand, historical availability or operational benefit. July remains development evidence.

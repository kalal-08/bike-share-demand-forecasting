# Proposed Stage 0 timestamp contract amendment

Historical proposal: accepted by the owner on 2026-10-20 through ADR-0006. The accepted policy basis is `OWNER_APPROVED_PROVISIONAL`; provider verification remains false. This document retains the evidence and proposal rationale; the canonical plan and ADR-0006 now govern acceptance. The latest verdict is in stage0_verdict.json. Stage 1 is not authorized.

## Evidence examined

The existing authentic samples are November 2025 and March 2026, not March 2025. Each early-member sample has 5,000 trips and 10,000 naive endpoint fields. They are biased partial member samples, not complete monthly/day/station coverage. Re-read budget: 10,000 additional rows, no additional source archive downloads. Exact counts, sample hashes and illustrative timestamp text are in timestamp_comparison_evidence.json; original range provenance is in dst_range_probe.json.

- November 2: 371 sampled trips touch the day; 24 endpoint fields lie in naive 01:xx (11 starts, 13 ends). Two records have negative naive elapsed durations, both entirely in that repeated-clock window: -3039.198 and -624.638 seconds. Under a hypothetical first-fold departure/second-fold arrival, those differences become positive. This is explanatory evidence, not permission to assign either fold.
- March 8: 457 sampled trips touch the day. Starts/ends at naive 01:xx and 03:xx are present; no naive 02:xx occurs in this sample. Other low-activity sample hours are also absent, so this alone does not prove either timezone or complete-day absence.
- Under UTC interpretation, there is no clock rollback in the two November records; negative durations remain invalid and require a data-error explanation. The March missing 02:xx would be a gap in an ordinary UTC hour, not the New York 02:00 spring skip. UTC is not logically disproven because data errors and sampling gaps remain possible.
- Under America/New_York wall-time interpretation, the November sign reversals and March pattern are consistent with DST. This is stronger support for a provisional local-time policy, not provider verification of all modern files.

The official field list https://citibikenyc.com/system-data does not establish the timezone/fold convention. An independent 2020 analysis of historical exports reports the same EDT/EST ambiguity and negative apparent durations: https://rstudio-pubs-static.s3.amazonaws.com/616391_8986df01612049b4b7e669bf3c9e5d95.html . That is supporting historical evidence, not authority over 2025/2026 archives. A separate 2024-data project parses the raw strings as UTC without a provider statement: https://chenchen-7.github.io/p8105_final_project/Data_webpage.html . Third-party choices are therefore not treated as proof or as a majority vote.

## Exact proposed ADR decision

For the admitted modern Citi Bike source window, allow `NY_WALL_PROVISIONAL_V1`: treat offset-free started_at/ended_at strings as America/New_York wall time under an owner-approved, evidence-backed analysis assumption. Preserve original strings, source hashes and source_time_policy_version. Set provider_timezone_verified=false and policy_basis=OWNER_APPROVED_PROVISIONAL in derived lineage. Do not describe the convention as confirmed by Citi Bike.

Convert only unambiguous valid local timestamps to UTC. Quarantine every indistinguishable fall-back 01:xx endpoint as AMBIGUOUS_LOCAL_DST. Record both candidate UTC instants for audit only; do not choose a fold using row order, a convenient positive duration, neighboring future data or ride identifiers. Flag both candidate station/direction UTC hours PARTIAL_SOURCE with count=NULL; unresolved station identity follows the existing cohort-wide directional uncertainty rule. Retain an independently valid opposite-side forecasting event only under the existing directional accounting rule; exclude unresolved trips from conservation replay. Reject feature histories touching partial buckets and exclude partial target labels from evaluation while reporting excluded counts/denominators.

Build physical hourly keys in UTC. A complete New York spring-forward day has 23 physical hours: never synthesize local 02:00 or flag its normal absence as missing source. A complete fall-back day has 25 physical hours with distinct offset-bearing 01:00 instances. An actual record carrying a nonexistent spring local timestamp is a quarantine/data-quality issue, not an instruction to shift it forward. Apply source-partition uncertainty where the affected instant cannot be bounded. Complete-source zeros still require the existing source completeness gate.

Validate elapsed trip durations only after timestamp classification/conversion. A negative naive wall-clock difference around fall-back is not automatically an invalid trip and is not automatically repaired. All ambiguity exclusions must remain visible in coverage reports.

If later authoritative evidence contradicts the provisional policy, supersede its version and invalidate/rederive affected V2 canonical, feature, model and public artifacts through lineage. Preserve V1 and previous immutable evidence.

## Exact proposed admission-gate replacement

Replace the Stage 0 requirement for provider-confirmed timezone semantics with: "Stage 0 may accept either provider-verified semantics or an explicitly owner-approved, evidence-backed provisional timezone contract. Provider verification status must remain accurate. Before admission, the chosen policy must pass 23/25-hour UTC-grid, ambiguity-quarantine, missingness/eligibility and bounded real-source UTC data-path checks. Unresolved ambiguity is quarantined and its coverage impact reported; it is never silently resolved. Source integrity, forecasting leakage and later-stage requirements are unchanged."

This replaces a hard provider-confirmation dependency with a transparent, reversible modeling assumption. It does not turn partial samples into complete-source evidence, assert provider semantics, waive the UTC data-path check, declare PASS or authorize Stage 1.

## Approval recommendation and residual risk

Recommend owner approval for provisional analytical use, with the explicit disclosure above. If the real source is UTC, the provisional policy would systematically move timestamps by four/five hours and affect calendar features and cutoff eligibility. Sample evidence cannot exclude that possibility. The observed 24 ambiguous fields are 0.24% of sampled November endpoint fields, not an estimate of full-window exclusion rate. Quantify actual coverage before modeling; stop if exclusions make the planned cohort/folds inadequate.

After approval, implement only the accepted policy portion of Stage 0 and run the remaining positive UTC data-path spike with honest partial-source masks. Reassess Stage 0 against the amended gates. Approval does not automatically produce PASS, commit changes or permit Stage 1.

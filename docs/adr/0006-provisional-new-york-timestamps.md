# ADR 0006: Owner-approved provisional New York timestamp contract

Status: Accepted by owner on 2026-10-20 for Stage 0. Policy: `NY_WALL_PROVISIONAL_V1`. Basis: `OWNER_APPROVED_PROVISIONAL`. Provider timezone verification: false. This decision does not authorize Stage 1.

Later scoped supersession: [ADR-0008](0008-stage0-source-snapshot-admission.md) defines a source-snapshot positive diagnostic for CONDITIONAL_PASS only. It does not change this timestamp policy or its quarantine/uncertainty requirements; the original positive production baseline below remains required for full PASS. Snapshot completeness is not calendar-window completeness, and provider verification remains false. Documentation approval alone changes no verdict and authorizes no execution.

## Evidence and decision

Authentic November 2025 and March 2026 samples support New York wall time more strongly than UTC, but do not prove the provider's convention. The November sample contains 24 ambiguous endpoint fields and two apparent negative durations within the repeated hour; March contains 01:xx and 03:xx but no sampled 02:xx on the transition day. Partial, unsorted samples cannot establish complete-day coverage. See `artifacts/v2/stage0/timestamp_comparison_evidence.json` and the historical `timestamp_contract_proposal.md`. Independent historical findings are supporting evidence only.

For offset-free timestamps, provisionally interpret wall time as `America/New_York`. Preserve original strings, source sample hash, archive/member/row provenance and policy version. Convert only unambiguous valid times. Every documentation claim and derived output must identify the basis as `OWNER_APPROVED_PROVISIONAL`; never label this policy `PROVIDER_VERIFIED`.

Quarantine indistinguishable fall-back 01:xx endpoints without assigning a fold. Candidate UTC instants are audit-only. Mark both potentially affected station/direction UTC hours incomplete with count NULL. Never resolve ambiguity using row order, positive duration or future outcomes. Independently valid opposite-side events may remain under ADR-0005 directional accounting; unresolved trips cannot enter conservation replay.

The original missing-station blanket-taint clause is superseded by owner-approved ADR-0007: unassigned station endpoints remain in a quality ledger and do not alone invalidate every known-ID count. This does not change timestamp quarantine. For otherwise qualifying known-ID endpoints, missing, invalid or nonexistent times with no bounded instant still taint the affected partition/direction; ambiguous times still taint both candidate hours. Unassigned endpoints retain their raw timestamp/status/candidates without an invented station or UTC instant. Incomplete required histories and target labels remain excluded with denominators reported. Unknown total activity is never zero; complete-source zero is interpreted only under the explicit known-ID target definition.

UTC physical grids contain 23 hours for 2026-03-08 and 25 for 2025-11-02. The normal spring absence of local 02:00 is not missing source. Actual nonexistent-time records are quarantined, never shifted forward. Validate elapsed durations after timestamp classification.

## Exact Stage 0 gate amendment

Stage 0 may accept either provider-verified semantics or an explicitly owner-approved, evidence-backed provisional timezone contract. Provider verification status must remain accurate. Before admission, the chosen policy must pass 23/25-hour UTC-grid, ambiguity-quarantine, missingness/eligibility and bounded real-source UTC data-path checks. Unresolved ambiguity is quarantined and its coverage impact reported; it is never silently resolved. Source integrity, forecasting leakage and later-stage requirements are unchanged.

This removes provider confirmation as the sole indefinite Stage 0 blocker. It does not waive the existing positive eligible real-source baseline check, establish source completeness, freeze a cohort, declare PASS or permit Stage 1. CONDITIONAL PASS remains available under ADR-0005 when required evidence is incomplete, with explicit owner authorization needed for any subsequent work.

## Residual risk and reversal

If the actual provider convention is UTC, this assumption moves events by four/five hours and affects calendar/cutoff eligibility. Seek provider confirmation as a follow-up, without claiming a response was received. Contrary authoritative evidence requires a superseding policy version and invalidation/rederivation of affected V2 artifacts through lineage. Preserve V1 and historical evidence. Full archive integrity, cohort adequacy, Linux runtime execution and release rights remain their existing gates.

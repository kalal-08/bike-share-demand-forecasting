# ADR 0007: Known-ID recorded endpoints are the primary forecasting target

**Scoped supersession for active Stage 2 research (2026-10-28):** ADR-0011 defines
the owner-approved snapshot-recorded-ID pilot branch and its separate source and
correction/training vintages. This ADR remains the original stricter target;
missing physical identity/calendar evidence is not relabelled as verified. Its
unsupported counts stay NULL. Its independence, uncertainty and replay safeguards
carry forward, but its physical-evidence admission requirements do not block the
explicitly narrowed research pilot. Earlier execution statements below are history.

Status: Accepted by the owner on 2026-10-20. Target: `KNOWN_ID_RECORDED_ENDPOINTS_V1`. The original decision authorized documentation; later owner authorization implemented the Stage 0 production-target probe and synthetic fixtures in `known_id_implementation_validation.json`. That is not Stage 1 production ingestion or positive production-window proof. Current Stage 0 CONDITIONAL_PASS comes only from the separate ADR-0008/0009 source-snapshot route; this target's historical validity, completeness and replay requirements remain unchanged.

Later scoped supersession: [ADR-0008](0008-stage0-source-snapshot-admission.md) changes only the Stage 0 CONDITIONAL_PASS path. A `SOURCE_SNAPSHOT_ONLY` raw-ID diagnostic is not verified `KNOWN_ID_RECORDED_ENDPOINTS_V1` data, historical validity evidence or production evaluation. This ADR's production target, validity guard, zero/NULL and replay rules remain unchanged; its positive complete-window baseline requirement remains for full Stage 0 PASS. The isolated diagnostic is now implemented and synthetically tested; its initial attempt and separately authorized final retry stopped before all-member EOF, so no positive proof exists and Stage 0 remains BLOCKED. No retry or Stage 1 is authorized; see `artifacts/v2/stage0/final_verification_validation.json`.

The owner explicitly chose forecasting identifiable recorded completed-trip activity rather than strict attribution of every source endpoint. Departures and arrivals are counted independently when their station IDs are valid and time-appropriate. A valid departure can remain when its arrival station is unknown, and vice versa. The target is not all completed-trip activity, attempted demand or unmet requests.

Missing station attribution alone no longer implies that every station's known-ID count is incomplete. Preserve every unassigned endpoint with source provenance in a separate quality ledger, reporting counts/rates by direction, time (or unknown time) and supported dimensions with explicit denominators and duplicate/reject accounting. Never invent IDs from names/coordinates; recovery requires independent, approved, time-valid evidence. Missingness may be systematic, and excluded endpoints can understate activity without a known station-level bias bound.

A source-complete hour with no qualifying known-ID endpoints may be zero. Incomplete source remains NULL. Timestamp ambiguity quarantine, `NY_WALL_PROVISIONAL_V1` / `OWNER_APPROVED_PROVISIONAL` lineage, target-affecting incomplete-hour propagation, training-only station selection, origin-safe features, label maturity and full 1..24-hour trajectories remain required. Unassigned endpoints retain timestamp uncertainty in the ledger; their missing ID alone is not blanket target incompleteness.

Dashboard/model wording and metrics must identify recorded completed-trip activity with known station IDs. Carry target version and quality-summary lineage through station-hours, features/labels, trajectories, model/run manifests, comparisons and public packs. Do not relabel V1/strict-policy evidence or claim gains from changing the target.

Forecast endpoint eligibility is not simulator eligibility. Preserve conservation-safe linked-trip replay, explicit valid external boundaries, exclusions/denominators and the post-plan-freeze evaluation firewall. Unknown endpoints must never become synthetic external flows; forecast and replay populations may differ and must be labelled separately.

This supersedes only the earlier primary target and blanket missing-station propagation clauses in ADR-0005/0006 and the canonical plan/Phase 2 register. No eligibility code, source data or resource limit is changed by this document, and no unrelated quality gate is waived. Existing strict-policy tests and April rejections remain historical evidence, not new-target verification. Positive real-source complete-window baseline proof is still required in Stage 0; exhaustive admitted-history integrity and cohort adequacy remain their later gates. The master plan remains canonical. Do not begin Stage 1.

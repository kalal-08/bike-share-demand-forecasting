# ADR 0011: Snapshot-scoped recorded-ID research target

**Execution-authority update, 2026-10-29:** after the successful research pilot,
the owner approved completing Stage 2 in scope. The new full-stage numeric grant
and predeclared training policy are consolidated in
`artifacts/v2/stage2/full_stage_execution_proposal.md` and remain pending launch
approval. The pilot authorization stays closed. Earlier pilot-only execution text
below records its historical authority; it does not revoke the new scope approval
or authorize silent resource increases. The scientific safeguards are unchanged.

Status: **OWNER-APPROVED RESEARCH DIRECTION, AMENDED FOR THE CONDITIONAL SINGLE
PILOT**, 2026-10-28. The owner approved this direction in principle and explicitly
authorized one pilot after the amendments and focused synthetic gates pass.
Training thresholds remain provisional; no real cohort freeze or full-stage
expansion is authorized. This is not a declaration of scientific PASS.

## Context and proposed decision

The accepted 24-month collection does not independently prove physical station
identity intervals or calendar-event completeness. One bounded historical archive
query returned no matching captures. Waiting for unguaranteed provider metadata
is not necessary for a narrower, explicitly labelled research question.

Use `SOURCE_SNAPSHOT_RECORDED_IDS_V1` for the authorized V2 research pilot. It measures
recorded, qualifying endpoints attributed to exact source-reported station-ID
strings in a declared frozen source scope. It does not measure all rider demand,
verified physical-station activity or operator service. Keep the original
`KNOWN_ID_RECORDED_ENDPOINTS_V1` fields NULL/ineligible where its evidence is absent.
Do not reclassify the old evidence or claim the old gate passed.

## Target, scope and missingness

- Source entity key: `(provider, raw_station_id_string)`. Preserve spelling,
  leading zeros and alphanumeric IDs. Nonempty IDs are source identifiers, not
  historical physical-identity proof. Names/coordinates cannot establish aliases.
- Pin the final logical collection, identity generations, selected source objects,
  target/quality/time versions and window in `source_scope_hash`. Apply global
  representative/conflict decisions before counting. A representative must belong
  to the declared selected occurrence scope. A pilot over April/May must not claim
  to aggregate all 24 months; results from different scopes are not interchangeable.
- `snapshot_recorded_endpoint_count` is integer or NULL. A scoped zero means no
  qualifying endpoint in the fully examined selected scope, with no target-affecting
  uncertainty. It does not establish a calendar-complete or operational zero.
  Incomplete reads, uncertain timestamps/ride identity or missing scope proof remain
  NULL/ineligible. Publish separate scope completeness and calendar/physical-identity
  status; the latter stay NOT_VERIFIED unless independently established.
- Use the existing reason-specific endpoint matrix: missing one ID or an unresolved
  opposite timestamp is not a blanket row veto; evaluate each endpoint's own gates.
  Proven invalid-duration rides and conflicting identities are excluded. Exact
  duplicates count once. Unknown reason/ride-identity categories fail affected
  claims closed. Preserve both DST candidate-hour masks, unknown-time uncertainty,
  23/25-hour days and `OWNER_APPROVED_PROVISIONAL` timezone lineage.
- Full-hour eligibility remains the approved conservative rule; partial-hour
  diagnostics never become targets. Record source metadata observations separately
  from identity/service validity. ID reuse or changed reported coordinates is an
  unresolved physical interpretation, not permission to invent version boundaries.
  For the proposed raw-ID target, a whole UTC hour is evaluated for that exact
  source identifier and declared source scope; this is not an operator-validity
  interval. A later approved source-episode boundary cannot silently make a
  partial episode-hour a fully eligible target.

## Source scope and correction-vintage semantics

The label vintage is the exact final collection manifest hash. Later source
months may contain duplicate/conflicting ride IDs that change an earlier label;
all final pinned identity generations must govern evaluation labels. The pilot's
occurrence universe is only the accepted April/May objects, with representatives
selected under that final vintage. It is not a calendar-complete observation.

**Cohort selection has a different, frozen training vintage.** Its source-object
membership is predeclared training-source months October 2024–January 2026,
identified by their immutable object/proof hashes, not by a mutable latest root.
Within that scope, project endpoints into the predeclared training UTC interval
**before training-only endpoint dedup/conflict reconciliation**. Its correction
vintage hashes those projected endpoints and their provenance. Do not use final
global row outcomes/identity deltas to score or exclude training IDs: those
contain later activity and could alter membership. Later source months, later
event times and final-vintage flags cannot enter that selection measure.

Training-local endpoint activity is a cohort-selection measure, not a claim of
final-vintage canonical volume or forecast skill. Pin both vintages separately.
Later corrections may affect label eligibility and evaluation denominators,
but cannot refreeze/re-rank the cohort. An intentional revision of frozen training
inputs requires a new cohort version, never silent replacement. The bounded
synthetic producer demonstrates this rule; authentic full-training reconciliation
and its storage plan need the later full-stage grant. No such scan occurs here.

All availability remains RETROSPECTIVE_HISTORICAL_OBSERVATIONS. Publication/capture
times unknown in source evidence stay unknown. No actual availability at an old
forecast origin is claimed; features still use only events ending by that origin.

## Provisional training policy

The following are proposed predeclared feasibility choices, not demonstrated
data suitability: train event buckets from `2024-10-01T04:00Z` through exclusive
`2026-02-01T05:00Z`; at least 95% eligible hourly cells and 1,000 qualifying
training endpoints independently per direction. Rank passing source IDs by the
smaller directional training total, descending, breaking ties by exact ID string;
retain at most 100. A separate 8,760-hour minimum is redundant with 95% of this
fixed training interval and is omitted. Do not enforce a single-version cap.

Freeze only from training data and training quality. Report source IDs and physical
identity uncertainty, not verified canonical stations. Later validation/test activity
or survival cannot select membership. Post-hoc source corrections may annotate past
records only under disclosed retrospective lineage, never a claim of live availability.
If these thresholds produce no adequate cohort, stop with training-only diagnostics;
do not lower them after examining holdout performance. No real freeze is authorized
until the contract, data scope and full-stage processing grant are accepted.

## Active research claim changes

| Area | Proposed replacement for research outputs |
| --- | --- |
| Forecasting, labels and metrics | Forecast the scoped recorded-ID proxy at 1–24h. Preserve origin-safe features, mature labels, rolling validation and calibrated interval rules. Carry the new target/scope hashes; do not claim verified physical demand, calendar-total error or V1 superiority on differing populations. No Stage 3 work is authorized here. |
| Cohort/mapping | A train-frozen source-ID cohort and provenance-linked source metadata table, not fabricated historical `station_version` intervals. Raw alias observations remain observations; merging or physical continuity needs evidence. |
| Map | Display source-reported identifiers/positions with observation and snapshot dates. Do not label them verified historical station identity, service, capacity or inventory. Separate any later live overlay. |
| Simulator/optimizer | A synthetic source-ID graph and source-snapshot linked-trip population. Independently declare replay eligibility and graph boundaries; missing/unknown endpoints never become external flows. Retain pre-origin exclusions, integer capacities, conservation and the planning/evaluation firewall. Benefits describe the research scenario, not measured operator impact. No Stage 5/6 contract implementation is authorized here. |
| Acceptance | Introduce an explicitly labelled `PASS_RESEARCH_SCOPE` gate only after the full amended Stage 2 deliverables below pass. The original historical-identity/calendar-completeness gate stays NOT_VERIFIED; a successful small pilot is not full Stage 2 PASS. |

## Proposed full Stage 2 research gate

For the approved 24-month source collection and final declared cohort:

1. Versioned exact source-ID mapping/metadata observations, complete source-scope
   manifests and independent departure/arrival provenance/quality ledgers.
2. Scoped UTC hours with unique keys, uncertainty masks and exact NULL/zero rules;
   no undocumented physical validity or calendar-total claim.
3. A frozen training-only cohort with threshold diagnostics and future-activity
   mutation checks. Distinguish missing/invalid, out-of-cohort, duplicate/conflict
   and temporal reasons with explicit denominators.
4. Exact directional/year-month reconciliation against the same declared logical
   occurrence population, including exclusions; DST and scoped cache/recovery tests.
5. Immutable typed artifacts, source/target/cohort/quality hashes and honest resource
   accounting; rights-cleared summary evidence and consistent status/handoff.

These are full-stage requirements, not proof already supplied by Stage 1 or the
synthetic foundation. Complete them only within separately approved resources.

## Scoped contract supersession

The active research branch of C4 and Section G uses the entity/count/cohort
and research gate above; C5/C6 target, label and metric claims are qualified accordingly. Carry
the research scope into C7/C8 and Stage 7 wording without loosening conservation,
uncertainty, leakage or rights rules. P2 adds target/scope/quality-specific derived
cache invalidation; unchanged parsed source objects remain reusable. C2 source-once
lineage and C3 timezone safeguards remain intact. ADR-0007's stricter target and
ADR-0008's original diagnostic limits remain historical/available, not retroactively
verified; this would be an explicit new primary research route, not their implicit
reinterpretation. V1, Stage 1, original failures/accounting and Stages 0–8 remain.

## Execution boundary

The latest owner instruction authorizes one April/May pilot under the exact
resume-package limits after these amendments and focused synthetic tests pass.
Its immutable grant is `data/v2/stage2/research_pilot_20261028_v1/authorization.json`;
all work and failures use its separate budget. Record those preconditions before
launch. Do not rename old fields or produce full Stage 2 PASS. Full-stage
expansion requires a measured proposal, not automatic resource escalation.

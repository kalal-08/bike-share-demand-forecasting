# CITI BIKE V2 — STAGE 2 KICKOFF
# Historical Station Identity, Source Coverage and UTC Station-Hours

## 1. OBJECTIVE AND AUTHORITY

Begin Stage 2 under the approved nine-stage implementation plan.

Authorize:
- Repository/evidence inspection.
- Stage 2 implementation planning.
- Minimal existing-code extensions.
- Focused synthetic tests.
- Necessary Stage 2 documentation and handoff updates.

Do not redesign Stages 0–8 or reopen accepted Stage 1 ingestion.

Authentic analytical scans require a separately recorded, owner-approved
numeric budget. Implement only components independent of unresolved scientific decisions.
Identify missing evidence early and consolidate the necessary decisions,
external requests and pilot budgets into one proposal.

Do not infer authorization for downloads, external source requests, cleanup,
dependency changes, PostgreSQL writes, Git mutations or later stages.

No Stage 3 features, forecasting baselines, model training, simulation,
optimization or frontend implementation.

## 2. VERIFY AND PRESERVE THE CHECKPOINT

Repository:
C:\Users\BIT\Documents\Repo\bike-share-project\bike-share-demand-forecasting

Reported branch:
stage/0-admission

Reported HEAD:
f8b86c7141642e7b3f51451bd76b1e5b291ab07b

Verify actual branch, HEAD, working-tree changes and active writers.
Preserve all existing work. Do not switch branches or create a worktree.

If state differs, assess the actual impact. Stop only for a material unresolved
conflict, rather than a harmless newer checkpoint.

Read:
- Applicable AGENTS.md.
- docs/PROJECT_STATUS.md.
- docs/HANDOFF.md.
- docs/VERIFICATION_LOG.md.
- docs/STAGE1_INGESTION.md.
- Canonical master plan: Section G, C2–C6 and P2.
- Phase 2 contract amendments.
- Applicable ADRs 0005–0010.
- Stage 1 closure report, validation record and current verdict.
- Existing canonical schemas, manifest-bound readers and relevant tests.

Approved current Markdown contracts and explicit ADR supersessions govern.
Historical PDFs and dated execution entries do not override current decisions.

## 3. ACCEPTED STAGE 1 BASELINE

Reported checkpoint, to authenticate proportionately:

- Stage 1: PASS for canonical-source ingestion.
- Stage 0: CONDITIONAL_PASS.
- Stage 2: NOT_STARTED.
- Data scope: SOURCE_SNAPSHOT_ONLY.
- 24 source months: October 2024–September 2026.
- 92,085,994 source occurrences.
- 92,076,567 canonical occurrences.
- 483 exact-duplicate occurrences.
- 58 conflicting-ID occurrences, not necessarily 58 distinct IDs.
- 8,886 quarantined occurrences.
- 100,743,000 cumulative reservations, including failures.

Accepted collection:
data/v2/stage1/batch3_202609_recovery1/accepted/manifest.json

Expected SHA-256:
44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc

Recorded tests:
- 42 focused Stage 1 closure tests passed.
- Prior 336 V2 / 113 V1 regression results reused by closure.

Reuse authenticated proofs and the receipt-verification path.
Do not repeat ingestion, identity builds or full-history byte comparisons
merely to refresh timestamps.

Preserve accepted source objects, manifests, failure records, closed budgets
and original executed-code lineage.

## 4. NON-NEGOTIABLE CONTRACTS

### Target

KNOWN_ID_RECORDED_ENDPOINTS_V1:
recorded completed-trip activity with valid, time-appropriate station IDs.

Evaluate departures and arrivals independently.
A missing start ID does not erase an independently valid arrival, or vice versa.

Distinguish:
- Missing raw ID.
- Invalid ID.
- Historically unresolved ID.
- Historically valid ID.
- Valid out-of-cohort ID.

Do not infer IDs from names or coordinates without approved independent,
time-valid evidence.

### Timestamp

Preserve NY_WALL_PROVISIONAL_V1:
- OWNER_APPROVED_PROVISIONAL.
- provider_timezone_verified=false.
- Original timestamp strings and provenance retained.
- Ambiguous/nonexistent timestamps remain quarantined.
- Candidate-hour uncertainty propagates as required.
- No guessed offsets or fabricated spring-forward observations.

### Missingness

Zero is permitted only when source coverage and applicable identity/temporal
conditions support a genuine zero under the approved target.

Incomplete coverage remains NULL/ineligible.
Unknown service status remains independent from observed trip counts.

Missing station attribution alone must not invalidate every station-hour.
Unknown endpoints never silently become simulator external flows.

### Storage

Canonical data remains immutable monthly Parquet.
Identity/conflict decisions remain pinned to accepted collection generations.
Use the manifest-bound logical reader.

Physical Parquet contains all occurrences; it is not an already-deduplicated
or production-eligible demand table.

Derived mapping, station-hours, ledgers and manifests remain local, versioned
and Git-ignored where appropriate.

Preserve V1 PostgreSQL. V2 PostgreSQL is optional derived serving and is not
required for this stage.

## 5. STAGE 2 WORK BATCH A — EVIDENCE AND CONTRACT FOUNDATION

Inspect existing evidence without reading authentic trip/identity rows.

Produce a concise requirement-to-evidence matrix:
Requirement | Contract | Existing evidence | Gap | Proposed action |
Acceptance condition | Owning phase

### Historical station identity

Define the implementation against canonical C4:
- Raw aliases.
- canonical_station_id.
- station_version.
- Half-open validity intervals with explicit boundary semantics.
- Evidence hashes and provenance.
- Name/location changes and relocations.
- Conflicting or unresolved identity states.
- Independently evidenced operating/service state.

Do not equate:
- Nonempty ID with historical validity.
- First/last observed trip with a continuous validity interval.
- Current GBFS membership/capacity with historical truth.
- Name similarity or geographic proximity with identity equivalence.

Do not silently bridge gaps, merge reused IDs or split stations using arbitrary
distance thresholds.

Specify how retrospective identity annotations differ from information allowed
for training-cohort selection and forecast inputs.

If the existing contract does not determine an important scientific rule,
propose the exact minimal decision for approval before implementing that rule.

### Contributing-source coverage

Determine what existing evidence establishes about archive assignment.

Separate:
1. Verified source snapshot integrity.
2. Archive-to-event-window contribution.
3. Station-hour target eligibility.

Account for departures and arrivals independently, including cross-month trips.

Do not claim coverage from contiguous filenames, matching row totals or observed
minimum/maximum timestamps alone.

Specify affected windows when coverage remains unknown.
Do not invent a safe interior window or a maximum trip duration.

### Evidence acquisition plan

List existing local evidence first.
For missing external evidence, identify exact official sources and proposed
bounded requests, response limits and caching.

No external request or download is authorized by this kickoff.
Batch approved evidence requests into one precise proposal when necessary.

Deliver a short Stage 2 contract/evidence note.
Do not create a competing roadmap or modify scientific gates.

## 6. STAGE 2 WORK BATCH B — MINIMAL IMPLEMENTATION AND SYNTHETIC PROOF

Reuse existing schemas, readers, dependencies and test patterns.
Implement only the coherent Stage 2 foundation required by Section G.

Expected responsibilities, following existing repository layout:
- Historical station mapping and evidence resolution.
- Source/event-window coverage states.
- Independent endpoint classification.
- UTC station-hour aggregation.
- Quality/exclusion accounting.
- Training-only cohort configuration and freezing.
- Versioned manifests, cache keys and publication.

Do not generate unused modules or introduce new frameworks.

### Station-hour output

Implement the canonical fields, including:
- station_version.
- direction.
- bucket_start_utc and bucket_end_utc.
- completed_trip_count: integer or NULL.
- target_definition_version.
- observation_state.
- source_completeness.
- station_service_state.
- source collection reference.
- Mapping/coverage policy versions.
- Quality-summary lineage.

Use unique station-version/direction/UTC-hour keys.

Preserve known event counts in diagnostic evidence when useful, but do not
publish an uncertain count as an eligible production target.

### Accounting

For each declared population, classify endpoints through mutually exclusive
outcomes with explicit direction, time and duplicate/reject basis.

Keep overlapping quality flags separate.
Unknown-time endpoints require an explicit unknown-time category.

Do not require arrivals to equal departures inside a bounded cohort/window.
Cross-boundary rides and independently valid endpoints can legitimately differ.

Reconcile outcomes to the pinned logical collection, including exclusions,
unresolved identity and valid out-of-cohort endpoints.

### Cohort

Declare training cutoff and coverage/activity/stability thresholds before
real selection.

Locate previously approved thresholds; do not invent replacements if absent.
Propose any unresolved threshold choice for owner approval.

Freeze membership/configuration with provenance and hashes.
Validation/test activity must not select the training cohort.

### Caching and publication

Bind outputs to:
- Collection manifest/generation.
- Identity mapping and evidence.
- Coverage decisions.
- Timestamp and target policies.
- Aggregation contract.
- Cohort configuration.

Invalidate only affected artifacts.
Keep old versions reproducible.

Use atomic publication and authenticated checkpoints.
Readers must not consume incomplete or unaccepted output.

## 7. FOCUSED SYNTHETIC TESTS

Assert exact numerical outcomes for:

- Identity interval boundaries, gaps and overlapping evidence.
- Relocation, reused IDs and conflicting mappings.
- Missing/invalid/unresolved IDs versus valid out-of-cohort IDs.
- Independent departure and arrival eligibility.
- Complete-source zero versus source-incomplete NULL.
- Known-ID temporal ambiguity and candidate-hour masks.
- Missing-ID uncertainty without blanket cohort contamination.
- Cross-month trips and differing directional totals.
- Unknown-time ledger categories and exact denominators.
- 23-hour spring and 25-hour fall local-day presentation.
- Unique station-hour keys and integer/nonnegative eligible counts.
- Training-only cohort membership and future-data mutation.
- Cache invalidation and old-version reproducibility.
- Interrupted writes, resource refusal and fail-closed publication.

Do not implement Stage 3 feature/label panels as part of these tests.

Run focused tests first. Run broader relevant regressions when changes justify
them, using .venv-v2 for V2 and the compatible V1 environment for V1 tests.

Do not install packages into V1 merely because V2 requires them.

## 8. STAGE 2 WORK BATCH C — AUTHENTIC PILOT PROPOSAL

After synthetic foundations pass, prepare one bounded authentic pilot.

Do not execute it until exact numeric budgets and unresolved scientific choices
receive owner approval.

Predeclare:
- Pinned source objects and required identity generations.
- Station-selection rule and training cutoff.
- UTC interval.
- A justified month-boundary test.
- Supported evidence for identity and coverage.
- Exact output and acceptance criteria.

Estimate physical reads, not only returned rows.
A small cohort/window can still require a large Parquet/identity scan.

Inspect metadata to assess pruning and reader costs.
Do not launch a hidden full-history scan to discover pilot feasibility.

Propose numeric limits for:
- Physical bytes and logical records scanned, including identity resolution.
- Cumulative processing/runtime and recovery allowance.
- Aggregate RSS, including children.
- Available-RAM launch/runtime floors.
- New disk, temporary spill and total retained footprint.
- Minimum free-disk reserve.
- Checkpoint interval and durable accounting.
- External evidence requests, if separately proposed.

Stage 1 grants are closed and cannot fund Stage 2.

### Positive pilot acceptance

Require at least one predeclared usable station-hour window with:
- Supported historical identity.
- Justified contributing-source coverage.
- Both directions correctly represented.
- Exact endpoint reconciliation.
- Correct zero/NULL and uncertainty behavior.
- Reproducible version-pinned outputs.

An all-NULL/ineligible result may prove plumbing but is not positive
production-target feasibility.

Do not add Stage 3 forecasting baselines or impose its 168-hour/24-lead
requirements on this Stage 2 aggregation pilot.

If evidence is insufficient, report BLOCKED and the exact missing evidence.
Do not weaken gates or silently substitute a different cohort/window.

## 9. STAGE 2 WORK BATCH D — LATER EXPANSION PROPOSAL

After pilot acceptance, propose separately authorized expansion.

Use measured pilot costs, including verification/publication/recovery.
Avoid repeated per-station full-history scans and unrestricted station×hour grids.

Plan bounded processing units, authenticated checkpoints and exact reconciliation.
Preserve the 24-month target.

Do not begin full-history expansion under this initial kickoff.

## 10. STATUS AND HANDOFF

Update only necessary Stage 2 records.

Report:
1. Verified Stage 1 input and preservation state.
2. Contract-to-code/evidence matrix.
3. Implemented synthetic foundation.
4. Tests, commands, environments and exact results.
5. Identity/coverage gaps and required owner decisions.
6. Changed files and Git status.
7. Measured synthetic costs.
8. Exact authentic-pilot proposal and numeric budget.
9. Smallest next authorization.

Keep Stage 2 IN_PROGRESS, or BLOCKED when a required unresolved condition
prevents progress. Foundation or pilot success alone is not full Stage 2 PASS.

Full Stage 2 PASS requires the approved scope, historical mapping, coverage-aware
station-hours, frozen training-only cohort, exact quality denominators,
reconciliation and applicable tests.

Do not upgrade Stage 0 or authorize Stage 3 automatically.

## STOP

Stop after:
- Evidence/contract foundation.
- Minimal synthetic implementation and validation.
- Updated handoff.
- Bounded authentic-pilot proposal.

No authentic row scans, downloads, cleanup, dependency changes, PostgreSQL
writes, Git mutations or later-stage implementation under this kickoff.

## APPROVED AUDIT AMENDMENTS (2026-10-28)

These refinements govern execution where wording above is less specific.

1. Evidence feasibility precedes implementation of scientific rules. Build only
   evidence-independent components; record unresolved identity, partial-hour,
   quarantine and cohort decisions before implementing any production policy.
2. Foundation inspection uses small receipts and metadata only. Never call
   _chain, read_collection, next(read_collection(...)) or authentic identity
   lookup before numeric approval. The current reader hashes parent payloads
   before yielding rows; count authentication, decompression, filtering and
   identity reads in pilot costs, not merely returned rows.
3. Write an occurrence-to-endpoint eligibility table. Exact duplicates do not
   count twice; conflicting variants remain excluded with uncertainty preserved.
   Retain quarantine influence instead of filtering it away. Any unresolved
   independently usable opposite-endpoint rule requires approval. Forecast
   endpoint eligibility remains separate from linked-trip replay.
4. Cover UTC half-open event/identity boundaries, gaps, mid-hour version changes,
   coarse/uncertain effective dates and endpoints mapped at their own timestamps.
   Do not invent an eligible partial-hour production target. Preserve IDs as
   strings, including leading zeros, decimal-looking values and letters.
5. Locate approval for cutoff and cohort thresholds. Stage 0 safety limits are
   not cohort-quality criteria. Record effective/retrieval/publication times
   where evidenced, otherwise unknown. Retrospective annotations do not permit
   future activity/survival to select the training cohort. Diagnostic pilot
   station lists are not frozen production cohorts.
6. Use shared bounded passes for both directions and candidate summaries.
   Materialize only the declared cohort/time grid, not all stations for 24
   months. Reuse existing publication/cache helpers; no new orchestration stack.
7. Positive pilot needs actual qualifying endpoint evidence plus at least one
   fully eligible paired-direction UTC-hour window. One direction may be zero;
   both need not be positive. All-NULL is diagnostic only. External-evidence
   proposals include provenance, terms, local-use/publication/retention limits.
   No requests occur during this kickoff.

Reuse compatible tests and accepted Stage 1 proofs. Run only changed Stage 2
tests and targeted boundary regressions. Documentation-only checks do not
require whole-suite reruns. Record synthetic costs separately from closed
source-processing ledgers. Preserve all work; no worktree, commit or cleanup
workflow is introduced by execution skills.

This is an execution brief subordinate to the canonical master plan, not a
replacement roadmap. Initial completion means foundation/tests/handoff and a
pilot proposal are ready; it does not mean full Stage 2 PASS.


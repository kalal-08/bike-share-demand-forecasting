# Stage 2 foundation and decision boundaries


## Stage 2 audit and repair complete: authentic research scope panel accepted (v2) — 2026-11-01

Stage 2 research scope is verified and complete with verdict PASS_RESEARCH_SCOPE.
Prior attempt full_stage_20261031_v1/ was audited and marked SUPERSEDED; repaired execution under
data/v2/stage2/full_stage_20261101_v2/ is the authentic accepted version.
See artifacts/v2/stage2/stage2_audit_and_repair_report.md for full audit findings and metrics.
- Frozen training cohort: 100 stations, hash 1034ae4d3d0f17e1483408cce634c904f9597cabd8849984794a1428f63a9f73
- Accepted panel: 3,504,000 station-hour-direction rows under accepted_research_v2/station_hours.parquet
- Publication manifest: accepted_research_v2/manifest.json (SHA-256 ed7b823794de09807075a1e4d68a57d986863daa8c3f2858b9e102b5b4189a79)
- Validation receipt: stage2_validation.json (SHA-256 6fdd62afbf84b6320e9282a5f033a67380b06a07acbdb968a135c2bba3809afa)
- Quality summary: accepted_research_v2/quality_summary.json (directional breakdown summing to 92,085,994 occurrences)
- Tests: 56 distinct Stage 2 tests passing. Reader cache verified.


Current research execution supersession: ADR-0011 and the latest owner instruction
authorize one conditional research pilot after amended contracts and synthetic
gates. Original historical-identity/calendar evidence is not a requirement for its
narrowed counts. Label vintage and training-only selection vintage are separate;
no real cohort freeze or full Stage 2 PASS is implied. The original foundation
and pending-decision text below is preserved as history.

Owner amendment, 2026-10-28: conservative full-hour eligibility is approved,
retaining partial-hour diagnostic counts. Quarantine must be reason-specific;
the foundation's blanket unresolved-row branch is not production policy. The
training interval/thresholds remain provisional, and one version per station is
not an approved exclusion. No real cohort freeze or authentic pilot grant exists.
See the amended `artifacts/v2/stage2/next_pilot_proposal.md`; earlier pending
wording below records the foundation checkpoint, not a reversal of this approval.

The Stage 2 kickoff is recorded in
`docs/superpowers/plans/2026-10-28-stage2-foundation.md`. It includes the seven
audit amendments. This note records implementation scope, not an amendment to
the canonical plan or an admission of authentic production targets.

## Contract-to-code traceability

| Contract | Foundation implementation | Evidence |
| --- | --- | --- |
| C2–C4: evidenced identity at each endpoint's own time | `station_history.py`: exact string aliases, evidence hashes, half-open version intervals, gaps and overlapping identities | Synthetic identity boundary, gap, overlap and string-ID tests |
| C3–C5: independent known-ID endpoints | `station_hour.py`: directional counts and provenance-ledger sink; valid out-of-cohort distinct from unassigned | Exact counts, directional denominators and counterpart preservation |
| C3/C5: source completeness and uncertainty | Explicit coverage evidence; NULL for unknown coverage; zero only for evidenced complete cells; ambiguity masks both candidate UTC hours | Complete-zero/incomplete-NULL, conflict and temporal fixtures |
| C4: identity does not establish service | Separate `STATION_SERVICE_UNKNOWN` state; no continuous-operation assumption | Unknown-service assertions |
| C6/G: training-only cohort | `cohort.py`: explicit training interval and approved policy hash; activity/coverage/stability thresholds supplied by caller | Future mutation and omitted-hour denominator tests |
| P2/G: reproducible derived artifacts | `station_hour_artifacts.py`: immutable version, pinned lineage, typed Parquet, exact projection verification and descriptor-based recovery | Cache invalidation, abrupt process exit, unknown-lock refusal and changed-projection rejection |
| Existing provisional timestamp contract | Existing canonical timestamp conversion is reused | Existing DST tests plus 23/25-hour aggregation grids |

The modules have no real-source execution command. Callers must supply an
authorized resource guard, authenticated inputs and a streaming ledger sink.
The small synthetic cohort thresholds are fixtures, not approved real values.
The publication helper is a foundation seam; it does not prove that supplied
identity/coverage evidence is scientifically sufficient.

## Occurrence-to-endpoint rules

| Occurrence/endpoint | Count | Quality treatment |
| --- | --- | --- |
| Canonical, unambiguous, historically mapped, in cohort/window | One independently per direction | Retain provenance |
| Missing/invalid/unresolved identity | No production assignment | Retain directional identity reason; do not taint unrelated stations |
| Historically valid, outside cohort | No cohort count | Explicit `VALID_OUT_OF_COHORT` |
| Exact duplicate | No additional count | Retain duplicate occurrence |
| Conflicting ride ID | No count | Mask affected candidate station/direction hours |
| Ambiguous/unknown timestamp with known alias | No count | Mask candidate hours, or requested alias hours when no instant is bounded |
| Quarantined row with a potentially usable opposite endpoint | Diagnostic only | `QUARANTINED_ENDPOINT_RULE` remains unresolved; no silent policy adoption |
| Identity changes within an hour | Diagnostic only | `PARTIAL_HOUR_IDENTITY_RULE` remains unresolved |

Ledger outcome counts are mutually exclusive. The denominator is all supplied
endpoint occurrences per direction, including duplicates and exclusions.
Original reason flags remain on each ledger record and may overlap. Missing
identity and unknown time remain separately visible. This denominator is not
an estimate of total rider demand. All replay eligibility remains false.

## Evidence requiring owner decisions

1. **Historical evidence and partial hours:** approve acceptable independent,
   time-valid mapping evidence, coarse-date treatment and the production rule
   when a version changes within an hour. Current IDs/names/coordinates and
   observed trips alone do not prove a historical mapping interval.
2. **Quarantined counterpart:** reconcile completed-trip endpoint counting with
   a row quarantined for the other endpoint's unresolved time or duration.
   Do not count an invalid-duration trip merely because one timestamp parses.
3. **Cohort policy:** approve the real training start/cutoff, minimum complete
   hours/activity/coverage and stability threshold. Separately decide allowable
   retrospective identity corrections versus information available at an origin.
4. **Event-window completeness:** independently establish contributing archive
   partitions, including cross-month arrivals. EOF alone is insufficient. No
   maximum trip duration or safe interior window has been invented.

Keep these together with the pilot budget in one approval. Stage 2 remains
IN_PROGRESS; production labels and affected Stage 3/4 admission remain blocked.
Stage 0 CONDITIONAL_PASS and Stage 1 canonical-ingestion PASS are unchanged.

## Foundation limits

Tests use small, explicit endpoint/cell/row bounds. No global station-by-history
grid is constructed. The publisher authenticates ledger/output files and
checks exact typed values before publication; an uncheckpointed output fails
closed. Dead-writer recovery requires an exact supplied lock pin and preserves
the original lock. Cache hits authenticate existing files without rebuilding.

Real throughput, peak RSS, historical evidence, production-cohort feasibility
and source-window coverage are NOT_VERIFIED. Synthetic results must not be
reported as authentic Stage 2 acceptance. Do not invoke the existing collection
reader for a diagnostic peek: it authenticates its whole parent chain first.

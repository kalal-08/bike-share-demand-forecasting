# Stage 1 local ingestion

## Current checkpoint — Stage 1 source-ingestion PASS, 2026-10-28

All 24 source months (October 2024–September 2026) are accepted and closed:
92,085,994 occurrences, of which 92,076,567 are CANONICAL; 483 exact-duplicate,
58 conflicting-ID and 8,886 quarantined occurrences remain separately accounted.
Stage 1's canonical-source gate is PASS. Stage 0 remains CONDITIONAL_PASS and
Stage 2 is NOT_STARTED. SOURCE_SNAPSHOT_ONLY is retained: historical station
validity/event-window completeness are NOT_VERIFIED and production eligibility
remains NULL. Read `artifacts/v2/ingest/stage1_closure_report.md` for the closure
matrix, reused evidence and downstream restrictions. No new source work is
authorized by this status.

### Read-only verification of the accepted collection

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.cli verify-ingest --manifest data/v2/stage1/batch3_202609_recovery1/accepted/manifest.json --manifest-sha256 44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc --evidence artifacts/v2/ingest/batch3_validation.json --evidence-sha256 b9bcba2359c7e5df5eb090f24dbc2a9d163e5513d5ce2b8d6569f3dfa0974182
```

Expected scope: authenticated JSON receipts, 24 month/population bindings and
payload metadata; prior byte-integrity/exact-row proofs are reused. This command
does not hash canonical payloads, read trip rows, write output, query identity
tables, download or rebuild anything. Changed size/mtime or incompatible proof
fails closed. It does not assert fresh payload-byte authentication. Do not mix
`--config`, `--months`, `--run-id` or `--report` into this receipt-only mode.

Legacy source-audit/ingest/recovery options retain their April-only restrictions.
The approved batch runner supports explicitly granted source months; old
execution grants and private recovery runners are closed and must not be rerun.

### Storage and static delivery

Local Parquet is authoritative for canonical/derived analytical datasets;
immutable SQLite deltas and JSON manifests own collection identity decisions.
Canonical-trip queries must use the pinned logical reader: physical Parquet
retains all occurrences, including duplicates/conflicts, and is not an already
eligible demand table. Stage 2 derives versioned station-hours from that logical
view; DuckDB can query those derived Parquet tables directly.
V1 PostgreSQL remains unchanged. V2 PostgreSQL is optional local serving of
selected derived data, not required ingestion or a second full trip store.
The public static frontend loads bounded, rights-cleared, versioned result packs;
it does not require PostgreSQL, a continuously running API or raw-data uploads.
Stage 2 mapping/quality work and later public-export gates remain unexecuted.

## Historical checkpoint — October accepted; queue not authorized

October 2024 and April–June 2026 are accepted SOURCE_SNAPSHOT_ONLY. The active
four-month manifest is `data/v2/stage1/october_202410_1/accepted/manifest.json`,
SHA-256 `2361ff2dd7d1d83a8ffcbab8a6c55afc0c21ab167e833acee768569ed811457d`.
Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS and Stage 2 NOT_STARTED.
Historical station validity and contributing-calendar completeness remain
NOT_VERIFIED; production eligibility remains NULL. Read PROJECT_STATUS.md and
HANDOFF.md for current authority, and `october_pilot_report.md`,
`october_reporting_corrections.json` and `remaining20_execution_plan.md` under
`artifacts/v2/ingest/` for evidence and the unapproved next queue proposal.
Do not restart closed workers or treat the historical instructions below as
current launch authorization. No new source processing is authorized here.

## Historical execution checkpoints

Historical terminal checkpoint, 2026-10-23: the April-only source-once pilot passed
after the owner-approved bounded ordering correction and one additional build.
`source_once_april_pilot_2/accepted/manifest.json` under `data/v2/stage1/` pins the
original April object, new identity, validated reader and COMPLETE budget gate.
The source object was not copied; physical Parquet order is not occurrence order.
Exact unique ordinal coverage precedes bounded group sorting; overlapping groups
use bounded ordinal windows, never an unbounded global sort. Every logical reader
uses the same pinned descriptor. Legacy snapshots remain unchanged/readable.
Independent identity, all accepted projections, preservation and a zero-source-
reparse cache hit passed. See `april_ordering_execution.md` and
`april_ordering_closure.json` under `artifacts/v2/ingest/` for commands, timings,
accounting and resource evidence. No May/June integration or acquisition is
authorized by this result. Stage 1 remains IN_PROGRESS, not production-label PASS.

Previous terminal checkpoint, 2026-10-23: April, May and June are accepted
SOURCE_SNAPSHOT_ONLY collections. June's 5,400-second verification extension
completed all 13,939,717 occurrences, typed/provenance checks, preservation,
zero-reparse cache verification and atomic publication in 2,985.67375419999
charged seconds. Accepted manifest: `data/v2/stage1/june_admission_2/accepted/manifest.json`.
The old uncheckpointed prefix was not reused; 140 new range proofs are durable.
No CSV rows, downloads or reservations were added. Preserve all old failed debt
and stops. See `june_verification_extension_closure.json` and execution report.
Stage 1 remains IN_PROGRESS; historical identity/calendar completeness remain
unverified. No remaining-month, pilot or Stage 2 execution is authorized.

Historical terminal checkpoint: June's separately approved 10-GiB, zero-CSV
continuation exhausted its remaining 3,062.1589809000725-second clock during
full output correspondence. Charge 3,062.2889724000124 seconds including sampled
shutdown overshoot; no refunds or processing allowance remain. Source/identity
proof reuse and prospective output descriptors passed. Typed/cache/publication
did not run; June is unaccepted. No worker remains. See
`artifacts/v2/ingest/june_admission_closure.json` and `next_june_admission_proposal.md`.

The new recovery can reference retained output objects without copying them via
an explicit `output_root` in the same Stage 1 workspace. Both the typed verifier
and manifest-bound legacy reader resolve that root; COMPLETE accounting and
matching manifest hashes remain required. A terminal resource-stop receipt makes
the new admission attempt reader-ineligible even if interruption occurs around
publication. No old accepted manifest or failed receipt is rewritten.

Historical 8-GiB checkpoint: the approved June recovery completed source/identity
authentication and full new-version finalization, then stopped typed verification
at the 8-GiB June disk boundary. It is not accepted. Source/identity/finalization
proofs survive; an output hash descriptor and completed typed/cache/publication
proofs do not. No CSV reparse occurred. Preserve all failed files and counters.
Use `june_finalization_closure.json` / `june_finalization_execution.md`; the older
runtime checkpoint below remains historical. Further real processing requires a
physical-budget decision; unused time is not authority to exceed the disk cap.

April and May source snapshots are accepted. The verification-only May extension
passed within 1,800 seconds without reparsing CSV rows. June subsequently stopped
at its existing 3,600-second limit during output finalization and is not accepted.
Its six source members/5,384,468 rows have a durable pre-finalization checkpoint;
partial output and stale receipts remain preserved. No download, other month,
Stage 2 or production forecasting is authorized. The canonical plan and ADRs remain
authoritative. See `may_verification_extension_execution.md` for current execution;
the older stopped checkpoints below are historical. Current closure is
`may_verification_extension_closure.json`; no further source processing is allowed
under the exhausted June clock. Its 5,390,000 reservations are never refunded.

## Previous incremental checkpoint — May BLOCKED, June NOT_STARTED

Updated 2026-10-22: the owner-approved fresh May comparison passed all 4,694,878
source rows and five member EOF/hash/CRC checks, with exactly 4,699,000 new
reservations. A bounded-key correction independently compared every source,
outcome and endpoint value across 8,555,249 April–May occurrences. The remaining
failure is runtime: the process stopped during final preserved-file hashing
after typed manifest verification, before saving a candidate or checking cache.
No May CSV reparse is needed. Source proof is durable; field comparison is an
observed result, not a saved process-issued output checkpoint or accepted manifest.
Old failures/source output bytes stay preserved. The original missing anchor is
still historical; the fresh proof is newly earned, not backdated. See
may_comparison_closure.json and the verification-only next-step proposal.

`python -B -m src.v2.data.cached_batches --execute-approved-may-june` was executed
once. Its closed accounting refuses another launch. Parent manifests authenticate
immutable canonical source inputs; versioned collection outputs quarantine every
late conflicting variant without changing earlier snapshots or reparsing old ZIPs.
The finalizer streams from disk-backed identity state and preserves independent
endpoint quality, provisional timestamps, NULL production eligibility and FALSE
linked-trip replay eligibility. No production station validity is inferred.

The original May attempt failed at an unbounded logical hash sort after parsing/output
construction, with 4,699,000 new reservations. Bounded ordinal-range hashing fixes
that defect without increasing spill capacity. New ingestion durably pins source
cache hashes/member EOF receipts before finalization. The actual failed May run
did not have this checkpoint, so it cannot be accepted from current hashes alone.
The verification-only continuation is unexecuted and refuses missing original
anchors before activating an addendum. Independent duplicate verification derives
its classes from authenticated source occurrences, not producer SQLite decisions.

Preserve original FAILED_NO_RETRY receipts and candidate Parquet. Do not execute
the continuation command or June until the explicit fresh May source-comparison
resource amendment is approved and its proof passes. See
`artifacts/v2/ingest/may_june_closure.json` and `next_stage1_batch_proposal.md`.
No retry, reparse, debt refund or resource increase is implied by these interfaces.

## Commands and environments

The original initial authentic attempt is FAILED_NO_RETRY and was BLOCKED before manifest
publication. The commands below document interfaces, not a next-action sequence.
Do not rerun them against the closed namespace. Verification-only recovery needs
separate authorization and must preserve the executed transformation lineage.

From the repository root, use the existing `.venv-v2` environment:

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.cli source-audit --config configs/v2/sources.json
.venv-v2/Scripts/python.exe -B -m src.v2.cli ingest --config configs/v2/sources.json --months 2026-04 --report artifacts/v2/ingest/initial_ingest.json
.venv-v2/Scripts/python.exe -B -m src.v2.cli verify-ingest --config configs/v2/sources.json --run-id april_initial --report artifacts/v2/ingest/cache_verification.json
```

These are operator commands, not authorization for repeated source experiments.
The execution log records which were actually run. Metadata audit hashes the
archive but does not claim member EOF. All commands use the same durable clock;
ingest on an accepted identical snapshot verifies a cache hit without decoding
source records. `verify-ingest` cannot create an ingestion. It authenticates the
accepted manifest against accounting and checks artifact hashes, counts, unique
provenance, exactly one endpoint per direction, partition membership, UTC buckets,
typed nulls and independent Arrow samples.

The environments remain unchanged: `.venv` runs existing V1/Stage 0 regressions;
`.venv-v2` supplies the installed columnar libraries. Bare full-suite collection
currently needs a unified environment that is not authorized in this batch.
Document exclusions and combined coverage; never silently skip missing imports.

## Private outputs and publication

`data/v2/stage1/april_initial/` contains durable accounting, a SQLite identity
ledger, staged records and `accepted/`. Only `accepted/manifest.json` commits
verified output. Uncommitted files, pending candidates and failed namespaces
must not be consumed. Raw/private outputs stay Git-ignored; small aggregate
evidence is separate under `artifacts/v2/ingest/`.

Canonical Parquet is partitioned by source month, not event time or direction.
Each trip retains raw JSON values, raw timestamps, typed UTC instants/candidates,
raw string station IDs, validated numeric coordinates, reason flags and exact
archive/member/logical-record provenance. Station versions and production
endpoint eligibility remain NULL; replay eligibility is false. A CANONICAL row
means structurally usable trip data, not historically validated production truth.

The occurrence ledger assigns exactly one outcome per source record: CANONICAL,
QUARANTINED, MISSING_RIDE_ID, CONFLICTING_RIDE_ID or EXACT_DUPLICATE. A late conflict
quarantines every occurrence with that ID. Duplicate-content overlap within a
conflicting group is reported separately and must not be added to outcome totals.
Missing ride IDs never collapse unrelated records.

The raw directional quality ledger includes every source occurrence, including
duplicates and quarantines. Its assignment counts/rates use that explicit
denominator, not an inferred population of historically valid station demand.
It distinguishes missing/invalid IDs from historical validity not yet verified.
It preserves independent endpoint candidates and timestamp uncertainty, without
inventing stations, zero counts, external trips or service intervals.

## Limits and failure handling

The registry fixes one cached ZIP, zero network requests, five million reserved
rows, 3,600 cumulative processing seconds, 2 GiB process-tree RSS and 4 GiB private
disk. Disk reserve is 10 GiB. Launch requires 1 GiB available RAM; runtime stops
below 512 MiB. Member/aggregate decompression and ratio limits are checked before
reading, then member bytes/hash/CRC are checked at EOF. Two seconds per operation
are additionally charged for startup/report I/O. Unused row reservations remain
charged. Stage 0 accounting is never reused or modified.

A failed, active, corrupt or stale-writer state fails closed. Preserve the entire
namespace and request a separately authorized recovery; no automatic source
reparse or row-level resume is implemented. Synthetic fresh-namespace rebuilds
prove deterministic logical results. A changed source/transformation requires
a new authorized immutable namespace; target-independent canonical artifacts
are not invalidated merely by a downstream mapping change.

Full Stage 1 remains incomplete until the approved historical window is ingested
and verified. Historical station validity, contributing-calendar coverage and
production-target baseline conditions still apply before affected Stage 3/4 work.

## Historical failure and cache-first source inventory

The initial final-provenance join exceeded its internal 1 GB temporary spill cap.
Exact provenance checks now run in bounded ordinal ranges; the same synthetic
resource-stress test passes without raising a ceiling. This corrected verifier
has not run against the retained authentic candidate, which remains unaccepted.
No normal cache hit is possible without an accepted, accounting-anchored manifest.

The owner-requested local audit is recorded separately in
`artifacts/v2/ingest/local_cache_audit.json`. It used no source-row decoding,
extraction, downloads, database writes or ingestion retry. April integrity was
reused from Stage 0 after rechecking its identical ZIP hash; May/June members were
streamed to EOF for CRC/SHA and header checks. This is not row-quality admission.

`artifacts/v2/ingest/source_inventory.json` contains exactly 24 unique source
months, October 2024–September 2026. April, May and June originals are cached;
21 complete archives remain required in the inspected local project. Partial
November/March samples do not count. Before any future source download, consult
this inventory and revalidate the pinned cache; reuse an identical valid original.
Preserve old hashes if an upstream month is later revised rather than overwriting
provenance. The current ingestion registry remains April-only; this audit does
not authorize or automatically register a May/June ingestion batch.

All three local sizes match the previously recorded official listing. Original
retrieval receipts, provider checksums and remote byte identity remain unverified.
Snapshot integrity is not evidence of complete contributing-calendar coverage,
historical station validity or production labels. Never substitute V1 station-hour
aggregates, predictions, model outputs or partial samples for original V2 trips.

## Verification-only recovery and module ownership

The owner subsequently approved one recovery of retained April output, not another
ingestion attempt. Its pinned grant is recovery_authorization.json in the Stage 1
evidence directory. The sole real-data entry point for that grant is:

```powershell
.venv-v2/Scripts/python.exe -B -m src.v2.cli recover-ingest --execute-approved-april-recovery --report artifacts/v2/ingest/recovery_result.json
```

This one authorized attempt has now stopped BLOCKED; no manifest or cache reuse
was accepted. Do not repeat this command. The new namespace is created exclusively; failure
closes it without resetting old or new debt. The original april_initial directory
is read-only to the recovery implementation. Retained outputs are not rebuilt.
Only byte-identical Parquet copies may be published after all verification passes.

| Module | Responsibility | Deliberate exclusion |
| --- | --- | --- |
| contracts/archive.py and trip.py | Typed source, resource and canonical-row interfaces | No downloads or station-history inference |
| data/archive.py and zipstream.py | Bounded pinned-source admission, streaming and EOF provenance | No model/target eligibility |
| data/canonical.py | Independent endpoint parsing and reason-coded canonical structure | No invented historical station validity |
| data/ingest.py | One-attempt accounting, disk-backed reconciliation, manifest verification/publication | No automatic failed-run retry |
| data/recovery.py | Verification-only recovery lifecycle and independent retained-data proof | No CSV reader, rebuilding, training or ingestion fallback |
| cli.py | Explicit authorization, pinned paths and operator commands | No implicit scope/resource expansion |

The existing timestamp classifier, guards and atomic JSON writer are reused from
the accepted Stage 0 helpers; their logic is not copied into another implementation.
Only Stage 1 modules exist here. There is no speculative Stage 2–8 tree, orchestration
service, dependency or new CI workflow.

Recovery separates two identities: the original transformation/snapshot hash and
the current verification-code hashes. It first checks the original executable
backup, unchanged transformation dependencies and code equivalence outside the
corrected verifier. It must reproduce the failed run's original snapshot key.
It does not relabel old candidates with a new parser hash.

An acceptance-time-pinned Stage 0 raw fingerprint ledger can independently check the retained raw
record identities, content and member ordinals. Every saved canonical row is
revalidated against the authenticated original transformation, using retained
JSON rather than parsing source CSV trips. Exact bounded checks compare candidate
canonical, occurrence and directional-quality values with those verified rows.
Existing manifest checks then enforce complete counts, unique provenance, UTC
types/buckets, unresolved production NULLs and hashes. The corrected protocol keeps
the descriptor private and accounting PENDING_CACHE_CHECK while a fresh durable
candidate read verifies zero-reparse reuse. Only then may the manifest and COMPLETE
acceptance anchor be published. Consumers require both the manifest hash and a
matching COMPLETE receipt; a manifest alone is insufficient. Abrupt termination
before cache verification leaves no accepted manifest. These corrections have
synthetic proof only; no authentic recovery success is implied.

Local storage remains explicit:

```text
data/raw/                              original monthly ZIPs, unchanged
data/v2/stage0/                        accepted independent raw-reference ledger
data/v2/stage1/april_initial/           original failed receipt/staging/candidate, preserved
data/v2/stage1/april_recovery_1/        new recovery receipt/reference index/accepted manifest
artifacts/v2/ingest/                    small aggregate evidence, no raw trip payloads
```

All private roots remain Git-ignored. The aggregate Stage 1 disk/RSS/clock and
free-space guards include the retained initial folder and new recovery outputs.
The failed clock and audit reservation carry forward; parsing reservations never
reset. A recovered initial batch is still not full Stage 1 PASS, production-target
admission, historical inventory or permission for another month or Stage 2.

The stopped attempt lacked an acceptance-time hash for its full reference ledger.
Older ledger pins are for different failed directories. A current hash cannot be
backdated or silently adopted. Current recovery code refuses an absent/changed
reference pin before admission. The old interrupted receipt is preserved, with
terminal liveness and conservative cumulative debt in recovery_closure.json.
The executed source is backed up separately from the subsequent synthetic fixes.

## Separately authorized fresh-source verification

`src/v2/data/source_verify.py` provides the one-shot command
`python -B -m src.v2.data.source_verify --execute-approved-april-stream`.
It requires the pinned fresh verification grant, uses only the registered April
ZIP and creates an exclusive new workspace. An existing workspace refuses retry.
This operation is now consumed; the command is documented for traceability, not
as permission to run it again.

It reuses streaming, canonicalization, original-recipe authentication and manifest
verification. Fresh typed Arrow batches authenticate every retained staging field;
independent duplicate classification then checks all retained canonical/quarantine,
occurrence and directional-ledger values. The fast unique-ID path requires an
actual count/distinct proof; nonunique IDs use the same conflict-first classification
as ingestion. Only verified byte-identical Parquet copies are published, after a
private zero-reparse cache check. No historical Stage 0 reference hash is invented.

The owner authorized 3,864,000 additional reservations with a 7,728,000 cumulative
Stage 1 ceiling. Existing failed debt and conservative recovery clock carry forward,
with all RAM/disk/free-space/time limits unchanged. Durable reservations precede
CSV decoding, including unused EOF allowances; no refund occurs. In-memory parsed
progress is checkpointed with reservations. On abrupt exit, the last durable
parsed count is a lower bound, while reservations and the runtime upper bound
remain binding. Pending atomic writes are preserved rather than overwritten.

Observed result: all 3,860,371 rows, four verified member EOFs and 7,720,742 endpoint
records reconcile. Accepted namespace: `data/v2/stage1/april_fresh_verify_1/`.
Initial April batch PASS does not admit production station identities, prove
calendar-window coverage, upgrade Stage 0, or authorize any further source month.

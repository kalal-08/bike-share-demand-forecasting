# May/June source-once cleanup proposal — no deletion authority

## Refreshed metadata-only checkpoint — 2026-10-24

`completion_cleanup_dry_run.json` refreshed all six exact spill file lengths:
their combined logical size remains 347,668,480 bytes. The existing dry-run
helper conservatively classifies all six as `KEEP_DEPENDENCY` against the selected
accepted-manifest and preservation-authority references. This is not proof that
each spill is required by an operational reader; the complete transitive census
is still NOT_VERIFIED. Certified deletable bytes remain zero.

June's source-once worker is live, so a no-active-worker cleanup prerequisite is
not satisfied. Nothing was deleted, relocated or credited back to accounting.
Any future release must check legacy-reader compatibility as well as preservation
pins; a source-once acceptance does not silently release legacy obligations.

The performance investigation also found expensive repeated metadata censuses
over more than 28,000 Stage 1 files. After acceptance, separately inventory owned
synthetic-test fixture files as possible disposable scratch, retaining test code,
results, interruption receipts, executed-code backups and cumulative counters.
Their exact file census, dependency status and savings are not established here;
do not delete a test/cache directory based on its name or move it to hide costs.
Future batch authority should explicitly define post-acceptance scratch ownership
and retention rather than retaining unlimited fixture/spill copies or silently
relaxing resource checks.

Date: 2026-10-23. This is a dependency/approval proposal, not a cleanup command.
All paths below are relative to the repository unless stated otherwise.

## Required retention

| Class | Treatment | Dependency / reason |
| --- | --- | --- |
| Original ZIPs | KEEP | Immutable source provenance and future reproducibility; no acquisition/deletion authorized. |
| April original canonical and May/June retained staging source objects | KEEP_DEPENDENCY | Accepted `canonical_inputs` and the new source-once monthly objects reference these files directly. A staging filename does not make a file disposable. |
| Accepted legacy projection files | KEEP | Independent migration oracles, historical reproduction and existing preservation requirements. No blanket supersession authorized. |
| New monthly identity deltas and pinned parent generations | KEEP_DEPENDENCY | Every manifest-bound reader needs the immutable identity chain. |
| Source proofs, quality/provenance evidence, manifests and descriptors | KEEP_DEPENDENCY | Required authentication, interpretation, recovery and release-rights lineage. |
| Executed-code backups and private checkpoints | KEEP | Historical transformation and checkpoint authentication; no obsolete-backup classification based on age alone. |
| Resource/failure accounting and receipts | KEEP | Cumulative charges are never reset or refunded by cleanup. |
| Batch-owned spill/scratch/test artifacts | REVIEW AFTER ACCEPTANCE | Candidate only after proving no reader, recovery, preservation or provenance dependency. |

In particular, `june_admission_2/accepted/manifest.json` references outputs under
`data/v2/stage1/june_finalize_1/accepted`. Never delete that earlier namespace by
its historical failure status.

## Exact retained June spill candidates

Base directory: `data/v2/stage1/june_finalize_1/duckdb_tmp/`.

| Exact filename | Observed logical bytes |
| --- | ---: |
| `duckdb_temp_storage_DEFAULT-0.tmp` | 231,473,152 |
| `duckdb_temp_storage_S128K-0.tmp` | 103,940,096 |
| `duckdb_temp_storage_S160K-0.tmp` | 819,200 |
| `duckdb_temp_storage_S32K-0.tmp` | 1,671,168 |
| `duckdb_temp_storage_S64K-0.tmp` | 1,310,720 |
| `duckdb_temp_storage_S96K-0.tmp` | 8,454,144 |
| Total candidate saving | 347,668,480 |

The exact first filename occurs in historical authorization/frozen preservation
records, including `june_admission_authorization.json`, April pilot authorities and
the current preservation inventory. These are preservation dependencies even if
the spill is not an accepted data input. Removing it without a scoped retention
amendment could invalidate later preservation checks. The other five files need
the same individual reference and ownership review before deletion approval.

Certified safe-to-delete bytes at this checkpoint: **0**. Potential candidate
saving is logical file length, not a guarantee of physical allocation reclaimed.
No savings from full failed datasets or backups are assumed.

A metadata-only comparison of the accepted April, May and June manifests found
no repeated output SHA-256 values across those snapshots. Similar filenames or
logically related projections therefore do not establish identical disposable
copies. This comparison used recorded descriptors, not a fresh all-file byte
authentication or a complete census of every cache/backup.

## Proposed timing and future bounded policy

1. Finish May/June acceptance, authenticated cache reuse and recovery evidence.
2. At a no-active-worker checkpoint, enumerate exact files, ownership and current
   size/hash; resolve all transitive manifest, `canonical_inputs`, reader, cache,
   recovery, executed-code and preservation references. Caller-selected JSON
   references alone do not establish a complete dependency census.
3. Present an exact-path approval request for legacy candidates. Explicitly
   release only their closed-file preservation obligations; retain the original
   historical receipts and recorded hashes unchanged.
4. For future acquisition batches, request advance authority for disposable files
   registered to a particular new batch namespace, only after that month's
   acceptance and dependency/recovery checks. This policy is proposed, not active.
5. A cleanup implementation must reject roots/directories, paths outside the
   approved workspace, junctions/symlinks, unknown ownership and live writer locks.
   Recheck the path/file identity before deletion and record the exact outcome.
6. Test dry-run non-mutation, dependency refusal, Windows path confinement,
   interrupted cleanup and repeat invocation with absent files. No deletion may
   refund reservations, elapsed processing or historical peak measurements.

Current May/June authority permits **dry-run proposals only**. Current available
disk does not make legacy deletion a prerequisite for this integration.

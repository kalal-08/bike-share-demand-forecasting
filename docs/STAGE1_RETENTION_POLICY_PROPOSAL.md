# Stage 1 post-acceptance scratch retention policy

Status: PROPOSED — separate owner approval is required for future batches.

Current scoped exception: the owner separately approved and completed the
October-only registered-scratch policy in ADR-0010's 2026-10-24 addendum.
It removed 1,380 synthetic bulk files / 22,391,541 bytes after acceptance and
cache/dependency checks; raw/real data, code and accounting remain. See
`artifacts/v2/ingest/october_pilot_report.md`. This does not approve future monthly
cleanup or release any legacy obligation. The following initial-grant description
is historical; the proposed future policy and six-spill release still need approval.

The initial 2026-10-24 cleanup authorization permitted individually verified
disposable files in existing Stage 1 workspaces. It does not authorize October
ingestion, future monthly cleanup or changes to ADR-0010 preservation obligations.
The existing `cleanup_dry_run` interface remains non-mutating.

## Proposed future rule

A separately approved monthly grant may register exact disposable files before
creation, or a narrowly bounded batch-owned scratch namespace with explicit
allowed artifact kinds. Registration is not itself deletion eligibility.

After atomic acceptance, output authentication, zero-source-reparse cache
verification, durable recovery evidence and closed writers, the batch may remove
only registered disposable files that pass a fresh dependency and preservation
check. No additional routine confirmation is needed within that approved policy.

Required checks:

1. Resolve each exact file under the approved boundary; reject roots, directories,
   junctions, symlinks, reparse points, hard-link uncertainty and path escapes.
2. Establish ownership, file identity, size and hash. Refuse unexpected or changed
   files, rather than treating an entire scratch directory as disposable.
3. Check explicit accepted manifests, canonical inputs, parent identities, legacy
   aliases, code lineage, caches, recovery checkpoints and preservation receipts.
   A historical command reference is not automatically a live input dependency;
   an explicit file-preservation obligation still requires a separate release.
4. Confirm no relevant worker/writer is active. Use exclusive file access to
   refuse files held by another process; do not close applications or kill workers.
5. Persist the exact-file deletion intent before removing the checked object.
   Record the outcome, size and identity. An uncertain outcome stops the batch
   for journal reconciliation, not a blind retry or a second savings credit.
6. Verify protected pins and existing reader/cache access after cleanup. Record
   measured retained bytes and free space separately from lifetime accounting.

Always retain original raw archives, accepted real monthly objects, required
legacy snapshots, identity generations, source proofs, required quality and
recovery evidence, frozen code, and all authorization/resource/failure receipts.
Unclassified files remain untouched. No age-based or filename-based deletion is
allowed. The words staging, cache, failed, old or backup confer no deletion right.

Deleting approved scratch may reduce current retained bytes; it never refunds
cumulative rows, downloads, failed attempts, runtime or historical peak records.

## Existing protected June files: proposed release wording

The six spill files under `data/v2/stage1/june_finalize_1/duckdb_tmp/` total
347,668,480 logical bytes. Existing preservation inventories name them. They are
not released by the current exact-file cleanup authorization. If their complete
operational/recovery dependency checks pass, a separate owner decision could say:

> Release only the file-retention obligations for the following six closed
> spill files. Preserve their historical hashes, inventories, failure records
> and cumulative accounting unchanged. Authorize exact-file removal only after
> fresh no-writer, identity, path and dependency checks. Do not remove any other
> file, namespace, accepted object or checkpoint.

- `duckdb_temp_storage_DEFAULT-0.tmp`
- `duckdb_temp_storage_S128K-0.tmp`
- `duckdb_temp_storage_S160K-0.tmp`
- `duckdb_temp_storage_S32K-0.tmp`
- `duckdb_temp_storage_S64K-0.tmp`
- `duckdb_temp_storage_S96K-0.tmp`

This wording is a proposal, not an applied retention amendment. Other failed
identities, backups and unverified fixture roots require their own dependency
and preservation assessment; they are not covered by this six-file release.

## Minimal canonical amendment, only after approval

Append a scoped exception to ADR-0010 and canonical F/P2, without removing their
historical preservation clauses:

> Separately owner-approved batch retention manifests may authorize removal of
> registered disposable scratch after acceptance and the checks in the approved
> retention policy. Protected data, lineage, required recovery dependencies and
> all cumulative failure/resource receipts remain immutable. Existing explicit
> preservation obligations require individual release. Dry runs alone authorize
> no deletion, and this exception grants no acquisition or later-stage authority.

Until approved, future execution prompts must explicitly request this policy
and any applicable amendment; no automatic future cleanup is enabled.

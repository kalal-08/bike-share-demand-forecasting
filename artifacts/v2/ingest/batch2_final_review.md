# Batch 2 final independent review

Date: 2026-10-26. Scope: March–October 2025 source-once ingestion and bounded
recovery, authentication, caching, cleanup and final reporting. Read-only review;
no source processing, tests, downloads or Git mutations by the reviewer.

## Findings

Critical: 0. Important: 0. Minor: 0. No unresolved implementation finding.

The review inspected current working files, including untracked V2 files, rather
than an empty HEAD-to-HEAD diff. Capsules v1–v7 matched their preflight hashes;
embedded file lengths/hashes validated, and v3–v7 retained predecessor links.
Original accepted-manifest fingerprints, baseline inventory and predecessor-result
pins matched the original preflight. All eight monthly budgets were COMPLETE and
closed, with matching manifest hashes. August retained 31 reused verification
partitions and its failed-attempt accounting.

Reviewed code included `collections.py` identity/conflict generations, independent
endpoint and provenance behavior, `stage1_batch1.py` limits/reconciliation,
`stage1_batch2_august_recovery.py` retained-proof recovery, final reporting and
the private post-regression exact-file cleanup/authentication driver.

The reviewer found stable duplicate representatives, preservation of conflicting
variants and missing-ID occurrences, pinned old-generation readers, separate
August recovery accounting, honest missing-telemetry reporting, and bounded
dependency-checked cleanup consistent with the approved scope.

## Declined to judge

- Final regression success and actual post-test authentication/cleanup: these
  were still executing with the primary agent and require their own receipts.
- Raw ZIP, Parquet and SQLite contents: no real-data scans were performed by the
  reviewer; independent executed proofs remain the evidence for those claims.
- Continuous physical-limit compliance and missing v4 heavy-phase telemetry:
  persisted samples do not establish continuous measurements.
- Historical station validity, calendar completeness and provider timestamp or
  checksum confirmation: intentionally unresolved under SOURCE_SNAPSHOT_ONLY.

Disposition: all exclusions are retained as explicit limitations or separate
final gates, not silently treated as verified. Ready to finish those gates;
this review alone is not Batch 2 completion or full Stage 1/Stage 0 PASS.

## Subsequent primary-agent correction

Post-test cleanup exposed one additional narrow bug: empty diagnostic strings
were interpreted as an existing owner-root path, conservatively blocking all
disposable cleanup. A failing numerical dependency-set fixture reproduced it;
the shared collector now ignores blank strings while retaining explicit root
and real-file references. Seventy-five focused regressions passed afterward.
This correction and updated final receipt selection were validated by the
primary agent, not misrepresented as a second independent review.

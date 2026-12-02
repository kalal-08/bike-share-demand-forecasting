# June checkpoint-based completion proposal

Status: PROPOSED ONLY; no further processing is authorized by this file.

April and May source snapshots are accepted. June reached EOF for all six members,
5,384,468 rows and 5,390,000 reservations, then stopped during finalization. Its
source checkpoint is pinned as
`991316f38287e21780eb5a0b6ad08682c35b4b2f08a203dec145d3ce1954fd55`.
There is no accepted/candidate June manifest or cache verification. Partial output
is not complete; the expected 13,939,717 collection occurrences are input counts,
not verified output counts. No June CSV reparse or download is needed or proposed.

## Proposed owner decision

Authorize one checkpoint-based finalization/verification attempt with **zero
additional CSV rows, zero downloads and no physical-limit increase**, capped at
**4,800 additional June processing seconds**. This is a proposed safety ceiling,
not a demonstrated minimum or guarantee. Carry the full watchdog charge of
3,600.1882486999966 seconds; the amended June ceiling would be
8,400.188248699997 seconds. May's unused extension must not be borrowed.

Keep June rows 6,500,000, cumulative rows 23,626,000, RSS 2 GiB, June disk 8 GiB,
combined additional disk 14 GiB, total retained disk 18 GiB, free disk 10 GiB,
start RAM 1 GiB and runtime RAM 512 MiB. Current reservations remain 5,390,000 June /
22,516,000 cumulative; no reset/refund or another CSV scan. Current retained disk
is 11,526,329,634 bytes. Failed/partial output stays included in these limits.

## Preparation and execution after approval

1. Preserve every old receipt, resource stop, stale lock and partial file. Create
   separate extension accounting and frozen code pins. Verify no writer is alive.
2. Authenticate the source checkpoint, parent manifest and actual canonical input
   bytes within the new clock. A matching small checkpoint receipt alone does not
   reauthenticate those large files. Reuse the completed source conversion/member
   proofs. Do not decode June, May or April CSV again.
3. Profile the finalizer with synthetic data first. Fix only demonstrated scoped
   defects/bottlenecks. Cached identity seeding cost 1,135.7 seconds and parsing
   1,540.8 seconds; do not unnecessarily repeat them. The existing identity ledger
   lacks a pre-finalization hash pin: prove correspondence against authenticated
   caches or independently derive identities, rather than trust its existence.
4. Partial Parquet is not append-resumable without valid footers and exact proven
   completed ranges. Rebuild only unproven derived output in a new version while
   preserving failed files. Preflight the temporary plus final footprint; stop for
   a precise storage decision if it cannot fit unchanged caps. No whole-history
   copies or deletion of failure evidence to manufacture space.
5. Persist authenticated phase checkpoints before expensive later checks. Complete
   duplicate/conflict, endpoint and output reconciliation, typed/hash checks, one
   zero-source-reparse cache check and atomic publication within the new clock.
   Include authentication, recovery and publication—not just transformation—in
   per-operation timings and cumulative debt.
6. Stop after June. No other month, Stage 2, training, PostgreSQL writes, dependency
   changes or Git mutations. Full Stage 1 PASS still requires the approved history.

## Basis and uncertainty

June spent 108.388860499952 seconds on parent authentication, 1,135.7303667999804
on cached identities and 1,540.7707030000165 on conversion/writes. Roughly 800
remaining seconds did not finish finalization. A complete derived rebuild may be
needed because the interrupted writer did not finish its Parquet files. The
proposed cap includes finalization plus authentication/verification/cache costs;
no additional real-data trial was performed to prove its sufficiency. Synthetic
optimization and footprint checks should precede a separately approved run.

Historical station validity, calendar completeness, full-history integrity and
artifact-specific release rights remain unverified later-stage conditions.

# May/June source-once integration — measured-cost proposal only

Date: 2026-10-23. April source-once pilot PASS; no other-month execution is
authorized. Stages 0–8, V1, accepted legacy snapshots and all scientific gates
remain unchanged. This supersedes provisional cached-integration timing estimates
in `source_once_followon_proposal.md`, not the canonical roadmap.

## Measured basis

April: 3,860,371 occurrences; identity plus independent verification
3,706.2950001 seconds; full logical equivalence 2,020.0114833 seconds. End-to-end
new worker clock was 5,825.9692973 seconds. Hashing, descriptor work, publication
and cache authentication are real costs, not free finalization. Do not reuse a
parsing-only budget or extrapolate the short failed identity prefix.

Accepted manifests report May cumulative 8,555,249 occurrences, hence
**4,694,878** new May records; June cumulative 13,939,717, hence **5,384,468** new
June records. These counts came from existing manifests; no May/June trip rows
were processed for this proposal.

## Proposed separately authorized budgets

| Bound | May integration | June integration |
| --- | ---: | ---: |
| Additional CSV rows/reservations/downloads | 0 | 0 |
| Total execution seconds, including tests and recovery | 14,400 | 21,600 |
| Identity allocation | 1,610,612,736 bytes | 2,147,483,648 bytes |
| Rollback reservation | 3 GiB | 4 GiB |
| DuckDB spill | 1 GiB | 1 GiB |
| New monthly integration disk, including failures | 8 GiB | 10 GiB |

Potential combined grant: **36,000 seconds** and **18 GiB** cumulative additional
integration disk, with separate durable monthly ledgers. A combined approval could
allow June automatically after May passes, without routine monthly confirmation.
RSS stays 2 GiB aggregate, free disk at least 10 GiB, available RAM at least 1 GiB
before launch and 512 MiB during execution. Proposed aggregate Stage 1 retained
cap: **36 GiB**; additional cap: **34 GiB** against the original 3,123,535,560-byte
baseline. All old snapshots, failed pilot files and current accepted April data
remain counted. These larger limits are proposals, not amendments already applied.

Budget derivation is explicit, not a measured May/June throughput claim:

- May identity estimate: April identity phase times 4,694,878 / 3,860,371 times
  an **assumed 1.25 parent-lookup factor**: about 5,634 seconds. Full legacy-output
  comparison scales to about 4,477 seconds for 8,555,249 occurrences.
- June identity estimate uses **assumed 1.5 parent-lookup factor**: about 7,754
  seconds. Full comparison scales to about 7,294 seconds for 13,939,717 occurrences.
- Add 250/300 seconds for bridge/authentication/reader/publication overhead, then
  at least 25% recovery headroom. Round upward to 4/6 hours, not downward to fit
  a previously advertised envelope. Tests and interrupted work must fit those totals.

Parent-chain behavior, cache compatibility and allocator sizes remain estimates.
Preflight must reserve the worst-case object, identity, rollback, spill and buffers
before allocation. If a phase cannot fit, stop; no automatic resource extension.

## Prerequisites before any build

1. Authenticate an all-occurrence input object for each month and its original
   transformation/provenance. A reduced canonical partition from a later collection
   omits conflicting variants and is not sufficient. Sparse occurrence metadata
   is not a substitute for missing original raw JSON.
2. Verify retained staging caches' member hashes, original timestamps, canonical
   fields and global occurrence indices. Do not assume unfinished staging has
   final provenance. Any supported derivation needs a versioned envelope and
   approved scope; unsupported proof is BLOCKED, never a fabricated backfill.
3. Preserve existing record indices and first-admitted representatives. Validate
   each monthly logical ordering descriptor before identity allocation, with
   parent-consistent starting ordinal. Do not renumber to hide gaps.
4. Pin a new source envelope and budget gate; preserve the original accepted
   manifest and prior failed receipts. Count failed and new files together.
5. Declare exactly one initial build per month. An uncheckpointed output is not
   automatic rebuild authority. Authenticated completed phases may resume without
   another CSV parse or duplicate reservation.

## Acceptance and stop

Reuse `publish_collection`, the manifest-bound reader and existing engines.
Authenticate the parent generation and every monthly object. Preserve all exact
duplicate occurrences and all late conflicting variants; apply pinned decisions
consistently across every projection. Compare the complete May/June logical
collection against its independently accepted legacy snapshot, then authenticate
cache reuse and atomic publication. No repeated whole-history Parquet copies.

Record phase costs and retention/temporary/RSS peaks. May must pass before June.
Routine scoped fixes may proceed within an approved grant, but integrity failure,
unsupported provenance, exhausted budgets or another initial-build requirement
must stop. No cleanup, raw CSV parsing, acquisition, training, dependencies,
PostgreSQL, Git mutation or Stage 2 is included.

## Remaining 21 months

The 24-month inventory is unchanged: three archives cached, 21 still required.
Existing recorded missing payload is 15,253,342,419 bytes, not newly refreshed
official availability. No remaining-month download is approved here.

April proves the source-once logical path, not 24-month scale. The previous
2-hour typical / 4-hour large / 10-hour final-window and 52–94-hour overall
envelopes remain uncalibrated and must not be activated. Current exact checks
already took about 97 minutes for a cached 3.86M-row month without CSV ingestion.
An eventual 6M-row ordinary month needs more headroom than a parsing-only two-hour
budget. Recalibrate from May/June parent-chain measurements plus actual ingestion
cost before proposing queue tiers or a final full-history verification budget.

Keep one active month plus at most one queued archive; reuse authenticated ZIPs;
separate downloaded bytes, retained raw storage, new monthly objects, immutable
deltas and peak active scratch. Full-history scans should occur only where an
actual correctness gate requires them. Any future proof reuse must retain source,
parser, timezone, quality and reader bindings; do not optimize by dropping checks.

Smallest next owner scope: approve zero-CSV May/June integration with the explicit
budgets above, after authenticating their complete retained monthly inputs.
No manual intervention is presently required for April, and no automatic
continuation follows this proposal.

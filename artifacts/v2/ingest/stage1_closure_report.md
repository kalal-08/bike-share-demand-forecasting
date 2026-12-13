# Stage 1 final closure and admission audit

Date: 2026-10-28. Verdict: **PASS for Stage 1 canonical-source ingestion**.
Data scope remains **SOURCE_SNAPSHOT_ONLY**. Stage 0 remains CONDITIONAL_PASS;
Stage 2 is NOT_STARTED and requires separate owner authorization.

## Acceptance interpretation

The canonical master plan Section F defines Stage 1's objective as ingestion of
the frozen official sources with reason-coded evidence. Its gate requires
archive/DST tests, complete row/exclusion reconciliation, byte integrity and V1
preservation. These requirements are satisfied by authenticated Batch 3 evidence
plus the focused closure checks below. Section G explicitly owns historical
mapping, UTC station-hours, cohort and missing-versus-zero rules. Section E item
14 and the Phase 2 amendment register require production identity, contributing
coverage and target eligibility before affected Stage 3/4 admission. Closing
Section F does not certify those later outputs or upgrade Stage 0.

No scientific definition, architecture, quality gate or stage ownership was
changed. No Stage 1 CONDITIONAL_PASS exception was invented.

## Requirement-to-evidence matrix

| Requirement | Approved reference | Evidence | Result / remaining owner |
| --- | --- | --- | --- |
| Frozen 24-month inventory | C1; F integrity gate | `batch3_inventory.json`: Oct 2024–Sep 2026, 24 raw files and accepted months | PASS |
| ZIP/member hashes, CRC, headers, EOF and provenance | C1; F archive/stream work | Linked source proofs and member receipts authenticated in `batch3_validation.json` | PASS; prior byte proofs reused |
| Raw timestamps, provisional UTC and quarantine | C3; ADR-0006 | Accepted policy hashes, preserved raw fields, prior real-source evidence; focused DST tests | PASS for approved provisional interpretation; provider confirmation remains false |
| Typed canonical occurrences and independent endpoint quality | C2; ADR-0007; F | Existing exact reconciliation and private directional quality ledgers; typed-output verification receipts | PASS for source candidates; historical production identity is not inferred |
| Duplicate/conflict and occurrence accounting | C2; ADR-0010 | Pinned identity chain, 32 partition proofs per new generation and reconciled collection outcomes | PASS; no new identity scan |
| Source-once objects, stable identities and pinned readers | ADR-0010; P2 | Immutable monthly objects, SQLite deltas, existing legacy/cache/reader tests and closed receipts | PASS; unaffected canonical caches retained |
| Atomic publication and recovery | F; ADR-0010 | Accepted COMPLETE anchors, frozen code lineage, source/budget proofs and interruption tests | PASS; historical failures preserved |
| Resource/failure accounting | Approved grants; F/P2 | 100,743,000 cumulative reservations, linked authorizations and sampled resource history | PASS; closed counters/grants unchanged |
| Supported ingestion/audit/verification paths | F CLI requirement | Existing authorized batch runner and legacy April CLI; new pinned collection receipt mode | PASS; ingestion permissions not expanded |
| V1 preservation | F gate; repository AGENTS | Batch 3 preservation: 315 baseline files, none missing; original manifest pins; prior 113 V1 tests | PASS; no V1 code, SQL, metrics or DB changes |
| Archive partition provenance | C1; C3 | Each occurrence retains source archive/month/member/ordinal; event timestamps remain independent | PASS for provenance; provider event-partition semantics NOT_VERIFIED |
| Event-window completeness and historically valid station-hours | C4; G; E item 14 | `calendar_window_complete=NOT_VERIFIED`, production eligibility NULL | NOT_VERIFIED; Stage 2 evidence/quality-state work, prerequisite for affected Stage 3/4 artifacts |

## Collection population

| Mutually exclusive occurrence outcome | Count |
| --- | ---: |
| CANONICAL | 92,076,567 |
| EXACT_DUPLICATE | 483 |
| CONFLICTING_RIDE_ID | 58 |
| QUARANTINED | 8,886 |
| Total source occurrences | 92,085,994 |

These are occurrence classifications, not distinct ride-ID counts. Directional
quality flags overlap and have separate direction/time/duplicate denominators;
they must not be summed into this row-outcome table. All previous exclusions and
required conflicting variants remain preserved.

## Coverage and downstream restrictions

The 24 monthly source snapshots are internally verified. Their filenames and
source-month provenance do not establish a provider rule that all event times
belong to that calendar month. No new temporal scan or minimum/maximum calculation
was performed. Departures depend on start endpoints and arrivals on end endpoints;
cross-month rides may contribute outside their archive's labelled month.

Neither complete event-time coverage for a requested window nor historical
station validity is certified. No interior window is assumed safe solely because
24 filenames are contiguous. Stage 2 must retain these unknowns, obtain the
necessary evidence and propagate unresolved coverage into NULL/ineligible
station-hours. Stage 3/4 production artifacts remain blocked where that evidence
is missing. No adjacent-month download or new partition assumption is authorized.

## Minimal closure implementation and checks

`src/v2/data/admission.py` adds bounded, read-only receipt verification. The
existing `verify-ingest` CLI now accepts an explicit manifest SHA-256 and a
trusted accepted validation SHA-256. It authenticates small JSON proofs, COMPLETE
anchors, policy bindings, month/population reconciliation and 48 payload
descriptors. Payload existence, size and modification time are checked against
the prior authentication checkpoint; payload bytes are not reread or rehashed.
The output explicitly distinguishes reused payload proofs from fresh byte
verification. Changed payload metadata fails closed and requires separately
authorized verification; no ingestion fallback exists.

Legacy April commands and their authorization guards remain unchanged. Mixing
legacy ingestion options into receipt mode is rejected. This adapter is not a
general download/ingestion authorization or a replacement for the full reader.

Fresh final focused command:

```powershell
.venv-v2/Scripts/python.exe -B -m pytest tests/v2/test_cli.py tests/v2/test_archive.py tests/v2/test_dst.py -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/closure_20261028/t3
```

Result: **42 passed in 1.96 seconds**. Cases cover ingestion non-entry, no payload
hashing, bad pins, malformed/incomplete proofs, stopped budgets, payload drift,
unsafe paths, conflicting options, legacy guards and the original archive/DST
gate. An initial test invocation had an absent temporary-parent directory
(1 passed, 16 setup errors); creating the new closure workspace corrected the
harness. The intermediate CLI-only run passed 17 tests. No production source
attempt failed or restarted during closure.

The real collection receipt command passed: 24 months, 92,085,994 occurrences,
48 payload descriptors, zero payload bytes rehashed and zero CSV rows parsed.
See `STAGE1_INGESTION.md` for the pinned command. Batch 3's 336 V2 / 113 V1
regressions, independent identity comparisons and final byte authentication were
reused for unchanged ingestion/reader/time code; they were not rerun as closure
tests. New receipt verification does not invalidate parsed-object caches.

## Storage ownership

The Phase 2 architecture (pp. 57–61, 77–78), ratified through ADR-0009, and
ADR-0010 already establish local columnar processing and source-once ownership.
Raw ZIPs remain local immutable originals. Canonical occurrences remain monthly
Parquet; identity/conflict generations remain immutable SQLite deltas; JSON
manifests pin both. Future station-history/hour, feature and prediction datasets
remain versioned local analytical artifacts. PostgreSQL is preserved for V1 and
optional local derived serving, not a Stage 1 dependency. A selected station-hour
mirror may be proposed later if justified; duplicating all canonical trips is
not required or authorized.

Stage 7 consumes finite, versioned, rights-cleared catalog/result exports with
genuine client-side selection. Raw/private analytical artifacts are not mirrored
wholesale to GitHub or a database. The static frontend requires no continuously
running DB/API; arbitrary live queries or solver runs are outside static scope.
Host, tile, rights and public-pack size gates remain later requirements under
the zero-mandatory-recurring-cost contract.

## Resources, preservation and next action

This closure used local code/documentation edits, small synthetic fixtures and
bounded JSON/metadata reads only. Receipt reads are bounded to 8 MiB per file,
32 MiB total and a checked 30-second operation limit. No real CSV rows, Parquet
rows or SQLite identity rows were scanned. No old grant was reopened, no failure
refunded, and no accepted manifest, accounting record or frozen capsule changed.
Closure evidence is recorded separately from the closed Batch 3 allowance.
No cleanup, dependency change, PostgreSQL write, Git mutation or deployment ran.

Stage 1 PASS permits proposing Stage 2, not executing it. The smallest next
proposal is historical station-identity and contributing-window evidence with
quality-aware station-hour design, bounded separately and preserving production
NULLs until eligibility is demonstrated. No owner amendment is required for the
storage clarification or this Stage 1 verdict; any new archive-partition
assumption, scientific gate change, DB migration or processing budget would
require explicit approval.

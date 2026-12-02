# Stage 5 Batch 1 completion

Batch 1 is complete for synthetic simulator mechanics only. Stage 5 remains IN_PROGRESS; no authentic replay or full-stage PASS is claimed.

## Implementation and contract traceability

- `src/v2/contracts/scenario.py`: frozen integer synthetic inventory/capacity, UTC half-open horizon, separate planning and evaluation lineage.
- `src/v2/operations/events.py`: bounded linked-trip admission; pinned identity decisions, explicit exclusion provenance, unknown endpoints excluded rather than fabricated external flows, pre-origin transit denominator.
- `src/v2/operations/simulation.py`: deterministic diversion-only replay; suppressed rejected-rental returns; internal transit, regional entry/exit and event-level conservation/capacity checks.
- `src/v2/operations/validation.py`: independently reconstructs events and inventory transitions from admitted trip facts. Reference fixtures supply numerical correctness evidence; agreement alone is not proof.
- `src/v2/operations/artifacts.py`: immutable hash-bound synthetic outputs; accepted cache path, fail-closed leases, retained-result recovery and dependency-specific implementation invalidation.
- `src/v2/operations/compatibility.py`: 24-month JSON manifest/schema/reader/acceptance metadata audit. No Parquet payload/footer or identity database is opened.
- `scripts/stage5_synthetic.py`: two fixed toy examples, normal publication/cache checks, metadata audit and owner-review sheet.

## Validation

The exact focused command in `batch1_closure.json` passed **37 tests in 7.79 seconds**. Coverage includes zero/full capacities, ghost returns, external flow, late returns, half-open boundaries, both tie orders, missing/ambiguous inputs, provenance, corrupted ledgers, randomized reference conservation, cache invalidation, interrupted publication, ownership/path guards and metadata-only chain checks. No full-suite rerun was needed because existing production paths were not modified.

Publication completed successfully. Canonical final stock is A=1/B=1; the boundary/diversion fixture finishes A=0/B=1, with external_in=1 and external_out=2. The latter excludes one ongoing arrival out of four otherwise eligible arrivals (25%); unknown assignments remain excluded. Both immutable manifests and zero-replay accepted cache paths were checked. The independent final code review found no important gaps.

All 24 months are COMPATIBLE_METADATA_ONLY. Fresh payload hashes, physical schemas, identity decisions, trip-level quality, calendar coverage and monthly replay remain NOT_VERIFIED by this audit. February authentic replay is still proposed, not executed; the seasonal/DST windows in the amended kickoff are Stage 6 proposals only.

## Resource accounting

Cumulative synthetic execution: 66.840/1800 seconds, including failed attempts. Synthetic operator reservations: 41,721/1,000,000. Metadata/authentication reservations: 5,671,652/67,108,864 bytes. Authentic rows, bytes and identity queries: zero. Peak observed aggregate RSS: 54,849,536 bytes; peak guarded local workspace: 835,813 bytes. These monitor samples are not proof of an instantaneous unsampled maximum. Persisted code and small public evidence sit outside the workspace disk census; the closure inventory records their sizes separately.

No counter reset, cleanup, download, dependency change, database write or Git mutation occurred. All 460 preexisting small-file fingerprints matched before the explicitly authorized handoff edits. Failed setup/test evidence remains retained.

## Remaining work

Owner accepted both traces on 2026-11-06; see `owner_trace_acceptance.json`. The original closure receipt remains historical. Batch 2 requires separate authorization for the bounded February authentic extraction/event cache under the existing kickoff; do not interpret this synthetic PASS as processing authority. Batch 3 owns cached authentic sensitivity checks, full Stage 5 acceptance and eligible post-acceptance cleanup. Stage 6 is not started.

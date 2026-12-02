# June verification extension — 2026-10-23

## Authorization and preflight

The owner approved up to 5,400 additional June-only verification seconds, zero
CSV reparsing, downloads or new row reservations, and unchanged physical limits.
The frozen authorization is `june_verification_extension_authorization.json`.
Preserve the original June clock of 8,400.318240199937 seconds and Stage 1 clock
of 19,187.597926199785 seconds. Amended ceilings are 13,800.318240199937 and
24,587.597926199785 seconds respectively. Ten seconds are conservatively reserved
for the metadata/pin preflight; interpreter launch and all authentic verification
are charged to the same allowance. Synthetic tests are reported separately.

Branch and HEAD match `stage/0-admission` / `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`.
No Python/DuckDB worker remained at preflight. All 60 original receipt pins match.
The old admission receipts and two pre-edit verifier backups are separately pinned.
Available RAM: 7,686,721,536 bytes; free disk: 129,419,210,752 bytes; retained Stage 1:
16,225,378,582 bytes. Launch rechecks the resource guards. No old grant is rewritten.

## Recovery assessment and workload

The old 11.5-million stdout progress is not a durable range or complete phase
proof. The full 13,939,717-occurrence comparison must restart at row 1. Reuse the
authenticated source/identity proof, output descriptor and 193,446,956-byte
identity reference; do not re-export or copy whole outputs. The new descriptor
records the new verifier lineage prospectively, not as original producer evidence.

The observed old rate is approximately 3,856 occurrences/second. A linear full
comparison projection is about 3,615 seconds (60.25 minutes), not a proven bound.
Reserve an estimated 600 seconds each for typed verification and the independent
cache read, 140 seconds for authentication/preservation/publication, ten seconds
for preflight and 435 seconds of contingency. These total 5,400 seconds. Typed
and cache costs were not measured in the failed run; the grant is not a guarantee.

The old SQL re-evaluated the wide source/identity join for each output check.
The revised verifier materializes only the current bounded 100,000-row batch
once. A durable, accounting-pinned range checkpoint is saved only after all
canonical, occurrence and directional values for that range pass. Its scope
binds the output descriptor and frozen verifier; the descriptor binds source
and output hashes. Changing scope, range coverage or counts fails closed.
Partial SQL work or stdout messages never become completed range proofs.

## Synthetic validation

The new range test failed on the missing interface before implementation, then
passed. It covers exact duplicate/conflict/missing-ID counts, interruption after
durability, resumption, wrong scope and malformed ranges. The identity-reuse
fixture initially failed because it attempted a rebuild, then passed with no
new export. Related tests: 30 passed in 35.84 seconds. Full V2: 138 passed in
110.66 seconds. Final focused source/admission tests: 19 passed in 29.10 seconds.
Separate original/Stage 0 environment: 113 passed in 19.25 seconds. `git diff
--check` passed with preexisting CRLF warnings only. No dependencies changed.

## Execution

```powershell
.venv-v2/Scripts/python.exe -B -X faulthandler -m src.v2.data.june_admit --execute-approved-june-admission --extension-90-minutes
```

Not yet accepted at creation. Terminal closure and authenticated accepted
accounting determine the result. Preserve every failed receipt and resource
stop, and do not execute the remaining 21 months or Stage 2.

## Terminal result — accepted, source snapshot only

Session 20917 exited 0. All 140 newly completed ranges, aggregate outcomes,
directional quality and the logical digest reconcile. Typed verification and the
independent zero-source-reparse cache read passed before atomic publication.
The accepted manifest is `data/v2/stage1/june_admission_2/accepted/manifest.json`,
SHA-256 `d5d42f24c5e3a3c349f09bd6316bed8f327952b168fb4d8bad323216e3e21dde`.
Its COMPLETE accounting authenticates the manifest and references existing
Parquet in place; the failed producer/admission receipts were not overwritten.

The three-month collection contains 13,939,717 occurrences, reconciled as
13,939,176 canonical rides + 483 exact-duplicate occurrences + 58 quarantined
conflicting occurrences belonging to 29 ride IDs. There are 27,879,434 directional
quality records. Missing station assignments remain separately recorded:
7,535 departures and 36,258 arrivals, with all-occurrence directional denominators.
June itself contributes 5,384,468 source/canonical rides. Its existing six-member
EOF/CRC/hash/source proof was authenticated, not reparsed. No new source rows,
reservations, downloads or additional months were processed.

Measured operation costs under the same clock:

| Operation | Seconds |
| --- | ---: |
| Current execution-lineage authentication | 0.021346 |
| Original source/parent/recipe proof authentication | 25.503806 |
| Current output-descriptor authentication | 10.826765 |
| Reuse existing identity export | 0.573862 |
| Full field/range/aggregate/logical-digest correspondence | 2,386.424835 |
| Typed manifest verification | 254.728409 |
| Preservation and lineage reauthentication | 67.580188 |
| Independent cache verification | 227.601425 |
| Atomic manifest publication | 0.124160 |

The terminal worker clock is 2,975.673752599978 seconds; the conservative preflight
reservation adds ten seconds. Total new charge is **2,985.67375419999 seconds
(49.761229 minutes)**. The phase table is not the whole clock: startup, accounting,
durable checkpoint writes and closing I/O are also charged. All previous failures
remain: June cumulative 11,385.991994399927 seconds; Stage 1 cumulative
22,173.271680399776 seconds. Reservations stay 5,390,000 June / 22,516,000 total.
Unused June-only time is 2,414.32624580001 seconds; it is not transferable authority.

Sampled aggregate processing RSS peaked at 1,692,553,216 bytes; sampled June
footprint at 8,825,353,119 bytes. Minimum available RAM was 4,845,838,336 bytes and
minimum free disk 129,381,097,472 bytes. Sampled total retained Stage 1 peaked at
16,228,128,550 bytes; after the small terminal receipt it is 16,228,129,038 bytes.
These are sampled peaks/final measurements, not a mathematical claim that every
instantaneous allocation was observed. No resource guard triggered in this run;
worst-case phase-space reservations remained binding. The new namespace retains
2,750,456 bytes in 152 files and does not duplicate the large output objects.

All 71 old receipt/backup pins, 22 current code pins and 17 original executed-code
versions match. All 239 preexisting private file sizes match. All three old
resource-stop records remain in place. The old numeric timestamp precision issue
is not relabeled as an exact timestamp proof. No worker remains; branch/HEAD and
empty Git index are unchanged. Original V1 tracked source/tests/SQL/CI/README and
requirements have no diff. No manual cleanup, installation or Git mutation ran.

## Why previous budgets failed

1. The remaining 3,062-second grant was smaller than the projected old full
   comparison alone (~3,615 seconds), before aggregate hashing, typed/cache reads,
   reauthentication and publication. Parsing speed was not an end-to-end budget.
2. The verifier repeated the wide source/identity join across checks. Bounded
   materialization now removes that repetition without dropping any fields.
   The new complete correspondence took 2,386 seconds; the old incomplete phase
   consumed 2,982 seconds. This is observed execution evidence, not a controlled
   hardware benchmark or a guaranteed speedup for future months.
3. The old 11.5M stdout prefix had no durable range proof and could not be safely
   reused. This run restarted at row 1 and saved 140 authenticated checkpoints.
4. Earlier physical planning underestimated coexisting retained inputs, new full
   outputs and spill under the 8-GiB monthly cap. The approved 10-GiB amendment
   addressed that separate boundary without deleting evidence or hiding debt.
5. June added 5.38M rides, but verification covered the 13.94M cumulative
   collection. Repeating legacy whole-history work for each later month grows
   increasingly expensive. More timeout alone does not fix that scaling pattern.

No new source corruption or dataset defect was demonstrated by those boundaries.

## Required changes before the remaining 21 months

Keep the nine-stage roadmap and scientific gates unchanged. First complete the
separately authorized authentic source-once legacy-proof/budget bridge and the
proposed April-only zero-CSV pilot in `remaining21_execution_plan.md`. Verify
immutable monthly objects, pinned identity/conflict generations, old-generation
reproducibility, reader reconciliation and recovery without whole-history copies.
Do not claim the synthetic library alone proves authentic migration or capacity.

Use pilot measurements to budget parsing, identity/conflict work, logical digest,
typed/cache reads, all file authentication, publication and recovery separately.
Persist useful phase/range proofs before the next expensive operation. Reserve
at least the proposed 25% explicit recovery/finalization headroom, and distinguish
active-month disk from all retained generations. The provisional 2–4-hour and
80-GiB queue envelopes remain proposals, not proven bounds or execution grants.

Use the exact 24-month inventory: three cached original archives, 21 still
required. Acquire through the proposed authenticated rolling queue only after
approval, rechecking caches first. No cleanup is implied. Avoid revalidating or
materializing every old wide row at each admission; the approved source-once
reader/conflict contract and final full-window gate must still be demonstrated.

Stage 0 remains CONDITIONAL_PASS and Stage 1 IN_PROGRESS, not full PASS.
Historical station validity, contributing-calendar coverage, production-target
baseline admission and provider confirmations remain unresolved as recorded.
No Stage 2 or remaining-month execution was performed.

## Exact changed files

- Code: `src/v2/data/june_admit.py`, `src/v2/data/source_verify.py`.
- Tests: `tests/v2/test_june_admission.py`, `tests/v2/test_source_verification.py`.
- Evidence: new `june_verification_extension_authorization.json`, this report,
  `june_verification_extension_closure.json`, `june_verification_extension_validation.json`
  and operator-generated `2026-06_extension_result.json` under `artifacts/v2/ingest/`.
- Current records: `stage1_verdict.json`, `source_inventory.json`,
  `remaining21_execution_plan.md`, `remaining21_budget_proposal.md`,
  `next_june_admission_proposal.md` in that same evidence directory.
- Documentation: `docs/HANDOFF.md`, `docs/PROJECT_STATUS.md`,
  `docs/VERIFICATION_LOG.md`, `docs/STAGE1_INGESTION.md` and the canonical plan's
  execution note only. No ADR, scientific definition or stage gate changed.
- Ignored local files: the 152-file `data/v2/stage1/june_admission_2` namespace;
  pre-edit verifier and pre-update verdict/inventory backups under
  `data/v2/implementation/june-extension-20261023/`. No user data was deleted.

# May/June source-once integration execution ledger

Authority: owner-submitted `pasted-text-1.txt`, recorded in
`may_june_source_once_authorization.json`. The May and June grants are separate;
completed April accounting and all source-row reservations remain immutable.

## Preflight

- Existing goal resumed; no duplicate goal created.
- Branch/HEAD match `stage/0-admission` /
  `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; index empty.
- No Python worker or source-once writer lock observed before implementation.
- April pilot closure and current status/handoff agree on SOURCE_SNAPSHOT_ONLY
  acceptance. No production-target or full Stage 1 admission is inferred.
- Read ADR-0010, existing source-once library, April adapter, guard, verification
  helpers and relevant fixtures. Reuse them rather than creating another engine.
- Ruling: retain the existing branch and use Stage 1 private namespaces for
  receipts and fixtures; no new worktree, commits, cleanup or Git mutations.
- Ruling: implement inline. Task-specific authorization governs resource limits
  and overrides generic workflow suggestions to commit or delete workspaces.

## Next task

Authenticate both retained monthly input objects and their original proof chains
under durable monthly accounting before allocating any identity. Complete EOF
evidence must not be inferred from an unfinished staging filename or file hash.

No May/June source-once identity build has started.

## Retained-input preflight completed

Both monthly candidate hashes match the independently accepted legacy manifests.
The original parser/transform files were located and authenticated. Member EOF,
CRC/hash receipts and row populations reconcile at the metadata level:

- May: 4,694,878 rows, 4,695 row groups, first sampled index 3,860,372.
- June: 5,384,468 rows, 5,385 row groups, first sampled index 8,555,250.
- Both bounded first-row samples carry finalized source-member hashes.
- Full per-record canonical/provenance and cross-month verification is pending.

Durable source proofs and separate preflight closures exist in the new monthly
namespaces. Preflight runtime was approximately 31.67 May seconds and 29.79 June
seconds; final clock reconciliation must use the larger closure measurements.
The 600-second synthetic reservation is charged once to May, without refunds.
An initial operator-script import failure is preserved and charged two seconds;
invocation through repository-root `runpy` corrected it before source processing.

## Implementation and regression evidence

- Admission and monthly disk isolation fixtures were observed failing before the
  adapter existed, then passed.
- The migration verifier now checks canonical, occurrence, quarantine and both
  directional-quality projections against an independent legacy fixture with
  exact duplicates, late conflicts and a missing ride ID. Exact expected counts
  are 6 occurrences, 2 canonical, 3 quarantine and 12 quality rows.
- A bounded-file-reader regression exposed one Parquet footer reopen per row
  group. This is material for 4,695/5,385-group inputs. Reusing one current file
  preserves rows, group bounds, logical ordinals and original member provenance.
- April's executed `collections.py` is retained under
  `source_once_april_pilot_2/executed/collections.py`, authenticated SHA-256
  `4fb86c36e2995feec727c8b37a9b2f17d044c38fb501b3d12413ba87111e1518`.
- Two short expected-red import checks ran directly without the aggregate
  watchdog. Their RAM peaks are NOT_VERIFIED; they produced no real-source work.
  They remain covered by the unrefunded 600-second synthetic reservation. All
  subsequent broader tests use the watchdog. Do not backfill missing telemetry.
- Final V2 regressions passed 166 tests in 166.05 pytest seconds; V1/Stage 0
  passed 113 tests in 31.14 pytest seconds in the separate existing environment.
  Guarded synthetic runtime across ten closures is 410.79129260010086 seconds;
  a further conservative 40 seconds covers startup and short unmonitored red
  checks. Both fit the 600-second reservation, which remains charged in full.

Ruling: reuse the existing monthly Parquet objects directly. No normalization
copy is indicated by preflight; identity construction still validates every row.
Ruling: preserve the reader's semantics and fix only repeated metadata decoding;
parsed artifacts and the approved scientific target are unchanged.

## Authentic build continuation

The adapter is ready to execute one May build followed by June after May PASS.
Launch/state/closure files in each private monthly namespace are authoritative
for worker ownership and remaining accounting. Do not launch a second process
based only on missing console output or a stale status summary.

## Preallocation guard correction

The first real worker was confirmed live (PID 26392) but had not allocated any
identity or library accounting file. A measured secondary monthly directory walk
took about one second and expired the primary guard's sampling throttle, causing
repeated scans during small-file authentication. The owned worker was stopped
before any identity build; its frozen code and launch are retained.

`attempt-001-closure.json` conservatively charges 249.42170880001504 seconds,
including stop/receipt latency, without refunds. The closed charge was
883.0901624999242 seconds. An additional 300 seconds is reserved for scoped guard
regressions from the existing May grant, increasing synthetic reservation to 900
and the current May charge to 1,183.0901624999242 seconds. May's 14,400-second and
combined 36,000-second ceilings are unchanged. Interrupted peak telemetry was not
durably captured and is NOT_VERIFIED, not reconstructed from a later sample.

A regression reproduced the secondary metadata census. The shared guard now
exposes per-owned-path sizes from its existing single traversal; the monthly
adapter consumes those values rather than walking the same tree again. Existing
frozen code remains untouched. A preallocation-only code revision must preserve
the old fingerprint and may not proceed if identity allocation/proofs already
exist. The first broad reruns reproduced a Windows native access violation
(`3221225477`) in the deliberate `os._exit` manifest fixture. A focused rerun
passed, but the failure recurred in a full run. Exact native DLL cause remains
NOT_VERIFIED. The Windows fixture now uses `TerminateProcess` at the same durable
boundaries, retaining exact exit code 83 and every recovery/fail-closed assertion;
it does not accept arbitrary native failures. The original test file is retained
and authenticated in the monthly namespace.

Final guarded V2 run: **167 passed**, 165.52 pytest seconds. Earlier guarded
V1/Stage 0 run: **113 passed**, 31.14 pytest seconds in the existing separate
environment. An additional 300-second test reservation brings total synthetic
reservation to 1,200 seconds within the unchanged May 14,400-second grant.
The current pre-resume May charge is 1,483.0901624999242 seconds, including every
closed attempt and the full synthetic reservation. No refund or initial identity
build has occurred. Proceed with the preallocation-only lineage revision and
the single approved build, then automatic June continuation after acceptance.

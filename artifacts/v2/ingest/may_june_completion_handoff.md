# May/June source-once completion handoff

Date: 2026-10-24. Scope: the owner's completion-authorized May-then-June
integration, not the remaining months or full Stage 1 admission.

## Admission evidence

Both months are **SOURCE_ONCE_INTEGRATION_PASS / SOURCE_SNAPSHOT_ONLY**.
Their accepted manifests have been freshly hashed against their result receipts;
outer budgets are COMPLETE and `cache_reuse_verified=true`. No source CSV was
parsed and no new row reservation, download, whole-history copy or cleanup was
performed in this continuation. The original May identity was reused in place;
June used its one approved initial identity build. The worker exited and its
writer lock is absent.

| Exact cumulative projection | Through May | Through June |
| --- | ---: | ---: |
| All retained ride occurrences | 8,555,249 | 13,939,717 |
| Canonical rides | 8,554,708 | 13,939,176 |
| Exact duplicate occurrences | 483 | 483 |
| Conflicting occurrences | 58 | 58 |
| Endpoint-quality rows | 17,110,498 | 27,879,434 |
| Quarantine projection rows | 58 | 58 |
| Raw missing arrival assignments | 22,047 | 36,258 |
| Raw missing departure assignments | 4,381 | 7,535 |
| Exact ordinal ranges verified | 523 | 851 |

The conflicts involve 29 ride IDs. All four projections were compared exactly,
not accepted from matching totals. Counts above are cumulative collection
projections; do not add May and June together. Raw missing-assignment counts are
quality-ledger measures, not proof of historical station validity. Independent
directional endpoint handling, timestamp quarantine and linked-trip replay
restrictions remain unchanged.

Accepted May manifest SHA-256:
`eb59fd468b669b09d96a67f0946f319c43f39d694268fb96f9c98b6c70598502`.
Accepted June manifest SHA-256:
`a577d839a48ba53f0cf3055942f94e4050eef179ee419587d285bbe280db0dc4`.
June pins that exact May parent. Logical content digests:

- May: `25cc4de222ed3ac8785b176f71451f8f3bbf91f1d833b883b7f07125b2c183fa`.
- June: `bcc0651c04a17fb8299a82b711c74bbcd1e8686327dea27f12181d888fdf95f3`.

Small public result receipts: `completion_2026-05_result.json` and
`completion_2026-06_result.json`. Private durable descriptors, range proofs,
independent partition proofs, original code snapshots, failed attempts and
monthly closures remain under the existing ignored Stage 1 namespaces. No
accepted object or original closed grant was replaced.

## Timings, accounting and resources

| Measured phase | May recovery | June |
| --- | ---: | ---: |
| Logical-reader validation | Reused authenticated proof | 56.314 s |
| Identity generation and independent verification | Reused identity; earlier independent operation 1,128.788 s | 2,908.229 s |
| Exact equivalence | Recovery 1,044.808 s, plus preserved interrupted attempt | 4,552.680 s |
| Final output authentication | 5.862 s | 12.395 s |
| Zero-reparse cache verification | 8.501 s | 23.259 s |

May's recovery reused 412 durable SQL comparison ranges. Its prefix was streamed
again to reconstruct the ordered digest/counts; completed SQL checks were not
repeated. Windows boot-estimate drift caused one pre-allocation refusal; strict
monotonic-versus-wall elapsed continuity now protects recovery without resetting
the clock origin. Every interrupted/refused attempt remains chargeable.

Closed accounting before final post-acceptance validation/handoff:

- Earlier Stage 1 debt: 28,817.628142999834 s.
- Closed original May grant: 14,400 s, including its reserved closeout.
- Closed original June charge: 29.78843329998199 s.
- Completion-authorized May: 9,690.749892010936 s.
- Completion-authorized June: 7,563.44400030002 s.
- Cumulative closed total: 60,501.61046861077 s; 22,516,000 source-row
  reservations remain unchanged. No refunds or counter resets occurred.

These are durable, conservative elapsed charges including failures, setup and
recovery gaps, not pure CPU time. Post-acceptance testing has a separate linked
receipt, `source_once_may_runtime_v2/postacceptance-validation-001.json`; final
handoff accounting is recorded separately rather than editing closed ledgers.

Final metered closure receipt:
`data/v2/stage1/source_once_may_runtime_v2/completion-final-handoff-001.json`.
It links both unchanged monthly runtime pins, charges 291.99380839999867 seconds
for monitored validation and 84.04141680000066 additional seconds for metered
handoff, giving 60,877.64569381077 cumulative metered seconds. Earlier read-only
post-acceptance inspection was not instrumented and is explicitly not represented
as measured processing time. No old debt is removed by this telemetry limitation.

At final census, Stage 1 retained 19,893,743,731 logical bytes, including failed
and test artifacts; additional bytes against baseline were 16,770,208,171.
Combined May/June owned namespaces retained 2,528,237,783 bytes; free disk was
134,345,781,248 bytes. These are point-in-time observations, excluding the small
receipt itself and later documentation bytes, not physical allocation guarantees.

June's sampled peak aggregate RSS was 1,506,623,488 bytes; sampled peak owned
May/June integration disk was 2,383,296,797 bytes and owned temporary disk
23,284,821 bytes. Its sampled Stage 1 total peak was 19,748,803,449 bytes, or
16,625,267,889 bytes additional against the original 3,123,535,560-byte baseline.
Minimum sampled free disk was 117,103,775,744 bytes and available RAM
8,541,237,248 bytes. May's recovery peak RSS was 1,265,455,104 bytes; an earlier
interrupted attempt observed 1,557,684,224 bytes. Recovery-only peaks must not be
presented as whole-history peaks.

The inherited `peak_additional_disk_bytes` result field actually reports the
guard-root total; the additional number above is explicitly baseline-subtracted.
Disk values are logical file lengths, not verified NTFS allocated/compressed
bytes. Sampled peaks cannot prove absence of every between-sample transient.
The sampler retained all approved RSS, disk, free-space and available-RAM limits.

The directory-level ownership census reduced a quiescent exact accounting pass
from 7.842 s to 1.898 s with identical counts. Consecutive observed comparison
ranges ran about twice as fast after recovery, but this was not a controlled
whole-month benchmark. No SQL cache/memory increase was enabled.

## Validation and code lineage

Final fresh regression results: **195 V2 tests passed in 257.16 seconds** and
**113 original V1/Stage 0 tests passed in 23.33 seconds**, in their separate
existing environments. The monitored post-acceptance receipt records actual
wrapper elapsed charges, peak aggregate RSS 437,092,352 bytes and Stage 1
logical-byte peak 19,893,742,971 bytes, including retained test fixtures.
`git diff --check` exited 0; only existing LF/CRLF warnings were emitted.
Exact commands are retained in `docs/VERIFICATION_LOG.md` and the private receipt.
Historical failed path-length test runs remain recorded, not relabelled PASS.
The final run uses a short, new owned temporary path instead of changing Windows
settings or deleting old fixtures.

Two post-run sampler compatibility regressions were demonstrated first:
exact-file ownership and a file literally named `duckdb_tmp`. The red run had
two failures and three passes. The narrow fix preserves both classifications
without restoring expensive per-file path ownership checks. These shapes were
not used by the executed May/June namespace-directory ownership; their accepted
data proofs and frozen executed-code lineage are unchanged.

An independent narrow read-only review found no critical or important issue in
the census, clock continuity, May bridge or automatic May-to-June ordering.
It did not rerun tests or independently recompute authentic data projections.

Task implementation files: `src/v2/data/collections.py`,
`src/v2/data/source_once_integration.py`, `src/v2/data/april_pilot.py` and
`scripts/stage1_complete_may_june.py`; relevant tests:
`tests/v2/test_identity_verification.py`, `test_completion_runtime.py`,
`test_pilot_census.py`, and additions to `test_source_once_integration.py`.
Status, handoff, verification and bounded proposal/evidence files are updated
under `docs/` and `artifacts/v2/ingest/`. Existing unrelated dirty files are not
part of this task's changes.

Git remains `stage/0-admission` at
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`; the index is empty and the working
tree remains dirty. No tracked V1 source, original test, SQL, dependency, CI or
README diff was found. No commit, merge or push was performed.

## Next boundary and cleanup

Stage 0 remains CONDITIONAL_PASS, Stage 1 IN_PROGRESS, Stage 2 NOT_STARTED.
Historical station validity and calendar-window completeness remain NOT_VERIFIED.
`NY_WALL_PROVISIONAL_V1` remains OWNER_APPROVED_PROVISIONAL, not provider verified.
These snapshot collections are not production-target labels or measured forecast
skill. No scientific contract, stage count or admission gate changed.

The inventory contains exactly 24 unique target months: three local ZIPs
(April–June 2026) and 21 missing. This continuation did not refresh remote
metadata or independently provider-authenticate archive checksums.

The next smallest proposal is a raw-to-source-once adapter and one 2024-10 pilot,
not 21 legacy cumulative-copy runs. Its proposed 10-million-row / four-hour /
10-GiB owned-disk envelope and two-GiB download ceiling require separate
approval. Costs must include source hashing, parsing, independent checks,
publication and recovery. Larger bounded row groups are a candidate only for
new objects; no compaction of accepted April–June objects is proposed.
See `remaining21_execution_plan.md` for exact ceilings and the execution prompt.

Cleanup remains dry-run only. Six exact June spill paths total 347,668,480 bytes;
all remain conservatively KEEP_DEPENDENCY, with zero certified deletable bytes.
Complete the transitive reader/cache/code/preservation census before authorizing
any exact-path or tightly owned post-acceptance scratch cleanup. No file was
deleted. Existing historical snapshots and source-once outputs coexist.

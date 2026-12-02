# Stage 1 Batch 3 execution report

## Final result — 2026-10-28

**BATCH_3_PASS_SOURCE_SNAPSHOT_ONLY.** All eight authorized months are accepted
and closed; the collection now contains exactly 24 unique source months,
October 2024 through September 2026. Total source occurrences: **92,085,994**.
Batch 3 contributed 26,712,488 occurrences. No Stage 2 work was started.

| Source month | Occurrences | Endpoint records |
| --- | ---: | ---: |
| 2025-11 | 3,417,052 | 6,834,104 |
| 2025-12 | 2,091,620 | 4,183,240 |
| 2026-01 | 1,816,391 | 3,632,782 |
| 2026-02 | 1,219,444 | 2,438,888 |
| 2026-03 | 2,945,753 | 5,891,506 |
| 2026-07 | 4,993,137 | 9,986,274 |
| 2026-08 | 5,246,236 | 10,492,472 |
| 2026-09 | 4,982,855 | 9,965,710 |

Each month has complete member integrity evidence, exact reconciliation, 32
independent identity-partition proofs, authenticated cache reuse and closed
cleanup/handoff receipts. No affected parent decisions were found in this batch.
Synthetic tests cover duplicate/conflicting identities; their absence in this
authentic batch is not a claim that every future archive has none.

Final collection manifest: 2,461 bytes, SHA
`44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`.
The retained September Parquet was reused after the RAM stop. Exactly one
replacement identity build was explicitly approved; no CSV reparse or download
was performed by that recovery. Its charged duration was 8,646.134 seconds,
within the 14,400-second grant. The earlier failed identity remains preserved.

The owner-approved suspension receipt excludes 45,471.691 seconds only from
September's monthly timer. Original budget bytes and timestamps remain linked;
the aggregate deadline and physical limits were not extended. Raw source-parse
wall time was 46,284.031 seconds, including suspension; active parsing was about
812.340 seconds. Failed attempts and unused reservations were not refunded.

The all-closed resume path exposed an uninitialized `raw` variable after
September acceptance. A focused RED reproduced the error; the one-line fix
uses the batch workspace and no monthly raw argument for final cleanup.
Relevant GREEN checks passed 53 tests. No accepted data was rebuilt for this fix.

Fresh final verification:

- `.venv-v2/Scripts/python.exe -B -m pytest tests/v2 data/v2/stage1/batch3_202511_202609/test_september_recovery.py -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch3_202511_202609/tests/f4`: **336 passed**, 297.00 seconds.
- `.venv/Scripts/python.exe -B -m pytest tests --ignore=tests/v2 -q -p no:cacheprovider --tb=short --basetemp=data/v2/stage1/batch3_202511_202609/tests/fv1`: **113 passed**, 23.00 seconds.
- One fresh read-only review: **0 Critical / 0 Important**. One minor historical-document item is recorded in `batch3_final_review.md`.
- One post-test authentication pass: all 24 generations authenticated; genuine parsed-cache hit; **zero CSV rows**, unchanged before/after accounting. Existing exact reconciliation proofs were reused.
- Registered cleanup and post-test dry run: **no eligible disposable files**, zero deletions. Protected data, code, provenance and failure/accounting evidence were retained.
- Preservation check: 315 baseline files, 306 unchanged, nine explicitly authorized changes, zero missing files; original manifest pins preserved. Branch/HEAD remain `stage/0-admission` / `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`. No Git mutations.
- Nineteen approved historical chats were archived; the main chat was preserved.

Cumulative row reservations are **100,743,000**; Batch 3 reservations are
26,739,000 and payload reservations 5,213,276,396 bytes, including failed/unused
charges. Final reporting snapshot: retained Stage 1 logical storage
46,377,865,418 bytes; additional storage over the original baseline
43,254,329,858 bytes; Batch 3 all-path logical storage including companions
14,278,626,756 bytes; free disk 76,380,934,144 bytes. These are logical lengths
and sampled resource observations, not exact NTFS allocation or continuous
physical-peak guarantees. The original September RAM-stop receipt separately
records 475,430,912 available bytes and 571,215,872 sampled processing RSS; the
successful recovery sampled 451,325,952 peak RSS. No history is relabelled as a
clean first attempt.

Authoritative small evidence: `batch3_validation.json`, `batch3_inventory.json`,
`batch3_final_review.md`, and the linked private authorization, checkpoint,
regression and authentication receipts. Stage 0 remains CONDITIONAL_PASS and
Stage 1 remains IN_PROGRESS: historical station validity and contributing-source
calendar completeness are NOT_VERIFIED; production counts remain NULL. Provider
timezone confirmation remains false. Source snapshots do not prove production
forecasting eligibility. No more months or later stages are authorized here.

The dated sections below are preserved historical checkpoints.

## August closed; final September source month active — 2026-10-27

August manifest 2,441 bytes SHA d6c17b4698653df41102ef190a8f9260f83d1548001279f036118193daea22a5
freshly matches closed budget/handoff; cleanup receipt pin authenticates. Closed
epoch 1793123132.3199832. Counts 5,246,236 rows / 10,492,472 endpoints, all CANONICAL,
zero affected parents, production NULL. Closed source snapshots 23/24, cumulative
source rows 87,103,139; cumulative reservations 95,756,000.

August phase timings: source parsing 837.962s; ordering 190.989s; combined identity/
verification 9,667.436s; endpoint reconciliation 320.238s; candidate cache 234.949s;
public cache 115.544s; cleanup/closeout 1,963.849s. All passed. Twenty-three pinned
generation-reader probes and zero-reparse checks passed; no disposable files
eligible/deleted. Closeout guard sampled peak RSS 571,215,872 bytes and retained
Stage 1 peak 44,645,019,993 bytes; these are closeout samples, not all-attempt
continuous telemetry. Initial slice extended 14,400 to 16,200 under existing
21,600 maximum, without new authority. Same PID 37540 began September parent/
metadata/acquisition, pinned to August. No additional months or Stage 2 authorized.


## July accepted/closed; August automatic continuation — 2026-10-27

July closed at epoch 1793109281.951509; accepted manifest 2,461 bytes SHA-256
d8d7c9b431597a9b9d4697011794acfd2fe60607b53d78c16d75e64bdcdbcbba. Closed manifest,
handoff and cleanup pin authenticated. All 32 identity partitions passed with five
reused proofs; exact July counts 4,993,137 rows / 9,986,274 endpoints, all CANONICAL,
zero affected-parent decisions. Production counts remain NULL. Cumulative rows
81,856,903; source snapshot admissions 22/24; reservations remain 90,504,000.

Finalization timings: checkpoint authentication 122.623s; retained ordering 8.281s;
identity/verification 5,129.853s; endpoint reconciliation 290.437s; candidate cache
266.546s; public cache 96.417s; registered cleanup/closeout 1,990.448s. All passed.
Cleanup verified 22 pinned-generation readers, eligible/deleted zero files/bytes.
No new July CSV rows, downloads, source reservations or identity allocation.
Successful post-authentication guard sampled peak RSS 427,831,296 bytes, minimum
available RAM 3,472,125,952, minimum free disk 88,183,021,568, monthly owned peak
2,733,326,502 and retained Stage 1 peak 43,125,806,908 bytes. Initial authentication
and failed guards have separate preserved receipts; these are sampled observations.

Same actual worker PID 37540 continues August automatically under the original
grant. Its parent is the accepted July generation. August parent authentication
passed 148.581s and official metadata 2.304s; acquisition active. No prefetch,
parallel ingestion, cap increase, Stage 2 or Git mutation. Full Batch 3 remains open.


## Approved July time-only finalization launched — 2026-10-27

Owner approved 18,000 additional July-only seconds; first handling 16:54:42 IST,
deadline 21:54:42 IST. Actual worker PID 37540 launched 17:12:39; checkpoint/input
authentication is active. Source counters, physical caps and prior receipts are
unchanged. The minimal adapter recognizes this month-specific grant while retaining
legacy August's 2,400-second ceiling. Reporter labels/continuation now cover Batch 3.
Focused validation: seven observed RED then 74 GREEN; reporter four RED then 49
GREEN; full short-path V2 333 passed in 276.60 seconds; compatible V1 113 passed
in 20.53 seconds; affected entry checks two passed in 0.33 seconds. Initial full
fixture run had five Windows long-path failures, preserved without code/system
workarounds; rerun used short owned fixture path. No verifier/parser/engine edits.
Acceptance remains 21 snapshots pending the real finalization gates.

## July verification runtime boundary — 2026-10-27

Identity completed; verification stopped at its approved forward-time guard,
epoch 1793093902.5633898. PID 34456 is absent. Five complete proofs authenticate
781,251 decisions; partial progress reached 873,751, so 92,500 must be rechecked.
No July acceptance or integrity PASS is claimed. Twenty-seven partitions and all
later reconciliation/authentication/cache/publication/cleanup gates remain.

Combined identity/verification operation: 10,771.490 seconds, FAILED on runtime.
Failure receipt sampled peak RSS 323,690,496 bytes; minimum available RAM
2,069,176,320; minimum free disk 83,983,683,584; monthly owned peak 2,748,505,810;
batch all-path owned peak 8,726,125,367; retained Stage 1 peak 42,821,596,833 bytes.
These samples are not a continuous guarantee. Reservations remain 90,504,000;
new CSV rows zero; accepted snapshots 21. No cleanup or retry executed. Proposed
five-hour finalization is unapproved and changes no physical limits.

## July retained inputs authenticated; recovery in progress — 2026-10-27

Retained input/parent authentication passed in 109.095 seconds; existing logical
ordering reused in 0.011 seconds. Frozen v2 capsule SHA-256
4df1a801f6f590903a5638b8eed2c170dad1f9a7f0870210991a4cade5bf94d1.
Recovery activated without source counter changes or a Parquet copy. The original
failed identity/budget/code evidence remain preserved. Same actual worker PID
34456 is live; no July acceptance is claimed. Twenty-one snapshots remain accepted.


## July recovery launched; not yet accepted — 2026-10-27

Actual worker PID 34456 / creation 1793083003.8523967, launcher 28200, started
hidden at 12:06:43 IST. Input authentication is ACTIVE before replacement
allocation; persistent logs are retained. The original partial identity/budget
are untouched; source counters cannot increase under this recovery authority.
Tests passed: 66 focused (33.76 seconds), 320 V2 (249.35 seconds), 113 compatible
V1/Stage 0 (11.93 seconds). A bare V1-environment test command produced nine V2
collection errors for missing pyarrow/duckdb; the failure receipt remains, and
the successful compatible command excluded tests/v2 already tested separately.
No dependencies changed. Twenty-one snapshots remain accepted; recovery and
remaining August–September/final batch gates are unfinished.


## July recovery approved; synthetic preflight — 2026-10-27

Owner approved the proposed one replacement July build and 12,600 recovery
seconds, zero source rows/downloads and unchanged physical/aggregate limits.
Original allowance, partial identity and interruption debt remain untouched.
New checks: five observed RED tests; 66 focused tests passed in 33.76 seconds.
Full V2 regressions are running. No replacement build has begun at this checkpoint.
The current source-snapshot count remains twenty-one; this is not acceptance.


## Blocked: interrupted July identity build — 2026-10-27

Fresh diagnosis found PID 2652 absent and terminal session 96090 unavailable.
No other task-related Python worker was observed. Last July identity progress
2,822,144 is explicitly non-resumable. The 320,880,640-byte partial identity has
no completion descriptor or verification checkpoint. No July acceptance exists.
Termination cause is NOT_VERIFIED; the last OS boot predates Batch 3.

Twenty-one accepted snapshots remain. Source rows/reservations for July are
4,993,137 / 4,998,000; aggregate new reservations 16,500,000, cumulative 90,504,000,
payload reservations 3,215,910,466 bytes. Original clocks and failed/partial
evidence remain untouched. Small retained proof/parent/code pins authenticated;
large-object hashes and complete identity validity were not newly verified.
No source reparse, download, replacement build, cleanup or Git mutation occurred.
Specific new replacement-build and July-runtime approval is needed; see the
proposed recovery section in batch3_proposal.md. This is not a data-integrity
PASS or FAIL, and the full goal is not complete.


## March accepted; three months remain — 2026-10-27

March's closed handoff authenticated accepted manifest SHA-256
64ea87ba7a85285b8546caf77d7360cd98e58b1c44c8c61754b9cf2fff70ffc2.
Closeout passed in 1,610.335 seconds with twenty-one pinned-reader probes and
zero-source-reparse cache reuse; zero files deleted. Twenty-one accepted snapshots,
76,863,766 cumulative occurrences and 85,506,000 charged reservations. The same
worker continues July under unchanged limits (April–June accepted earlier).
This is SOURCE_SNAPSHOT_ONLY, not full Stage 1 PASS. Three months and final gates remain.


## March verification passed; closeout pending — 2026-10-27

March scan 523.832 seconds; ordering 182.626 seconds; identity and independent
verification 4,174.155 seconds; endpoint reconciliation 179.481 seconds. Source
occurrences/reservations: 2,945,753 / 2,948,000. Endpoint rows: 5,891,506;
affected parent decisions: zero. Candidate/public zero-reparse caches passed
in 182.524 / 107.239 seconds. Closeout is active with 2,700 seconds reserved.
Twenty snapshots remain accepted until March closure. Candidate cumulative
occurrences 76,863,766; production counts remain NULL.


## February accepted; four months remain — 2026-10-27

February's closed handoff authenticated accepted manifest SHA-256
d13a3eb9b995a605b857502ec018758fce3cdbdff9a7474b1a1a4a1aa326b9f8.
Closeout passed in 1,562.378 seconds with twenty pinned-reader probes and
zero-source-reparse cache reuse; zero files deleted. Twenty accepted snapshots,
73,918,013 cumulative occurrences and 82,558,000 charged reservations. The same
worker continues March under unchanged limits. This is SOURCE_SNAPSHOT_ONLY,
not full Stage 1 PASS. Four source months and final batch gates remain.


## February verification passed; closeout pending — 2026-10-27

February scan 294.982 seconds; ordering 167.835 seconds; identity and independent
verification 1,900.795 seconds; endpoint reconciliation 65.192 seconds. Source
occurrences/reservations: 1,219,444 / 1,221,000. Endpoint rows: 2,438,888;
affected parent decisions: zero. Candidate/public zero-reparse caches passed
in 212.586 / 85.701 seconds. Closeout is active with 2,700 seconds reserved.
Nineteen snapshots remain accepted until February closure. Candidate cumulative
occurrences 73,918,013; production counts remain NULL.


## January accepted; five months remain — 2026-10-27

January's closed handoff authenticated accepted manifest SHA-256
1006a8e829c23e0ddccd2a9ea4cace025422bc40b35e10664c4b28ce207e89f6.
Closeout passed in 1,391.992 seconds with nineteen pinned-reader probes and
zero-source-reparse cache reuse; zero files deleted. Nineteen accepted snapshots,
72,698,569 cumulative occurrences and 81,337,000 charged reservations. The same
worker continues February under unchanged limits. This is SOURCE_SNAPSHOT_ONLY,
not full Stage 1 PASS. Five source months and final batch gates remain.


## January verification passed; closeout pending — 2026-10-27

January source scan 372.139 seconds; ordering 175.047 seconds; identity and
independent verification 2,636.970 seconds; exact endpoint reconciliation
124.130 seconds. Source occurrences/reservations: 1,816,391 / 1,818,000.
Endpoint rows: 3,632,782; affected parent decisions: zero. Candidate/public
zero-reparse caches passed in 176.525 / 90.391 seconds. Closeout is active with
2,700 seconds reserved. Eighteen snapshots remain accepted until January closure.
Candidate cumulative occurrences 72,698,569; production counts remain NULL.


## December accepted; six months remain — 2026-10-27

Closed December manifest authenticated, SHA-256
bf8bbd17d8124174d0150a532289a4c72ccc927e4700fcdf23c9088fbb883d7a.
Closeout passed in 1,236.877 seconds with eighteen pinned-reader probes and
zero-reparse cache reuse; zero deletions. Total accepted snapshots: eighteen.
Cumulative source occurrences: 70,882,178; charged reservations: 79,519,000.
Same sequential worker continues January; no resource or source-attempt increase.
Full batch acceptance remains pending all six remaining months and final gates.


## December verification passed; closeout pending — 2026-10-27

December: 2,091,620 occurrences / 2,094,000 reservations; three members EOF/CRC
passed. Identity and independent verification passed in 2,694.200 seconds;
exact endpoint reconciliation passed in 134.313 seconds for 4,183,240 endpoints,
with zero affected parent decisions. Candidate/public zero-reparse caches passed
in 170.805 / 83.058 seconds. Monthly closeout is active with 2,700 seconds reserved.
Seventeen snapshots remain counted accepted pending the closed December handoff.
This remains SOURCE_SNAPSHOT_ONLY, not production-target or full Stage 1 PASS.


## November accepted; December active — 2026-10-26

The closed November handoff records 3,417,052 occurrences, 3,421,000 charged
reservations, exact endpoint reconciliation, authenticated cache checks and all
seventeen pinned readers. Closeout passed in 1,156.961 seconds. Cleanup deleted
zero files. Cumulative occurrences/reservations: 68,790,558 / 77,425,000.
Seventeen of 24 snapshots are accepted. December parent authentication passed
in 105.641 seconds and official metadata in 2.457 seconds on the same worker.
Batch 3 remains in progress; historical checkpoints below are not current gates.


## Sequential execution launched — 2026-10-26

Preflight passed: 315 V2 tests (229.50 seconds), 113 compatible V1/Stage 0 tests
(19.41 seconds), 77 focused reservation/queue/recovery tests (10.50 seconds).
Parent authentication and inherited 74,004,000 reservations passed. Source
worker PID 2652 / creation 1793032577.1431515 / terminal session 96090 is active
in November 2025 acquisition after parent/metadata checks passed. The launcher PID 27156 is not a second
worker. Frozen code capsule v1 SHA-256:
4dbe01e5277dd8e899b48bec929ae656b221fcb03845836197314844087ccdbc.

This is a launch checkpoint, not a new accepted month or batch PASS. Sixteen
snapshots remain accepted. Private monthly budgets, source/identity proofs and
closed receipts govern subsequent progress. No connection-reuse benchmark,
prefetch, parallel ingestion, resource expansion or Stage 2 is included.
Historical preflight notes below remain evidence, not outstanding launch gates.

Current checkpoint, 2026-10-26: OWNER_AUTHORIZED_PREFLIGHT, not batch acceptance.
All 19 historical review chats were archived first; the main V2 chat is retained.
The owner's explicit start lifts the previous hold under the exact numeric grant
in `batch3_authorization_v1.json`, with no resource expansion or closed-grant reuse.

The accepted 16-generation parent chain authenticated and inherited reservations
reconcile to 74,004,000. Sixteen of exactly 24 snapshots remain accepted. Batch 3
has no source download or CSV parse at this checkpoint.

The 2,700-second minimum closeout reservation was implemented at the shared guard
boundary. Six expected failing fixtures reproduced the old behavior; 77 focused
regressions then passed in 10.50 seconds. Legacy grants still use 900 seconds,
larger measured estimates are retained, insufficient monthly/aggregate headroom
refuses launch, and no final-handoff reserve or failed debt is refunded.

Full preflight V2 tests are running. Compatible original V1/Stage 0 tests and a
frozen execution capsule are required before the single sequential source worker.
No SQLite connection-reuse optimization/benchmark, verifier materialization
redesign, prefetch or parallel ingestion is authorized.

Planned order: 2025-11, 2025-12, 2026-01, 2026-02, 2026-03, 2026-07, 2026-08,
2026-09. Preserve monthly hashes/CRC/EOF, all occurrences, pinned identity deltas,
exact duplicate/conflict and endpoint reconciliation, zero-reparse caches and
atomic acceptance. Only prospectively registered disposable exact new files may
be cleaned after acceptance; all older artifacts, failures and charges remain.

Stage 0 remains CONDITIONAL_PASS; Stage 1 IN_PROGRESS; Stage 2 NOT_STARTED.
Historical station validity, calendar completeness and production counts remain
unverified/NULL. Twenty-four source snapshots would not waive these gates.

# April/May research pilot — final handoff

Status: **PASS_RESEARCH_PILOT_ONLY**, 2026-10-29. Stage 2 remains **IN_PROGRESS**.
The worker exited with code 0. Final authority is the separate pilot budget and
its authenticated verification receipt. The public summary is
`research_pilot_validation.json`; it is not a full Stage 2 admission receipt.

## Approved scope and preconditions

ADR-0011's source-snapshot recorded-ID direction is active for this one pilot.
Selected source occurrences are the accepted April/May Parquet objects under
final root `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`.
Raw ID `5276.04`, April 15 04:00–06:00Z and May 1 03:00–05:00Z were predeclared.
No physical
station identity or calendar-total completeness is inferred. Original target
counts remain NULL where unsupported. All final identity generations still
govern label duplicates/conflicts; no identity was rebuilt.

The training scope/vintage is independent of this final label vintage. Fixture
proofs show later events, late corrections outside the training source set and
final global conflict flags cannot change frozen training selection. No authentic
training source scan or real cohort freeze belongs to this pilot. All historical
availability remains retrospective, not an actual live-origin data claim.

32 distinct focused synthetic cases are resolved, including DST, independent
quarantine reasons, scope filtering, late conflicts, nonrefundable row/query/hash
caps, typed caching and authenticated checkpoint reuse. The initial 30-pass run
had one Windows recovery-name failure; affected reruns resolved it and added an
invalid-ID distinction case. 89 synthetic seconds are charged. One fresh review
found two Important defects; both reproduced RED, were corrected and rechecked.

## Observed result

April's 3,860,371 and May's 4,694,878 physical Parquet occurrences reached EOF
once: 8,555,249 decoded and reserved in total. Conservative scope filtering
retained 98 occurrences. All 196 directional endpoints reconciled. The pinned
24-generation lookup used 47 SELECTs, 2,332 key-generation probes and returned
98 identity decisions. No identity output was rebuilt.

| UTC hour start | Departures | Arrivals | Research eligibility |
| --- | ---: | ---: | --- |
| 2026-04-15 04:00Z | 4 | 4 | Eligible |
| 2026-04-15 05:00Z | 0 | 0 | Eligible |
| 2026-05-01 03:00Z | 3 | 3 | Eligible |
| 2026-05-01 04:00Z | 1 | 1 | Eligible |

These are counts within the selected source snapshot, not calendar-total demand.
All eight original `completed_trip_count` values remain NULL. No target cell
was rejected or substituted. Synthetic fixtures, rather than these non-DST
windows, demonstrate ambiguity masking and 23/25-hour physical days.

| Endpoint outcome | Departures | Arrivals |
| --- | ---: | ---: |
| Counted | 8 | 8 |
| Exact duplicate, excluded | 8 | 8 |
| Missing station ID, separate ledger | 9 | 66 |
| Outside pilot target | 73 | 16 |
| Total scoped endpoints | 98 | 98 |

The denominator is the conservatively retained scope, not all monthly endpoints;
these values must not be presented as full-month missingness rates. Missing
assignments do not invalidate another ID's recorded count. Replay eligibility
remains false in this pilot, independently of research-count eligibility.

## Accounting and publication

Immutable authorization, live accounting, original code snapshots, scoped ledger,
EOF checkpoints and result descriptors remain private under
`data/v2/stage2/research_pilot_20261028_v1/`. No Stage 1 allowance is reused.
Input authentication is one full pinned-chain pass using existing helpers, not
a trip-row scan of other months. Source decoding remains limited to April/May.
Hash reservations include a conservative 1-GiB control/fixture overhead debt;
completed metered hashes and actual source reads are reported separately.

| Resource or phase | Observed | Approved ceiling |
| --- | ---: | ---: |
| Grant elapsed at final accounting | 6,748.236 seconds | 14,400 seconds |
| Worker runtime | 3,885.845 seconds | Included in the grant |
| Synthetic time charged, including failures | 89 seconds | 600 seconds |
| Input authentication | 2,320.913 seconds | Included in the grant |
| Selected-source scan | 1,558.124 seconds | Included in the grant |
| Scoped reconciliation | 1.150 seconds | Included in the grant |
| Publication | 1.912 seconds | Included in the grant |
| Cache verification | 1.302 seconds | Included in the grant |
| Post-acceptance public read | 1.249 seconds | Included in the grant |
| Aggregate sampled/high-water RSS | 478,908,416 bytes | 2 GiB |
| Sampled peak additional pilot disk | 1,353,174 bytes | 6 GiB |
| Lowest free disk | 74,909,544,448 bytes | At least 10 GiB |
| Lowest available system RAM | 5,010,509,824 bytes | At least 512 MiB during execution |
| Cumulative hash reservations | 27,822,399,055 bytes | 32 GiB |

The grant includes approximately 41 minutes of pre-launch amendment/test work;
that time is not hidden or refunded. Worker measurements were captured before
the final marker; post-acceptance reader verification was separately charged.
The 28,221,881,574 process read-transfer bytes are OS counters, not device traffic
or SQLite cache misses. Disk peaks are sampled; tiny final receipt/control writes
are measured separately at handoff. No failed authentic attempt occurred.

At handoff the retained private pilot tree was 1,369,841 bytes. Conservatively
counting the entire 22 public files, including pre-existing document contents,
added 778,688 bytes of current footprint. These are endpoint inventories, not
claims that every transient allocation was captured by sampling.

Accepted manifest SHA-256:
`3a5735848e0e2a4554a31e59862129db807383f70fc010eca31874b2b64b19db`.
Verification receipt SHA-256:
`667127e65c108a2640d055d099b16b48e4ae22eabf0858862452f3d2f4360ccd`.

Public artifact readers require the matching final acceptance marker and verified
receipt, and reject a resource stop. A manifest by itself is not a pilot PASS.
Source-incomplete or target-uncertain hours remain NULL/ineligible. No new raw
data or row-level ledger is published; derived-summary rights require review
before any later external release.

The zero-source-reparse cache path passed. After the worker stopped, a normal
public reader, without the candidate override, authenticated the final marker,
receipt, ledger and output. It read eight typed rows, preserved eight original
NULL counts and consumed zero additional source-row reservations. Accepted
Stage 1 root and closure-receipt hashes were checked unchanged. No full source
authentication or completed scan was repeated for handoff.

## Contract-to-code traceability and changed files

- `src/v2/data/research.py`: exact source-ID entities, independent endpoint and
  uncertainty treatment, scoped NULL/zero counts, and training-only projection
  before training-local reconciliation. Final-vintage flags are not cohort inputs.
- `src/v2/data/collections.py`: optional durable source/query metering on the
  existing pinned reader/lookup path; default existing callers remain compatible.
- `src/v2/data/station_hour_artifacts.py`: typed research outputs, exact cache
  comparison, shortened authenticated Windows recovery names and final receipt-bound
  public-read acceptance. Original-target publication remains supported.
- `scripts/stage2_research_pilot.py`: single-owner execution, code lineage,
  nonrefundable reservations, bounded scope, EOF/scan proofs and final acceptance.
- `tests/v2/test_research_scope.py`, `test_research_reader.py` and
  `test_research_pilot_controls.py`: exact synthetic counts, later-activity exclusion,
  pinned late conflicts, resource refusal, checkpoint recovery and acceptance gates.
- Documentation: `AGENTS.md`, canonical master plan, Phase 2 amendments, ADR-0007
  supersession note, ADR-0011, `STAGE2_FOUNDATION.md`, `PROJECT_STATUS.md`,
  `HANDOFF.md` and `VERIFICATION_LOG.md`.
- Evidence: current proposal, historical-evidence and lookup-review supersession
  notes, verdict, this report and `research_pilot_validation.json`.

The JSON summary lists all 22 affected public paths and exact test commands.
Private fixtures, original file backups, executed-code copies, scoped row ledger,
Parquet, grants and checkpoints remain ignored/local. Older Stage 0/1 changes
already present in the working tree are not attributed to this revision.
Git remains on `stage/0-admission` at
`f8b86c7141642e7b3f51451bd76b1e5b291ab07b`, with 93 dirty/untracked porcelain
entries. Tracked V1 source/tests/README have no diff. No Git mutation occurred.
Final handoff checks resolved all 32 unique synthetic cases, verified tested
code/contract hashes unchanged, confirmed private storage is ignored and passed
targeted documentation diff checks. No unrelated files were cleaned or repaired.

Executed authentic command:

```powershell
.venv-v2/Scripts/python.exe -B -m scripts.stage2_research_pilot data/v2/stage2/research_pilot_20261028_v1
```

## Measured next-scope proposal, not execution authority

Keep the nine stages. Full Stage 2 still requires the full declared research
source scope, authentic training-only cohort reconciliation/freeze, full panel,
compact provenance-linked quality accounting and exact directional reconciliation.
The provisional thresholds have not demonstrated feasibility on authentic
training data. No original physical-identity/calendar-total fact is newly proved.

Before proposing that grant, bound the training-only reconciliation and compact
ledger storage using the existing immutable objects. Do not reuse the final
global identity flags to save cohort-selection work. A small synthetic benchmark
of guard/check cadence and needed-column projection is worthwhile: input hashing
took 38.7 minutes, and May has 4,695 small row groups versus April's 59. These
facts identify cost exposure; they do not establish a profiled bottleneck or a
verified speedup. Do not change the guard or reader during an active run.

At the pilot's average scan rate, 92.09 million occurrences would imply roughly
4.7 hours for scanning alone. This is an unvalidated extrapolation: row-group
layout, full-cohort lookup selectivity, training reconciliation, output size and
finalization costs differ. Neither the pilot's 6-GiB disk bound nor its four-hour
runtime is an approved or demonstrated full-stage envelope. Reuse authenticated
proofs only with verified scope/input continuity; changed inputs require fresh
proof. Submit one measured full-stage resource proposal before authentic expansion.

## Stop boundary

The pilot is closed successfully. It cannot expand to all 24 months, train a model, change dependencies,
clean files, contact providers, write PostgreSQL, mutate Git or begin Stage 3.
Full Stage 2 research acceptance still needs the approved full source scope,
training-only real cohort, complete panel/quality ledger and exact full-scope
directional reconciliation. Pilot success alone cannot satisfy that gate.

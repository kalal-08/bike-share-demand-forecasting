# Stage 0 follow-up assessment

Starting commit: f8b86c7 on stage/0-admission. The owner accepted prior 24 passing tests and source evidence, then authorized a minimal follow-up with two additional attempts per archive, persistent budgets, no commits/push/merge, and no Stage 1 work.

## Resolved

- Official HEAD returns 200 for November 2025 and March 2026; byte lengths and ETags match the earlier observations. Small sequential range reads succeeded with If-Match, exact Content-Range and ETag checks. Existing partial files were not joined or overwritten. Large-transfer timeouts remain historical failures, not attributed to a proven server/proxy cause.
- Each archive received two bounded follow-up probes: the first stored member, then the lexicographically first member to reach early-month DST dates. Total new source bytes: 7,173,960 (about 6.84 MiB). Each examined range has a SHA-256; complete ZIP/member integrity remains NOT_VERIFIED.
- November early sample contains 11 starts and 13 ends at naive November 2 01:xx. March early sample contains starts/ends at March 8 01:xx and 03:xx, with no 02:xx in this limited sample. This verifies authentic transition-date examples, not timezone or full-day counts. The files are unsorted and ZIP stored member order is not chronological.
- Six focused tests cover propagation of ambiguous times, missing endpoints, incomplete-source labels/history and denominators, rejection of unknown timezone and changed archive identity, and persistent follow-up attempt limits. Fixture New York timezone is explicit and does not establish real provider semantics.
- The bounded real-source raw/columnar path reconciles 5,000 November rows through CSV, Parquet and DuckDB. It rejects UTC assignment before aggregation because source timezone is unverified. No model was trained. This is a successful fail-closed probe, not a passing end-to-end forecasting spike.
- A training-period November sample supplies 20 provisional station candidates under an illustrative activity threshold of 10 events. No March/test data selected stations. Full-history suitability, stable identity and the final cohort remain unverified; the cohort is not frozen.

## Unresolved source-time contract

Official source reviewed: https://citibikenyc.com/system-data . It lists started_at/ended_at fields but does not state their timezone or repeated-hour representation. Domain-restricted searches of Citi Bike/Lyft documentation did not establish an authoritative rule. A finite documentation search cannot prove no such documentation exists. Local-time-looking DST patterns support a hypothesis, not a verified source contract. No offsets or folds were invented.

Needed provider evidence: Are modern started_at/ended_at values New York wall time, UTC or another convention? If wall time, how are the repeated fall 01:xx instants distinguished, and how should unresolved records be treated? A provider statement/data dictionary is required before the real-source UTC path can pass. No third-party message was sent.

Sample records also include prior-calendar-month timestamps (October 31 in November and February 28 in March). Therefore source_month must remain a provenance label, not proof that event-time boundary buckets are complete. Stage 1/2 must verify adjacent-month context and temporal inclusion before emitting complete zeros. No claimed full-hour completeness derives from these partial samples.

## Linux, resource and later-stage gates

WSL executable exists but reports WSL is not installed; Docker is unavailable. No infrastructure was installed. pip resolved the existing exact package set against CPython 3.13 manylinux x86-64 wheels with --dry-run and --ignore-installed. This proves wheel availability/resolution only; no Linux process, import, tests or CI execution passed. Linux execution remains NOT_VERIFIED and must precede claims of portable runtime support. No model switch was performed or claimed; no additional agent or Astra review was needed for these mechanical checks.

Hosting-account access and final map/tile approval belong before Stage 7 release. Exhaustive admitted source integrity belongs to Stage 1 before modeling. Full-history cohort coverage belongs to Stage 1/2 before cohort freezing; this follow-up checks only Stage 0 sample feasibility. Full-member throughput remains unverified; use bounded monthly batches and prove resource limits before backfill. These are recorded later-stage gates, not reasons by themselves to deny Stage 0.

Stage 0 remains BLOCKED only on accepted source timezone semantics and the dependent real-source UTC/forecast spike. Further full downloads are unnecessary for the remaining semantic question. No manual archive request is needed now: partial authentic examples are accessible. If complete verification later fails, request the exact official November/March ZIP rather than another broad download sweep.

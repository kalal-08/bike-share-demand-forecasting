# Initial Stage 1 contract coverage

| Requirement | Implementation / verification | Admission scope |
| --- | --- | --- |
| C1 archive/member provenance | Pinned local JSON registry; SHA, CRC, byte/header checks at EOF; source/member/record lineage | April snapshot only; provider checksum not invented |
| C2 canonical trips | Typed Arrow UTC/null/string fields; original values retained; source month separate from event times | Canonical structure, not historical identity or production labels |
| C2 duplicate reconciliation | Disk-backed ride-ID/content identity; all conflicting occurrences quarantined; exact duplicates linked | Multi-member/month fixtures; one authentic archive authorized |
| C3 provisional time | Existing classifier reused; ambiguous/nonexistent endpoints quarantined; session pinned UTC | OWNER_APPROVED_PROVISIONAL; provider confirmation false |
| C4 endpoint quality | Independent raw-ID/time candidates; provenance-linked directional ledger with explicit rates/denominators | Missing/invalid raw IDs separate from historical validity unverified |
| Source completeness | All expected members and row outcomes must reconcile before publication | Snapshot completeness is not calendar-window completeness |
| P2 cache lineage | Input/member/schema/parser/time/quality hashes; immutable namespace; authenticated zero-reparse hit | Target-independent raw/canonical cache; no Stage 2 mapping produced |
| Publication/recovery | Exact provenance/partition/direction checks before atomic manifest; durable SHA anchor; failed states closed | No automatic source retry or row-level resume |
| Resource controls | Durable pre-decode row reservations; cumulative charged clock; RSS/disk/free-memory watchdog | Fresh Stage 1 allowance; Stage 0 counters unchanged |
| Security/rights | Path/member/ratio/encoding/schema boundaries; no extraction/network/PG; private output ignored | No public data-pack or redistribution clearance implied |
| V1 preservation | Pre-change fingerprints/backups, unchanged application/SQL/dependencies/CI; split-environment tests | No single-environment full-suite PASS claimed |

## Deferred and unverified

Full historical archive ingestion, cross-archive source-window coverage, historical
station identity/cohort, positive production baseline, Linux execution and public
artifact rights remain their approved stage gates. The initial batch cannot close
them. No station-hours, features, trained models, simulation or frontend is built.

## Review disposition

Three Important static-review findings were fixed before source execution, with
observed RED-to-GREEN regressions: UTC session truncation, count-preserving output
corruption and direct verification authentication. The additional partition-swap
regression also passed after correction. The reviewer performed no source scan,
test execution or output inspection. Main-thread execution supplies those checks.

Deferred Minor: actual downstream target/mapping cache selection cannot be tested
end-to-end before the Stage 2 mapping interface exists. Do not add that interface
to this batch merely to eliminate the deferred test.

## Approved recovery proof

The later explicit recovery grant adds no new scientific target or later stage.
`data/recovery.py` owns only the failed-candidate verification lifecycle. Its
synthetic tests protect raw fingerprint/recipe/typed-value/directional corruption,
old-receipt preservation, no CSV decoding, exclusive one-attempt namespaces,
atomic publication failures and an authenticated zero-reparse cache read.
The original ingest state machine remains closed to failed-run retries.

The accepted Stage 0 ledger supplies independent raw-content/member/row evidence;
it is not V1-derived forecasting data. Original source and generator identities
are authenticated before current verification and preserved separately from the
new verifier identity. The full-history, calendar, historical station and public
release gates remain unchanged. Only the terminal recovery report can close the
initial April batch; it cannot close full Stage 1.

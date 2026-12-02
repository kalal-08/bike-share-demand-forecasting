# Stage 2 historical identity and event-window evidence review

**Current research supersession (2026-10-29):** ADR-0011's narrowed research
direction and a conditional single pilot are owner-authorized. Missing physical
identity/calendar evidence remains NOT_VERIFIED for the original target, not a
requirement for snapshot-recorded-ID counts. The provider-only decisions below
are historical. No original evidence gate is relabelled as passed.

Date: 2026-10-28. Scope: contract review and bounded public-document inspection;
no authentic Parquet/SQLite rows, ZIP contents or payload bytes were read.

## Current result: authorized metadata acquisition closed

The owner authorized the bounded CDX/capture acquisition. Receipt:
`historical_metadata_acquisition_v1.json`; private index:
`data/v2/stage2/metadata_acquisition_20261028_v1/cdx_index.json`.
One CDX request returned HTTP 200, a 3-byte JSON response containing zero entries.
Its SHA-256 is
`37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570`.
This is the **index-response hash**, not a station-metadata content hash.
The exact query URL is pinned in the receipt. No capture was relevant/available
from this result, so zero capture requests were made; no retry or alternate URL.

No historical capture time, station content hash, raw-ID join semantics or
payload rights were established. The queried original URL is official; the
index is third-party archive metadata, not provider confirmation. Zero matches
for this exact URL/date query does not prove that no historical metadata exists.
The existing missing archive-partition contract also remains unresolved. This
is unavailable supporting documentation, not a demonstrated data defect.

Current decisions: full-hour eligibility APPROVED; reason-specific quarantine
required; training policy PROVISIONAL with no real freeze; authentic pilot grant
NOT APPROVED. The metadata grant is CLOSED, not permission for more queries.
Historical proposals and earlier failures below are retained as history.

## Finding

Stage 1 source-snapshot acceptance remains valid. It does not establish either
historical station-entity validity or completeness of an endpoint calendar
window. Neither requirement was resolved by the documents inspected below.
This is an evidence boundary, not a demonstrated defective dataset.

| Inspected primary source | Observed | What it does not establish |
| --- | --- | --- |
| [Citi Bike System Data](https://citibikenyc.com/system-data), Trip Histories / Real-Time Data | Endpoint fields, multi-CSV monthly aggregation and a separate real-time GBFS feed | Exact trip-assignment rule for archive months; historical ID-validity intervals; maximum duration or revision-finality guarantee |
| [Citi Bike Service Updates](https://citibikenyc.com/service), page dated October 23, 2026 | Current weekly named station changes | April/May validity of `5276.04`, machine-readable historical aliases or exact effective UTC boundaries |
| [NYC DOT Data Feeds](https://www.nyc.gov/html/dot/html/about/datafeeds.shtml), Bicyclists / Bike Share | Links to operator trip records, live status and monthly reports | An independently supplied historical station registry or endpoint-partition contract |
| [NYC Comptroller, Riding Forward](https://comptroller.nyc.gov/reports/riding-forward-overhauling-citi-bikes-contract-for-better-more-equitable-service/), data limitations | Explains why historical analysis needs captured real-time observations | A validated historical station mapping for the requested window |

The third-party [ctbk.dev](https://ctbk.dev/) landing page returned no extractable
text to the browsing tool. Its historical coverage, downloadable metadata,
provenance and rights remain NOT_VERIFIED. No station payload was fetched and no
claim is made that a suitable archive does not exist elsewhere. Targeted searches
did not locate independent evidence sufficient for this candidate/window.

The sources above were inspected through the web tool. No byte-authenticated
HTML archive or provider response was captured. Research claims are limited to
the displayed documentation, not an exhaustive search or provider confirmation.

## Exact missing evidence

**Identity:** an operator registry/change log, or independently approved captured
historical metadata, binding raw trip ID `5276.04` to an entity for the proposed
April 15 and May 1 UTC windows. Require capture/source provenance, raw-ID field
semantics, effective boundaries/precision, relocation/reuse handling and rights.
A pair of matching snapshots alone cannot prove uninterrupted validity between
them without an explicitly approved interpolation/change-detection contract.
First/last trip observations, current GBFS, names and coordinates are insufficient.

**Contributing window:** operator documentation or an equivalent independently
verified partition contract defining inclusion by start/end/event time, source
timezone, cross-month placement, corrections and applicable history boundaries.
If completeness relies on a maximum duration, that bound needs evidence; none
is assumed. Scanning April/May can reveal cross-month examples but cannot prove
that no other archive contributes. Contiguous archive names and EOF are not proof.

No provider has been contacted or message sent. A provider reply or supplied
existing metadata can resolve this boundary without new trip downloads.

## Contracts and code implications

Master C2–C6, Section G and P2; ADR-0005/0006 as superseded by ADR-0007; ADR-0008
and ADR-0010 retain their existing authority. Source-snapshot diagnostics cannot
be promoted to production targets. Section G requires a genuine station mapping,
coverage-aware panel, frozen train-only cohort and exact directional/monthly
reconciliation; a two-window pilot alone cannot satisfy that gate.

At the initial foundation checkpoint full-hour and quarantined-row behavior
was diagnostic. The owner subsequently approved conservative full-hour eligibility
and required reason-specific quarantine reconciliation. The blanket row branch
is not production policy. Real cohort thresholds remain provisional. No code
change or test rerun was needed for this evidence acquisition.

## Decision

### Targeted follow-up and owner amendment

The owner approved conservative full-hour eligibility with partial-hour
diagnostics. Quarantine must be reason-specific against independent-endpoint
semantics; training thresholds remain provisional. No authentic numeric grant
or real cohort freeze is approved. The amended proposal records these boundaries.

Two tightly targeted Wayback availability metadata requests for the official
`https://gbfs.citibikenyc.com/gbfs/en/station_information.json` URL, at requested
capture timestamps `20260415040000` and `20260501030000`, both returned
**HTTP 429 Too Many Requests**. Exact URLs/failures are in
`targeted_evidence_discovery.json`. No archived station payload was retrieved;
there is no verified capture timestamp, content hash, historical mapping or
rights claim. Do not treat either availability URL as identity evidence.
No retry, alternate endpoint bypass or broad research followed the rate limit.

### Historical acquisition proposal — superseded by completed receipt

The numbered text below preserves the pre-execution proposal, not an active
request or remaining allowance. The approved attempt is closed; see the
[completed receipt](historical_metadata_acquisition_v1.json): one CDX request,
zero entries and zero captures. No further acquisition is authorized.

1. Prefer an existing operator/evidenced registry plus relocation/reuse log
   covering April 15, 2026 04:00–06:00Z and May 1, 2026 03:00–05:00Z for raw
   ID `5276.04`. Supply the actual file/record URL, capture time, source hash,
   ID field semantics and effective-time precision. None is currently verified.
2. The original proposal, after rate-limit clearance, was **one** bounded CDX
   index query of that exact official station-information URL for April 14–May 2,
   2026, returning only timestamp/original URL/MIME/status/digest metadata, at
   most 100 entries / 64 KiB. Retrieve at most two matching archived JSON captures
   only if their identities/times are relevant: maximum 4 MiB each, 8 MiB total,
   10 minutes overall, 15-second request timeout, zero automatic retries and
   16 MiB additional local storage. Stop on 429 or unsupported content. This
   was the historical proposed limit set; it was later approved and executed.
   Unused capture capacity closed with that attempt.

   Historical planned/executed index URL; the response is an empty index,
   not a station-validity evidence artifact:
   `https://web.archive.org/cdx/search/cdx?url=gbfs.citibikenyc.com%2Fgbfs%2Fen%2Fstation_information.json&from=20260414&to=20260502&output=json&filter=statuscode%3A200&fl=timestamp%2Coriginal%2Cmimetype%2Cstatuscode%2Cdigest&limit=100`
3. Archived snapshots establish observations at capture times, not uninterrupted
   validity between them. If no independently supported change/interval evidence
   exists, the identity gate remains closed; do not interpolate to manufacture it.
4. Ask the operator/data custodian for the exact archive-inclusion rule and
   cross-month/revision treatment. No public document inspected supplied that
   contract. A targeted request draft follows; **no message is authorized or sent**.

Operator request draft:

> Please identify the historical entity/alias mapping and any relocation or ID
> reuse affecting raw trip station ID 5276.04 for the two UTC windows above,
> including effective-time precision and the relationship to GBFS identifiers.
> Please also document how a completed trip is assigned to a monthly trip ZIP
> (start/end/other date and timezone), how cross-month trips and later corrections
> are placed, and any guaranteed duration/history boundary relevant to exhaustive
> arrivals and departures within those windows. Source documents or exported
> metadata with provenance are sufficient; no rider-level data is requested.

The next decision is now the provider-evidence route or an explicitly amended
research target, described below; the authorized archive query has finished.
No further archive discovery or trip download/parse is proposed.

## One consolidated next decision

The current route/lookup comparison and exact downstream claim changes are in
[lookup_and_evidence_routes_review.md](lookup_and_evidence_routes_review.md).

**Recommended: retain the current target and obtain the missing provider
metadata using the unsent draft above.** Supply a registry/change record and
archive-partition statement with file/URL, author/custodian, effective/capture
dates, hashes and use rights. No automatic contact is authorized. A manual
operator response can cover both gates without more trip processing. Do not
spend authentic-pilot resources merely to reconfirm the documents are absent.

If that evidence cannot be obtained, the smallest honest alternative is an
explicit, versioned **source-snapshot recorded-ID research target**, proposed
only: count provider-reported IDs and endpoint timestamps within a pinned logical
collection, label entities `SOURCE_REPORTED_ID` and coverage `SOURCE_SNAPSHOT_ONLY`,
and make no verified physical-identity or calendar-total claim. Versioning would
describe source-reported changes, not infer physical continuity. Keep the current
target's `completed_trip_count` NULL/ineligible; put diagnostic counts in a
separate field/artifact. Snapshot-qualified zeros are not calendar-complete zeros.

This alternative would require an owner-approved ADR explicitly changing C4,
affected C5/C6 and Section G acceptance if it were to become the primary V2 target;
otherwise it remains a diagnostic and cannot produce Stage 2 PASS. Forecast,
cohort, map and simulator claims would need matching scope labels and review.
It does not establish historical capacity, operator status or operational demand.
No such amendment or new assumption is adopted here. The owner should choose
the provider-evidence route or authorize drafting this exact contract amendment;
neither choice authorizes authentic pilot execution by itself.

**Stage 2 BLOCKED** on missing admissible identity/partition evidence and an
unapproved authentic-processing grant. Synthetic foundation remains complete;
its existing 35 passing tests are reused, not claimed as fresh executions.
The consolidated approval is in `next_pilot_proposal.md`. Approving resources
alone does not remove the evidence gate. Preserve NULL/ineligible production
counts and stop before authentic scans if the documents remain unavailable.

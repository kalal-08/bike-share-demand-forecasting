# Stage 2 scoped lookup and evidence-route review

Current authority (2026-10-29): owner approved the ADR-0011 research direction and
one pilot conditional on amendments/synthetic gates. The provider-first choice
below is historical. The scoped lookup plan/caps now govern that conditional
pilot; no full-stage expansion is granted. Original missing evidence remains
unverified, not a blocker for the explicitly narrowed research target.

Date: 2026-10-28. Documentation/code inspection only. No data scans, identity
queries, downloads, benchmark, implementation or new target adoption.

## Observed implementation and metadata

`src/v2/data/collections.py:118` `_lookup` queries unresolved keys newest to
oldest, in chunks of at most 500, and closes each read-only SQLite connection.
`_classify` at line 259 uses its decisions to distinguish representatives,
duplicates and conflicts before creating endpoint rows. `_chain` at line 65
authenticates every payload in the pinned chain before returning manifests.

Thus **205,325,976 = 24 × 8,555,249** was a loose logical key-generation-probe
bound for looking up all physical input occurrences. It is not an observed
query count, physical read count or measured requirement. Already-resolved keys
stop early, repeated keys within a batch are deduplicated, and ID-less rows need
no key lookup. No claim about actual selectivity is supported yet.

Targeted JSON-only inspection found April's descriptor declares ROW_GROUP_RANGES,
3,860,371 rows / 59 distinct groups; May declares the same mode, 4,694,878 rows /
4,695 distinct groups. Paths: `data/v2/stage1/source_once_april_pilot_2/logical_reader.json`
and `data/v2/stage1/source_once_may_1/logical_reader.json`. These support proposing
a single selected-object pass; they are declared metadata, not fresh row proofs.

## Smallest recommended lookup plan — proposed, not implemented

1. Authenticate the pinned chain once using existing `_chain`; do not call
   `read_collection` or `_chain` anew for each batch. Reuse `_source_rows` with
   the selected April/May descriptors. Keep every physical visit/reservation
   charged even when its row is later outside the pilot scope.
2. Before `_classify`, apply a predeclared, tested **conservative scope filter**:
   retain rows whose endpoints could affect either requested window, all relevant
   historical raw aliases, the scoped unassigned-endpoint ledger, and uncertainty
   that cannot be proven irrelevant. Do not filter on predictions, final outcome
   or future activity. Both endpoint directions must be assessed independently.
   Identity/coverage evidence must exist before declaring this filter complete.
3. Feed retained occurrences to existing `_classify` in batches of at most 500.
   Its `_lookup` must still see **all final pinned generations**, including later
   months: a conflict outside the selected source/window can invalidate an inside
   event. Do not restrict identity lookup to April/May or assume Bloom-filter,
   month-name or missing-index shortcuts. Missing decisions fail closed.
4. Propose a hard cap of **50,000 scoped physical occurrences** submitted to
   classification, including repetitions. This gives at most **1,200,000
   key-generation probes and 2,400 identity SELECTs**. ID-less/deduplicated keys
   can reduce actual work. This cap is a proposed safeguard, not a measured
   population estimate. Exceeding it stops the pilot; never truncate the scope.
5. No new identity index, combined database, global sort, connection pool or
   all-history copy is needed. Cache/checkpoint derived scoped output and input
   scope/hash lineage through existing publication helpers. Resume only proven
   physical ranges; an actual reread consumes a new reservation. An uncheckpointed
   failure does not authorize a rebuild or counter refund.

**Necessary scope approval:** this is a pilot-scoped ledger/reconciliation, not
a fresh reclassification of every April/May canonical outcome. Report all-input
physical totals separately from scoped deduplicated/eligible endpoint totals.
Reuse accepted Stage 1 global outcome summaries with their original scope; do
not call them new pilot monthly outcomes. Full Section G direction/year-month
reconciliation still requires the later approved full-stage work. If the owner
requires fresh all-month outcome classification in this pilot, this shortcut
does not meet that requirement and the original larger-work proposal must return.

Synthetic acceptance must cover outside-window late conflicts, representatives
and duplicates, multiple historical aliases, unknown time/provenance, scoped
unassigned denominators, exact agreement with the unfiltered reader for retained
rows, resource refusal and authenticated recovery. No tests ran in this review.

## Honest cost model

The unchanged `_chain` path hashes **26,740,230,118 declared payload bytes**,
not only the selected 1,440,628,667 source bytes. It avoids a new partial-chain
authentication mechanism. At hypothetical sustained 25–100 MiB/s this hash pass
alone takes approximately **17–4.3 minutes**. No such throughput was measured.
The 32-GiB authentication proposal fits one full pass; two full passes would
exceed it. Do not silently repeat chain authentication for a cache check. Reuse
only valid authenticated proofs under an explicit cache policy; otherwise stop
for revised authority rather than weaken authentication.

The 8,555,249-row decode/filter still exists. Hypothetical rates of 1,000–10,000
rows/s imply **143–14 minutes**, before classification, output checks and other
overhead. SQLite costs are unmeasured; 1.2 million is a cap, not a promised count.
Reducing the key-probe bound does not establish a proportional end-to-end speedup.
The four-hour proposal remains a ceiling, not an ETA or guaranteed sufficient
budget. Existing RSS/disk/free-space limits are unchanged and still conditional.

## Remaining evidence routes and exact claim changes

| Area | A — provider metadata, current target | B — snapshot-scoped research target, proposed only |
| --- | --- | --- |
| Evidence | Historical entity/alias intervals plus archive-inclusion/cross-month/revision contract; assess actual provenance and rights | Declare exact pinned collection membership; no invented historical-identity or calendar completeness proof |
| Forecast target/metrics | Keep KNOWN_ID_RECORDED_ENDPOINTS_V1, valid historical station endpoints and complete target windows | Propose SOURCE_SNAPSHOT_RECORDED_IDS_V1: recorded ID/time occurrences in the declared collection; accuracy is against that snapshot proxy, not all calendar activity or verified physical-station demand |
| Cohort | Freeze using evidenced historical entities and approved training-only thresholds | Freeze source-reported IDs/explicit source episodes using training data only; do not infer physical continuity or exclude mapped changes solely by version count; thresholds remain provisional |
| Map | Evidenced historical station versions/locations; observed service/capacity only when independently documented | Label source-reported IDs/positions and date/snapshot; no verified station identity, operating status or live/historical inventory implication |
| Simulator/optimizer | Separate conservation-safe linked trips and evidenced boundaries under existing contracts | Research source-ID graph only; require a separately approved linked-trip eligibility/boundary contract, synthetic capacities/inventory and counterfactual outcomes; unknown IDs never become external flows; no measured operational benefit |
| NULL/zero | Keep original quality/coverage gates and production NULLs until satisfied | Keep original target NULL/ineligible; separate versioned proxy fields/artifacts. A zero means no qualifying endpoint in the declared collection, never an independently complete calendar total |
| Acceptance | Existing Section G PASS only when its full approved evidence/reconciliation/cohort gate is demonstrated | Requires explicit ADR amendments to C4, affected C5/C6 and G plus simulator/UI/metrics wording. Diagnostic work alone cannot pass existing G; any amended research acceptance must be separately labelled and cannot retroactively verify the original target |

Both routes preserve V1, Stage 1 bytes/provenance/accounting, timezone uncertainty,
leakage controls, rights review and Stages 0–8. Neither authorizes a pilot now.
Provider response time is unknown. Route B changes scientific/product claims
and downstream specifications; it is not a cheap way to claim the same result.

## Recommendation and consolidated owner decisions

**Recommend route A first: one focused provider evidence request and one response
assessment, with no further broad archive research.** It preserves the approved
target and operational meaning. The existing draft is sufficient; no recipient,
message or follow-up automation is authorized here. If the provider cannot supply
admissible evidence, return to the owner once for an explicit route B ADR decision
instead of repeating metadata searches or letting documentation block indefinitely.

Consolidate: (1) choose provider-evidence route or authorize drafting the exact
research amendment; (2) approve pilot-scoped reporting and the 50,000-occurrence /
1.2-million-probe / 2,400-SELECT caps if/when a pilot is authorized; (3) approve
the final numeric grant only after route/evidence and filter/recovery proofs are
satisfied. Real cohort thresholds remain a separate unresolved scientific choice
within that consolidated stage decision, not an approved freeze. No action in
this review changes a target, opens a grant or sends a message.

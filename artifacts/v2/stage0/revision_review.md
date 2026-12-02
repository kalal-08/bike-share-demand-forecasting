# Stage 0 revision review and remaining admission proof

Date: 2026-10-20. Scope: final targeted Stage 0 documentation revision and Stages 0–8 consistency review. This is an evidence/handoff record, not another implementation roadmap. The canonical plan remains `docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`.

## Decision and authority

- Planning revision: ready for owner review, not finally locked.
- Stage 0 admission: **BLOCKED**. Positive complete-window real-source baseline proof is still absent.
- Stage 1 execution: **NOT AUTHORIZED**. No modeling, ingestion or frontend work was started.
- Branch/HEAD observed: `stage/0-admission`, `f8b86c7141642e7b3f51451bd76b1e5b291ab07b`. The index was empty; pre-existing changes were preserved.
- Target: `KNOWN_ID_RECORDED_ENDPOINTS_V1`. Time policy: `NY_WALL_PROVISIONAL_V1`, `OWNER_APPROVED_PROVISIONAL`, provider verification false.

The owner authorized documentation reconciliation and narrow contract-preserving Stage 0 defect fixes, not new source processing, downloads, extraction, training, database writes, dependency changes, Git mutations or later stages. No implementation defect requiring a code change was demonstrated in the inspected paths. No source or test code was changed. Existing accepted synthetic validation was reused rather than rerun: 65 full-suite tests and 52 focused tests in each existing environment, as recorded in `known_id_implementation_validation.json`. These are previously recorded results, not fresh pytest results from this revision.

Ruling: use the existing checkout, canonical plan and verification log rather than workflow-generated worktrees, task frameworks, extra roadmaps or commits. The owner's explicit preservation and no-Git-mutation constraints govern. Documentation-only validation does not require rerunning accepted synthetic tests or creating frontend packages.

## Corrections made

1. Reconciled stale implementation-pending wording in the canonical header/active Stage 0C paragraph, Phase 2 amendment register and ADR-0007 status. The existing probe is implemented and synthetically validated; production ingestion and authentic complete-window proof are not.
2. Distinguished the original plan's 18 October authoring evidence from current Phase 4 Stage 0 progress. The original imported Markdown and PDFs were not replaced or edited.
3. Aligned Stage 0's goal and item 14 with already accepted ADR-0005/0006: a positive no-training source/time/quality/baseline spike, not a new Stage 0 optimizer/public-export implementation. Later exhaustive integrity, full-history resources/cohort, Linux execution and hosting-release gates remain required at their existing boundaries.
4. Added document-origin cross-references to the existing Section L1 frontend register. Its design refinements and optional GBFS remain proposals; no new FR/ADR was accepted.
5. Updated current project status/handoff to this review and the exact next approval. Historical April/November outputs, `stage0_verdict.json`, `artifact_hashes.json` and resource reservations remain unchanged.

The historical machine verdict still records the old strict-policy April rejection. Its BLOCKED decision remains valid because positive new-target proof is missing, but its missing-ID rejection rationale is not a current new-target eligibility result. `PROJECT_STATUS.md`, `HANDOFF.md`, `known_id_implementation_validation.json` and this review supply the explicit current scope. Historical evidence is not silently regenerated or relabelled.

## Requirement, stage, test and evidence delta matrix

All nine stages are retained: 0 admission; 1 canonical ingestion; 2 station-hour/identity/cohort; 3 features/folds/baselines; 4 fitted models/calibration; 5 replay; 6 optimization; 7 frontend; 8 release. Existing boundaries separate genuine scientific and engineering obligations; no additional top-level stage or framework is justified by this review.

| Requirement / decision | Canonical section and stage | Current state / evidence | Remaining action and approval |
|---|---|---|---|
| FR-001 V1 preservation | A1, 0A, 8 | ALREADY COMPLETE within prior bounded work: recorded V1 regressions and protected files; no V1 edits in this revision | Keep V1 history/code/metrics unchanged; cold reproduction remains Stage 8 |
| FR-002 source period and integrity | C1, 0B, Stage 1 | Representative archive/headers/hashes and 24-month inventory recorded; full admitted-history integrity NOT_VERIFIED | Maintain Oct 2024–Sep 2026 target; exhaustive CRC/hash/schema/accounting before modeling; any fallback needs owner approval |
| FR-003/023 known-ID quality and zero/NULL | C2–C4, Stages 0–2 | Probe and exact synthetic fixtures recorded; current-state documentation drift corrected | Authentic time-valid identity and source-complete counts remain required; no strict-policy result is reused as new-target proof |
| FR-004 timezone/DST | C3, ADR-0006, Stages 0–2 | ALREADY COMPLETE provisional decision and bounded sample/converter evidence; not provider-confirmed semantics | Preserve quarantine, 23/25-hour handling and lineage; provider confirmation follow-up, not sole admission blocker |
| FR-005 training-only station identity/cohort | C4, Stage 2 | Twenty provisional November training-sample candidates, not a frozen historical cohort | Bounded validity evidence for the spike; full-history adequacy before cohort freeze; future activity must not select stations |
| FR-006/007/021/022 origin and label safety | C5, Stages 3–4 | Baseline and future-mutation synthetic evidence recorded; production feature/fold builders NOT IMPLEMENTED | Full 1–24h trajectories, feature end <= O and label end <= fit cutoff; planned BIKE-T21/T22 remain later tests |
| FR-008 rolling validation | C6, Stages 3–4 | DOCUMENTED, not fitted/evaluated V2 evidence | Group by origin, tune on validation, reserve calibration and untouched test; no accuracy promise |
| FR-009/024 intervals | C6, Stage 4 | Uncapped finite-sample rule documented and Stage 0 guard evidence recorded; fitted calibration NOT RUN | `ceil((n+1)*0.8)`, insufficient status when unavailable/minimum unmet, empirical holdout coverage/width and n |
| FR-010 reporting and comparability | C6/C9, Stages 4/7 | DOCUMENTED; V1 metrics remain historical, no new V2 scores | Match target/cohort/origins and pooled WAPE denominators; report exclusions and interval limitations |
| FR-011 inventory honesty | C7, Stage 5 | Synthetic stock/capacity and proxy tags DOCUMENTED | No inferred historical inventory; capacity/stock sensitivity and event conservation remain Stage 5 work |
| FR-012 constrained optimization | C7, Stage 6 | Native statuses, independent verifier and instantaneous abstraction corrections already DOCUMENTED | Only OPTIMAL/FEASIBLE solutions usable after verification; UNKNOWN/MODEL_INVALID/INFEASIBLE expose no optimized plan; no native TIME_LIMIT status |
| FR-013 replay | C8, Stage 5 | Strict underway predicate has prior focused evidence; full simulator NOT IMPLEMENTED | Exclude linked unresolved/underway trips, cancel dependent returns, preserve external ledger/queues/censoring; return exactly at O still needs an explicit policy |
| FR-014 policy comparisons | C7/C8, Stage 6 | DOCUMENTED no-move/heuristic/solver, fixed offered trips/seeds and post-freeze future firewall | Report rental and return tradeoffs, waits, moved bikes and proxy costs; surrogate slacks are not replay failures or real savings |
| FR-015/016 interactive static frontend | C9, Stage 7, L1 | DOCUMENTED, no frontend/runtime tests or deployment | Reuse immutable packs, 24 leads, accessible map/table, provenance and INR 0 hosting; L1 refinements remain proposals |
| FR-017 optional local API / live additions | B/L1, Stage 7 P1 | DEFERRED; GBFS view is a separate proposal, live optimization deferred | No mandatory backend; separately approve identity/freshness/rights and no historical-pack contamination |
| FR-018 pipeline/resource choices | 0C, Stages 1/2 | Small Windows slice evidence recorded; full member/backfill adequacy NOT_VERIFIED | Columnar local batching; no Spark or additional infrastructure without measured need and approval |
| FR-019 rights/security | 0D, Stages 7/8 | Artifact-specific local assessment recorded; public pack rights/account/tile release checks outstanding | No raw distribution; preserve code/data distinction; public fields, notices, attribution, CSP and actual hosting checks before release |
| FR-020 reproducibility/cache | P2, Stages 1–3/8 | Cache policy corrections already DOCUMENTED; V2 production caches/cold release NOT IMPLEMENTED | Invalidate affected source/time/parser/target/identity/quality descendants; preserve unaffected raw caches and immutable versions |

Planned Stage 1–8 test names, frontend E2E and solver metrics are specifications, not passing results. Actual Linux execution remains NOT_VERIFIED despite wheel resolution. Stage 0's explicit owner-acceptance clause for remaining proposed ADR-0001..0004 choices is preserved; approvals must be evidenced or obtained, not inferred from a coherent roadmap.

## Reference documents and meaningful differences

Local documents were located and inspected without modification. Page numbers below are physical PDF pages, starting at 1. Text and annotation-link extraction was used for source/requirement cross-checking; PDF screenshots, visual layout fidelity and interactive website behaviour were not evaluated in this revision.

| Document | Version identification | Targeted inspection / significance |
|---|---|---|
| `C:/Users/BIT/Downloads/Portfolio_Phase1_Research.pdf` | 43 pages; title `Phase One Final Deep Research Audit: Four-Project Portfolio Architecture and Readiness Review`; SHA-256 `9a33b190f35ee634ba37bf07c0e4f70c2a1b0324e18ca8a6baa8146f905022f3` | Shared UI pp.9/42, Bike pp.16–20, shared stack p.34. Earlier p.20 calls current GBFS LOCK and p.19 discusses vehicle capacity; current approved static/proxy/instant-transfer contracts and L1 proposal status govern, not those earlier claims. |
| `C:/Users/BIT/Downloads/Bike_V2_Phase2_Reference.pdf` | 89 pages, 18 Oct 2026 design-candidate footer; SHA-256 `d04c521576823a1881eba6e6f6b8ca417a062ee0aaf25a9818b9a81d2fd86d7c` | Bike PRD pp.52–55, architecture pp.57/60–62, UX pp.66–67, gates pp.68–69, reference matrix pp.10/70/73 and static ADR p.78. Its TIME_LIMIT shorthand, vehicle wording, earlier missingness/quantile/provider-only provisions are read subject to accepted ADRs and current canonical corrections. |
| `C:/Users/BIT/Downloads/Bike_V2_Implementation_Plan.pdf` | 30 pages, 18 Oct 2026 agent edition; SHA-256 `53b0f0e475f5f405d0466fae473497effcba52bef92396d755f30d6e841defb2` | Reference copy, not an updated mirror: p.19 still suggests UNKNOWN/time-limit incumbent and loading/no-cycle restrictions, superseded in canonical C7/Stage 6; pp.19–20 retain baseline Stage 7 scope; p.29 supplies source links. No attempt to rewrite the PDF. |
| `C:/Users/BIT/Downloads/BIKE_V2_MASTER_IMPLEMENTATION_PLAN_PHASE4_READY.md` | Imported 18 Oct source; SHA-256 `2a1b729faf8286eed000334691336fe06ebc632bedc3fdf7a4115cd4b3645400` | Header still says ready to execute Stage 0 and instructs placement in docs. The in-repository canonical copy, accepted ADRs and current evidence supersede that historical status/path. |

The original editable Phase 2 package files linked from PDF p.51 use `file:///mnt/data/...` paths; they were not available as that editable package in this checkout. The PDF and maintained in-repository amendment register were used, not an invented copy of PRD/UX Markdown. The separately described Phase 3 research report remains unavailable as a separately identified source; the located implementation PDF is not silently equated to it.

### Frontend-reference origins without duplicate website research

The complete owner-supplied 16-site list plus UrbanPulse is retained in canonical L1, including KEEP/ADAPT/OPTIONAL/SKIP/DEFER and inspection/rights caveats. This review reused those attributable website/source inspections; no websites, feeds or tile endpoints were refetched. A link extracted from a PDF is not a claim of visiting it.

| Origin | Exact reference or distinction | Treatment |
|---|---|---|
| Phase 1 pp.9/15/42 | `https://21st.dev/plans` | Pricing/catalog URL variant, not the same page as L1's `https://21st.dev/`; extracted, not independently rechecked |
| Phase 1 pp.9/42 | `https://github.com/ibelick/motion-primitives`, `https://github.com/DavidHDev/react-bits`, `https://github.com/magicuidesign` | Official project/organization variants; the Magic UI organization is not identical to the selected `magicui` repository; retain inherited item-level rights caveats |
| Phase 1 pp.9/42 | `https://haikei.app/pricing/`, `https://www.realtimecolors.com/`, `https://animos.app/` | Generated-asset/palette/presentation guidance, no mandatory runtime package; pricing/export rights not freshly verified |
| Phase 1 pp.9/34 | shadcn/Radix, Tailwind and project-specific charts/maps named without a distinct URL on those pages | Keep name-only references distinct from exact links supplied later; do not invent PDF URLs |
| Phase 1 pp.9/42 | `https://www.w3.org/WAI/WCAG22/Understanding/` | Accessibility criteria reference, not a visual theme or automatic compliance certificate |
| Phase 1 p.20 | Embedded map-first wireframe with filters, uncertainty/assumptions, policy-comparison area | Textual composition inspected; no screenshot/visual approval claimed; adapt existing Stage 7 workspace, not a cloned third-party layout |
| Phase 2 p.10 | `https://github.com/Surabhi3011/urbanpulse/blob/main/src/services/dataLoader.ts`, `https://github.com/Surabhi3011/urbanpulse/blob/main/src/pages/Methodology.tsx` | Distinct loader/methodology reference paths; loader inspection reused from prior review, methodology source not independently opened in this revision |
| Phase 2 pp.66–67 | Proposed `/`, `/forecast`, `/evaluation`, `/rebalance`, `/data-quality`, `/methodology`, `/sources` and other evidence/limitations content | These are product route proposals, not external websites. L1's four-area navigation is only a proposed grouping; do not silently delete evidence/data-quality/source/limitations content. |
| Phase 2 pp.10/70/73; implementation PDF p.29 | UrbanPulse, V1, `yimingwang820/citibike-rebalancing-optimization`, `aditi-1996/demand-forecasting-experiment-design`; MLForecast, StatsForecast, Darts and OR-Tools | Reuse prior same-data/library review; source links do not reproduce performance or grant code reuse rights. No new model framework, Gurobi dependency or copied missing-hour zero fill. |
| Implementation PDF pp.19–20/29 and imported Markdown Stage 7/source list | MapLibre, ECharts, UrbanPulse, static pack/source documentation | Existing architecture, not an additional design-site inventory. Current canonical C7/C9/L1 clarify abstraction, all-lead forecasts and proposals. |
| Latest owner list / canonical L1 | Tremor, Aceternity, Manus and the explicit shadcn/Radix/TanStack/ECharts/MapLibre/Tailwind website URLs | Retain as owner-supplied references; do not claim every one was separately linked in the historical PDFs. React Bits/Magic UI site variants likewise remain distinct from repository references. |

Code-source availability, component licenses, generated assets, branding/fonts, map tiles and Citi Bike data rights remain separate assessments. No visual design, Vite compatibility, accessibility, performance or INR 0 deployment was newly proven here. Proposed shared tokens, synchronized scope labels, stale-response tests and navigation remain Stage 7 owner decisions. Optional GBFS, FR-025 and ADR-0008 were not accepted or created.

## Stage 0 root cause and preserved historical April results

Past blockers were not one unresolved software bug. They combined genuinely undocumented provider time semantics (now owner-approved provisionally), partial row samples unable to prove complete station-hours, the superseded strict missing-ID target, and missing full-source identity/partition/resource evidence. The approved known-ID target removes blanket station taint from missing IDs; it does not make partial samples complete or establish historical identity validity.

The following counts come from saved `april_precheck.json`, not a new source read or a rerun. Each historical origin had 48 required weekly-lag direction cells and 48 target direction cells. All witnesses were `MISSING_STATION_ENDPOINT` under the old strict policy.

| Historical origin UTC | History departures | History arrivals | Target departures | Target arrivals | Old-policy result / current interpretation |
|---|---:|---:|---:|---:|---|
| 2026-04-15 04:00 | 3 | 2 | 5 | 2 | Rejected; new-target eligibility NOT_VERIFIED |
| 2026-04-16 04:00 | 1 | 0 | 0 | 0 | Rejected; new-target eligibility NOT_VERIFIED |
| 2026-04-17 04:00 | 1 | 0 | 0 | 0 | Rejected; new-target eligibility NOT_VERIFIED |
| 2026-04-18 04:00 | 7 | 2 | 0 | 0 | Rejected; new-target eligibility NOT_VERIFIED |
| 2026-04-19 04:00 | 2 | 0 | 0 | 0 | Rejected; new-target eligibility NOT_VERIFIED |
| 2026-04-20 04:00 | 5 | 1 | 0 | 0 | Rejected; new-target eligibility NOT_VERIFIED |
| 2026-04-21 04:00 | 4 | 2 | 0 | 0 | Rejected; new-target eligibility NOT_VERIFIED |

The 46 missing start and 17 missing end fields, 30 history-cell and seven target-cell witnesses are old-policy partial-sample evidence. A zero witness count is not an available label. No new origin has passed or failed under the known-ID contract from real complete data. The earlier 0/960 November spike is also partial-source safety evidence, not an observed new-target accuracy result.

## Smallest separately authorized positive-proof proposal

### Iteration 1: metadata-first prerequisite decision, no trip parsing

Use existing `local_sample_run.json`, `zip_member_manifest.jsonl`, source audits and approved documentation to establish:

1. Independent, approved time-valid evidence for station `5276.04` over required buckets. A current GBFS ID match, a station name/coordinate match, sample membership or a well-formed hash is not historical validity proof. Synthetic validity intervals are never real evidence.
2. The archive's actual source-partition rule and whether all endpoints in the selected UTC interval can be accounted for by the cached April archive. Member CRC/hashes establish byte integrity, not event-time coverage. If archives are partitioned by start time, arrivals can originate in an earlier archive; no arbitrary duration cutoff or monthly-filename assumption may exclude them.
3. A bounded streaming ledger/deduplication design using existing local facilities, not the current whole-slice lists. Do not silently classify other unverified IDs as valid out-of-cohort endpoints. Preserve separate unknown/missing/invalid/temporal categories and rates.

Stop before parsing if identity or source-partition coverage cannot be established. Request the exact missing evidence or revised owner contract; do not download adjacent months, start provider retries or run another partial precheck automatically. No source is currently demonstrated to satisfy these prerequisites.

### Iteration 2: one cached-archive check only if separately authorized and prerequisites pass

- Source proposed: existing `data/raw/202604-citibike-tripdata.zip`, already recorded SHA-256 `fefc1fca369818baeb9206792e02a098b71b59f263064b6627b42317965e2ffb` and length 164,592,563 bytes. These values are reused metadata, not newly recomputed archive hashes.
- Members: `202604-citibike-tripdata-part1.csv` through `part4.csv`. The manifest records all four member hashes/CRC and a total 753,543,600 uncompressed CSV bytes. Full row counts remain NOT_VERIFIED. Read all necessary members to EOF, not just matching station rows, only after source-partition coverage is justified. A four-member scan alone does not prove that no contributing trips occur outside that archive.
- Fixed station: `5276.04`, previously selected from November training-period evidence; both directions. Preserve the seven daily origins April 15–21, 2026 at 04:00Z and report each. No replacement station/origin chosen from outcomes.
- Code-derived baseline: `seasonal_prediction` reads bucket `O + (h-1) hours - 168 hours`, for h=1..24. Required baseline history is `[O-168h, O-144h)` (24 physical hours, 48 directional cells), with labels `[O, O+24h)` (48 cells). It does not read the intervening 144 hours. This is not the full future Stage 3 lag/rolling feature builder.
- Smallest contiguous envelope for April 15's origin: `[2026-04-08T04:00Z, 2026-04-16T04:00Z)`, 192 physical hours. All seven predeclared origins together fit `[2026-04-08T04:00Z, 2026-04-22T04:00Z)`, 336 hours. Use the full approved contiguous coverage envelope to retain feature-history evidence; do not confuse the baseline's sparse dependencies with full Stage 3 feature eligibility.
- Downloads: zero proposed; reuse cached bytes. New archive access or additional sources require separate approval.
- Processing approval requested, not active: a renewed cumulative ceiling of at most 5,000,000 parsed rows, including the existing 440,001 reservation, leaving at most 4,559,999 additional rows. Charge all parsed rows, rejected records, non-cohort rows, retries and rereads. Full EOF completion within this ceiling is NOT_VERIFIED; reaching the cap first means BLOCKED, not a filtered-row exemption or automatic extension.
- Proposed hard resource bounds: peak RSS <=2 GiB, additional disk <=2 GiB, at least 10 GiB free disk, total bounded processing <=30 minutes. Keep CSV decompression streaming, use unique private run outputs and never materialize whole monthly row/ledger lists. Exact scratch/output bytes and full-member throughput remain unknown until measurement; stop before exceeding limits. Hash/CRC byte streams must be recorded separately from parsed rows.
- Success evidence: source/partition and identity proofs; reconciled distinct-ride/reject/endpoint/ledger accounting; complete/unknown masks; per-origin/lead/direction eligibility; at least one origin with all 48 predictions and complete labels; pre-origin baseline values, future-mutation invariance and matched error numerators/denominators; peak RSS, bytes, time and guard results. No fitting, recursive forecast, optimization, replay or production ingestion is required.
- Failure interpretation: unresolved identity/coverage, cap exhaustion, duplicate conflicts, target-affecting temporal uncertainty or no eligible full trajectory keeps Stage 0 BLOCKED. Retain honest evidence, no automatic second dataset or changed station. One successful bounded case would not establish 24-month integrity/cohort adequacy or Stage 1 authorization.

Current active limits remain 500,000 parsed rows / 440,001 reserved, 775,016,724 source bytes reserved / 2,147,483,648 limit. The remaining 59,999 rows are not permission to parse under this revision. No part of this proposal was executed.

## Owner decisions and continuation

The next decision is specific: authorize the metadata-first historical-identity/source-partition investigation, and separately approve any bounded code preparation and cumulative row budget before real parsing. If the required evidence is unavailable, resolve the scientific/source contract explicitly rather than manufacturing a passing slice. Existing required acceptance of remaining proposed ADR choices must also be evidenced before an eventual Stage 0 PASS; new frontend proposals do not become Stage 0 requirements.

Suggested continuation prompt:

> Continue Stage 0 only from `stage/0-admission` / `f8b86c7`, preserving all uncommitted work. Perform the metadata-first prerequisite review in `artifacts/v2/stage0/revision_review.md`: identify authentic time-valid evidence for station 5276.04 and establish the archive's partition semantics for both endpoint directions. Use existing metadata and bounded official documentation only; no source-row parsing, archive scans/downloads, model fitting, dependency/database/Git changes or Stage 1. Return exact evidence, unresolved questions and the smallest execution authorization needed. Do not activate the proposed five-million-row ceiling or implement an unapproved streaming pipeline. Stop before parsing if prerequisites remain unverified.

**Final status:** REVISION READY FOR OWNER REVIEW — STAGE 0 BLOCKED — REAL-SOURCE VERIFICATION REQUIRES SEPARATE APPROVAL.

## Final review and validation

A separate read-only reviewer reported no Critical or Important issue and one minor stale active Stage 0C implementation-pending paragraph. Ruling: this is a required consistency correction within the owner's explicit scope, rather than unrelated polish, because it could instruct the next executor to repeat completed implementation. That paragraph was reconciled while preserving its historical April/42-test caveats and the full real-source gate. Cost if wrong would be a misleading handoff; no contract or executable behaviour was changed. No unresolved reviewer minor remains.

The reviewer independently checked accepted gate/target wording and baseline windows, but did not independently verify PDF/site/license content, source coverage, tests or the entire pre-existing branch. These limitations are retained: document extraction is not visual/site verification; prior accepted pytest evidence is not fresh execution; real data coverage is still a blocker. A task-scoped SHA-256 comparison against 79 pre-edit files identified only six modified documentation paths and this new report, with no removed files. Code, tests, SQL, CI and all snapshotted Stage 0 JSON/JSONL/hash/budget/source evidence were unchanged. Final static checks cover all 24 FR IDs, all nine stages, all 17 explicit frontend references, active status consistency and unchanged budget/verdict/provisional-time lineage. Whitespace validation has only the pre-existing CSV line-ending warnings. No new pytest, UI, Linux, model, simulator, solver or deployment test result is claimed.

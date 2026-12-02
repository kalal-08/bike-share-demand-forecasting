# Lower Manhattan Phase A — authentic profiling result

Metadata erratum, 27 November 2026: Phase B preparation verified that the pinned 35-ID component contains **408 directed arcs**, already recorded in Phase A preflight v2. The 410 figure quoted below was the full 37-ID zone's count. Graph hash, nodes, coordinates, threshold, profiling scope and every Phase A receipt remain unchanged. See `lower_manhattan_phase_b_report.md` for the current graph and separate Phase C proposal. Original profiling/accounting evidence is retained.

## Verdict — 27 November 2026

**PHASE_A_PROFILE_COMPLETE_NOT_REPLAY_ACCEPTANCE.** One authorized attempt completed. Forecast compatibility and exact source/candidate reconciliation passed. No source or candidate truncation, retry, identity examination/query, trip admission, optimization, replay, training or forecast expansion occurred. This does not establish replay eligibility or rebalancing effectiveness.

Private immutable run namespace: `data/v2/stage7/lower_manhattan_phase_a_20261127_v1/`. The grant is closed in its durable budget. `profile_manifest.json` is the worker receipt; `completion_verification.json` and `phase_a_closure.json` record final verification and cumulative charges. The worker manifest's counters precede closeout hashing; use the closure/budget counters below as final accounting. Prior stages, failures, counters and frontend pages remain intact.

## Binding and forecast compatibility

- Approved execution specification: `lower_manhattan_phase_a_preflight_v2.json`, file SHA-256 `7389851c222aa270194fc691b86d64f00ed3e3e4c3f7f3a77ae2edc9a8a7b962`; normalized specification hash `537f842516b40074eb88cc4c8550ef05a9ceddb92f69fc4f419b382ecb29e9c4`.
- Authorization hash: `65e3f15762014e27ea50cc662bca91d6e6f9851e42c665da01300b1a110f564d`.
- Origin: `2026-07-15T04:00:00Z`, a previously inspected development window, not a new untouched holdout. Exact 35 IDs are retained in the approved specification.
- Collection hash: `44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc`; cohort hash: `b690012a60efc552cc8bb94e8de6d72da9689a1faec73899d951a1eb41146c6d`.
- All 16 critical-code hashes and the fresh metadata-only preflight matched before activation. All code snapshots are retained. Headroom before activation: 65,663,967,232 free-disk bytes and 8,871,100,416 available-RAM bytes. No competing Stage 4–7 Python worker was found.
- The normal accepted Stage 4 reader projected the named July member using its planning-only whitelist. Of 115,200 physical forecast cells, the selected **1,680 cells = 35 IDs × 2 directions × 24 leads** passed the existing planning adapter: unique complete trajectories, common origin, exact target hours, availability, feature/model/calibration cutoffs, supported 80% intervals and model lineage. No observed labels entered planning. The neutral validation shell was not solved and is not an approved inventory configuration.
- The 1,767,282-byte selected planning JSON has a closeout pin for reuse. Reuse this proof/projection in Phase B; do not reopen the original forecast Parquet without a demonstrated compatibility problem and new authority.

## Candidate population and exact reconciliation

| Population | Count |
|---|---:|
| Physical July source occurrences examined | 4,993,137 |
| Outside the conservative selected-node/time scope | 4,973,645 |
| Retained candidate occurrences | **19,492** |
| Both recorded endpoint IDs in the proposed network | 2,216 |
| External-or-unassigned candidate endpoints/population classification | 17,276 candidate occurrences |
| Candidate start times unresolved | 0 |
| Candidate end times unresolved | 0 |
| Start endpoint status differs from the expected recorded-ID marker | 2 |
| End endpoint status differs from the expected recorded-ID marker | 19 |
| Final identity decisions / admitted trips | **NOT_EXAMINED / UNKNOWN** |

Exact equations: `4,993,137 = 4,973,645 + 19,492` and `19,492 = 2,216 + 17,276`. The two endpoint-status counts are not necessarily disjoint records and must not be summed into excluded rides. “Expected recorded-ID marker” means `HISTORICAL_VALIDITY_UNVERIFIED`, not verified physical station identity. All historical identity/service claims remain unsupported.

Scope includes either selected endpoint within the 24-hour interval, or selected-node unresolved time. It does not drop a record because its opposite endpoint is missing/unsupported. The 17,276 residual candidates are not proven valid external flows: identity, duration, boundary, ongoing-trip and quality decisions remain for authorized admission. Internal membership also does not guarantee that both events fall inside the window.

The 3,048,977-byte candidate Parquet is complete and retained. SHA-256: `6c40bd42572ce10471c2ad6ea7fbb2d5b06858d4c6898009583fc236d6d22d47`. It preserves original occurrence keys, raw IDs, timestamps, quality and source provenance. No identity databases were opened.

## Admission implication

**No admission-limit amendment is needed for this exact candidate population.** The 20,000 cap applies before exclusions; 19,492 leaves 508 records of headroom. Pass the complete population once when separately authorized, then retain exact exclusion dispositions. Do not append records from other windows/months, silently split the replay, truncate or reinterpret the cap as eligible-only. This finding does not establish final replay feasibility or coverage for another zone/window.

## Measured work and resources

| Measurement | Actual |
|---|---:|
| Forecast projection/validation phase | 1.5054 seconds |
| Source authentication and one projected source pass | 15.8396 seconds |
| Worker end-to-end elapsed | **17.4253 seconds** |
| Closeout verification phase | 0.0787 seconds |
| Continuous activation-to-close time, including intervening review | **105.0656 seconds** |
| Peak worker aggregate RSS, including children | 848,478,208 bytes (809.17 MiB) |
| Minimum observed available RAM | 8,225,579,008 bytes |
| Minimum observed free disk through closeout | 65,657,270,272 bytes |
| Retained namespace after closure | 5,065,694 bytes |
| Candidate output | 3,048,977 bytes |
| Automatic retries | 0 |

The worker's sampled peak disk was 5,058,542 bytes; closeout sampled 5,063,718 bytes before its own final receipt. Final directory metadata reports 5,065,694 bytes. No scratch, spill, source copies or cleanup were needed. Timing is a measurement of this profiling workload; it is not a measurement of identity lookup, solving, linked replay or independent verification.

Final non-refundable reservations in the closed budget:

| Counter | Charged | Approved ceiling |
|---|---:|---:|
| Source rows | 4,993,137 | 5,100,000 |
| Endpoint checks | 9,986,274 | 10,200,000 |
| Derived rows | 40,060,296 | 50,000,000 |
| Source-input bytes | 871,865,372 | 2,147,483,648 |
| Forecast cells | 115,200 | 115,200 |
| Forecast-input bytes | 2,288,248 | 8,388,608 |
| Authentication/proof-read bytes, including closeout | 892,501,973 | 4,294,967,296 |
| Extraction attempts | 1 | 1 |
| Identity queries, admission, solves, replays, fits | 0 | 0 |

Byte counters follow the approved reservation convention: full input descriptor sizes for projected reads; separate authentication charges; two producer-budget metadata consultations charged conservatively as proof reads. They are not physical device-I/O telemetry. Unused grant capacity is closed and cannot fund Phase B/C.

## Geometry options

1. **Recommended for this bounded development experiment:** explicitly approve a synthetic fixed graph derived from the already inspected July monthly source-reported points, the frozen 35-ID population and the proposed 1 km geodesic rule. Its hash is `4271c8cd123c0f238453683fd54fc4b5d318fcfb11c6bc7e204e62fde5da7f3c`, with 410 directed candidate arcs. Freeze positive integer geodesic-meter costs and all rounding/tie rules before events. Disclose retrospective geometry and September-derived zone cuts; this is not an origin-safe operational experiment or road/truck plan.
2. If origin-safe geometry is required, obtain admissible pre-origin evidence or a separately authorized temporal-coordinate projection. Current monthly summaries cannot establish it. Do not label the present graph historically available or silently launch new extraction.
3. The older coordinate-free three-node synthetic graph remains accepted for its original scenario only; it does not supply a geographically justified 35-node replacement.

## Next decision and limits of evidence

The consolidated Phase B/C decision is appended to `lower_manhattan_pilot_proposal.md`. Recommend reusing the entire 19,492-record projection and existing forecasts, with no new source extraction or admission-cap change. A metadata-only upper bound gives at most 19,492 identity keys, 467,808 key-generation probes and 936 batched SELECTs across the existing 24 generations. Actual distinct keys, identity exclusions, solver feasibility and replay costs remain unmeasured.

All 24 identity-generation files total 10,421,243,904 bytes; authentication therefore needs a separate budget substantially larger than Phase A's unused allowance. No identity file was hashed or queried during this profile. The proposed per-station no-worsening rule, capacities, starting stocks, movement budgets and geometry must be approved before preparation/execution of Phase B/C.

No tests were rerun because production code did not change. Existing eight focused tests and synthetic reference evidence were reused. Authentic evidence comprises the normal planning reader/adapter, exact source/projection reconciliation, charged output hashes, file-metadata checks against existing authentication proofs, code snapshots, immutable checkpoints and closed accounting. No broad audit or repeated source scan was performed. Stage 7 and Page 3 acceptance remain open.

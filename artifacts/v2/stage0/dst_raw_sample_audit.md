# Timestamp, DST and station quality audit

Current status: ADR-0006 accepts `NY_WALL_PROVISIONAL_V1`, basis `OWNER_APPROVED_PROVISIONAL`, provider_timezone_verified=false. Stage 0 is BLOCKED after the cached-April precheck: all seven fixed origins have observed missing-endpoint uncertainty in required history/labels. Positive eligible real-source baseline remains unverified. See april_precheck.json and april_precheck_report.md. The original checkpoint observations below are historical and superseded where noted.

Observed: the cached April 2026 archive has four CSV members with matching modern 13-column headers. All four members were streamed through CRC verification and SHA-256 hashing. Local ZIP size matches the current official month listing (164,592,563 bytes); no provider checksum or remote byte-for-byte identity comparison was obtained. See `zip_member_manifest.jsonl`.

The retained first 250,000 rows of part 1 contain 500,000 naive start/end timestamp fields, 124 missing start-station IDs and 48 missing end-station IDs. Station IDs were read as strings; 2,224 distinct raw endpoint IDs occurred. This is a biased parser sample, not random coverage or a frozen training cohort. Raw timestamps span April 1-16 and are not ordered; this is source-quality inspection, not a 336-hour modeling spike. No cohort/time slice was admitted to modeling.

The initial iterator decoded one extra source record before checking its cap. It was not retained or counted as an accepted sample row; conservatively charge 250,001 parsed rows in the durable budget. The corrected iterator regression test proves no extra record is requested. Two 20,000-row rereads for the columnar benchmark are separately reserved, giving 290,001 conservatively charged source-record decodes, below 500,000.

The official system-data page names timestamp fields but does not establish their timezone or resolve fall-back folds. Neither a naive timestamp string nor a synthetic conversion proves the provider's convention. November 2025 transfer attempts timed out; March 2026 is listed but was not downloaded. Actual raw DST transitions are NOT_VERIFIED. No ambiguous record was assigned an invented UTC offset.

Synthetic fixtures independently pass: New York 2025-11-02 has 25 elapsed hours, repeated 01:30 maps to 05:30Z or 06:30Z, 2026-03-08 has 23 hours, and naive 02:30 that day has no valid local instant. These tests prove only hypothetical converter behavior.

Quality policy accepted in ADR-0005: ambiguous times taint all candidate UTC buckets; unbounded time uncertainty taints the partition. A missing endpoint cannot silently become an EXTERNAL endpoint or complete zero. Preserve an independently valid direction only with excluded/unassigned counts. Partial feature histories and target labels are ineligible; evaluation reports exclusions and denominators. Actual implementation of the full quality grid belongs to Stages 1-3 and remains NOT_RUN.

Training thresholds, relocation/alias history, station operating evidence and full-window coverage remain NOT_VERIFIED. No historical bike/dock inventory is inferred from trips or current GBFS.

## Follow-up: authentic samples obtained

ETag-pinned official ranges now expose early November 2025 and March 2026 source rows: 11 start and 13 end timestamps at November 2 01:xx, and March 8 samples on both sides of the prospective 02:00 transition. These are naive strings; no UTC instants or folds were assigned. Zero observed 02:xx rows in a 5,000-row sample is not full-day absence proof. Range hashes and exact counters are in dst_range_probe.json. Complete member CRC and archive integrity remain NOT_VERIFIED.

Provider documentation examined still does not establish the timestamp convention. The new quality prototype refuses actual naive timestamps without verified semantics. Synthetic New York ambiguity tests separately prove candidate-bucket taint, incomplete feature-window rejection and exclusion from evaluation denominators. See followup_assessment.md and followup_spike.json.

## Owner-approved provisional conversion checkpoint

The explicit owner-approved policy now permits conversion without claiming provider verification. The actual 5,000-row November spike converts 9,976 unambiguous endpoint fields, quarantines 24 ambiguous fields without choosing folds, and preserves both affected UTC hours as incomplete. Candidate keys total 46 (eight inside the cohort). Raw strings and provenance remain in ignored local Parquet. The 336-hour, 20-station, two-direction grid has 13,440 NULL-count/PARTIAL_SOURCE buckets because the sample is incomplete, not because of normal spring clock skipping. All 960 seasonal prediction attempts are excluded; no valid demand metric is reported. See approved_timestamp_spike.json and approved_execution_report.md. Actual Stage 1-3 pipeline implementation remains out of scope.

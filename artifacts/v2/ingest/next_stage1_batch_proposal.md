# Next Stage 1 batch proposal — May source proof, then June

Status: PROPOSED, NOT APPROVED, NOT EXECUTED. No new month or download is proposed.

## Smallest necessary owner decision

Authorize one fresh, streamed comparison of the original cached May ZIP against
the retained May canonical source cache. Preserve all failed receipts, debt and
candidate files. Do not rebuild or redownload the source. A current cache hash
cannot replace the missing original source-cache anchor.

The observed retained population is 4,694,878 May rows. The original reader used
4,699,000 reservations, including member EOF/batch allowances. A second full
comparison therefore needs up to **4,699,000 new reservations**, rather than the
remaining 801,000. Unused old reservations are not refunded. Requested amended
May cumulative ceiling: **9,398,000**, an increase of **3,898,000** over 5,500,000.
Keep June's 6,500,000 unchanged. Amended new May–June ceiling: **15,898,000**;
including immutable April debt: **23,626,000**. These are ceilings, not predicted
parsed counts or evidence of permission.

Propose at most **3,600 additional processing seconds** for the fresh May proof,
including hashes, source comparison, independent duplicate/output reconciliation,
publication and cache authentication. Carry forward 2,807.9408685999224 charged
May seconds, including the conservative closure charges. Requested amended May
ceiling: **6,407.9408685999224 seconds**. With June's unchanged 3,600 seconds,
new combined ceiling: **10,007.9408685999224 seconds**. Capacity is not guaranteed;
stop fail-closed if the bounded implementation cannot finish.

Retain existing physical bounds: May 6 GiB, June 8 GiB, combined new disk 14 GiB,
total retained Stage 1 disk 18 GiB, process-tree RSS 2 GiB, free disk 10 GiB,
available RAM at least 1 GiB before launch and 512 MiB during processing.
Keep 1 GiB/member, 2 GiB/archive, 100:1 compression and 1,000-row durable batches.
Current May footprint is 3,996,020,100 bytes; all Stage 1 is 7,119,613,374 bytes
at the recorded preservation check, not a forecast of peak verification storage.
Avoid copying whole candidate collections; use separate small evidence/acceptance
addenda while preserving original Parquet bytes. Stop if safe verification needs
more disk. No limit changes become effective without the owner's explicit grant.

## Required verification before acceptance

1. Authenticate the original pinned May ZIP, original executed transformation
   backups and immutable April manifest. Create a separate durable attempt receipt
   linked to every old reservation/clock; reserve before decoding source rows.
2. Read all five May members to EOF. Compare each canonical field and provenance
   value with retained staging, respecting the inherited April record-index offset.
   Preserve complete member byte/CRC/SHA receipts and original timestamp text.
3. Independently derive duplicate/conflict decisions from authenticated source
   occurrences, not the producer's SQLite classification. Compare all canonical,
   quarantine, occurrence and directional-quality values. Any mismatch blocks
   admission; do not repair candidate bytes silently or retry the source parse.
4. Use bounded logical hashing and enforce the same spill/RSS/disk gates. Publish
   an authenticated manifest only after complete reconciliation and one zero-source-
   reparse cache check. Preserve the failed original receipt; a separate acceptance
   addendum must pin it and carry its debt. Existing verification helpers require
   targeted adaptation for May's inherited offset and new authorization, not reuse
   of the consumed April execution command.
5. Only after May passes, automatically execute June's first cached-archive attempt
   under its existing per-month limits and the amended combined accounting. Verify
   conflicts against both accepted input caches without reparsing April or May.
   Stop on integrity, provenance, contract or resource failure. No automatic retry.

No further source month is proposed for execution. After May/June acceptance,
prepare a separate contiguous-window acquisition proposal using the existing
24-month inventory. March 2026 is a possible adjacency/DST candidate, but it is
not fully cached, admitted or authorized here. Do not request/download the full
24-month backfill as a recovery shortcut.

Provider checksum, remote-byte identity, independent member-list evidence,
historical station validity and calendar-window completeness remain NOT_VERIFIED.
No synthetic fixture is a substitute for authentic source proof. No training,
PostgreSQL writes, dependency changes, Git mutations or Stage 2 are included.

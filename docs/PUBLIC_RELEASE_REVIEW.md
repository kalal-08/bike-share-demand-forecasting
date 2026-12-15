# Public release review

## Replay navigation update · 15 December 2026

The Results link now opens the exact [April 20 replay](https://bike-rebalance.urvilkalal07.workers.dev/?replay=april-20-2026#scenarios) on every click. Older replay links still work. A fresh Scenarios view starts on July 10. Refresh preserves a manually selected replay in the same tab or reopens the replay named in the URL.

Live browser checks covered repeat clicks, new tabs, Back and Forward, refresh, and both URL formats. Navigation focuses the Scenarios heading without a purple outline. Keyboard focus remains visible on the picker. Only frontend navigation changed. The published data and research results are unchanged.

## Release status · 14 December 2026

The demo is live as an assets-only Cloudflare Worker. Wrangler published the vetted release folder and its prepared browser exports. GitHub holds source, tests and curated evidence. The old repository sample is retired. The [release receipt](results/v2_final_results_receipt.json) records the published version and catalog scope.

This release confirms technical delivery. Data use remains subject to source terms, and any new export or redistribution needs its own review. The following December 13 pre-deployment assessment retains its original scope.

## Pre-deployment assessment

Reviewed 13 December 2026. The combined Overview, Explore, Scenarios and Results UI is locked for local review at revision `20261213-4`. The full private bundle is **not ready to push or deploy**.

## Public inclusion

| Item | Decision |
| --- | --- |
| Project-owned source, UI, tests and build files | Include the reviewed source needed to reproduce the project and use the public-safe UI. |
| Methods, plans and evidence | Include curated Markdown and redacted research summaries. Use aggregate metrics and selected modeled case summaries with clear scope, assumptions and attribution. |
| OpenFreeMap streets | Use the hosted service directly with visible map credits and access to full attribution. Keep the MapLibre, OpenFreeMap, OpenMapTiles and OpenStreetMap credits. The free service has no SLA. |
| NYC borough outline | Include the simplified outline with NYC Department of City Planning and NYC Open Data attribution. The outline supplies no station locations. |
| Citi Bike trip downloads and derived packs | Exclude raw downloads, individual trips, the full station-hour browser export, bulk forecast files and trip-derived coordinate packs from the public manifest. The policy permits use in a product and source material in noncommercial research, with restrictions including standalone distribution, extraction and branding. Scope approval is still needed for publishing the bulk packs. |
| Archived station inventory and replay payloads | Exclude raw GBFS snapshots, detailed browser replay payloads and internal manifests. Public access to the archive does not establish redistribution rights. Confirm rights or use a reviewed summary without source rows. |
| Local and operational files | Exclude backups, caches, secrets, databases, logs, superseded drafts, local paths and unneeded run receipts. Preserve the local evidence archive. |

Sources: [Citi Bike Data Sharing Policy](https://citibikenyc.com/data-sharing-policy), [OpenFreeMap](https://openfreemap.org/), [OSM attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines), [NYC Open Data terms](https://cityofnewyork.github.io/opendatatsm/publicpolicies.html), [NYC boroughs dataset](https://data.cityofnewyork.us/City-Government/Borough-Boundaries/gthc-hcne), [GBFS archive pipeline](https://github.com/hudcostreets/ctbk.dev/blob/main/docs/pipeline.md#gbfs-availability-pipeline). Use the project’s own brand, credit sources factually and avoid implying operator affiliation.

## Historical pre-deployment checklist

1. Review the exact proposed commit, including tracked artifacts already in the GitHub checkout. The private staging build uses GitHub base `c598562ca2fdd2d36432c029cf727979e12e73a2`. Cleanup in a new commit affects the visible tree and leaves prior Git history accessible.
2. Build from an explicit public file list. The private checkout has about 586 MB across 5,914 files. The 5,848 hourly history packs alone occupy about 562 MB. Keep the private package and its inventory outside the public release.
3. Run the public build from a clean checkout. Check the exact file manifest for secrets, raw rows, private metadata and held assets. Open all four sections, exercise the public Explore and Scenarios data paths, and verify Evidence links. The working Stage 7 preview is currently under the ignored `data/v2/` tree, so a plain push does not publish the locked UI.
4. Review the resulting staged file list and one desktop and phone smoke test manually. Push and deploy only after that review, then rewrite the README with the deployed URL and verified scope.

## Local UI lock

Chrome verified fitted layouts and smooth sticky navigation at 320, 390, 800, 1366 and 1920 pixels, Explore charts and Scenarios default readiness, the April 20 replay link, browser Back and reduced motion. The current local and private checkout copies match on the seven active files below.

```text
58ad0a64c7e3669e7a4b8eabf637e1a67b2dc4318b635b04e6354a27ff38543b  index.html
f94a20ae5553b239833fa57c9c2fd07f25d477b5274f362d49735856967b1e4f  overview.html
f750bfb1f50f594ffb6f9df67fc7cb8ea2592e85b88e4f2763b258c9f784880f  explore-candidate.html
d03d6e5ec11ba71c0f6d93ab69ceafe4ea01db95d285d01efd6cffd5738f3aa4  scenarios-candidate.html
bbc50c675daf8a3f5c02b5f826062cc87bede9b8d991e217ad4a64ef5f02b81f  results-candidate.html
66c04163db31042f6b8cbf079414de87ca5975986f95e782a16e34ba325d0b54  scenarios.js
dc1e4a5bb3ca09bee709d535e075c99fd71acc429533c99cbb2eefe14643e086  nyc-borough-outline.json
```

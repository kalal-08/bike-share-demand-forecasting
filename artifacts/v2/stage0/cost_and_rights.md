# Stage 0 cost and artifact-rights assessment

Checked 2026-10-20. Fetch status and response SHA-256 values are in `official_sources.json`; a response hash records the response examined, not a stable provider license version.

## Access and analysis

Official sources: https://citibikenyc.com/system-data and https://citibikenyc.com/data-sharing-policy. The official system-data page links the tripdata S3 interface and documents multiple CSV members per large month. Use that authorized interface only; no access restrictions were bypassed. The data policy permits analysis subject to its terms, prohibits standalone source dataset distribution and contains trademark and affiliation restrictions. This is an engineering publication assessment, not provider permission or legal clearance.

## Artifact decisions

| Artifact | Stage 0 disposition | Reason / release gate |
|---|---|---|
| Raw ZIP/member CSV; sampled raw rows | LOCAL ONLY | Never commit or publish standalone source data |
| Source URLs, byte hashes, headers, aggregate quality counts | SAFE FOR LOCAL COMMIT | Provenance evidence without trip-level republication; review before future public push |
| Synthetic fixtures and project-owned audit code | SAFE FOR LOCAL COMMIT | Independently created; MIT code license applies |
| Existing V1 prediction CSV with observed hourly counts | REVIEW REQUIRED BEFORE NEW DISTRIBUTION | Already published by V1; do not delete or rewrite history in Stage 0. Small size alone does not grant rights |
| V1 figures / README analysis tables | RETAIN; REVIEW FOR FUTURE RELEASE | Analytical presentation differs from standalone dataset; preserve attribution and do not imply endorsement |
| Forecast-only V2 outputs / synthetic policy metrics | NOT GENERATED; CONTENT REVIEW REQUIRED | Do not assume model-derived automatically means unrestricted |
| Station coordinates, names and GBFS captures | LOCAL ONLY UNTIL CONTENT REVIEW | Library license does not license basemap or provider data; no historical-stock claim |
| Public V2 JSON packs | PUBLICATION BLOCKED | Check actual fields, attribution, source rights, privacy, byte limits and embedded provenance |

MIT covers project-owned code only. Citi Bike, map and other third-party rights remain separate. No raw-source rights are transferred by this repository's LICENSE. No existing public artifact was removed by this audit.

## Hosting and maps

- Cloudflare Pages official Free limits: 500 builds/month, 20,000 files, 25 MiB per asset, 20-minute build timeout. Source: https://developers.cloudflare.com/pages/platform/limits/ . Actual account access, billing settings and deployment are NOT_VERIFIED.
- GitHub Pages supports public repositories on GitHub Free; published site <=1 GB, soft bandwidth 100 GB/month, ordinary build limit 10/hour. Source: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits . No deployment performed.
- GitHub Actions standard hosted runners are free for public repositories under documented conditions: https://docs.github.com/en/billing/concepts/product-billing/github-actions . Repository is observed public. Premium runners, billing settings, authenticated permissions and future V2 CI are NOT_VERIFIED.
- OSM community tiles have no SLA; attribution, identifiable access and caching rules apply; no bulk prefetch. Source: https://operations.osmfoundation.org/policies/tiles/ . No tile subscription or unlimited free traffic assumed. Initial cost-safe design can use station geometry plus accessible table without remote basemap; final map product remains Stage 7.
- Mandatory recurring hosting target remains INR 0, conditional on actual account/free-plan approval. Local electricity, storage and time are not free compute claims. No cloud resource or paid service created.

# Stage 5 synthetic trace review

Owner accepted both traces on 2026-11-06. See `artifacts/v2/stage5/owner_trace_acceptance.json`. These toy inventories and outcomes are synthetic, not observed operations.

## canonical_v1

| UTC | Event | Node | Outcome | Node stock before/after | Transit | In | Out |
|---|---|---|---|---|---|---|---|
| 2026-02-15T05:01:00+00:00 | DEPARTURE | A | DEPARTURE_ACCEPTED_INTERNAL | 1/0 | 1 | 0 | 0 |
| 2026-02-15T05:30:00+00:00 | RETURN | B | RETURN_DOCKED_INTERNAL | 1/2 | 0 | 0 | 0 |
| 2026-02-15T05:40:00+00:00 | DEPARTURE | A | DEPARTURE_REJECTED_EMPTY | 0/0 | 0 | 0 | 0 |
| 2026-02-15T05:50:00+00:00 | RETURN | B | RETURN_SUPPRESSED | 2/2 | 0 | 0 | 0 |
| 2026-02-15T06:00:00+00:00 | DEPARTURE | B | DEPARTURE_ACCEPTED_INTERNAL | 2/1 | 1 | 0 | 0 |
| 2026-02-15T06:30:00+00:00 | RETURN | A | RETURN_DOCKED_INTERNAL | 0/1 | 0 | 0 | 0 |

Final stock: {"A": 1, "B": 1}.
Admission/exclusion denominators: `{"calendar_total_coverage": "NOT_VERIFIED", "considered_trips": 3, "eligible_trips": 3, "excluded_directional_endpoints": {"arrivals": 0, "departures": 0}, "exclusions": {"ELIGIBLE_INTERNAL": 3}, "ongoing_arrival_exclusion_rate": 0.0, "ongoing_excluded_arrivals": 0, "otherwise_eligible_arrivals": 3, "physical_identity": "NOT_VERIFIED", "unresolved_time_records": 0}`.

## boundary_v1

| UTC | Event | Node | Outcome | Node stock before/after | Transit | In | Out |
|---|---|---|---|---|---|---|---|
| 2026-02-15T05:01:00+00:00 | DEPARTURE | A | DEPARTURE_ACCEPTED_INTERNAL | 1/0 | 1 | 0 | 0 |
| 2026-02-15T05:05:00+00:00 | RETURN | B | RETURN_DIVERTED_FULL | 1/1 | 0 | 0 | 1 |
| 2026-02-15T05:06:00+00:00 | RETURN | A | RETURN_DOCKED_EXTERNAL | 0/1 | 0 | 1 | 1 |
| 2026-02-15T05:07:00+00:00 | RETURN | B | EXTERNAL_RETURN_REJECTED_FULL | 1/1 | 0 | 1 | 1 |
| 2026-02-15T05:08:00+00:00 | DEPARTURE | A | DEPARTURE_ACCEPTED_EXTERNAL | 1/0 | 0 | 1 | 2 |

Final stock: {"A": 0, "B": 1}.
Admission/exclusion denominators: `{"calendar_total_coverage": "NOT_VERIFIED", "considered_trips": 6, "eligible_trips": 4, "excluded_directional_endpoints": {"arrivals": 2, "departures": 0}, "exclusions": {"ELIGIBLE_INFLOW": 2, "ELIGIBLE_INTERNAL": 1, "ELIGIBLE_OUTFLOW": 1, "PRE_ORIGIN_UNDERWAY": 1, "UNRESOLVED_ENDPOINT": 1}, "ongoing_arrival_exclusion_rate": 0.25, "ongoing_excluded_arrivals": 1, "otherwise_eligible_arrivals": 4, "physical_identity": "NOT_VERIFIED", "unresolved_time_records": 0}`.

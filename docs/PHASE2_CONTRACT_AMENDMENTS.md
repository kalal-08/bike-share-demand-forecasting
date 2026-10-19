# Phase 2 contract amendments

Authority: owner-approved ADR-0005, 2026-10-20. This is a narrow change register, not another roadmap. The canonical master plan supplies the complete design.

Source reference: Bike_V2_Phase2_Reference.pdf, edition 2026-10-18, pages 62-65 (contracts), 68-69 (gates), 75-78 (proposed ADRs).

- BIKE-DG-01 / FR-002: representative source admission at Stage 0; exhaustive admitted archive/member integrity at Stage 1 before modeling. Unexamined objects never receive integrity PASS.
- BIKE-DG-02/03 / T23/T26: propagate quarantines and missing directional assignment into partial buckets, feature-window eligibility and excluded evaluation denominators. Station service state stays independent.
- FR-013/014 / T25: exclude started_at < origin < ended_at rides in MVP evaluation; report excluded in-window arrivals and affected percentage after plan freezing.
- FR-019/020: artifact-specific rights assessment; MIT code license does not cover third-party datasets. Raw archives are never published.
- FR-011/012: stock/capacity/budget feasibility is under instantaneous-transfer abstraction; surrogate slacks are not replay or observed failures.
- FR-009/024 / T24: finite-sample 80% rank is ceil((n+1)*0.8), never capped; return INSUFFICIENT_CALIBRATION when unavailable or below minimum n.
- FR-001: existing clean V1 checkout is preserved; no redundant clone.
- BIKE-DG-05: bounded resource evidence is not dataset adequacy; hard Stage 0 limits are in ADR-0005.

ADRs 0001-0004 remain proposed design references except for the choices explicitly approved in the owner's Stage 0 instruction. Implementation evidence and outstanding decisions are recorded in PROJECT_STATUS and HANDOFF; approval never means unexecuted tests passed.

# Citi Bike V2 project status

Current stage: Phase 4 Stage 0 only, on `stage/0-admission`.

Base V1 commit: `89fa8ff7f5b5b2fe4e03be536cbbb890596a9772`.

Owner approved the ten readiness corrections and bounded Stage 0 execution on 2026-10-20. Canonical plan: `BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md`; accepted change record: ADR-0005. No other stage is authorized.

Stage 0 decision: **BLOCKED**. The final admission decision is stored in `../artifacts/v2/stage0/stage0_verdict.json`. Missing evidence is never interpreted as PASS. Stage 1 cannot begin: source timezone, authentic DST proof, cohort adequacy and the real-source end-to-end spike remain open. The representative cached April archive passed member CRC/hash checks; this does not authenticate all 24 archives.

Preservation: V1 source modules, SQL, dependency requirements, tests, figures, historical results and Git history are retained. The V1 test suite passed 13 tests before edits. Database inspection is read-only.

Known gates: source timezone, authentic DST coverage, training-only cohort adequacy, exhaustive archive integrity, full-member resource benchmark, V2 Linux CI, final public pack rights and hosting account access remain evidence-dependent. Stage 1 is not automatically started.

# Stage 3 next expansion — proposed, not authorized

The fixed pilot passed, but one source ID over two days cannot establish full-scale
spill/runtime sufficiency. Keep the approved policy and 100-ID frozen cohort.

Recommend one predeclared 24-hour validation slice for all 100 IDs before full
monthly materialization: 2026-02-15T05Z through exclusive 2026-02-16T05Z.
This schedules 4,800 directional origins and 115,200 lead rows. Do not select IDs
or dates from pilot performance. Use the same immutable input manifest, source
proofs and native pipeline; no CSV/ZIP access or source reconstruction.

Proposed new grant: 1,800 seconds, 2-GiB aggregate RSS, 2-GiB additional disk,
6-GiB authentication, 3,600,000 physical source-row reservations, 16-MiB source-file
reservations, 4,800 origin rows, 115,200 lead rows and 4,000,000 declared derived
reservations. Preserve 10-GiB free disk, 1-GiB launch/512-MiB runtime RAM,
512,000,000-byte DuckDB memory and 1-GiB spill. Fresh linked accounting; no refunds
or reuse of the pilot allowance. One initial projection; recover authenticated
owned caches only within the same grant. No automatic full-stage expansion.

Measure this wider partition before proposing a complete development-scope run.
The full 100-ID hourly development scope has approximately 2.77 million origins
and 66.47 million lead rows; metrics and exact publication costs do not scale
reliably from a 2,304-row pilot. Full-stage scheduling/budgets and the two-origin
human review remain explicit admission requirements. No Stage 4 authority.

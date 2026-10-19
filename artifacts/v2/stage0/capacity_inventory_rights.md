# Inventory and capacity admission

Observed historical trip files contain completed trip endpoints, not historical bike/dock inventories. No usable historical inventory archive was authenticated during Stage 0. A current GBFS capture would not prove 2024-2026 inventory; no status feed was downloaded or published.

Accepted MVP mode: synthetic initial station stock and explicitly synthetic capacity unless a source-backed, timestamped capacity proxy is separately admitted. No observed historical inventory or real missed-demand claim is allowed. Capacity ranges, scenario seeds and source/proxy version remain pending; Stage 0 did not invent station stock values for real stations.

The approved instantaneous-transfer abstraction covers integer stock, capacity, allowed arcs and move budget. Truck schedules, vehicle capacity and travel-time feasibility are excluded. Solver slacks are surrogate objective terms; eventual replay metrics are separate simulated outcomes.

MVP evaluation excludes rides satisfying started_at < origin < ended_at, including their within-horizon arrivals. Report excluded arrival count and percentage over otherwise eligible within-horizon arrivals; compute only after freezing decisions. Initial transit may then be zero under that explicit reduced replay population. Actual exclusion counts and percentages are NOT_RUN because the source-time gate blocks the real-source replay spike. No invented zero percentage is reported.

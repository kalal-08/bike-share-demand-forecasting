from datetime import datetime, timezone

import pytest

from scripts import stage0_followup as followup


def station_validity(*stations):
    return {station: [{"valid_from_utc": "2025-01-01T00:00:00+00:00",
        "valid_to_utc": "2027-01-01T00:00:00+00:00", "station_version": station + "-fixture-v1",
        "source_evidence_hash": "a" * 64}] for station in stations}


def synthetic_rows(rows):
    return [dict(source_manifest_id="synthetic-manifest", source_member="fixture.csv",
        source_row_number=index, ride_id=f"fixture-{index}", **row) for index, row in enumerate(rows, 1)]


def probe(rows, cohort, source_complete, **kwargs):
    validity = kwargs.pop("station_validity", station_validity("A", "B", "OTHER", "5276.04"))
    audit = kwargs.pop("audit", None)
    result = followup.quality_probe(synthetic_rows(rows), cohort, source_complete,
        station_validity=validity, **kwargs)
    if audit is not None:
        audit.update(result)
    return result["station_hours"]


def test_missing_endpoint_keeps_valid_count_without_tainting_other_stations():
    rows = [{"started_at": "2026-03-08T07:15:00+00:00", "ended_at": "2026-03-08T08:15:00+00:00",
             "start_station_id": "A", "end_station_id": ""}]
    result = probe(rows, {"A", "B"}, source_complete=True)
    assert result[("A", "departures", "2026-03-08T07:00:00+00:00")] == {"count": 1, "state": "COMPLETE"}
    assert result[("B", "arrivals", "2026-03-08T08:00:00+00:00")] == {"count": 0, "state": "COMPLETE"}


def test_ambiguous_time_does_not_create_zero_or_invent_fold():
    rows = [{"started_at": "2025-11-02 01:30:00", "ended_at": "2025-11-02 02:15:00",
             "start_station_id": "A", "end_station_id": "B"}]
    result = probe(rows, {"A", "B"}, source_complete=True,
                                    timestamp_policy=followup.TIMESTAMP_POLICY)
    for hour in ("2025-11-02T05:00:00+00:00", "2025-11-02T06:00:00+00:00"):
        assert result[("A", "departures", hour)]["count"] is None
    assert not followup.eligible_window(["COMPLETE", "PARTIAL_SOURCE"])
    assert followup.evaluation_denominator(["COMPLETE", "PARTIAL_SOURCE", "SOURCE_MISSING"]) == 1


def test_unknown_timezone_blocks_all_utc_assignment():
    with pytest.raises(ValueError, match="source timezone"):
        probe([{"started_at": "2026-04-01 10:00:00", "ended_at": "2026-04-01 11:00:00",
                                 "start_station_id": "A", "end_station_id": "B"}], {"A"}, True)


def test_incomplete_source_never_creates_complete_observation():
    rows = [{"started_at": "2026-03-08T07:15:00+00:00", "ended_at": "2026-03-08T08:15:00+00:00",
             "start_station_id": "A", "end_station_id": "B"}]
    result = probe(rows, {"A", "B"}, source_complete=False)
    assert all(x["count"] is None and x["state"] == "PARTIAL_SOURCE" for x in result.values())


def test_range_reader_rejects_changed_object_before_consuming_body(tmp_path, monkeypatch):
    import io

    class ChangedResponse(io.BytesIO):
        status = 206
        headers = {"ETag": '"changed"', "Content-Range": "bytes 0-9/10"}

    monkeypatch.setattr(followup, "OUT", tmp_path)
    monkeypatch.setattr(followup.urllib.request, "urlopen", lambda *a, **k: ChangedResponse(b"0123456789"))
    budget = {"reserved_bytes": 0, "received_bytes": 0, "limit_bytes": 100}
    reader = followup.ZipRangeReader("https://example.invalid/file", 10, '"expected"', [], budget)
    with pytest.raises(ValueError, match="identity"):
        reader.read(1)
    assert budget["received_bytes"] == 0
    assert budget["reserved_bytes"] == 10


def test_followup_attempt_cap_survives_reinvocation(tmp_path, monkeypatch):
    import json

    monkeypatch.setattr(followup, "OUT", tmp_path)
    monkeypatch.setattr(followup, "PRIVATE", tmp_path / "private")
    for name, data in {
        "source_budget.json": {"reserved_bytes": 0, "received_bytes": 0, "limit_bytes": 100},
        "resume_object_metadata.json": [{"url": "https://example.invalid/file"}],
        "dst_range_probe.json": [{"url": "https://example.invalid/file", "attempts": [{}, {}]}],
    }.items():
        (tmp_path / name).write_text(json.dumps(data))
    with pytest.raises(followup.LimitExceeded, match="two follow-up"):
        followup.source_probe()


@pytest.mark.parametrize("day,expected", [("2026-03-08", 23), ("2025-11-02", 25)])
def test_dst_day_grid_uses_elapsed_utc_hours_and_keeps_fall_offsets(day, expected):
    from datetime import timedelta
    from zoneinfo import ZoneInfo

    zone = ZoneInfo("America/New_York")
    local_start = datetime.fromisoformat(day).replace(tzinfo=zone)
    start = local_start.astimezone(timezone.utc)
    end = (local_start + timedelta(days=1)).astimezone(timezone.utc)
    grid = followup.physical_hours(start, end)
    assert grid[-1] + timedelta(hours=1) == end
    assert len(set(grid)) == expected
    if expected == 23:
        assert 2 not in [x.astimezone(zone).hour for x in grid]
    else:
        repeated = [x for x in grid if x.astimezone(zone).hour == 1]
        assert [x.isoformat() for x in repeated] == ["2025-11-02T05:00:00+00:00", "2025-11-02T06:00:00+00:00"]
        assert [x.astimezone(zone).strftime("%z") for x in repeated] == ["-0400", "-0500"]


def test_normal_spring_clock_skip_does_not_mark_valid_hours_partial():
    rows = [{"started_at": "2026-03-08 01:15:00", "ended_at": "2026-03-08 03:15:00",
             "start_station_id": "A", "end_station_id": "B"}]
    result = probe(rows, {"A", "B"}, source_complete=True,
                                    timestamp_policy=followup.TIMESTAMP_POLICY)
    assert {key[2] for key in result} == {"2026-03-08T06:00:00+00:00", "2026-03-08T07:00:00+00:00"}
    assert all(x["state"] == "COMPLETE" for x in result.values())
    assert followup.eligible_window([x["state"] for x in result.values()])


def test_fall_quarantine_masks_reach_real_feature_and_evaluation_checks():
    rows = [{"started_at": "2025-11-02 01:30:00", "ended_at": "2025-11-02 02:15:00",
             "start_station_id": "A", "end_station_id": "B"}]
    result = probe(rows, {"A", "B"}, source_complete=True,
                                    timestamp_policy=followup.TIMESTAMP_POLICY)
    hours = ["2025-11-02T05:00:00+00:00", "2025-11-02T06:00:00+00:00", "2025-11-02T07:00:00+00:00"]
    states = [result["A", "departures", h]["state"] for h in hours]
    assert not followup.eligible_window(states)
    assert followup.evaluation_denominator(states) == 1
    assert [result["A", "departures", h]["count"] for h in hours[:2]] == [None, None]


def test_approved_endpoint_preserves_raw_and_never_assigns_ambiguous_offset():
    raw = "2025-11-02 01:52:07.056"
    result = followup.timestamp_endpoint(raw, followup.TIMESTAMP_POLICY)
    assert result["raw"] == raw
    assert result["utc"] is None
    assert result["status"] == "AMBIGUOUS_LOCAL_DST"
    assert len(result["candidates_utc"]) == 2
    assert result["policy_basis"] == "OWNER_APPROVED_PROVISIONAL"
    assert result["provider_timezone_verified"] is False
    valid = followup.timestamp_endpoint("2026-03-08 03:15:00", followup.TIMESTAMP_POLICY)
    assert valid["utc"] == "2026-03-08T07:15:00+00:00"


@pytest.mark.parametrize("raw", ["", "bad", "2026-03-08 02:15:00"])
def test_unbounded_time_taints_whole_direction_not_just_observed_hour(raw):
    from datetime import timedelta

    start = datetime(2026, 3, 8, 5, tzinfo=timezone.utc)
    hours = followup.physical_hours(start, start + timedelta(hours=23))
    rows = [{"started_at": raw, "ended_at": "2026-03-08 03:15:00",
             "start_station_id": "A", "end_station_id": "B"}]
    result = probe(rows, {"A", "B"}, True,
        timestamp_policy=followup.TIMESTAMP_POLICY, hours=hours)
    assert all(result["A", "departures", h.isoformat()]["count"] is None for h in hours)
    assert result["B", "arrivals", "2026-03-08T07:00:00+00:00"]["count"] == 1


def test_seasonal_probe_reads_only_complete_pre_origin_history():
    from datetime import timedelta

    origin = datetime(2025, 11, 10, 4, tzinfo=timezone.utc)
    history = (origin - timedelta(hours=168)).isoformat()
    key = ("A", "departures", history)
    grid = {key: {"count": 7, "state": "COMPLETE"}}
    assert followup.seasonal_prediction(grid, "A", "departures", origin, 1) == 7
    # Future targets must not participate even when their values are extreme.
    grid["A", "departures", origin.isoformat()] = {"count": 99999, "state": "COMPLETE"}
    assert followup.seasonal_prediction(grid, "A", "departures", origin, 1) == 7
    grid[key] = {"count": None, "state": "PARTIAL_SOURCE"}
    assert followup.seasonal_prediction(grid, "A", "departures", origin, 1) is None
    with pytest.raises(ValueError):
        followup.seasonal_prediction(grid, "A", "departures", origin, 169)


def test_april_sample_cannot_approve_an_origin_even_without_uncertainty():
    origin = datetime(2026, 4, 15, 4, tzinfo=timezone.utc)
    rows = [{"started_at": "2026-04-08 00:15:00", "ended_at": "2026-04-08 00:30:00",
             "start_station_id": "5276.04", "end_station_id": "5276.04"}]
    result = followup.april_origin_rejections(synthetic_rows(rows), [origin],
        station_validity=station_validity("5276.04", "OTHER"))
    assert result[0]["status"] == "NOT_DISQUALIFIED_BY_SAMPLE"
    assert result[0]["source_completeness"] == "NOT_VERIFIED"


def test_missing_station_alone_no_longer_disqualifies_known_id_origin():
    origin = datetime(2026, 4, 15, 4, tzinfo=timezone.utc)
    rows = [{"started_at": "2026-04-08 00:15:00", "ended_at": "2026-04-08 00:30:00",
             "start_station_id": "OTHER", "end_station_id": ""}]
    result = followup.april_origin_rejections(synthetic_rows(rows), [origin],
        station_validity=station_validity("5276.04", "OTHER"))[0]
    assert result["status"] == "NOT_DISQUALIFIED_BY_SAMPLE"
    assert result["excluded_history_cells"] == 0
    assert result["excluded_target_cells"] == 0
    assert result["affected_leads"] == {}
    assert result["reason_cell_counts"] == {}
    assert result["source_completeness"] == "NOT_VERIFIED"


def test_unbounded_selected_station_time_disqualifies_all_predeclared_origins():
    from datetime import timedelta

    origins = [datetime(2026, 4, 15, 4, tzinfo=timezone.utc) + timedelta(days=d) for d in range(7)]
    rows = [{"started_at": "bad", "ended_at": "2026-04-08 00:30:00",
             "start_station_id": "5276.04", "end_station_id": "OTHER"}]
    results = followup.april_origin_rejections(synthetic_rows(rows), origins,
        station_validity=station_validity("5276.04", "OTHER"))
    assert len(results) == 7
    assert all(r["excluded_history_cells"] == r["excluded_target_cells"] == 24 for r in results)
    assert all(r["status"] == "DISQUALIFIED_BY_SAMPLE_WITNESS" for r in results)


@pytest.mark.parametrize("start,end,departures,arrivals,unassigned", [
    ("A", "B", 1, 1, 0), ("", "B", 0, 1, 1), ("A", "", 1, 0, 1),
    ("", "", 0, 0, 2), ("UNKNOWN", "B", 0, 1, 1), (123, "B", 0, 1, 1),
])
def test_known_id_target_counts_endpoints_independently(start, end, departures, arrivals, unassigned):
    audit = {}
    result = probe([{"started_at": "2026-04-08T04:10:00+00:00", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": start, "end_station_id": end}], {"A", "B"}, True, audit=audit)
    hour = "2026-04-08T04:00:00+00:00"
    assert result["A", "departures", hour]["count"] == departures
    assert result["B", "arrivals", hour]["count"] == arrivals
    assert result["B", "departures", hour]["count"] == 0
    assert len(audit["unassigned_endpoints"]) == unassigned
    assert audit["replay_candidates"][0]["eligible"] is (unassigned == 0)
    assert audit["target_definition_version"] == "KNOWN_ID_RECORDED_ENDPOINTS_V1"


def test_known_id_ledger_retains_provenance_and_matching_directional_rates():
    audit = {}
    rows = [{"started_at": "2026-04-08T04:10:00+00:00", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": "", "end_station_id": "B", "start_station_name": "Do not infer A",
        "start_lat": 40.7, "start_lng": -74.0, "rideable_type": "electric_bike"},
        {"started_at": "2026-04-08T04:25:00+00:00", "ended_at": "2026-04-08T04:30:00+00:00",
        "start_station_id": "A", "end_station_id": "B", "rideable_type": "classic_bike"}]
    probe(rows, {"A", "B"}, True, audit=audit)
    entry, = audit["unassigned_endpoints"]
    assert entry["provenance"] == {"source_manifest_id": "synthetic-manifest", "source_member": "fixture.csv",
        "source_row_number": 1, "direction": "departures"}
    assert entry["station_id_raw"] == ""
    assert entry["station_name_raw"] == "Do not infer A"
    assert entry["timestamp"]["raw"] == "2026-04-08T04:10:00+00:00"
    assert entry["assignment_status"] == "MISSING_STATION_ID"
    assert entry["reason_codes"] == ["MISSING_STATION_ID"]
    assert audit["source_time_policy_version"] == "NY_WALL_PROVISIONAL_V1"
    assert audit["policy_basis"] == "OWNER_APPROVED_PROVISIONAL"
    assert audit["provider_timezone_verified"] is False
    assert audit["quality_summary"]["by_direction"]["departures"]["source_endpoints"] == 2
    assert audit["quality_summary"]["by_direction"]["departures"]["unassigned_rate"] == 0.5
    assert audit["quality_summary"]["by_direction"]["arrivals"]["unassigned_rate"] == 0
    electric = next(x for x in audit["quality_summary"]["by_time_and_type"]
        if x["direction"] == "departures" and x["rideable_type"] == "electric_bike")
    assert electric["time_bucket_utc"] == "2026-04-08T04:00:00+00:00"
    assert electric["source_endpoints"] == electric["unassigned_endpoints"] == 1


def test_known_id_valid_out_of_cohort_is_not_unknown_or_missing():
    audit = {}
    probe([{"started_at": "2026-04-08T04:10:00+00:00", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": "OTHER", "end_station_id": "B"}], {"A", "B"}, True, audit=audit)
    assert audit["unassigned_endpoints"] == []
    assert audit["quality_summary"]["by_direction"]["departures"]["known_out_of_cohort_endpoints"] == 1
    assert audit["replay_candidates"][0]["boundary"] == ["EXTERNAL", "INTERNAL"]
    assert audit["replay_candidates"][0]["eligible"] is True


def test_known_id_requires_time_valid_evidence_and_preserves_boundary():
    validity = station_validity("A", "B")
    validity["A"][0]["valid_to_utc"] = "2026-04-08T04:00:00+00:00"
    audit = {}
    result = probe([{"started_at": "2026-04-08T04:00:00+00:00", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": "A", "end_station_id": "B"}], {"A", "B"}, True,
        station_validity=validity, audit=audit)
    assert result["A", "departures", "2026-04-08T04:00:00+00:00"]["count"] is None
    assert result["B", "arrivals", "2026-04-08T04:00:00+00:00"]["count"] == 1
    assert audit["unassigned_endpoints"][0]["assignment_status"] == "OUTSIDE_STATION_VALIDITY"
    assert audit["replay_candidates"][0]["eligible"] is False
    assert audit["replay_candidates"][0]["boundary"] is None


def test_known_id_complete_zero_differs_from_partial_source_and_empty_rate():
    from datetime import timedelta

    start = datetime(2026, 4, 8, 4, tzinfo=timezone.utc)
    hours = followup.physical_hours(start, start + timedelta(hours=1))
    audit = {}
    complete = probe([], {"A"}, True, hours=hours, audit=audit)
    partial = probe([], {"A"}, False, hours=hours)
    assert complete["A", "departures", start.isoformat()] == {"count": 0, "state": "COMPLETE"}
    assert partial["A", "departures", start.isoformat()] == {"count": None, "state": "PARTIAL_SOURCE"}
    assert audit["quality_summary"]["by_direction"]["departures"]["unassigned_rate"] is None


def test_known_id_unknown_ambiguous_endpoint_is_quarantined_without_blanket_taint():
    audit = {}
    result = probe([{"started_at": "2025-11-02 01:30:00", "ended_at": "2025-11-02 02:15:00",
        "start_station_id": "", "end_station_id": "B"}], {"A", "B"}, True,
        timestamp_policy=followup.TIMESTAMP_POLICY, audit=audit)
    assert result["A", "departures", "2025-11-02T05:00:00+00:00"]["count"] == 0
    assert result["A", "departures", "2025-11-02T06:00:00+00:00"]["count"] == 0
    entry, = audit["unassigned_endpoints"]
    assert entry["timestamp"]["utc"] is None
    assert len(entry["timestamp"]["candidates_utc"]) == 2
    assert entry["time_bucket_utc"] == "UNKNOWN_TIME"
    assert entry["reason_codes"] == ["MISSING_STATION_ID", "AMBIGUOUS_LOCAL_DST"]
    assert audit["replay_candidates"][0]["boundary"] is None


def test_known_id_validity_must_not_resolve_an_ambiguous_fold():
    validity = station_validity("A", "B")
    # Only the first fold is inside this evidence interval; it still cannot select an offset.
    validity["A"][0]["valid_to_utc"] = "2025-11-02T06:00:00+00:00"
    audit = {}
    result = probe([{"started_at": "2025-11-02 01:30:00", "ended_at": "2025-11-02 02:15:00",
        "start_station_id": "A", "end_station_id": "B"}], {"A", "B"}, True,
        station_validity=validity, timestamp_policy=followup.TIMESTAMP_POLICY, audit=audit)
    assert result["A", "departures", "2025-11-02T05:00:00+00:00"]["count"] is None
    assert result["A", "departures", "2025-11-02T06:00:00+00:00"]["count"] is None
    assert audit["quarantined_endpoints"][0]["timestamp"]["utc"] is None
    assert audit["replay_candidates"][0]["eligible"] is False


def test_known_id_unknown_unbounded_time_stays_in_ledger_without_contaminating_counts():
    from datetime import timedelta

    start = datetime(2026, 4, 8, 4, tzinfo=timezone.utc)
    audit = {}
    result = probe([{"started_at": "bad", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": "", "end_station_id": "B"}], {"A", "B"}, True,
        hours=followup.physical_hours(start, start + timedelta(hours=2)),
        timestamp_policy=followup.TIMESTAMP_POLICY, audit=audit)
    assert [result["A", "departures", h]["count"] for h in
        ["2026-04-08T04:00:00+00:00", "2026-04-08T05:00:00+00:00"]] == [0, 0]
    assert audit["unassigned_endpoints"][0]["timestamp"]["status"] == "MISSING_OR_INVALID_TIME"


def test_known_id_invalid_duration_is_not_a_completed_trip_or_a_complete_zero():
    audit = {}
    result = probe([{"started_at": "2026-04-08T04:30:00+00:00", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": "A", "end_station_id": "B"}], {"A", "B"}, True, audit=audit)
    assert result["A", "departures", "2026-04-08T04:00:00+00:00"]["count"] is None
    assert result["B", "arrivals", "2026-04-08T04:00:00+00:00"]["count"] is None
    assert len(audit["quarantined_endpoints"]) == 2
    assert audit["replay_candidates"][0]["eligible"] is False


def test_known_id_evidence_and_provenance_fail_before_consuming_rows():
    def forbidden_rows():
        pytest.fail("Rows must not be consumed without station-validity evidence")
        yield

    with pytest.raises(ValueError, match="station.validity"):
        followup.quality_probe(forbidden_rows(), {"A"}, True)
    validity = station_validity("A")
    validity["A"][0]["source_evidence_hash"] = ""
    with pytest.raises(ValueError, match="evidence"):
        followup.quality_probe(forbidden_rows(), {"A"}, True, station_validity=validity)
    with pytest.raises(ValueError, match="provenance"):
        followup.quality_probe([{}], {"A"}, True, station_validity=station_validity("A"))


def test_known_id_duplicate_inputs_require_upstream_reconciliation():
    row = synthetic_rows([{"started_at": "2026-04-08T04:10:00+00:00", "ended_at": "2026-04-08T04:20:00+00:00",
        "start_station_id": "A", "end_station_id": "B"}])[0]
    for duplicate in [dict(row), dict(row, source_row_number=2)]:
        with pytest.raises(ValueError, match="duplicate"):
            followup.quality_probe([row, duplicate], {"A", "B"}, True,
                station_validity=station_validity("A", "B"))


def test_known_id_result_always_preserves_ledger_and_reconciles_endpoint_categories():
    common = {"ended_at": "2026-04-08T04:20:00+00:00", "end_station_id": "B"}
    rows = synthetic_rows([dict(common, start_station_id=station, started_at=raw) for station, raw in
        [("A", "2026-04-08T04:10:00+00:00"), ("", "2026-04-08T04:10:00+00:00"),
         ("OTHER", "2026-04-08T04:10:00+00:00"), ("A", "bad")]])
    result = followup.quality_probe(rows, {"A", "B"}, False, timestamp_policy=followup.TIMESTAMP_POLICY,
        hours=[datetime(2026, 4, 8, 4, tzinfo=timezone.utc)], station_validity=station_validity("A", "B", "OTHER"))
    assert result["target_definition_version"] == "KNOWN_ID_RECORDED_ENDPOINTS_V1"
    assert len(result["unassigned_endpoints"]) == len(result["quarantined_endpoints"]) == 1
    departures = result["quality_summary"]["by_direction"]["departures"]
    assert departures == {"source_endpoints": 4, "unassigned_endpoints": 1, "unassigned_rate": 0.25,
        "known_out_of_cohort_endpoints": 1, "accepted_cohort_endpoints": 1, "quarantined_known_endpoints": 1}
    arrivals = result["quality_summary"]["by_direction"]["arrivals"]
    assert arrivals["source_endpoints"] == arrivals["accepted_cohort_endpoints"] == 4
    assert arrivals["unassigned_endpoints"] == arrivals["quarantined_known_endpoints"] == 0
    assert result["quality_summary"]["source_complete"] is False
    assert all(x["count"] is None for x in result["station_hours"].values())


def test_known_id_rejects_invalid_policy_even_for_empty_input():
    with pytest.raises(ValueError, match="source timezone"):
        followup.quality_probe([], {"A"}, True, timestamp_policy="GUESS_UTC",
            station_validity=station_validity("A"))


def test_known_id_rejects_overlapping_validity_and_naive_grid():
    validity = station_validity("A")
    validity["A"].append(dict(validity["A"][0], station_version="A-ambiguous-v2"))
    with pytest.raises(ValueError, match="overlapping"):
        followup.quality_probe([], {"A"}, True, station_validity=validity)
    with pytest.raises(ValueError, match="aware"):
        followup.quality_probe([], {"A"}, True, hours=[datetime(2026, 4, 8, 4)],
            station_validity=station_validity("A"))


def test_known_id_all_leads_use_only_pre_origin_counts_with_separate_labels():
    from datetime import timedelta

    origin = datetime(2026, 4, 15, 4, tzinfo=timezone.utc)
    history = origin - timedelta(hours=168)
    hours = followup.physical_hours(history, origin + timedelta(hours=24))
    rows = [{"started_at": (base + timedelta(hours=h, minutes=10)).isoformat(),
        "ended_at": (base + timedelta(hours=h, minutes=20)).isoformat(),
        "start_station_id": "A", "end_station_id": "A"} for base in (history, origin) for h in range(24)]
    rows.append({"started_at": (history + timedelta(minutes=30)).isoformat(),
        "ended_at": (history + timedelta(minutes=40)).isoformat(), "start_station_id": "", "end_station_id": "A"})
    before = probe(rows, {"A"}, True, hours=hours)
    assert [followup.seasonal_prediction(before, "A", "departures", origin, h) for h in range(1, 25)] == [1] * 24
    assert [followup.seasonal_prediction(before, "A", "arrivals", origin, h) for h in range(1, 25)] == [2] + [1] * 23
    target_states = [before["A", direction, (origin + timedelta(hours=h)).isoformat()]["state"]
        for direction in ("departures", "arrivals") for h in range(24)]
    assert followup.evaluation_denominator(target_states) == 48
    # Changing actual future endpoints changes labels, never the already-issued baseline.
    mutated = [dict(row, start_station_id="B", end_station_id="B") if 24 <= n < 48 else row
        for n, row in enumerate(rows)]
    after = probe(mutated, {"A"}, True, hours=hours)
    assert after["A", "departures", origin.isoformat()]["count"] == 0
    for direction in ("departures", "arrivals"):
        assert [followup.seasonal_prediction(after, "A", direction, origin, h) for h in range(1, 25)] == [
            followup.seasonal_prediction(before, "A", direction, origin, h) for h in range(1, 25)]


def test_known_id_quarantined_history_blocks_only_its_directional_predictions():
    from datetime import timedelta

    origin = datetime(2026, 4, 15, 4, tzinfo=timezone.utc)
    history = origin - timedelta(hours=168)
    hours = followup.physical_hours(history, origin + timedelta(hours=24))
    result = probe([{"started_at": "bad", "ended_at": (history + timedelta(minutes=20)).isoformat(),
        "start_station_id": "A", "end_station_id": "A"}], {"A"}, True,
        hours=hours, timestamp_policy=followup.TIMESTAMP_POLICY)
    assert [followup.seasonal_prediction(result, "A", "departures", origin, h) for h in range(1, 25)] == [None] * 24
    assert [followup.seasonal_prediction(result, "A", "arrivals", origin, h) for h in range(1, 25)] == [1] + [0] * 23
    assert followup.evaluation_denominator([result["A", "departures", origin.isoformat()]["state"],
        result["A", "arrivals", origin.isoformat()]["state"]]) == 1


@pytest.mark.parametrize("runner", [followup.approved_spike, followup.april_precheck])
def test_known_id_real_source_runners_require_identity_evidence_before_io(runner, monkeypatch):
    class NoSourceAccess:
        def __truediv__(self, name):
            pytest.fail("Real-source paths must not be touched without explicit identity evidence")

    monkeypatch.setattr(followup, "PRIVATE", NoSourceAccess())
    with pytest.raises(ValueError, match="station.validity"):
        runner()

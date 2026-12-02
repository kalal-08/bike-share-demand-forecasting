import hashlib
import json

import pytest

from scripts.stage7_zone_readiness import (
    MetadataReader, assign_zones, common_origin_ids, connected_groups,
    retrospective_assessment, zone_rules,
)


def test_bounded_metadata_authentication_and_dataset_refusal(tmp_path):
    path = tmp_path / 'catalog.json'
    raw = b'{"ids":["001"]}'
    path.write_bytes(raw)
    pin = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    reader = MetadataReader(tmp_path, max_bytes=len(raw))
    assert reader.read(path, pin) == {'ids': ['001']}
    with pytest.raises(ValueError, match='ceiling'):
        reader.read(path, pin)
    with pytest.raises(ValueError, match='authentication'):
        MetadataReader(tmp_path).read(path, dict(sha256='0' * 64))
    with pytest.raises(ValueError, match='scope'):
        MetadataReader(tmp_path).read(tmp_path / 'trip.parquet')
    with pytest.raises(ValueError, match='scope'):
        MetadataReader(tmp_path).read(tmp_path.parent / 'other.json')


def test_geographic_pairing_holes_cut_boundary_and_missing_pins():
    geography = dict(projection=dict(west=0, north=10, x_scale=1, y_scale=1),
                     view_box=[0, 0, 10, 10],
                     paths={'Example': 'M0,0 10,0 10,10 0,10Z M4,4 6,4 6,6 4,6Z'})
    rules = {'Example': dict(axis=0, cuts=[5], names=['South', 'North'])}
    stations = {'001': {'point': [3, 2]}, '002': {'point': [5, 2]},
                'hole': {'point': [5, 5]}, 'missing': {'point': None},
                'outside': {'point': [20, 2]}}
    assert assign_zones(stations, geography, rules) == {
        '001': 'South', '002': 'North', 'hole': 'Other mapped areas'}
    with pytest.raises(ValueError, match='coordinate'):
        assign_zones({'bad': {'point': [float('nan'), 1]}}, geography, rules)
    geography['paths'] = {'Example': 'M0,0 Q1,1 2,2Z'}
    with pytest.raises(ValueError, match='command'):
        assign_zones({}, geography, rules)


def test_distance_graph_components_and_isolates_are_exact():
    result = connected_groups({'001': [40, -74], '002': [40.001, -74],
                               '003': [41, -74]}, 500)
    assert result == dict(components=[['001', '002'], ['003']],
                         directed_candidate_arcs=2, isolated_ids=['003'])
    assert connected_groups({}, 1000)['components'] == []
    with pytest.raises(ValueError, match='bounded'):
        connected_groups({str(i): [0, 0] for i in range(101)}, 1000)


def test_origin_masks_preserve_exact_ids_and_timezone():
    catalog = dict(cohort=['001', '1'], forecast=dict(starts={
        '001': {'2026-07-15': 1 << 4}, '1': {'2026-07-15': 1 << 5}}))
    assert common_origin_ids(catalog, '2026-07-15T04:00:00+00:00') == {'001'}
    assert common_origin_ids(catalog, '2026-07-16T04:00:00+00:00') == set()
    with pytest.raises(ValueError, match='UTC'):
        common_origin_ids(catalog, '2026-07-15T04:00:00')
    catalog['forecast']['starts']['1']['2026-07-15'] = -1
    with pytest.raises(ValueError, match='bitmask'):
        common_origin_ids(catalog, '2026-07-15T04:00:00Z')


def test_all_replay_nodes_protected_even_when_aggregate_improves():
    before = {'donor': dict(rejected_departures=2, full_dock_returns=10),
              'receiver': dict(rejected_departures=10, full_dock_returns=2)}
    after = {'donor': dict(rejected_departures=3, full_dock_returns=4),
             'receiver': dict(rejected_departures=4, full_dock_returns=2)}
    result = retrospective_assessment(before, after)
    assert result['qualifies'] is False
    assert result['deltas']['donor']['rejected_departures'] == 1
    after['donor']['rejected_departures'] = 2
    assert retrospective_assessment(before, after)['qualifies'] is True
    assert retrospective_assessment(before, before)['qualifies'] is False
    with pytest.raises(ValueError, match='populations'):
        retrospective_assessment(before, {'donor': after['donor']})


def test_zone_config_fails_closed_on_frontend_contract_change():
    with pytest.raises(ValueError, match='declaration'):
        zone_rules('const replacement={};')
    with pytest.raises(ValueError, match='configuration'):
        zone_rules("const areaSplits={\n A:{axis:0,cuts:[1],names:['a','b']}\n};")

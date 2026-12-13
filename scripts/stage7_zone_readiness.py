"""Bounded catalog-only zone diagnostics; never opens forecast or trip datasets."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import time


class MetadataReader:
    def __init__(self, root, max_bytes=32 * 1024**2):
        self.root = Path(root).resolve()
        self.max_bytes = max_bytes
        self.bytes_read = 0
        self.inputs = []

    def read(self, path, pin=None):
        path = Path(path)
        path = (self.root / path).resolve() if not path.is_absolute() else path.resolve()
        if not path.is_relative_to(self.root) or path.suffix not in {'.json', '.html'}:
            raise ValueError('metadata path outside permitted scope')
        size = path.stat().st_size
        if size > 2 * 1024**2 or self.bytes_read + size > self.max_bytes:
            raise ValueError('metadata byte ceiling exceeded')
        self.bytes_read += size
        with path.open('rb') as stream:
            raw = stream.read(size + 1)
        if len(raw) != size:
            raise ValueError('metadata changed during read')
        digest = hashlib.sha256(raw).hexdigest()
        if pin and (digest != pin['sha256'] or size != pin.get('bytes', size)):
            raise ValueError('metadata authentication failed')
        self.inputs.append(dict(path=str(path.relative_to(self.root)), bytes=size, sha256=digest))
        return json.loads(raw) if path.suffix == '.json' else raw.decode('utf-8-sig')


def zone_rules(html):
    """Read the current browsing rules without executing frontend code."""
    block = re.search(r'const areaSplits=\{(.*?)\n\};', html, re.S)
    if not block:
        raise ValueError('area split declaration unavailable')
    rules = {}
    for name, axis, cuts, names in re.findall(
        r"(\w+):\{axis:([01]),cuts:\[([^]]+)\],names:\[([^]]+)\]\}", block[1]
    ):
        labels = re.findall(r"'([^']+)'", names)
        thresholds = [float(v) for v in cuts.split(',')]
        if len(labels) != len(thresholds) + 1 or thresholds != sorted(thresholds):
            raise ValueError('invalid area split')
        rules[name] = dict(axis=int(axis), cuts=thresholds, names=labels)
    if len(rules) != 4 or sum(len(r['names']) for r in rules.values()) != 10:
        raise ValueError('unsupported browsing zone configuration')
    return rules


def outline_rings(paths):
    result = {}
    for name, path in paths.items():
        # The existing simplified outlines contain absolute M/L coordinate pairs and Z closures.
        if re.sub(r'[MLZ\s\d.,\-]', '', path):
            raise ValueError('unsupported outline command')
        result[name] = []
        for part in path.split('Z'):
            points = [tuple(map(float, pair)) for pair in re.findall(r'(-?[\d.]+),(-?[\d.]+)', part)]
            if len(points) >= 3:
                result[name].append(points)
    return result


def assign_zones(stations, geography, rules):
    p = geography['projection']
    left, top, width, height = geography['view_box']
    rings = outline_rings(geography['paths'])
    assignments = {}
    for station, row in stations.items():
        point = row.get('point')
        if point is None:
            continue
        if (len(point) != 2 or any(type(v) not in (int, float) or not math.isfinite(v) for v in point)
                or not -90 <= point[0] <= 90 or not -180 <= point[1] <= 180):
            raise ValueError('invalid paired coordinate')
        x = (point[1] - p['west']) * p['x_scale']
        y = (p['north'] - point[0]) * p['y_scale']
        if not (left <= x <= left + width and top <= y <= top + height):
            continue
        area = 'Other mapped areas'
        for name, polygons in rings.items():
            crossings = 0
            for polygon in polygons:
                for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
                    if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                        crossings += 1
            if crossings % 2:
                rule = rules.get(name)
                area = rule['names'][sum(point[rule['axis']] >= c for c in rule['cuts'])] if rule else name
                break
        assignments[station] = area
    return assignments


def distance_metres(a, b):
    lat1, lat2 = math.radians(a[0]), math.radians(b[0])
    value = math.sin((lat2 - lat1) / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(math.radians(b[1] - a[1]) / 2)**2
    return 6371000 * 2 * math.asin(math.sqrt(min(1, max(0, value))))


def connected_groups(points, radius):
    if len(points) > 100 or not math.isfinite(radius) or radius <= 0:
        raise ValueError('bounded candidate graph required')
    neighbors = {station: set() for station in points}
    ids = sorted(points)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if distance_metres(points[a], points[b]) <= radius:
                neighbors[a].add(b)
                neighbors[b].add(a)
    unseen = set(ids)
    groups = []
    while unseen:
        pending = [min(unseen)]
        unseen.remove(pending[0])
        group = []
        while pending:
            station = pending.pop()
            group.append(station)
            for other in sorted(neighbors[station] & unseen):
                unseen.remove(other)
                pending.append(other)
        groups.append(sorted(group))
    return dict(components=sorted(groups, key=lambda g: (-len(g), g)),
                directed_candidate_arcs=sum(map(len, neighbors.values())),
                isolated_ids=sorted(s for s in ids if not neighbors[s]))


def common_origin_ids(catalog, origin):
    instant = datetime.fromisoformat(origin)
    if instant.utcoffset() is None or instant.utcoffset().total_seconds() != 0 or instant.minute or instant.second or instant.microsecond:
        raise ValueError('whole-hour UTC origin required')
    day, hour = instant.date().isoformat(), instant.hour
    starts = catalog['forecast']['starts']
    if not set(starts) <= set(catalog['cohort']):
        raise ValueError('forecast index outside accepted cohort')
    for days in starts.values():
        if any(type(mask) is not int or not 0 <= mask < 2**24 for mask in days.values()):
            raise ValueError('invalid origin bitmask')
    return {s for s, days in starts.items() if days.get(day, 0) & (1 << hour)}


def retrospective_assessment(baseline, candidate):
    """Diagnostics only; these evaluation counts must never select prospective moves."""
    if not baseline or set(baseline) != set(candidate):
        raise ValueError('identical complete replay populations required')
    differences = {}
    for station in baseline:
        differences[station] = {}
        for field in ('rejected_departures', 'full_dock_returns'):
            a, b = baseline[station][field], candidate[station][field]
            if any(type(v) is not int or v < 0 for v in (a, b)):
                raise ValueError('nonnegative integer outcomes required')
            differences[station][field] = b - a
    values = [v for row in differences.values() for v in row.values()]
    return dict(qualifies=all(v <= 0 for v in values) and any(v < 0 for v in values),
                deltas=differences, scope='RETROSPECTIVE_ALL_DECLARED_NODES')


def audit(root):
    started = time.monotonic()
    reader = MetadataReader(root)
    web = Path('data/v2/stage7/history_full_v1/web')
    maps = Path('data/v2/stage7/coordinate_expansion_v1/web')
    manifest = reader.read(web / 'manifest.json')
    if manifest['status'] != 'ACCEPTED':
        raise ValueError('accepted history catalog required')
    catalog = reader.read(web / 'catalog.json', manifest['packs']['catalog.json'])
    s2 = reader.read('data/v2/stage2/full_stage_20261101_v3/accepted/manifest.json', dict(sha256=manifest['stage2']))
    cohort = reader.read(s2['outputs']['training_cohort.json']['path'], s2['outputs']['training_cohort.json'])
    s4 = reader.read('data/v2/stage4/recovery_20261104_v1/accepted_research_v1/manifest.json', dict(sha256=manifest['stage4']))
    if (set(cohort['source_station_ids']) != set(catalog['cohort']) or len(catalog['cohort']) != 100
            or s4['lineage']['cohort'] != s2['lineage']['cohort_hash']):
        raise ValueError('accepted cohort lineage differs')
    map_manifest = reader.read(maps / 'manifest.json')
    if map_manifest['history_catalog_sha256'] != manifest['packs']['catalog.json']['sha256']:
        raise ValueError('coordinate catalog lineage differs')
    html = reader.read('data/v2/stage7/preview/explore-candidate.html')
    rules = zone_rules(html)
    geography = reader.read('data/v2/stage7/preview/nyc-borough-outline.json')
    zones = [name for rule in rules.values() for name in rule['names']]
    rows = []
    for month in ('2026-07', '2026-08', '2026-09'):
        pack = reader.read(maps / (month + '.json'), map_manifest['packs'][month + '.json'])
        if pack['month'] != month:
            raise ValueError('coordinate month differs')
        assignments = assign_zones(pack['stations'], geography, rules)
        origin = month + '-15T04:00:00+00:00'
        supported = common_origin_ids(catalog, origin)
        for zone in zones + ['Other mapped areas', 'Staten Island']:
            ids = sorted(s for s, area in assignments.items() if area == zone)
            current = sorted(set(ids) & set(catalog['cohort']))
            indexed = sorted(set(current) & supported)
            graph = connected_groups({s: pack['stations'][s]['point'] for s in indexed}, 1000)
            eligible = [s for s in ids if s in cohort['training_summary'] and all(
                coverage >= cohort['min_coverage'] and activity >= cohort['min_activity']
                for coverage, activity in cohort['training_summary'][s])]
            rows.append(dict(month=month, zone=zone, mapped_ids=len(ids), cohort_ids=len(current),
                indexed_common_origin_ids=len(indexed), origin=origin, candidate_graph=graph,
                additional_training_threshold_candidates=len(set(eligible) - set(catalog['cohort'])),
                training_threshold_failures=len(set(ids) & set(cohort['training_summary']) - set(eligible)),
                training_summary_unavailable=len(set(ids) - set(cohort['training_summary'])),
                planning_geometry='NOT_VERIFIED_MONTHLY_RETROSPECTIVE_OBSERVATIONS',
                trajectory_proof='ACCEPTED_EXPORT_INDEX_ONLY', candidate_radius_metres=1000))
    return dict(status='METADATA_READINESS_DIAGNOSTICS', catalog_ids=len(catalog['ids']),
        cohort_ids=len(catalog['cohort']), rows=rows, inputs=reader.inputs,
        bytes_read=reader.bytes_read, elapsed_seconds=time.monotonic() - started,
        scope='CATALOG_ONLY_NO_TRIP_FEATURE_OR_PREDICTION_PARTITION_READS',
        limitations=['Candidate distance graph is not road or truck feasibility.',
                     'Monthly display points and September-derived zone cuts are not origin-safe planning evidence.',
                     'Forecast index coverage does not independently reverify forecast cells.',
                     'Training-threshold candidates have not received expanded forecasts or calibration.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = json.dumps(audit(args.root), indent=2, allow_nan=False)
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            stream.write(result + '\n')
    else:
        print(result)


if __name__ == '__main__':
    main()

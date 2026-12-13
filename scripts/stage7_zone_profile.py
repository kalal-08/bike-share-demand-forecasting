"""Grant-gated, disk-backed zone input profiling. Never admits, solves or replays."""

import argparse
from collections import Counter
from datetime import datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
import time
from types import SimpleNamespace

import psutil
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from scripts.stage0_snapshot import save_json
from scripts.stage5_pilot import PilotMeter, FINAL_SHA, COHORT_SHA
from scripts.stage7_zone_readiness import MetadataReader, connected_groups
from src.v2.data.cached_batches import SampledResourceGuard
from src.v2.data.station_hour import contract_hash
from src.v2.data.verification import reserve_phase
from src.v2.contracts.scenario import Scenario
from src.v2.contracts.optimization import OptimizationPolicy
from src.v2.modeling.final_acceptance import read_accepted_trajectories
from src.v2.operations.compare import planning_from_rows
from src.v2.operations.extraction import FIELDS, save_scoped_rows

GIB = 1024**3
ORIGIN = '2026-07-15T04:00:00+00:00'
MEMBER = 'test_20260715T04.parquet'
PLANNING = ['source_station_id', 'direction', 'origin_utc', 'lead', 'target_start',
            'target_end', 'point', 'status', 'fit_cutoff_utc', 'feature_eligible',
            'max_feature_bucket_end', 'lower', 'upper', 'calibration_n', 'nominal_coverage']
LIMITS = dict(source_rows=5100000, endpoint_checks=10200000, derived_rows=50000000,
              source_bytes=2*GIB, authentication_bytes=4*GIB, forecast_bytes=8*1024**2,
              forecast_rows=115200, extraction_attempts=1)
EXECUTION_FILES = (
    'scripts/stage7_zone_profile.py', 'scripts/stage5_pilot.py', 'scripts/stage0_snapshot.py',
    'scripts/stage0_audit.py', 'scripts/stage7_zone_readiness.py',
    'src/v2/data/cached_batches.py', 'src/v2/data/verification.py', 'src/v2/data/collections.py',
    'src/v2/modeling/final_acceptance.py', 'src/v2/modeling/artifacts.py',
    'src/v2/operations/compare.py', 'src/v2/operations/extraction.py',
    'src/v2/contracts/scenario.py', 'src/v2/contracts/optimization.py',
    'src/v2/data/station_hour.py', 'src/v2/data/station_history.py')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def preflight(root):
    """Authenticate small metadata and inspect footers, without decoding dataset rows."""
    root = Path(root).resolve()
    reader = MetadataReader(root)
    readiness = reader.read('artifacts/v2/stage7/zone_readiness_v1.json')
    row = next(r for r in readiness['rows'] if r['month']=='2026-07' and r['zone']=='Lower Manhattan')
    nodes = row['candidate_graph']['components'][0]
    if row['origin'] != ORIGIN or len(nodes) != 35 or len(set(nodes)) != 35:
        raise ValueError('frozen July network differs')
    # Authenticate the specific prior rule/geometry inputs, without adopting them as origin-safe.
    for ref in readiness['inputs']:
        if ref['path'].endswith(('explore-candidate.html', 'nyc-borough-outline.json', '2026-07.json')):
            reader.read(ref['path'], ref)
    maps = root/'data/v2/stage7/coordinate_expansion_v1/web'
    coordinates = reader.read(maps/'2026-07.json')
    points = {n: coordinates['stations'][n]['point'] for n in nodes}
    graph = connected_groups(points, 1000)
    if graph['components'] != [nodes]:
        raise ValueError('pinned component disconnected')
    generations = []
    ref = dict(path=str(root/'data/v2/stage1/batch3_202609_recovery1/accepted/manifest.json'), sha256=FINAL_SHA)
    seen = set()
    while ref:
        if ref['sha256'] in seen or len(seen)>=24:
            raise ValueError('collection chain cycle or size')
        seen.add(ref['sha256'])
        manifest = reader.read(ref['path'], ref)
        generations.append(manifest)
        ref = manifest.get('parent')
    if len(generations)!=24 or len({m['source_month'] for m in generations})!=24:
        raise ValueError('collection month coverage differs')
    july = next(m for m in generations if m['source_month']=='2026-07')
    if len(july['objects'])!=1:
        raise ValueError('one July object required')
    source = july['objects'][0]
    source_path = Path(source['path']).resolve()
    if not source_path.is_relative_to(root) or source_path.stat().st_size != source['bytes']:
        raise ValueError('source metadata differs')
    with pq.ParquetFile(source_path) as parquet:
        if not set(FIELDS)<=set(parquet.schema_arrow.names):
            raise ValueError('source projection schema differs')
        source_rows = parquet.metadata.num_rows
    verdict = reader.read('artifacts/v2/stage4/stage4_verdict.json')
    if verdict['status'] != 'PASS_RESEARCH_SCOPE':
        raise ValueError('Stage 4 acceptance required')
    bundle_ref = verdict['accepted_manifest']
    bundle = reader.read(bundle_ref['path'], bundle_ref)
    stage2 = reader.read(bundle['lineage']['stage2']['path'], bundle['lineage']['stage2'])
    stage2_auth = reader.read(Path(bundle['lineage']['stage2']['path']).resolve().parent.parent/'authorization.json',
        dict(sha256=stage2['lineage']['pilot_gate']['authorization_sha256']))
    if (bundle['lineage']['cohort'] != COHORT_SHA or stage2_auth['collection_sha256'] != FINAL_SHA
            or bundle['lineage']['target'] != 'SOURCE_SNAPSHOT_RECORDED_IDS_V1'):
        raise ValueError('forecast lineage differs')
    forecast = bundle['outputs'][MEMBER]
    producer_root = Path(bundle_ref['path']).resolve().parent.parent
    producer_budget_bytes = (producer_root/'budget.json').stat().st_size
    # The existing normal reader consults producer metadata twice; charge both reads conservatively.
    if producer_budget_bytes>16*1024**2:
        raise ValueError('producer metadata exceeds bounded reader envelope')
    forecast_path = Path(forecast['path']).resolve()
    if not forecast_path.is_relative_to(root) or forecast_path.stat().st_size != forecast['bytes']:
        raise ValueError('forecast metadata differs')
    with pq.ParquetFile(forecast_path) as parquet:
        forecast_rows = parquet.metadata.num_rows
        columns = set(parquet.schema_arrow.names)
        if not (set(PLANNING)-{'status'})<=columns or not {'status','prediction_status'} & columns:
            raise ValueError('forecast planning schema differs')
    if source_rows>LIMITS['source_rows'] or forecast_rows>LIMITS['forecast_rows'] or forecast['bytes']>LIMITS['forecast_bytes']:
        raise ValueError('metadata exceeds proposed grant')
    return dict(status='PREFLIGHT_ONLY_AWAITING_NUMERIC_GRANT', origin=ORIGIN, nodes=nodes,
        collection_sha256=FINAL_SHA, cohort_sha256=COHORT_SHA, source=source,
        source_rows=source_rows, identity_generations=[m['identity'] for m in generations],
        identity_use='INHERITED_PINS_ONLY_ZERO_EXAMINATIONS_OR_QUERIES',
        input_root=str(producer_root), producer_budget_bytes=producer_budget_bytes, bundle=bundle_ref,
        bundle_members=[MEMBER], forecast=forecast, forecast_rows=forecast_rows,
        graph_sha256=contract_hash(dict(nodes=nodes, points=points, radius_metres=1000)),
        geometry='RETROSPECTIVE_MONTHLY_POINTS_NOT_APPROVED_FOR_SOLVING',
        graph=graph, metadata_inputs=reader.inputs, metadata_bytes=reader.bytes_read,
        observed_free_disk=shutil.disk_usage(root).free,
        observed_available_ram=psutil.virtual_memory().available,
        source_payload_hash_verified=False, forecast_payload_hash_verified=False,
        source_payload_reads=0, forecast_payload_reads=0,
        proposed_limits=LIMITS, max_seconds=1800,
        code_sha256={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in EXECUTION_FILES})


def project_candidates(path, output, nodes, origin, expected_rows, meter):
    """Retain uncertain endpoints, exact raw IDs and full inherited occurrence provenance."""
    if output.exists():
        raise ValueError('candidate already exists; no automatic extraction retry')
    meter.reserve('extraction_attempts', 1)
    meter.reserve('source_rows', expected_rows)
    meter.reserve('source_bytes', Path(path).stat().st_size)
    meter.reserve('endpoint_checks', 2*expected_rows)
    counts = Counter(source_rows=0, scoped_candidates=0, outside_scope=0)
    writer = None
    last = None
    try:
        with pq.ParquetFile(path) as source:
            if source.metadata.num_rows != expected_rows:
                raise ValueError('source row metadata differs')
            for batch in source.iter_batches(batch_size=16384, columns=FIELDS, use_threads=False):
                meter.check()
                meter.reserve('derived_rows', 8*batch.num_rows)
                table = pa.Table.from_batches([batch])
                indices = table['record_index'].to_pylist()
                if (any(type(i) is not int for i in indices)
                        or (indices and last is not None and indices[0]<=last)
                        or any(b<=a for a,b in zip(indices,indices[1:]))):
                    raise ValueError('source occurrence ordering differs')
                if indices: last = indices[-1]
                if pc.any(pc.fill_null(pc.not_equal(table['source_month'], '2026-07'), True)).as_py():
                    raise ValueError('source month differs')
                selected = []
                touches = []
                for side, name in [('start','started_at_utc'), ('end','ended_at_utc')]:
                    member = pc.fill_null(pc.is_in(table[side+'_station_raw'], value_set=pa.array(nodes)), False)
                    unresolved = pc.or_(pc.is_null(table[name]), pc.fill_null(
                        pc.not_equal(table[side+'_time_status'], 'UNAMBIGUOUS'), True))
                    within = pc.fill_null(pc.and_(pc.greater_equal(table[name], pa.scalar(origin)),
                        pc.less(table[name], pa.scalar(origin+timedelta(hours=24)))), False)
                    selected.append(pc.and_(member, pc.or_(unresolved, within)))
                    touches.append(member)
                relevant = pc.or_(*selected)
                subset = table.filter(relevant)
                # Reserve before native writer allocation; failures leave the partial file and charges intact.
                reserve_phase(meter.guard, output_bytes=3*subset.nbytes)
                if writer is None:
                    writer = pq.ParquetWriter(output, subset.schema, compression='zstd')
                writer.write_table(subset)
                counts['source_rows'] += table.num_rows
                counts['scoped_candidates'] += subset.num_rows
                counts['outside_scope'] += table.num_rows-subset.num_rows
                internal = pc.and_(*touches)
                counts['internal_candidates'] += pc.sum(pc.cast(pc.and_(relevant,internal),pa.int64())).as_py()
                for side in ('start','end'):
                    counts[side+'_unresolved_candidates'] += pc.sum(pc.cast(pc.or_(
                        pc.is_null(subset['started_at_utc' if side=='start' else 'ended_at_utc']),
                        pc.fill_null(pc.not_equal(subset[side+'_time_status'],'UNAMBIGUOUS'), True)),pa.int64())).as_py() or 0
                    counts[side+'_unverified_id_candidates'] += pc.sum(pc.cast(pc.fill_null(
                        pc.not_equal(subset[side+'_identity_status'],'HISTORICAL_VALIDITY_UNVERIFIED'),True),pa.int64())).as_py() or 0
        if counts['source_rows']!=expected_rows or counts['source_rows']!=counts['scoped_candidates']+counts['outside_scope']:
            raise ValueError('source reconciliation differs')
        counts['external_or_unassigned_candidates'] = counts['scoped_candidates']-counts['internal_candidates']
        return dict(counts=counts, admission_input_cap=20000,
            fits_current_input_cap=counts['scoped_candidates']<=20000,
            admitted_trips=None, identity_decisions='NOT_EXAMINED',
            scope='CANDIDATE_OCCURRENCES_NOT_ELIGIBLE_TRIPS')
    finally:
        if writer is not None: writer.close()


class ProfileMeter(PilotMeter):
    def __init__(self, work):
        self.work = Path(work)
        self.auth = load(self.work/'authorization.json')
        self.path = self.work/'budget.json'
        self.budget = load(self.path)
        if self.budget['authorization_sha256'] != hashlib.sha256((self.work/'authorization.json').read_bytes()).hexdigest():
            raise ValueError('authorization identity differs')
        self.authenticated = {}
        self.last_guard_check = 0
        self.guard = SampledResourceGuard(self.work, max_seconds=1800, max_rss=2*GIB,
            max_disk=2*GIB, min_free=10*GIB, min_available_ram=512*1024**2)


def validate_authority(auth, spec):
    if (auth.get('status')!='OWNER_APPROVED_PHASE_A' or auth.get('scope')!='PROFILE_ONLY_NO_ADMISSION_IDENTITY_SOLVE_REPLAY'
            or auth.get('spec_sha256')!=contract_hash(spec) or auth.get('limits')!=LIMITS
            or auth.get('max_seconds')!=1800 or type(auth.get('activated_epoch')) not in (float,int)
            or not 0<=time.time()-auth['activated_epoch']<1800):
        raise ValueError('fresh exact Phase A grant required')


def run(root, work, spec_path):
    """Requires a separately recorded owner grant; no activation is inferred by this CLI."""
    root, work = Path(root).resolve(), Path(work).resolve()
    if not work.is_relative_to(root/'data/v2/stage7'):
        raise ValueError('profile namespace outside Stage 7')
    spec = load(spec_path)
    auth = load(work/'authorization.json')
    validate_authority(auth, spec)
    if (set(spec.get('code_sha256',{}))!=set(EXECUTION_FILES)
            or auth.get('code_sha256')!=spec['code_sha256']):
        raise ValueError('complete executed revision binding required')
    if psutil.virtual_memory().available<GIB or shutil.disk_usage(work).free<12*GIB:
        raise RuntimeError('prelaunch RAM or peak coexistence reserve')
    if any((work/n).exists() for n in ('source_intent.json','profile_manifest.json','writer.lock')):
        raise ValueError('existing attempt requires explicit authenticated checkpoint recovery')
    # Exclusive ownership survives interruption. Never remove an old worker lock automatically.
    with (work/'writer.lock').open('x') as lock:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time()),lock)
    meter = ProfileMeter(work)
    meter.auth.update(input_root=spec['input_root'],bundle=spec['bundle'],bundle_members=spec['bundle_members'])
    meter.guard.start()
    try:
        with meter.phase('forecast_projection_validation'):
            for pin in spec['metadata_inputs']: meter.authenticate(pin, root)
            for name, sha in auth['code_sha256'].items():
                path = root/name
                meter.authenticate(dict(path=str(path),sha256=sha),root)
                frozen=work/'executed_code'/name
                frozen.parent.mkdir(parents=True,exist_ok=True)
                with frozen.open('xb') as stream: stream.write(path.read_bytes())
            consumer = SimpleNamespace(path=work, auth=meter.auth, budget=meter.budget,
                authenticate=meter.authenticate,reserve=meter.reserve)
            selected=[]
            origin=datetime.fromisoformat(spec['origin'])
            producer_budget=Path(spec['input_root'])/'budget.json'
            if producer_budget.stat().st_size!=spec['producer_budget_bytes']:
                raise ValueError('producer metadata sizing differs')
            meter.reserve('authentication_bytes',2*spec['producer_budget_bytes'])
            for frame in read_accepted_trajectories(consumer,spec['bundle'],producer_root=spec['input_root'],
                    members=spec['bundle_members'],columns=PLANNING):
                selected.extend(frame.loc[frame.source_station_id.isin(spec['nodes']) & frame.origin_utc.eq(origin)].to_dict('records'))
                if len(selected)>48*len(spec['nodes']):
                    raise ValueError('selected trajectory population exceeded')
            bundle=load(Path(spec['bundle']['path']))
            predictor=load(meter.authenticate(bundle['lineage']['decisions']['predictor'],root))
            calibration=load(meter.authenticate(bundle['lineage']['decisions']['calibration'],root))
            calibration=load(meter.authenticate(calibration['payload']['calibration'],root))
            if any(r['model_hash']!=predictor['payload']['models'][r['direction']]['sha256'] for r in selected):
                raise ValueError('selected model lineage differs')
            # Neutral validation shell only: these inventories/arcs are never solved or approved for Phase B.
            scenario=Scenario('profile_validation_only',origin,origin+timedelta(hours=24),
                {n:20 for n in spec['nodes']},{n:10 for n in spec['nodes']},42)
            planning_from_rows(scenario,OptimizationPolicy(0,(),'SYNTHETIC_EDGE_COST'),selected,
                contract_hash(spec['bundle']),model_available_at=datetime.fromisoformat(predictor['payload']['fit_cutoff']),
                calibration_available_at=datetime.fromisoformat(calibration['window'][1]))
            save_scoped_rows(work/'planning_projection.json',selected)
        with meter.phase('source_authentication_projection'):
            source=meter.authenticate(spec['source'],root)
            save_json(work/'source_intent.json',dict(source=spec['source'],automatic_retries=0))
            result=project_candidates(source,work/'candidates.parquet',spec['nodes'],origin,spec['source_rows'],meter)
            meter.assert_unchanged()
            result['candidate_pin']=dict(path=str(work/'candidates.parquet'),bytes=(work/'candidates.parquet').stat().st_size)
            from scripts.stage0_audit import digest
            meter.reserve('authentication_bytes',result['candidate_pin']['bytes'])
            result['candidate_pin']['sha256']=digest(work/'candidates.parquet',meter.check)
            save_json(work/'projection_checkpoint.json',result)
        meter.check()
        save_json(work/'profile_manifest.json',dict(status='PROFILE_COMPLETE_NOT_REPLAY_ACCEPTANCE',
            spec_sha256=contract_hash(spec),result=result,resources=meter.guard.measurements(),
            reservations=meter.budget['reservations'],identity_queries=0,solver_calls=0,replays=0))
        (work/'writer.lock').rename(work/'completed_owner.json')
    finally:
        meter.guard.stop()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--preflight',type=Path)
    parser.add_argument('--work',type=Path)
    parser.add_argument('--spec',type=Path)
    args=parser.parse_args()
    if args.preflight:
        if args.preflight.exists(): raise ValueError('immutable preflight already exists')
        save_json(args.preflight,preflight(args.repo))
    elif args.work and args.spec:
        run(args.repo,args.work,args.spec)
    else:
        parser.error('choose metadata --preflight or separately authorized --work and --spec')

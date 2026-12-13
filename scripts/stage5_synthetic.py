"""Publish bounded toy traces and metadata-only compatibility evidence for Batch 1."""

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path

from scripts.stage0_snapshot import save_json
from src.v2.contracts.scenario import Scenario, Trip, ReplaySource, POLICY
from src.v2.data.collections import _safe
from src.v2.data.station_hour import contract_hash
from src.v2.operations.events import admit_trips
from src.v2.operations.artifacts import run_scenario
from src.v2.operations.compatibility import audit_metadata


def examples():
    origin = datetime(2026, 2, 15, 5, tzinfo=timezone.utc)

    def trip(name, start, end, a='A', b='B', **changes):
        values = dict(occurrence_id=name, ride_id=name,
            start=origin+timedelta(minutes=start), end=origin+timedelta(minutes=end),
            start_id=a, end_id=b, start_id_status='SUPPORTED_RECORDED_ID',
            end_id_status='SUPPORTED_RECORDED_ID', identity_status='REPRESENTATIVE',
            start_time_status='UNAMBIGUOUS', end_time_status='UNAMBIGUOUS',
            raw_start=f'fixture minute {start}', raw_end=f'fixture minute {end}',
            provenance={'fixture': name})
        return Trip(**{**values, **changes})

    rows = [
        [trip('ride1',1,30), trip('ride2',40,50), trip('ride3',60,90,'B','A')],
        [trip('internal',1,5), trip('incoming',2,6,'X','A'), trip('full_external',2,7,'X','B'),
         trip('outgoing',8,9,'A','Y'), trip('unknown',3,4,None,'B',start_id_status='MISSING'),
         trip('ongoing',-1,10,'X','A')],
    ]
    return [dict(name=name, scenario=Scenario(name,origin,origin+timedelta(hours=24),
        {'A':2,'B':capacity}, {'A':1,'B':1}, 42), trips=trips,
        source=ReplaySource(contract_hash([t.payload() for t in trips]),contract_hash({'fixture':name})))
        for name,capacity,trips in zip(('canonical_v1','boundary_v1'),(2,1),rows,strict=True)]


def publish_examples(work, check, reserve):
    work=Path(work);repo=work.parents[3]
    destination=repo/'artifacts/v2/simulations';destination.mkdir(parents=True,exist_ok=True)
    reports=[]
    for case,expected in zip(examples(),({'A':1,'B':1},{'A':0,'B':1}),strict=True):
        admission=admit_trips(case['scenario'],case['trips'],case['source'])
        result=run_scenario(work/'runs',case['name'],case['scenario'],admission,check=check)
        assert result['result']['final_stock']==expected
        cached=run_scenario(work/'runs',case['name'],case['scenario'],admission,check=check)
        assert cached['cache_hit'] and cached['manifest']==result['manifest']
        reports.append(dict(name=case['name'],scenario=case['scenario'].payload(),
            admission=admission.report, result=result['result'], validation=result['validation'],
            accepted_manifest=result['manifest'],cache_hit_verified=True))

    root=repo/'data/v2/stage1'

    def read_json(ref):
        check();path=_safe(ref['path'],root)
        if path.suffix!='.json' or path.stat().st_size>8*1024**2:
            raise ValueError('only bounded JSON metadata is authorized')
        reserve('metadata_auth_bytes',path.stat().st_size)
        payload=path.read_bytes()
        if ref.get('sha256') and hashlib.sha256(payload).hexdigest()!=ref['sha256']:
            raise ValueError('metadata pin differs')
        return json.loads(payload)

    compatibility=audit_metadata(dict(path=str(root/'batch3_202609_recovery1/accepted/manifest.json'),
        sha256='44f2733bb7c788813631eebe5b4834bc1ac0c5c5a3151f0a2fdc2bac1bd054dc'),root,read_json)
    save_json(destination/'synthetic_fixture_trace.json',reports)
    save_json(destination/'simulator_policy.json',dict(policy=POLICY,inventory='SYNTHETIC',
        diversion_only=True,initial_internal_transit=0,interval='[origin,end)',
        primary_tie_order='RETURNS_FIRST',sensitivity_tie_order='DEPARTURES_FIRST',
        unknown_endpoints='EXCLUDED_NOT_EXTERNAL',ongoing_trips='EXCLUDED_WITH_DENOMINATOR',
        conservation='stock + internal_transit = initial_bikes + external_in - external_out'))
    save_json(destination/'sim_validation_report.json',dict(status='PASS_SYNTHETIC_ONLY',
        traces=[r['validation'] for r in reports], authentic_replay='NOT_STARTED',
        owner_trace_review='PENDING',full_stage5_pass=False))
    text=['# Stage 5 synthetic trace review','',
        'Owner review is pending. These toy inventories and outcomes are synthetic, not observed operations.','']
    for report in reports:
        text.extend(['## '+report['name'],'',
            '| UTC | Event | Node | Outcome | Node stock before/after | Transit | In | Out |',
            '|---|---|---|---|---|---|---|---|'])
        for row in report['result']['ledger']:
            text.append(f"| {row['timestamp_utc']} | {row['kind']} | {row['node']} | {row['outcome']} | "
                f"{row['stock_before']}/{row['stock_after']} | {row['transit_after']} | "
                f"{row['external_in_after']} | {row['external_out_after']} |")
        text.extend(['', 'Final stock: '+json.dumps(report['result']['final_stock'])+'.',
            'Admission/exclusion denominators: `'+json.dumps(report['admission'],sort_keys=True)+'`.',''])
    (destination/'two_trace_review.md').write_text('\n'.join(text),encoding='utf-8')
    evidence=repo/'artifacts/v2/stage5';evidence.mkdir(parents=True,exist_ok=True)
    save_json(evidence/'metadata_compatibility.json',compatibility)
    verdict=dict(status='BATCH1_SYNTHETIC_PASS_STAGE5_IN_PROGRESS',full_stage5_pass=False,
        authentic_processing=False,batch2='NOT_STARTED',batch3='NOT_STARTED',
        owner_trace_review='PENDING',compatibility_scope='24_MONTHS_METADATA_ONLY',
        remaining=['Owner review of two traces','Separately authorized authentic February pilot',
                   'Cached sensitivity checks and full Stage 5 acceptance'])
    save_json(evidence/'stage5_verdict.json',verdict)
    return dict(verdict=verdict,metadata_months=len(compatibility['months']),
        metadata_issues={r['source_month']:r['issues'] for r in compatibility['months'] if r.get('issues')},
        accepted_runs=[r['accepted_manifest'] for r in reports])

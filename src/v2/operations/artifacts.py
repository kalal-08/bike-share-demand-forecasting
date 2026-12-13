"""Immutable synthetic runs with explicit acceptance and retained-result recovery."""

from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import time

import psutil

from scripts.stage0_snapshot import save_json
from src.v2.data.collections import _safe,_pin
from src.v2.data.station_hour import contract_hash
from src.v2.operations.simulation import replay
from src.v2.operations.validation import validate_replay


@lru_cache(maxsize=1)
def implementation_hash():
    files=[Path(__file__).parent/name for name in ('events.py','simulation.py','validation.py','artifacts.py')]
    files.append(Path(__file__).parent.parent/'contracts/scenario.py')
    return contract_hash({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})


def input_key(scenario,admission):
    return contract_hash(dict(planning=scenario.planning_hash,replay=admission.replay_hash,implementation=implementation_hash()))


def pin(path,check=lambda:None,*,meter=None):
    if meter is not None:meter.reserve('authentication_bytes',Path(path).stat().st_size)
    return _pin(Path(path),check)


def checked_json(ref,root,check,*,meter=None):
    path=_safe(ref['path'],root);actual=pin(path,check,meter=meter)
    if actual!=ref:raise ValueError('artifact hash differs')
    return json.loads(path.read_text(encoding='utf-8'))


def _write_once(path,value):
    if path.exists():
        if json.loads(path.read_text(encoding='utf-8'))!=value:raise ValueError('immutable candidate differs')
    else:save_json(path,value)


def read_result(work,*,expected_key=None,check=lambda:None,meter=None):
    work=_safe(Path(work).absolute(),Path(work).absolute().parent)
    if (work/'writer.lock').exists() or not (work/'manifest.json').exists():raise ValueError('run is not accepted')
    manifest=json.loads((work/'manifest.json').read_text(encoding='utf-8'))
    expected_status={'SYNTHETIC_FIXTURE_ONLY':'ACCEPTED_SYNTHETIC_ONLY',
        'FEBRUARY_SOURCE_ONLY':'ACCEPTED_REPLAY_RESEARCH_SCOPE',
        'SOURCE_MONTH_SUBSET_V1':'ACCEPTED_REPLAY_RESEARCH_SCOPE'}.get(manifest.get('data_scope'))
    if expected_status is None or manifest.get('status')!=expected_status:raise ValueError('scope-specific acceptance required')
    if expected_key is not None and manifest['input_key']!=expected_key:raise ValueError('immutable run inputs differ')
    values={name:checked_json(ref,work,check,meter=meter) for name,ref in manifest['outputs'].items()}
    if (set(values)!={'scenario','input','result','validation'} or values['validation']['status']!='PASS_SYNTHETIC_REPLAY'
            or values['validation']['result_hash']!=contract_hash(values['result'])
            or values['result']['planning_hash']!=contract_hash(values['scenario'])
            or values['result']['replay_hash']!=contract_hash(values['input'])):
        raise ValueError('accepted proof bindings differ')
    return dict(manifest=pin(work/'manifest.json',check,meter=meter),cache_hit=True,**values)


def recover_dead_writer(work,scenario,admission):
    work=Path(work).resolve();lease=work/'writer.lock'
    owner=json.loads(lease.read_text(encoding='utf-8'));descriptor=work/'descriptor.json'
    expected=input_key(scenario,admission)
    if (owner.get('input_key')!=expected or type(owner.get('pid')) is not int
            or not isinstance(owner.get('created'),(int,float)) or not descriptor.exists()
            or json.loads(descriptor.read_text(encoding='utf-8'))['input_key']!=expected):
        raise ValueError('unknown publication owner')
    try:
        if psutil.Process(owner['pid']).create_time()==owner['created']:raise ValueError('live publication owner')
    except psutil.NoSuchProcess:pass
    lease.rename(work/f'recovered_owner_{time.time_ns()}.json')


def run_scenario(root,version,scenario,admission,*,check=lambda:None,meter=None):
    """Reuse accepted runs or authenticate saved candidates; never redo missing work silently."""
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',version):raise ValueError('invalid version')
    root=_safe(Path(root).absolute(),Path(root).absolute().parent)
    work=_safe(root/version,root);key=input_key(scenario,admission)
    if (work/'manifest.json').exists():return read_result(work,expected_key=key,check=check,meter=meter)
    work.mkdir(parents=True,exist_ok=True);lease=work/'writer.lock';descriptor=work/'descriptor.json'
    with lease.open('x') as stream:
        json.dump(dict(pid=os.getpid(),created=psutil.Process().create_time(),input_key=key),stream)
        stream.flush();os.fsync(stream.fileno())
    try:
        check()
        if descriptor.exists():
            state=json.loads(descriptor.read_text(encoding='utf-8'))
            if state['input_key']!=key:raise ValueError('immutable candidate inputs differ')
            for ref in state['outputs'].values():checked_json(ref,work,check,meter=meter)
            if not (work/'result.json').exists():raise ValueError('no retained result; use a separately budgeted namespace')
            result=json.loads((work/'result.json').read_text(encoding='utf-8'))
        else:
            if any(work.glob('*.json')):raise ValueError('unknown candidate files')
            result=replay(scenario,admission)
            state=dict(input_key=key,outputs={},data_scope=admission.source.data_scope,implementation_hash=implementation_hash())
            save_json(descriptor,state)
        for name,value in [('scenario',scenario.payload()),('input',admission.payload()),('result',result)]:
            path=work/(name+'.json');_write_once(path,value)
            state['outputs'][name]=pin(path,check,meter=meter);save_json(descriptor,state)
        # Inputs and result are durable before independent verification or final acceptance.
        proof=validate_replay(scenario,admission,result)
        _write_once(work/'validation.json',proof);state['outputs']['validation']=pin(work/'validation.json',check,meter=meter)
        save_json(descriptor,state)
        manifest={**state,'status':'ACCEPTED_SYNTHETIC_ONLY' if admission.source.data_scope=='SYNTHETIC_FIXTURE_ONLY'
            else 'ACCEPTED_REPLAY_RESEARCH_SCOPE'}
        _write_once(work/'manifest.json',manifest)
    finally:
        lease.rename(work/f'owner_{time.time_ns()}.json')
    accepted=read_result(work,expected_key=key,check=check,meter=meter);accepted['cache_hit']=False
    return accepted

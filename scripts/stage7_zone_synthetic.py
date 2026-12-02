"""Run focused Phase B tests with cumulative, grant-bound native-call accounting."""

from copy import deepcopy
from contextlib import contextmanager, ExitStack
import functools
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import sys
import time

from scripts.stage0_snapshot import save_json
from src.v2.data.cached_batches import SampledResourceGuard


class SyntheticMeter:
    def __init__(self, work):
        self.work=Path(work).resolve()
        self.auth=json.loads((self.work/'authorization.json').read_text())
        self.path=self.work/'budget.json'
        self.budget=json.loads(self.path.read_text())
        if (self.auth['scope']!='SYNTHETIC_FIXTURE_ONLY'
                or self.budget['authorization_sha256']!=hashlib.sha256((self.work/'authorization.json').read_bytes()).hexdigest()
                or self.budget['status']!='ACTIVE'):
            raise ValueError('active matching synthetic grant required')
        self.guard=SampledResourceGuard(self.work,max_seconds=max(.01,1800-(time.time()-self.auth['activated_epoch'])),
            max_rss=2*1024**3,max_disk=2*1024**3,min_free=10*1024**3,min_available_ram=512*1024**2,
            extra_files=[Path(__file__).resolve().parents[1]/p for p in (
                'scripts/stage7_zone_synthetic.py','src/v2/operations/zone_policy.py',
                'src/v2/operations/optimizer.py','tests/v2/test_zone_policy.py','tests/v2/test_zone_synthetic_meter.py')])

    def reserve(self,name,count):
        self.check()
        if type(count) is not int or count<0 or self.budget['reservations'].get(name,0)+count>self.auth['limits'][name]:
            raise RuntimeError(name+' ceiling')
        old=deepcopy(self.budget)
        self.budget['reservations'][name]=self.budget['reservations'].get(name,0)+count
        save_json(self.path,self.budget,expected=old)

    def check(self):
        if not 0<=time.time()-self.auth['activated_epoch']<1800:
            raise RuntimeError('Phase B continuous clock exhausted')
        self.guard.check()

    def authenticate(self,ref,root):
        path=Path(ref['path']).resolve()
        if not path.is_relative_to(self.work):
            raise ValueError('synthetic loader cannot open authentic input')
        self.reserve('metadata_bytes',path.stat().st_size)
        if (ref.get('bytes',path.stat().st_size)!=path.stat().st_size
                or hashlib.sha256(path.read_bytes()).hexdigest()!=ref['sha256']):
            raise ValueError('synthetic input authentication differs')
        return path


@contextmanager
def fixture_readers(work,meter):
    """Only the repository's bounded ParquetFile path is supported during preparation."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    import pyarrow.dataset as ds
    from unittest.mock import patch
    native=pq.ParquetFile
    def bounded(path,*args,**kwargs):
        if not isinstance(path,(str,Path)) or not Path(path).resolve().is_relative_to(Path(work).resolve()):
            raise PermissionError('Phase B Parquet must be inside fixture namespace')
        path=Path(path);meter.reserve('metadata_bytes',path.stat().st_size)
        result=native(path,*args,**kwargs)
        names=set(result.schema_arrow.names);count=result.metadata.num_rows
        category='forecast_cells' if 'source_station_id' in names else 'synthetic_trip_records'
        meter.reserve(category,count);meter.reserve('derived_rows',4*count)
        return result
    def unsupported(*args,**kwargs):
        raise PermissionError('unsupported native input API in Phase B; use bounded fixture ParquetFile')
    with ExitStack() as stack:
        stack.enter_context(patch.object(pq,'ParquetFile',bounded))
        for module,names in ((pq,('read_table','ParquetDataset')),(ds,('dataset',)),
                              (pa,('OSFile','memory_map','input_stream'))):
            for name in names:stack.enter_context(patch.object(module,name,unsupported))
        yield


@contextmanager
def instrument(meter):
    """Patch actual shared entry points before test modules import their aliases."""
    from ortools.sat.python import cp_model
    from src.v2.contracts.optimization import PlanningInputs
    from src.v2.operations import events,simulation,validation
    import pytest
    from unittest.mock import patch
    patches=[]
    def install(owner,name,value):
        item=patch.object(owner,name,value);item.start();patches.append(item)
    def aliases(original,wrapped):
        for module in list(sys.modules.values()):
            if module is None or not getattr(module,'__name__','').startswith(('scripts.','src.v2.')):continue
            for name,value in list(vars(module).items()):
                if value is original: install(module,name,wrapped)
    native=cp_model.CpSolver.solve
    @functools.wraps(native)
    def charged_solver(solver,*args,**kwargs):
        meter.reserve('solver_calls',1)
        if not 0<solver.parameters.max_time_in_seconds<=5 or solver.parameters.num_search_workers!=1:
            raise RuntimeError('native solve time/worker ceiling')
        return native(solver,*args,**kwargs)
    install(cp_model.CpSolver,'solve',charged_solver)
    original=PlanningInputs.__post_init__
    def planning(self):
        cells=sum(len(v) for values in (self.departures,self.arrivals) for v in values.values())
        meter.reserve('forecast_cells',cells);meter.reserve('derived_rows',4*cells)
        return original(self)
    install(PlanningInputs,'__post_init__',planning)
    admission=events.admit_trips
    @functools.wraps(admission)
    def charged_admission(scenario,trips,source,**kwargs):
        meter.reserve('admission_calls',1)
        # Fixture provenance can exercise authentic scope labels; the input firewall,
        # not that label, prevents genuine payload access in this synthetic process.
        rows=list(islice(trips,20001))
        meter.reserve('synthetic_trip_records',len(rows));meter.reserve('derived_rows',8*len(rows))
        if len(rows)>20000:raise ValueError('trip limit exceeded')
        return admission(scenario,rows,source,**kwargs)
    aliases(admission,charged_admission)
    replay=simulation.replay
    @functools.wraps(replay)
    def charged_replay(scenario,admission,*args,**kwargs):
        meter.reserve('replay_calls',1);meter.reserve('derived_rows',8*len(admission.events))
        return replay(scenario,admission,*args,**kwargs)
    aliases(replay,charged_replay)
    verifier=validation.validate_replay
    @functools.wraps(verifier)
    def charged_verifier(scenario,admission,result):
        meter.reserve('derived_rows',8*len(admission.events))
        return verifier(scenario,admission,result)
    aliases(verifier,charged_verifier)
    # Charge bounded fixture reference/enumeration and collection work even before a native call.
    class Plugin:
        @pytest.hookimpl(tryfirst=True)
        def pytest_runtest_setup(self,item):
            meter.reserve('derived_rows',100000)
    try:yield Plugin()
    finally:
        for item in reversed(patches):item.stop()


def main(work,tests):
    import pytest
    work=Path(work).resolve();meter=SyntheticMeter(work)
    attempt=len(meter.budget['attempts'])+1
    old=deepcopy(meter.budget)
    meter.budget['attempts'].append(dict(number=attempt,status='STARTED',tests=tests,started_epoch=time.time()))
    save_json(meter.path,meter.budget,expected=old)
    # Authentic payloads stay closed even if an accidentally broadened test tries opening them.
    repo=Path(__file__).resolve().parents[1]
    in_audit=False
    def audit(event,args):
        nonlocal in_audit
        if event not in ('open','sqlite3.connect') or not args or not isinstance(args[0],(str,bytes)):return
        raw=os.fsdecode(args[0])
        if event=='sqlite3.connect':
            if raw==':memory:':return
            if raw.startswith('file:'):
                from urllib.parse import urlparse
                from urllib.request import url2pathname
                raw=url2pathname(urlparse(raw).path)
            if not Path(raw).resolve().is_relative_to(work):
                raise PermissionError('Phase B SQLite must be inside fixture namespace')
            return
        path=Path(raw).resolve()
        if path.is_relative_to(repo/'data/v2') and not path.is_relative_to(work):
            raise PermissionError('Phase B cannot open authentic data payloads')
        mode=args[1]
        reading=isinstance(mode,str) and 'r' in mode
        if mode is None:reading=not(args[2] & (os.O_WRONLY|os.O_RDWR))
        if (not in_audit and reading and path.is_relative_to(work) and path.is_file()
                and path.name not in ('budget.json','authorization.json') and not path.name.endswith('.pending')):
            in_audit=True
            try:meter.reserve('metadata_bytes',path.stat().st_size)
            finally:in_audit=False
    sys.addaudithook(audit)
    meter.reserve('metadata_bytes',sum((repo/p).stat().st_size for p in tests if (repo/p).is_file()))
    code={}
    for name in ('scripts/stage7_zone_synthetic.py','src/v2/operations/zone_policy.py','src/v2/operations/optimizer.py',
                 'src/v2/operations/heuristic.py','src/v2/operations/validation.py','src/v2/operations/compare.py',
                 'src/v2/contracts/optimization.py','src/v2/contracts/scenario.py'):
        path=repo/name;raw=path.read_bytes();code[name]=hashlib.sha256(raw).hexdigest()
        frozen=work/f'executed_tests_{attempt}'/name;frozen.parent.mkdir(parents=True,exist_ok=True)
        with frozen.open('xb') as stream:stream.write(raw)
    save_json(work/f'test_execution_{attempt}.json',dict(code_sha256=code,tests=tests,authentic_processing=False))
    meter.guard.start();started=time.monotonic()
    try:
        with instrument(meter) as plugin, fixture_readers(work,meter):
            result=pytest.main([*tests,'-q','-p','no:cacheprovider','--tb=short',
                '--basetemp',str(work/f'tests_{attempt}')],plugins=[plugin])
        status='PASS' if result==0 else 'FAILED'
    except BaseException:
        result=1;status='INTERRUPTED';raise
    finally:
        old=deepcopy(meter.budget)
        meter.budget['attempts'][-1].update(status=status,seconds=time.monotonic()-started,resources=meter.guard.measurements())
        save_json(meter.path,meter.budget,expected=old);meter.guard.stop()
    return int(result)


if __name__=='__main__':
    raise SystemExit(main(sys.argv[1],sys.argv[2:]))

"""Fresh D.2 grant controller; reuse the existing synthetic native-call firewall."""

from contextlib import contextmanager, ExitStack
from copy import deepcopy
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch

from scripts.stage0_snapshot import save_json
from scripts.stage7_zone_synthetic import instrument, fixture_readers
from src.v2.data.cached_batches import SampledResourceGuard

ROOT = Path(__file__).resolve().parents[1]
FILES = ('scripts/stage7_ordered_synthetic.py', 'scripts/stage7_zone_synthetic.py',
         'src/v2/operations/ordered_policy.py', 'src/v2/operations/ordered_validation.py',
         'tests/v2/test_ordered_policy.py', 'src/v2/contracts/optimization.py',
         'src/v2/contracts/scenario.py', 'src/v2/operations/optimizer.py',
         'src/v2/operations/zone_policy.py', 'src/v2/operations/validation.py',
         'src/v2/operations/events.py', 'src/v2/operations/simulation.py',
         'src/v2/operations/heuristic.py', 'tests/v2/test_zone_policy.py',
         'tests/v2/test_simulation.py', 'tests/v2/test_optimizer.py',
         'scripts/stage5_synthetic.py', 'src/v2/operations/compare.py',
         'src/v2/operations/catalog.py', 'src/v2/operations/artifacts.py',
         'src/v2/operations/extraction.py')


class Meter:
    def __init__(self, work):
        self.work = Path(work).resolve()
        raw = (self.work/'authorization.json').read_bytes()
        self.auth = json.loads(raw)
        self.path = self.work/'accounting.json'
        if self.auth['scope'] != 'D2_SYNTHETIC_ONLY' or self.auth['status'] != 'ACTIVE':
            raise ValueError('active D.2 grant required')
        digest = hashlib.sha256(raw).hexdigest()
        if self.path.exists():
            self.budget = json.loads(self.path.read_bytes())
            if (self.budget['authorization_sha256'] != digest or self.budget['status'] != 'ACTIVE'
                    or any(a['status'] == 'STARTED' for a in self.budget['attempts'])):
                raise ValueError('unfinished or closed attempt requires explicit recovery')
        else:
            self.budget = dict(status='ACTIVE', authorization_sha256=digest, reservations={}, attempts=[])
            save_json(self.path, self.budget)
        remaining = self.auth['limits']['seconds'] - (time.time()-self.auth['activated_epoch'])
        if remaining <= 0:
            raise RuntimeError('D.2 continuous clock exhausted')
        self.guard = SampledResourceGuard(self.work, max_seconds=remaining,
            max_rss=2*1024**3, max_disk=128*1024**2, min_free=10*1024**3,
            min_available_ram=512*1024**2,
            extra_files=[ROOT/p for p in FILES if (ROOT/p).exists()])

    def check(self):
        if not 0 <= time.time()-self.auth['activated_epoch'] < self.auth['limits']['seconds']:
            raise RuntimeError('D.2 continuous clock exhausted')
        self.guard.check()

    def reserve(self, name, count):
        name = {'derived_rows':'derived', 'synthetic_trip_records':'admission_records'}.get(name, name)
        self.check()
        if type(count) is not int or count < 0:
            raise ValueError('nonnegative integer reservation required')
        used = self.budget['reservations'].get(name, 0)
        if name not in self.auth['limits'] or used+count > self.auth['limits'][name]:
            raise RuntimeError(name+' ceiling')
        old = deepcopy(self.budget)
        self.budget['reservations'][name] = used+count
        save_json(self.path, self.budget, expected=old)


def bounded_native(meter, native):
    def call(solver, *args, **kwargs):
        seconds = solver.parameters.max_time_in_seconds
        if not 0 < seconds <= 5 or solver.parameters.num_search_workers != 1:
            raise RuntimeError('native time/worker ceiling')
        meter.reserve('native_ms', math.ceil(seconds*1000))
        number = getattr(meter,'budget',{}).get('reservations',{}).get('solver_calls',0)
        receipt = dict(call=number,requested_ms=math.ceil(seconds*1000),status='STARTED')
        if hasattr(meter,'work'):
            save_json(meter.work/f'native_{number}_intent.json',receipt)
        try:
            result = native(solver, *args, **kwargs)
            receipt.update(status='RETURNED',native_status=str(result))
            return result
        except BaseException as exc:
            receipt.update(status='FAILED',error=type(exc).__name__)
            raise
        finally:
            if hasattr(meter,'work'):
                save_json(meter.work/f'native_{number}_receipt.json',receipt)
    return call


def controller_check():
    """Exercise the actual reservation wrapper with a stub, never a native solve."""
    from ortools.sat.python import cp_model
    calls = []
    class StubMeter:
        def reserve(self, name, count):
            calls.append((name, count))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = .25
    solver.parameters.num_search_workers = 1
    wrapped = bounded_native(StubMeter(), lambda *a, **k: 'STUB')
    assert wrapped(solver) == 'STUB' and calls == [('native_ms', 250)]
    solver.parameters.num_search_workers = 2
    try:
        wrapped(solver)
    except RuntimeError:
        pass
    else:
        raise AssertionError('worker refusal missing')
    class RefusingMeter:
        def reserve(self, *args):
            raise RuntimeError('exhausted')
    solver.parameters.num_search_workers = 1
    try:
        bounded_native(RefusingMeter(), lambda *a: calls.append('BYPASS'))(solver)
    except RuntimeError:
        pass
    assert 'BYPASS' not in calls
    calls.clear()
    with patch.object(cp_model.CpSolver,'solve',bounded_native(StubMeter(),lambda *a,**k:'STUB')):
        with instrument(StubMeter()):
            assert solver.solve(None) == 'STUB'
    assert calls == [('solver_calls',1),('native_ms',250)]
    return dict(status='PASS_STUB_ONLY',native_solves=0,requested_ms=250,
        direct_and_indirect_solver_reservation=True,refusal_prevents_native_call=True)


def bounded_replay(meter, native):
    def call(scenario, admission, *args, **kwargs):
        meter.reserve('replay_events',len(admission.events))
        return native(scenario,admission,*args,**kwargs)
    return call


@contextmanager
def replay_aliases(meter):
    from src.v2.operations import simulation
    native = simulation.replay
    wrapped = bounded_replay(meter,native)
    with ExitStack() as stack:
        for module in list(sys.modules.values()):
            if module is None or not getattr(module,'__name__','').startswith(('scripts.','src.v2.')):
                continue
            for name,value in list(vars(module).items()):
                if value is native:
                    stack.enter_context(patch.object(module,name,wrapped))
        yield


@contextmanager
def native_readers(meter):
    def deny(*args, **kwargs):
        raise PermissionError('D.2 native database/table API forbidden')
    with ExitStack() as stack:
        stack.enter_context(fixture_readers(meter.work,meter))
        try:
            import duckdb
        except ImportError:
            pass
        else:
            for name in ('connect','sql','query','execute','read_parquet','from_parquet','read_csv'):
                if hasattr(duckdb,name):
                    stack.enter_context(patch.object(duckdb,name,deny))
        yield


def main(work, tests):
    import pytest
    from ortools.sat.python import cp_model
    meter = Meter(work)
    work = meter.work
    audit_busy = False
    def audit(event, args):
        nonlocal audit_busy
        if event not in ('open', 'sqlite3.connect') or not args or not isinstance(args[0], (str, bytes)):
            return
        raw = os.fsdecode(args[0])
        if event == 'sqlite3.connect':
            raise PermissionError('D.2 identity/database access forbidden')
        path = Path(raw).resolve()
        if path.is_relative_to(ROOT/'data') and not path.is_relative_to(work):
            raise PermissionError('D.2 authentic payload access forbidden')
        if path.is_relative_to(ROOT/'artifacts') and path.suffix in ('.parquet', '.csv'):
            raise PermissionError('D.2 authentic table access forbidden')
        mode = args[1]
        reading = ('r' in mode or '+' in mode) if isinstance(mode, str) else not (args[2] & os.O_WRONLY)
        if (reading and not audit_busy and path.is_relative_to(ROOT) and path.is_file()
                and path.name not in ('accounting.json', 'authorization.json')
                and not path.name.endswith('.pending')):
            audit_busy = True
            try:
                meter.reserve('metadata_bytes', path.stat().st_size)
            finally:
                audit_busy = False
    sys.addaudithook(audit)
    number = len(meter.budget['attempts'])+1
    lock = work/'worker.lock'
    with lock.open('x',encoding='utf8') as stream:
        json.dump(dict(pid=os.getpid(),attempt=number,started_epoch=time.time(),
            authorization_sha256=meter.budget['authorization_sha256']),stream)
    old = deepcopy(meter.budget)
    meter.budget['attempts'].append(dict(number=number, status='STARTED', tests=tests))
    save_json(meter.path, meter.budget, expected=old)
    meter.reserve('derived', 100000)  # Binding, schema, hashing and receipt envelope.
    save_json(work/f'controller_checks_{number}.json', controller_check())
    code = {}
    for name in FILES:
        path = ROOT/name
        if path.exists():
            raw = path.read_bytes()
            code[name] = hashlib.sha256(raw).hexdigest()
            frozen = work/f'executed_{number}'/name
            frozen.parent.mkdir(parents=True, exist_ok=True)
            with frozen.open('xb') as stream:
                stream.write(raw)
    for test in tests:
        name = test.split('::',1)[0]
        if name not in code:
            raw = (ROOT/name).read_bytes()
            code[name] = hashlib.sha256(raw).hexdigest()
            frozen = work/f'executed_{number}'/name
            frozen.parent.mkdir(parents=True,exist_ok=True)
            with frozen.open('xb') as stream:
                stream.write(raw)
    save_json(work/f'execution_{number}.json', dict(files=code, tests=tests, authentic_reads=0))
    status = 'INTERRUPTED'
    result = 1
    meter.guard.start()
    try:
        native = cp_model.CpSolver.solve
        with patch.object(cp_model.CpSolver, 'solve', bounded_native(meter, native)):
            with native_readers(meter), replay_aliases(meter), instrument(meter) as plugin:
                # Older spelling must not bypass the common interception point.
                with patch.object(cp_model.CpSolver, 'Solve', cp_model.CpSolver.solve):
                    try:
                        ordered_policy = importlib.import_module('src.v2.operations.ordered_policy')
                    except ModuleNotFoundError:
                        result = pytest.main([*tests, '-q', '-p', 'no:cacheprovider', '--tb=short'], plugins=[plugin])
                    else:
                        token = ordered_policy.ACCOUNT.set(meter.reserve)
                        try:
                            result = pytest.main([*tests, '-q', '-p', 'no:cacheprovider', '--tb=short',
                                '--basetemp', str(work/f'tests_{number}')], plugins=[plugin])
                        finally:
                            ordered_policy.ACCOUNT.reset(token)
        status = 'PASS' if result == 0 else 'FAILED'
    finally:
        old = deepcopy(meter.budget)
        meter.budget['attempts'][-1].update(status=status, elapsed=time.time()-meter.auth['activated_epoch'],
            resources=meter.guard.measurements())
        save_json(meter.path, meter.budget, expected=old)
        meter.guard.stop()
        lock.rename(work/f'completed_owner_{number}.json')
    return int(result)


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1], sys.argv[2:]))

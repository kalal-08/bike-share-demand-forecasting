"""Bound expensive phases before allocation; keep exact checks in bounded ranges."""

import shutil
from pathlib import Path

from scripts.stage0_audit import LimitExceeded, digest
from scripts.stage0_snapshot import save_json


def output_root(work, manifest):
    """Bind zero-copy recovery to an ordinary accepted directory in the same workspace."""
    work = Path(work).resolve()
    raw = Path(manifest.get('output_root', work/'accepted'))
    path = raw.resolve()
    if (not raw.is_absolute() or path.name != 'accepted' or path.parent.parent != work.parent
            or any(p.is_symlink() or p.is_junction() for p in (raw, raw.parent))):
        raise ValueError('unsafe referenced output root')
    return path


def reserve_phase(guard, *, spill_bytes=0, output_bytes=0, journal_bytes=0, buffer_bytes=16 * 1024**2):
    """Refuse a phase whose declared worst-case growth cannot fit every existing cap."""
    values = (spill_bytes, output_bytes, journal_bytes, buffer_bytes)
    if any(type(n) is not int or n < 0 for n in values):
        raise ValueError('phase reservations must be nonnegative integer bytes')
    guard.check()
    paths = {p.resolve() for p in guard.path.rglob('*') if p.is_file()}
    paths.update(Path(p).resolve() for p in guard.extra_files if Path(p).is_file())
    used = sum(p.stat().st_size for p in paths)
    growth = sum(values)
    if hasattr(guard,'reserve_additional'):
        guard.reserve_additional(growth)
    margin = 16 * 1024**2
    if used + growth >= guard.max_disk - margin:
        raise LimitExceeded('phase reservation exceeds monthly disk allowance')
    if shutil.disk_usage(guard.path).free - growth < guard.min_free + margin:
        raise LimitExceeded('phase reservation violates free disk reserve')
    if hasattr(guard, 'combined'):
        total = sum(p.stat().st_size for p in guard.path.parent.rglob('*') if p.is_file())
        if (total + growth >= guard.combined['max_total_retained_stage1_disk_bytes'] - margin
                or total - guard.baseline + growth >= guard.combined['max_new_disk_bytes'] - margin):
            raise LimitExceeded('phase reservation exceeds retained/additional disk allowance')
    return growth


def checkpoint_outputs(work, manifest, guard):
    """Anchor the file descriptor before verification so an interruption does not lose it."""
    path = Path(work) / 'output_descriptor.json'
    save_json(path, manifest)
    return digest(path, guard)


def check_ordinals(db, view, population, guard, *, complete=False, batch_size=100000):
    """Check exact uniqueness without a full-history DISTINCT hash table."""
    if view not in {'sample', 'v_occurrences', 'v_retained', 'v_departures', 'v_arrivals'}:
        raise ValueError('unsupported ordinal view')
    if (type(population) is not int or population < 0
            or type(batch_size) is not int or batch_size <= 0):
        raise ValueError('ordinal population and batch size must be bounded integers')
    if db.execute(f'SELECT count(*) FROM {view} WHERE record_index IS NULL OR record_index NOT BETWEEN 1 AND ?', [population]).fetchone()[0]:
        raise ValueError('provenance ordinal outside declared population')
    for lower in range(1, population + 1, batch_size):
        guard()
        upper = min(population, lower + batch_size - 1)
        count = db.execute(f'SELECT count(*) FROM {view} WHERE record_index BETWEEN ? AND ?', [lower, upper]).fetchone()[0]
        # Check cardinality before DISTINCT: hostile repeated ordinals cannot grow the build.
        if count > upper - lower + 1 or (complete and count != upper - lower + 1):
            raise ValueError('provenance ordinal range population differs')
        unique = db.execute(f'SELECT count(DISTINCT record_index) FROM {view} WHERE record_index BETWEEN ? AND ?', [lower, upper]).fetchone()[0]
        if unique != count:
            raise ValueError('duplicate provenance ordinal')

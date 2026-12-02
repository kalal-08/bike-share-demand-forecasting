"""Copy committed sample state into a new database and compare every row."""

from pathlib import Path

import duckdb

from src.v2.forecasting.folds import literal


def verify_replayed_samples(original, replay, guard):
    """Compare the replay against committed samples, preserving duplicate rows."""
    original, replay = Path(original).resolve(), Path(replay).resolve()
    if original == replay or not original.is_file() or not replay.is_file():
        raise ValueError('distinct existing databases required')
    guard.check()
    with duckdb.connect() as db:
        db.execute("SET memory_limit='512MB'")
        db.execute("SET max_temp_directory_size='1GB'")
        db.execute(f'SET temp_directory={literal(str(replay.parent / "verification_spill"))}')
        db.execute(f'ATTACH {literal(str(original))} AS old (READ_ONLY)')
        db.execute(f'ATTACH {literal(str(replay))} AS new (READ_ONLY)')
        names = lambda catalog: [r[0] for r in db.execute(
            'SELECT table_name FROM information_schema.tables WHERE table_catalog=? AND table_schema=? ORDER BY table_name',
            [catalog, 'main']).fetchall()]
        tables = names('old')
        if tables != names('new') or 'completed_members' not in tables:
            raise ValueError('replay table set differs')
        for name in tables:
            guard.check()
            q = '"' + name.replace('"', '""') + '"'
            if db.execute(f'DESCRIBE old.main.{q}').fetchall() != db.execute(f'DESCRIBE new.main.{q}').fetchall():
                raise ValueError(f'replay schema mismatch: {name}')
            cap = 577 if name == 'completed_members' else 200000
            guard.reserve('derived_rows', 2 * cap)
            counts = [db.execute(f'SELECT count(*) FROM {catalog}.main.{q}').fetchone()[0] for catalog in ('old', 'new')]
            if any(count > cap for count in counts):
                raise ValueError(f'replay table exceeds reservation: {name}')
            if db.execute(f'SELECT count(*) FROM ((SELECT * FROM old.main.{q} EXCEPT ALL SELECT * FROM new.main.{q}) UNION ALL (SELECT * FROM new.main.{q} EXCEPT ALL SELECT * FROM old.main.{q}))').fetchone()[0]:
                raise ValueError(f'replay row mismatch: {name}')
        guard.check()
        return tables


def copy_committed_samples(source, target, guard):
    source, target = Path(source).resolve(), Path(target).resolve()
    if source == target or target.exists() or not source.is_file():
        raise ValueError('recovery requires an existing source and a new target')
    guard.check()
    # ATTACH read-only prevents recovery from checkpointing the original WAL.
    with duckdb.connect(str(target)) as db:
        db.execute('SET threads=1')
        db.execute("SET memory_limit='512MB'")
        db.execute("SET max_temp_directory_size='1GB'")
        db.execute(f'SET temp_directory={literal(str(target.parent / "recovery_spill"))}')
        db.execute(f'ATTACH {literal(str(source))} AS original (READ_ONLY)')
        tables = db.execute("SELECT table_name FROM information_schema.tables WHERE table_catalog='original' AND table_schema='main' ORDER BY table_name").fetchall()
        if not tables or ('completed_members',) not in tables:
            raise ValueError('missing source checkpoint table')
        for (name,) in tables:
            guard.check()
            quoted = '"' + name.replace('"', '""') + '"'
            if name == 'completed_members':
                db.execute('CREATE TABLE completed_members(member VARCHAR PRIMARY KEY, "scope" VARCHAR, receipt VARCHAR)')
                db.execute(f'INSERT INTO {quoted} SELECT * FROM original.main.{quoted}')
            else:
                db.execute(f'CREATE TABLE {quoted} AS SELECT * FROM original.main.{quoted}')
            source_schema = db.execute(f'DESCRIBE original.main.{quoted}').fetchall()
            target_schema = db.execute(f'DESCRIBE main.{quoted}').fetchall()
            if source_schema != target_schema:
                raise ValueError(f'recovery schema mismatch: {name}')
            difference = db.execute(f'SELECT count(*) FROM ((SELECT * FROM original.main.{quoted} EXCEPT ALL SELECT * FROM main.{quoted}) UNION ALL (SELECT * FROM main.{quoted} EXCEPT ALL SELECT * FROM original.main.{quoted}))').fetchone()[0]
            if difference:
                raise ValueError(f'recovery table mismatch: {name}')
            guard.check()
        db.execute('CHECKPOINT')
        guard.check()
        return [name for (name,) in tables]

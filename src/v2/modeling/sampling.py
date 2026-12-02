"""Bounded native reservoirs of mature training cells for frozen fit cutoffs."""

import re

import pandas as pd

from src.v2.modeling.models import KEYS


def update_sample(db, guard, table, rows, cutoff, direction, cap, *, persistent=False):
    if not re.fullmatch('[a-z][a-z0-9_]*',table) or type(cap) is not int or cap<=0:
        raise ValueError('bounded named training sample required')
    if cutoff.tzinfo is None or direction not in {'arrivals','departures'}:
        raise ValueError('valid cutoff and direction required')
    if len(rows)>115200: raise ValueError('training input exceeds one daily lead partition')
    selected=rows.loc[rows.direction.eq(direction) & rows.origin_utc.lt(cutoff)
        & rows.target_end.le(cutoff) & rows.feature_eligible.eq(True) & rows.label.notna()].copy()
    # Keys alone determine rank. Neither labels nor later cohort activity select a sample.
    selected['_sample_hash']=pd.util.hash_pandas_object(selected[KEYS],index=False)
    exists=db.execute('SELECT count(*) FROM information_schema.tables WHERE table_name=?',[table]).fetchone()[0]
    old=db.execute('SELECT count(*) FROM '+table).fetchone()[0] if exists else 0
    guard.reserve('derived_rows',old+len(selected))
    db.register('incoming_training_cells',selected)
    try:
        union=('SELECT * FROM '+table+' UNION ALL ' if exists else '')+'SELECT * FROM incoming_training_cells'
        keys=','.join(KEYS)
        # The sort sees at most the retained cap plus one bounded incoming partition.
        storage='' if persistent else 'TEMP '
        db.execute(f'''CREATE OR REPLACE {storage}TABLE {table} AS
          SELECT * FROM ({union})
          QUALIFY row_number() OVER(PARTITION BY {keys} ORDER BY _sample_hash)=1
          ORDER BY _sample_hash,{keys} LIMIT {cap}''')
    finally:
        db.unregister('incoming_training_cells')

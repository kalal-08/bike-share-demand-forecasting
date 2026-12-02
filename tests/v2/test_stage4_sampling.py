import duckdb
import pandas as pd

from test_model_contract import rows


def test_sampling_is_bounded_mature_and_independent_of_future_rows():
    from src.v2.modeling.sampling import update_sample
    class Guard:
        def reserve(self,name,amount):
            assert name=='derived_rows' and amount>=0
    data=rows(); cutoff=pd.Timestamp('2026-01-01T03:00:00Z')
    with duckdb.connect() as db:
        update_sample(db,Guard(),'s1',data,cutoff,'arrivals',2)
        first=db.execute('SELECT lead FROM s1 ORDER BY lead').fetchall()
        assert len(first)==2 and all(h<=3 for (h,) in first)
        future=data.loc[data.lead>3].copy();future['label']=999999
        update_sample(db,Guard(),'s1',future,cutoff,'arrivals',2)
        assert db.execute('SELECT lead FROM s1 ORDER BY lead').fetchall()==first
        update_sample(db,Guard(),'s1',data,cutoff,'arrivals',2)
        assert db.execute('SELECT lead FROM s1 ORDER BY lead').fetchall()==first

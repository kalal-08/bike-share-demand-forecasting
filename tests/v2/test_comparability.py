import pandas as pd

from src.v2.modeling.acceptance import finalize_sums,metric_sums
from test_stage4_acceptance import example


def test_unequal_daily_populations_pool_errors_not_daily_percentages():
    _,_,first,*_=example()
    first=first.loc[first.lead.eq(1)].copy()
    second=first.iloc[:2].copy()
    second['label']=100.;second['point']=90.
    daily=[metric_sums(day,{'A':'HIGH'}) for day in (first,second)]
    pooled=finalize_sums(pd.concat(daily,ignore_index=True))
    actual=metric_sums(pd.concat([first,second],ignore_index=True),{'A':'HIGH'})
    pd.testing.assert_frame_equal(pooled,finalize_sums(actual))
    point=pooled.loc[(pooled.dimension=='all')&(pooled.direction=='arrivals')&(pooled.predictor=='point')].iloc[0]
    assert point.n==26 and point.actual_sum==248
    assert point.mae==44/26 and point.wape_percent==4400/248

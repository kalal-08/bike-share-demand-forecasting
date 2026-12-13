import pandas as pd
import pytest


def sample():
    return pd.DataFrame({'source_station_id':['A','A'], 'direction':['arrivals']*2,
        'origin_utc':pd.to_datetime(['2026-01-01T00:00Z','2026-01-01T01:00Z']), 'lead':[1,1],
        'label':[0.,2.], 'point':[1.,1.], 'baseline':[0.,2.]})


def test_matched_metrics_and_zero_denominator():
    from src.v2.modeling.evaluate import matched_metrics
    result=matched_metrics(sample(), ('point','baseline'))
    model=next(x for x in result if x['predictor']=='point')
    assert (model['n'],model['mae'],model['rmse'],model['wape_percent'],model['sum_actual'])==(2,1,1,100,2)
    zero=sample(); zero['label']=0
    model=matched_metrics(zero, ('point','baseline'))[0]
    assert model['wape_percent'] is None and model['wape_status']=='N/A_ZERO_DENOM'


def test_comparison_uses_same_cells_and_preserves_exclusions():
    from src.v2.modeling.evaluate import matched_metrics
    data=sample(); data.loc[0,'baseline']=None
    result=matched_metrics(data, ('point','baseline'))
    assert {(x['n'],x['scheduled'],x['excluded'],x['sum_actual']) for x in result}=={(1,2,1,2)}


@pytest.mark.parametrize('change', ['duplicate','infinite','negative'])
def test_bad_comparison_data_fails_closed(change):
    from src.v2.modeling.evaluate import matched_metrics
    data=sample()
    if change=='duplicate': data=pd.concat([data,data.iloc[:1]])
    elif change=='infinite': data.loc[0,'point']=float('inf')
    else: data.loc[0,'label']=-1
    with pytest.raises(ValueError): matched_metrics(data, ('point','baseline'))

import pytest


def test_finite_sample_rank_uses_order_statistic_without_interpolation():
    from src.v2.modeling.calibration import fit_interval
    result = fit_interval([10, 11, 12, 13], [10, 10, 10, 10])
    assert result == {'status': 'AVAILABLE', 'nominal': 0.8, 'n': 4, 'rank': 4, 'radius': 3.0}


@pytest.mark.parametrize('observed', [[], [1], [1, 2, 3]])
def test_unavailable_rank_never_caps_to_largest_residual(observed):
    from src.v2.modeling.calibration import fit_interval, apply_interval
    result = fit_interval(observed, [0] * len(observed))
    assert result['status'] == 'INSUFFICIENT_CALIBRATION' and result['radius'] is None
    assert apply_interval(2, result) == (None, None)


def test_interval_geometry_and_unseen_test_errors_do_not_change_radius():
    from src.v2.modeling.calibration import fit_interval, apply_interval
    calibration = fit_interval([0, 1, 2, 3], [0, 0, 0, 0])
    assert apply_interval(1, calibration) == (0.0, 4.0)
    assert apply_interval(10, calibration) == (7.0, 13.0)
    assert not (7 <= 100 <= 13)
    assert calibration['radius'] == 3


@pytest.mark.parametrize('observed,predicted', [([1], []), ([float('nan')], [0]), ([1], [float('inf')]), ([-1], [0]), ([1], [-1])])
def test_invalid_calibration_pairs_fail_closed(observed, predicted):
    from src.v2.modeling.calibration import fit_interval
    with pytest.raises(ValueError):
        fit_interval(observed, predicted)


def test_mathematical_quantile_does_not_override_practical_support_policy():
    import pandas as pd
    from src.v2.modeling.calibration import calibrate_supported_group, apply_interval
    rows=pd.DataFrame(dict(source_station_id=['A']*4,direction=['arrivals']*4,lead=[1]*4,
        origin_utc=pd.date_range('2026-05-01',periods=4,freq='h',tz='UTC'),label=[0,1,2,3],point=[0]*4))
    policy=dict(min_pairs=5,min_origins=4,min_days=1,min_ids=1)
    result=calibrate_supported_group(rows,policy)
    assert result['status']=='INSUFFICIENT_CALIBRATION' and result['rank']==4
    assert result['support']['pairs']==4 and result['failed_support']==['pairs']
    assert apply_interval(2,result)==(None,None)
    policy['min_pairs']=4
    result=calibrate_supported_group(rows,policy)
    assert result['status']=='AVAILABLE' and result['radius']==3


def test_practical_support_counts_only_eligible_pairs_and_rejects_duplicate_keys():
    import pandas as pd
    from src.v2.modeling.calibration import calibrate_supported_group
    rows=pd.DataFrame(dict(source_station_id=['A']*5,direction=['arrivals']*5,lead=[1]*5,
        origin_utc=pd.date_range('2026-05-01',periods=5,freq='h',tz='UTC'),label=[0,1,2,3,None],point=[0]*5))
    policy=dict(min_pairs=4,min_origins=4,min_days=1,min_ids=1)
    result=calibrate_supported_group(rows,policy)
    assert result['scheduled']==5 and result['excluded']==1 and result['support']['origins']==4
    with pytest.raises(ValueError,match='duplicate'):
        calibrate_supported_group(pd.concat([rows,rows.iloc[:1]]),policy)

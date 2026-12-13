import pytest


def plan(limits):
    from src.v2.modeling.controller import preflight_workload
    return preflight_workload(limits,fold_count=3,station_count=100,validation_hours=2135,
        calibration_hours=1464,test_hours=2208,training_cap=200000,replacement_fits=2,
        prediction_headroom=5574720)


def test_controller_reserves_nominal_work_and_explicit_recovery_headroom():
    result=plan(dict(model_fits=10,training_rows=2000000,prediction_rows=33448320))
    assert result['nominal']==dict(model_fits=8,training_rows=1600000,prediction_rows=27873600)
    assert result['recovery']==dict(model_fits=2,training_rows=400000,prediction_rows=5574720)


@pytest.mark.parametrize('key,value',[('model_fits',8),('training_rows',1600000),('prediction_rows',27873600)])
def test_controller_refuses_a_grant_that_omits_requested_recovery_headroom(key,value):
    limits=dict(model_fits=10,training_rows=2000000,prediction_rows=33448320);limits[key]=value
    with pytest.raises(ValueError,match='headroom'): plan(limits)

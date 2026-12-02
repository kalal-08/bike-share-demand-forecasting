import pytest

from src.v2.modeling.consumer import ConsumerGuard
from test_stage4_consumer import setup_collection


def test_phase_decisions_are_ordered_authenticated_and_immutable(tmp_path):
    from src.v2.modeling.controller import freeze_decision, authenticate_holdout_decisions
    _, consumer, _=setup_collection(tmp_path);g=ConsumerGuard(consumer)
    with pytest.raises(ValueError): freeze_decision(g,'calibration',{}, {})
    pins={}
    for phase in ('selection','predictor','calibration','test_intent'):
        pins[phase]=freeze_decision(g,phase,{'fixture':True},pins)
    assert set(authenticate_holdout_decisions(g,'test',pins))==set(pins)
    assert freeze_decision(g,'selection',{'fixture':True},{})==pins['selection']
    with pytest.raises(ValueError,match='immutable'):
        freeze_decision(g,'selection',{'changed':True},{})


def test_hex_strings_cannot_replace_authenticated_decision_pins(tmp_path):
    from src.v2.modeling.controller import authenticate_holdout_decisions
    _, consumer, _=setup_collection(tmp_path)
    with pytest.raises(ValueError):
        authenticate_holdout_decisions(ConsumerGuard(consumer),'calibration',{'selection':'a'*64,'predictor':'b'*64})

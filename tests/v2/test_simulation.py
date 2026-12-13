from dataclasses import replace
from datetime import datetime,timedelta,timezone
import copy
import random

import pytest

from src.v2.contracts.scenario import Scenario,ReplaySource,Trip
from src.v2.operations.events import admit_trips
from src.v2.operations.simulation import replay
from src.v2.operations.validation import validate_replay

O=datetime(2026,2,15,5,tzinfo=timezone.utc)
SOURCE=ReplaySource('a'*64,'b'*64)


def scenario(stock=None,capacity=None,**kwargs):
    return Scenario('fixture',O,O+timedelta(hours=24),capacity or {'A':2,'B':2},
        stock if stock is not None else {'A':1,'B':1},seed=42,**kwargs)


def trip(name,start_minute,end_minute,a='A',b='B',**kwargs):
    values=dict(occurrence_id=name,ride_id=name,start=O+timedelta(minutes=start_minute),
        end=O+timedelta(minutes=end_minute),start_id=a,end_id=b,
        start_id_status='SUPPORTED_RECORDED_ID',end_id_status='SUPPORTED_RECORDED_ID',
        identity_status='REPRESENTATIVE',start_time_status='UNAMBIGUOUS',end_time_status='UNAMBIGUOUS',
        raw_start=f'raw:{start_minute}',raw_end=f'raw:{end_minute}',provenance={'fixture':name})
    values.update(kwargs);return Trip(**values)


def canonical_trips():
    return [trip('ride1',1,30),trip('ride2',40,50),trip('ride3',60,90,'B','A')]


def test_canonical_trace_conserves_two_bikes_and_suppresses_ghost_return():
    s=scenario();admission=admit_trips(s,canonical_trips(),SOURCE);result=replay(s,admission)
    assert [(r['stock_after'],r['transit_after'],r['outcome']) for r in result['ledger']]==[
        (0,1,'DEPARTURE_ACCEPTED_INTERNAL'),(2,0,'RETURN_DOCKED_INTERNAL'),
        (0,0,'DEPARTURE_REJECTED_EMPTY'),(2,0,'RETURN_SUPPRESSED'),
        (1,1,'DEPARTURE_ACCEPTED_INTERNAL'),(1,0,'RETURN_DOCKED_INTERNAL')]
    assert result['final_stock']=={'A':1,'B':1} and result['transit_ids']==[]
    assert result['summary']['rental_rejection_rate']==1/3
    assert validate_replay(s,admission,result)['conservation_violations']==0


def boundary_trips():
    return [trip('internal',1,5),trip('incoming',2,6,'X','A'),trip('full_external',2,7,'X','B'),
        trip('outgoing',8,9,'A','Y'),trip('unknown',3,4,None,'B',start_id_status='MISSING'),
        trip('ongoing',-1,10,'X','A')]


def test_diversion_external_entry_and_ongoing_arrival_denominator():
    s=scenario(capacity={'A':2,'B':1});a=admit_trips(s,boundary_trips(),SOURCE);r=replay(s,a)
    assert a.report['ongoing_excluded_arrivals']==1 and a.report['otherwise_eligible_arrivals']==4
    assert a.report['ongoing_arrival_exclusion_rate']==.25
    assert a.report['excluded_directional_endpoints']=={'departures':0,'arrivals':2}
    assert r['final_stock']=={'A':0,'B':1} and r['external_in']==1 and r['external_out']==2
    assert r['summary']['full_dock_returns']==2 and r['summary']['queue_status']=='NOT_APPLICABLE'
    assert validate_replay(s,a,r)['status']=='PASS_SYNTHETIC_REPLAY'


@pytest.mark.parametrize('kwargs',[{'seed':True},{'initial_stock':{'A':-1,'B':1}},
    {'capacities':{'A':True,'B':2}},{'initial_stock':{'A':1}}, {'tie_order':'random'},
    {'origin':O.replace(tzinfo=None)},{'end':O},{'capacities':{'A':1.5,'B':2}}])
def test_invalid_scenario_refused(kwargs):
    values=dict(scenario_id='fixture',origin=O,end=O+timedelta(hours=24),capacities={'A':2,'B':2},initial_stock={'A':1,'B':1},seed=42)
    values.update(kwargs)
    with pytest.raises(ValueError):Scenario(**values)


def test_frozen_initial_state_and_future_event_firewall():
    stock={'A':1,'B':1};s=scenario(stock);stock['A']=99
    with pytest.raises(TypeError):s.initial_stock['A']=99
    one=admit_trips(s,[trip('t',1,2)],SOURCE)
    changed=admit_trips(s,[trip('t',1,2),trip('new',3,4)],ReplaySource('c'*64,'d'*64))
    assert s.initial_stock['A']==1 and one.planning_hash==changed.planning_hash==s.planning_hash
    assert one.replay_hash!=changed.replay_hash
    assert replay(s,one)!=replay(s,changed)


def test_origin_end_and_long_trip_boundaries():
    s=scenario()
    rows=[trip('origin',0,1),trip('ends_at_origin',-1,0),trip('ongoing',-1,1),
        trip('late',2,1500,'B','A'),trip('end',1440,1441),trip('zero',3,3),
        trip('ongoing_after_horizon',-1,1500,'X','A')]
    a=admit_trips(s,rows,SOURCE);r=replay(s,a)
    reasons={x['occurrence_id']:x['disposition'] for x in a.dispositions}
    assert reasons['ends_at_origin']=='UNINITIALIZED_ORIGIN_RETURN'
    assert reasons['ongoing']=='PRE_ORIGIN_UNDERWAY' and reasons['zero']=='NONPOSITIVE_DURATION'
    assert reasons['end']=='OUTSIDE_WINDOW'
    assert a.report['ongoing_excluded_arrivals']==1 and a.report['otherwise_eligible_arrivals']==2
    assert r['transit_ids']==['late']
    assert validate_replay(s,a,r)['status']=='PASS_SYNTHETIC_REPLAY'


def test_end_at_exclusive_boundary_remains_in_transit():
    s=scenario();a=admit_trips(s,[trip('end',1,1440)],SOURCE);r=replay(s,a)
    assert len(r['ledger'])==1 and r['transit_ids']==['end']
    assert a.report['otherwise_eligible_arrivals']==0 and a.report['ongoing_arrival_exclusion_rate'] is None


def test_both_tie_orders_are_deterministic_and_have_different_outcomes():
    rows=[trip('returning',0,10,'B','A'),trip('leaving',10,20)]
    primary=scenario({'A':0,'B':1});alternate=replace(primary,tie_order='DEPARTURES_FIRST')
    first=replay(primary,admit_trips(primary,rows,SOURCE));second=replay(alternate,admit_trips(alternate,rows,SOURCE))
    assert first['summary']['rejected_departures']==0 and second['summary']['rejected_departures']==1
    assert first==replay(primary,admit_trips(primary,list(reversed(rows)),SOURCE))


def test_unknown_times_ids_duplicates_and_missing_ride_ids_remain_distinct():
    s=scenario();rows=[trip('missing',1,2,start=None,start_time_status='MISSING'),
        trip('ambiguous',1,2,start_time_status='AMBIGUOUS'),
        trip('id',1,2,end_id_status='UNRESOLVED'),trip('duplicate',1,2,identity_status='EXACT_DUPLICATE'),
        trip('conflict',1,2,identity_status='CONFLICTING_RIDE_ID'),
        trip('null1',1,2,ride_id=None,identity_status='OCCURRENCE_ONLY'),
        trip('null2',3,4,ride_id=None,identity_status='OCCURRENCE_ONLY')]
    a=admit_trips(s,rows,SOURCE)
    assert len(a.events)==4 and a.report['considered_trips']==7 and a.report['eligible_trips']==2
    assert a.report['unresolved_time_records']==2
    with pytest.raises(ValueError,match='occurrence'):admit_trips(s,[rows[0],rows[0]],SOURCE)
    with pytest.raises(ValueError,match='representative'):admit_trips(s,[trip('a',1,2,ride_id='same'),trip('b',3,4,ride_id='same')],SOURCE)


def test_limits_and_unsupported_identity_fail_closed():
    s=scenario()
    with pytest.raises(ValueError,match='trip limit'):admit_trips(s,canonical_trips(),SOURCE,max_trips=2)
    with pytest.raises(ValueError,match='event limit'):replay(s,admit_trips(s,canonical_trips(),SOURCE),max_events=2)
    bad=trip('x',1,2,identity_status='UNVERIFIED')
    assert admit_trips(s,[bad],SOURCE).report['eligible_trips']==0


@pytest.mark.parametrize('damage',['stock','transit','outcome','order','missing','summary','future'])
def test_independent_validator_rejects_corrupted_ledgers(damage):
    s=scenario();a=admit_trips(s,canonical_trips(),SOURCE);r=copy.deepcopy(replay(s,a))
    if damage=='stock':r['ledger'][0]['stock_after']+=1
    elif damage=='transit':r['ledger'][0]['transit_after']=0
    elif damage=='outcome':r['ledger'][3]['outcome']='RETURN_DOCKED_INTERNAL'
    elif damage=='order':r['ledger'][0],r['ledger'][1]=r['ledger'][1],r['ledger'][0]
    elif damage=='missing':r['ledger'].pop()
    elif damage=='summary':r['summary']['accepted_departures']=99
    else:r['ledger'][0]['timestamp_utc']=(O+timedelta(days=2)).isoformat()
    with pytest.raises(ValueError):validate_replay(s,a,r)


def test_zero_capacity_and_immutable_inputs():
    s=scenario({'A':0,'B':0},{'A':0,'B':0});rows=[trip('zero',0,1),trip('outside',0,2,'X','B')]
    before=[t.payload() for t in rows];a=admit_trips(s,rows,SOURCE);r=replay(s,a)
    assert r['final_stock']=={'A':0,'B':0} and r['external_in']==r['external_out']==0
    assert r['summary']['rejected_departures']==1 and r['summary']['full_dock_returns']==1
    assert before==[t.payload() for t in rows]
    validate_replay(s,a,r)


def test_validator_binds_events_to_original_linked_trip_fields():
    s=scenario();a=admit_trips(s,canonical_trips(),SOURCE)
    damaged=replace(a,events=(replace(a.events[0],node='B'),*a.events[1:]))
    result=replay(s,damaged)
    with pytest.raises(ValueError,match='linked trip'):
        validate_replay(s,damaged,result)


def test_exclusion_provenance_keeps_raw_and_utc_timestamps():
    s=scenario();a=admit_trips(s,[trip('ongoing',-1,10)],SOURCE)
    record=a.dispositions[0]
    assert record['raw_start']=='raw:-1' and record['raw_end']=='raw:10'
    assert record['started_at_utc']==(O-timedelta(minutes=1)).isoformat()
    assert record['identity_status']=='REPRESENTATIVE'


def test_published_example_inputs_match_canonical_and_boundary_fixtures():
    from scripts.stage5_synthetic import examples
    cases=examples()
    assert len(cases)==2
    for case,expected in zip(cases,[{'A':1,'B':1},{'A':0,'B':1}],strict=True):
        s,rows=case['scenario'],case['trips'];a=admit_trips(s,rows,case['source']);r=replay(s,a)
        assert r['final_stock']==expected
        assert validate_replay(s,a,r)['status']=='PASS_SYNTHETIC_REPLAY'

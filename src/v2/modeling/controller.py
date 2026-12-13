"""Pure workload preflight; this module does not grant execution authority."""

import json

from scripts.stage0_snapshot import save_json

PHASES=('selection','predictor','calibration','test_intent')


def _decision(guard, phase, pin):
    if not isinstance(pin,dict): raise ValueError('authenticated decision pin required')
    value=json.loads(guard.authenticate(pin,guard.path).read_text())
    if (value.get('phase')!=phase or value.get('status')!='FROZEN_STAGE4_DECISION'
            or value.get('authorization_sha256')!=guard.budget['authorization_sha256']):
        raise ValueError('decision phase or authority differs')
    return value


def freeze_decision(guard, phase, payload, prior):
    """Persist a controller-verified decision without claiming its scientific validity."""
    if phase not in PHASES: raise ValueError('unknown Stage 4 phase')
    required=PHASES[:PHASES.index(phase)]
    if any(k not in prior for k in required): raise ValueError('earlier frozen decisions required')
    for key in required: _decision(guard,key,prior[key])
    value=dict(status='FROZEN_STAGE4_DECISION',phase=phase,payload=payload,
        authorization_sha256=guard.budget['authorization_sha256'],prior={k:prior[k] for k in required})
    path=guard.path/('frozen_'+phase+'.json')
    if path.exists():
        if json.loads(path.read_text())!=value: raise ValueError('immutable decision differs')
    else:
        guard.check();save_json(path,value)
    return guard.pin(path)


def authenticate_holdout_decisions(guard, role, pins):
    required=PHASES[:2] if role=='calibration' else PHASES if role=='test' else ()
    if not required or any(k not in pins for k in required): raise ValueError('frozen holdout prerequisites missing')
    for key in required:
        value=_decision(guard,key,pins[key])
        for prior,ref in value['prior'].items():
            if pins.get(prior)!=ref: raise ValueError('holdout decision chain differs')
    return {k:pins[k]['sha256'] for k in required}


def preflight_workload(limits, *, fold_count, station_count, validation_hours,
                       calibration_hours, test_hours, training_cap,
                       replacement_fits, prediction_headroom):
    values=(fold_count,station_count,validation_hours,calibration_hours,test_hours,training_cap)
    if any(type(x) is not int or x<=0 for x in values) or any(
            type(x) is not int or x<0 for x in (replacement_fits,prediction_headroom)):
        raise ValueError('invalid workload dimensions')
    fits=2*(fold_count+1)
    nominal=dict(model_fits=fits,training_rows=fits*training_cap,
        prediction_rows=(validation_hours+calibration_hours+test_hours)*station_count*2*24)
    recovery=dict(model_fits=replacement_fits,training_rows=replacement_fits*training_cap,
                  prediction_rows=prediction_headroom)
    for key in nominal:
        if type(limits.get(key)) is not int or limits[key]<nominal[key]+recovery[key]:
            raise ValueError('grant cannot accommodate nominal work and requested recovery headroom: '+key)
    return dict(nominal=nominal,recovery=recovery)

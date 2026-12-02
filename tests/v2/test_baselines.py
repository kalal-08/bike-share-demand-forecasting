import math

from src.v2.forecasting.baselines import metrics
from test_forecast_origin import fixture


def test_daily_weekly_baselines_use_each_targets_safe_source_bucket():
    with fixture() as db:
        assert db.execute("SELECT lead,persistence,utc_day,utc_week,recent_average FROM leads WHERE source_station_id='A' AND direction='departures' AND lead IN(1,24) ORDER BY lead").fetchall()==[(1,209,186,42,197.5),(24,209,209,65,197.5)]
        assert db.execute('SELECT max(day_source_end-origin_utc),max(week_source_end-origin_utc) FROM leads').fetchone()[0].total_seconds()==0


def test_metrics_use_pooled_sufficient_statistics_and_common_denominators():
    with fixture() as db:
        db.execute("CREATE OR REPLACE TEMP TABLE leads AS SELECT 'A' source_station_id,'departures' direction,1 lead,'validation' AS role,'v1' fold_id,10.0 AS label,0.0 persistence,10.0 utc_day,NULL::DOUBLE utc_week,10.0 recent_average UNION ALL SELECT 'B','departures',1,'validation','v1',90.0,100.0,90.0,90.0,90.0")
        rows=metrics(db)
        native=next(r for r in rows if r['baseline']=='persistence' and r['population']=='NATIVE')
        common=next(r for r in rows if r['baseline']=='persistence' and r['population']=='COMMON')
        assert (native['n'],native['sum_actual'],native['mae'],native['rmse'],native['wape_percent'])==(2,100,10,10,20)
        assert common['n']==1 and common['scheduled']==2
        assert common['label_eligible']==2 and common['prediction_eligible']==2
        db.execute('UPDATE leads SET label=0,persistence=0')
        zero=next(r for r in metrics(db) if r['baseline']=='persistence' and r['population']=='NATIVE')
        assert zero['wape_percent'] is None and zero['wape_status']=='N/A_ZERO_DENOM'

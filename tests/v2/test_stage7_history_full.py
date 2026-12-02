from datetime import date

from scripts.stage7_history_full import forecast_groups, history_records, reduce_batches
from src.v2.data.ingest import connection, write_query


def test_sparse_cross_month_sum_and_masks(tmp_path):
    with connection(tmp_path) as db:
        for i,n in enumerate((2,3)):
            write_query(db, f"""SELECT '001' station,'arrivals' direction,
                '2025-11-01 00:00:00Z'::TIMESTAMPTZ bucket,{n}::BIGINT n""",
                tmp_path/f"count{i}.parquet",lambda:None)
        mask=tmp_path/"mask.parquet"
        write_query(db, """SELECT '001' station,'arrivals' direction,
            '2025-11-01 00:00:00Z'::TIMESTAMPTZ bucket,'TEMPORAL_UNCERTAINTY' outcome
            UNION ALL SELECT '001','arrivals','2025-11-01 01:00:00Z'::TIMESTAMPTZ,'TEMPORAL_UNCERTAINTY'""",mask,lambda:None)
        tables=([str(tmp_path/f"count{i}.parquet") for i in range(2)],[str(mask)])
        with history_records(db,tables,date(2025,11,1),date(2025,12,1)) as reader:
            assert reader.read_all().to_pylist()==[
                dict(event_day="2025-11-01",station="001",direction="arrivals",
                     cells=[dict(h=0,n=5,m=True),dict(h=1,n=None,m=True)])
            ]


def test_forecast_groups_order_leads_and_preserve_missing_labels(tmp_path):
    with connection(tmp_path) as db:
        db.execute("""CREATE TABLE stage4 AS SELECT '001' source_station_id,'departures' direction,
              '2026-09-30 22:00:00Z'::TIMESTAMPTZ origin_utc, i::INTEGER lead,
              origin_utc+(i-1)*INTERVAL '1 hour' target_start, i::DOUBLE point,
              0.0 lower, (i+1)::DOUBLE upper, CASE WHEN i<3 THEN 0 END AS label,
              'AVAILABLE' prediction_status, CASE WHEN i<3 THEN 'AVAILABLE' ELSE 'WITHHELD_WINDOW' END label_status
              FROM range(24,0,-1) r(i)""")
        batches=db.execute("SELECT * FROM stage4").to_arrow_table().to_batches()
        (origin,station,direction,rows),=list(forecast_groups(batches))
        assert (origin,station,direction)==("2026-09-30T22:00:00Z","001","departures")
        assert [r["lead"] for r in rows]==list(range(1,25))
        assert rows[0]["label"]==0 and rows[23]["label"] is None



def test_ledger_batches_merge_repeated_hour_keys(tmp_path):
    with connection(tmp_path) as db:
        db.execute("CREATE TABLE catalog AS SELECT '001' station")
        batch=db.execute('''SELECT '001' station,'arrivals' direction,
            '2025-11-01 00:30:00Z'::TIMESTAMPTZ instant,[]::TIMESTAMPTZ[] candidates,
            'OUT_OF_COHORT' outcome''').to_arrow_table().to_batches()[0]
        assert reduce_batches(db,[batch,batch],lambda:None)==[('arrivals','OUT_OF_COHORT',2)]
        assert db.execute("SELECT n FROM pilot_counts").fetchall()==[(2,)]
        assert db.execute("SELECT count(*) FROM pilot_masks").fetchone()==(0,)

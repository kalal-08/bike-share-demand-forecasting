"""Bounded global acceptance of already published Stage 3 daily members."""
from pathlib import Path
import sys
if str(Path.cwd()) not in sys.path:sys.path.insert(0,str(Path.cwd()))
from collections import defaultdict
from datetime import datetime
import json,math,os,time
import duckdb,psutil
from scripts.stage0_snapshot import save_json
from src.v2.forecasting.controller import AggregateBudget,PartitionGuard,partitions
from src.v2.forecasting.artifacts import read_result,code_hashes
from src.v2.forecasting.folds import literal

root=Path('data/v2/stage3/full_stage_20261102_v1').resolve()
if (root/'controller/writer.lock').exists():raise RuntimeError('controller still owns execution')
a=AggregateBudget(root);contract=json.loads((root/'approved_contract.json').read_text())['contract']
expected=list(partitions(datetime.fromisoformat(contract['schedule']['start']),datetime.fromisoformat(contract['schedule']['end'])))
candidate=json.loads((root/'collection_candidate.json').read_text())
assert len(candidate['members'])==len(expected)==577
assert json.loads((root/'executed_revision.json').read_text())['code_hashes']==code_hashes()
review=json.loads(Path('artifacts/v2/stage3/human_review_acceptance.json').read_text())
assert review['status']=='OWNER_ACCEPTED_TWO_ORIGIN_REVIEW'
ids=set(contract['stations']);totals=defaultdict(lambda:defaultdict(list));features=leads=0
with duckdb.connect() as db:
 db.execute("SET memory_limit='512MB'");db.execute("SET threads=2");db.execute("SET TimeZone='UTC'")
 db.execute('CREATE TEMP TABLE expected_ids(id VARCHAR)');db.executemany('INSERT INTO expected_ids VALUES(?)',[(s,) for s in sorted(ids)])
 for index,(start,end) in enumerate(expected):
  name=f'part_{index:04d}';member=candidate['members'][name]
  assert member['start']==start.isoformat() and member['end']==end.isoformat()
  local=root/name;g=PartitionGuard(local,a)
  # The normal reader authenticates lineage, registry and all outputs before native scans.
  n=sum(batch.num_rows for batch in read_result(local,member['output'],g,'features.parquet'))
  assert n==4800;features+=n
  manifest=json.loads(Path(member['output']['path']).read_text())
  lp=manifest['outputs']['leads.parquet']['path'];fp=manifest['outputs']['features.parquet']['path']
  a.reserve('derived_rows',115200+4800)
  db.execute('CREATE OR REPLACE TEMP VIEW l AS SELECT * FROM read_parquet('+literal(lp)+')')
  row=db.execute("SELECT count(*),count(DISTINCT(source_station_id,direction,origin_utc,lead)),count(*) FILTER(WHERE source_station_id NOT IN(SELECT id FROM expected_ids) OR direction NOT IN ('arrivals','departures') OR lead NOT BETWEEN 1 AND 24 OR origin_utc<? OR origin_utc>=? OR origin_utc!=date_trunc('hour',origin_utc) OR target_start IS DISTINCT FROM origin_utc+(lead-1)*INTERVAL 1 HOUR OR target_end IS DISTINCT FROM origin_utc+lead*INTERVAL 1 HOUR OR target_definition_version IS DISTINCT FROM 'SOURCE_SNAPSHOT_RECORDED_IDS_V1' OR (target_end>'2026-05-01T04:00:00Z'::TIMESTAMPTZ AND label IS NOT NULL)) FROM l",[start,end]).fetchone()
  assert row==(115200,115200,0),(name,row);leads+=row[0]
  db.execute('CREATE OR REPLACE TEMP VIEW f AS SELECT * FROM read_parquet('+literal(fp)+')')
  assert db.execute('SELECT count(*) FROM f WHERE max_feature_bucket_end>origin_utc').fetchone()[0]==0
  report=json.loads(Path(manifest['outputs']['baseline_metrics.json']['path']).read_text())
  for item in report['rows']:
   key=tuple(item[k] for k in ('baseline','population','fold_id','direction','lead'))
   for field in ('scheduled','label_eligible','prediction_eligible','n','sum_actual','absolute_error_sum','squared_error_sum','excluded'):
    totals[key][field].append(item[field])
  if index%50==0:print('Verified global member',index+1,flush=True)
assert features==2769600 and leads==66470400
metrics=[]
for key,fields in totals.items():
 row=dict(zip(('baseline','population','fold_id','direction','lead'),key))
 for k,values in fields.items():row[k]=math.fsum(values) if k in ('absolute_error_sum','squared_error_sum') else sum(values)
 n=row['n'];denom=row['sum_actual'];assert row['scheduled']-n==row['excluded']
 row.update(mae=row['absolute_error_sum']/n if n else None,rmse=math.sqrt(row['squared_error_sum']/n) if n else None,wape_percent=100*row['absolute_error_sum']/denom if denom else None)
 metrics.append(row)
save_json(root/'baseline_metrics_global.json',dict(target=contract['target'],method='pooled sufficient statistics; math.fsum for floating errors',rows=metrics))
result=dict(status='GLOBAL_CANDIDATE_PENDING_GATE_REVIEW',features=features,leads=leads,members=577,source_contract=candidate['contract_hash'],human_review='OWNER_ACCEPTED',counters=a.state['counters'],cleanup='PENDING_DEPENDENCY_CHECK',stage4_started=False)
save_json(root/'full_stage_validation_candidate.json',result)
print(json.dumps(result),flush=True)

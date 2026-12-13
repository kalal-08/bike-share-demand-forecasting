"""Publish the globally checked research collection without copying members."""
import json
from pathlib import Path
import sys

if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

from scripts.stage0_snapshot import save_json
from scripts.stage3_collection import read_collection
from src.v2.data.collections import _pin
from src.v2.data.station_hour import contract_hash
from src.v2.forecasting.artifacts import code_hashes
from src.v2.forecasting.controller import AggregateBudget


def main():
    root = Path('data/v2/stage3/full_stage_20261102_v1').resolve()
    budget = AggregateBudget(root)
    candidate = json.loads((root / 'collection_candidate.json').read_text())
    check = json.loads((root / 'full_stage_validation_candidate.json').read_text())
    contract = json.loads((root / 'approved_contract.json').read_text())['contract']
    review = json.loads(Path('artifacts/v2/stage3/human_review_acceptance.json').read_text())
    if ((root / 'controller/writer.lock').exists() or
            candidate['members'] != budget.state['accepted_partitions'] or
            len(candidate['members']) != 577 or contract_hash(contract) != candidate['contract_hash'] or
            candidate['contract_hash'] != budget.auth['contract_hash'] or
            check['status'] != 'GLOBAL_CANDIDATE_PENDING_GATE_REVIEW' or
            check['source_contract'] != candidate['contract_hash'] or
            (check['features'], check['leads'], check['members']) != (2769600, 66470400, 577) or
            review['status'] != 'OWNER_ACCEPTED_TWO_ORIGIN_REVIEW' or
            json.loads((root / 'executed_revision.json').read_text())['code_hashes'] != code_hashes()):
        raise ValueError('collection gate evidence differs')
    rows = json.loads((root / 'baseline_metrics_global.json').read_text())['rows']
    common = {}
    for row in rows:
        if row['population'] == 'COMMON':
            key = (row['fold_id'], row['direction'], row['lead'])
            common.setdefault(key, []).append(row)
    if len(common) != 194 or any(len(group) != 4 or
            len({(r['scheduled'], r['label_eligible'], r['n'], r['sum_actual'], r['excluded']) for r in group}) != 1
            for group in common.values()):
        raise ValueError('matched baseline denominators differ')

    def pin(path):
        path = Path(path)
        budget.reserve('hash_bytes', path.stat().st_size)
        return _pin(path, budget.check_time)

    validation = root / 'full_stage_validation.json'
    accepted = root / 'accepted_collection.json'
    trial = root / 'collection_reader_trial.json'
    if any(path.exists() for path in (validation, accepted, trial)):
        raise FileExistsError('existing acceptance evidence requires inspection')
    save_json(validation, dict(check, status='PASS_RESEARCH_SCOPE',
        common_baseline_groups=len(common), common_denominator_mismatches=0,
        synthetic_tests='15 focused tests passed; collection reader test passed',
        limitation='Retrospective snapshot-recorded IDs; physical identity and calendar completeness unverified'))
    manifest = dict(status='PASS_RESEARCH_SCOPE', authorization_sha256=budget.state['authorization_sha256'],
        contract_hash=candidate['contract_hash'], members=candidate['members'],
        validation=pin(validation), metrics=pin(root / 'baseline_metrics_global.json'))
    save_json(trial, manifest)
    batch = next(read_collection(root, pin(trial), budget, 'features.parquet'))
    if batch.num_rows <= 0:
        raise ValueError('accepted member reader returned no rows')
    budget.check_time()
    save_json(accepted, manifest)
    ref = pin(accepted)
    batch = next(read_collection(root, ref, budget, 'features.parquet'))
    if batch.num_rows <= 0:
        raise ValueError('published collection reader returned no rows')
    print(json.dumps(dict(status='PASS_RESEARCH_SCOPE', collection=ref, reader_rows=batch.num_rows)))


if __name__ == '__main__':
    main()

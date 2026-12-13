import random

from src.v2.operations.events import admit_trips
from src.v2.operations.simulation import replay
from src.v2.operations.validation import validate_replay
from test_simulation import scenario,trip,SOURCE


def test_bounded_seeded_event_streams_conserve_for_both_tie_rules():
    for seed in range(30):
        rng=random.Random(seed);caps={n:rng.randrange(6) for n in ('A','B')}
        stock={n:rng.randrange(caps[n]+1) for n in caps}
        rows=[trip(f'{seed}:{i}',t:=rng.randrange(100),t+rng.randrange(1,30),
            rng.choice(('A','B','X')),rng.choice(('A','B','Y'))) for i in range(40)]
        for tie in ('RETURNS_FIRST','DEPARTURES_FIRST'):
            s=scenario(stock,caps,tie_order=tie);a=admit_trips(s,rows,SOURCE);r=replay(s,a)
            assert validate_replay(s,a,r)['conservation_violations']==0
            assert sum(r['final_stock'].values())+len(r['transit_ids'])==sum(stock.values())+r['external_in']-r['external_out']

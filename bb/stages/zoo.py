"""Stage zoo: finite-horizon zoology measurements (width exponents, record laws, exact quasi-polynomial test) for one machine."""
import json, os, sys
from bb.core import *

NAME = 'zoo'; COST = 2
HELP = 'bb stage zoo N [3e9]  - zoo features + record regularity + decode of the record tapes (bb stage decode); labels are observations, never proofs'

def run(argv):
    from bb.zoo import features, regularity
    n = int(argv[0]); budget = float(argv[1]) if len(argv) > 1 else 3e9; M = machine_for(n); ensure_fastsim()
    f = features.features(FASTSIM, M, budget, 30); r = regularity.one(FASTSIM, {'index': n, 'machine': M}, budget, 30)
    wd = os.path.join(ROOT, 'work', '%06d' % n); os.makedirs(wd, exist_ok=True)
    json.dump({'features': f, 'regularity': r}, open(os.path.join(wd, 'zoo.json'), 'w'), indent=1)
    print('sides %s / %s, width exponent %s, records L %s R %s, quasi-polynomial: left=%s right=%s' % (f.get('sideL'), f.get('sideR'), f.get('exp_width'), f['rec_left'].get('law'), f['rec_right'].get('law'), r['left'], r['right']))
    print('--- decode the record tapes (bb stage decode N; work/%06d/decode.json) ---' % n)
    try:
        from bb.stages import decode; decode.run([str(n), '--steps', str(int(budget))])
    except Exception as e: print('decode stage failed: %r (run `bb stage decode %d` by hand)' % (e, n))
    return 0

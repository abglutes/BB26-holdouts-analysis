"""Stage zoo: finite-horizon zoology measurements (width exponents, record laws, exact quasi-polynomial test) for one machine,
decode of its record tapes, and (default) recording of the machine-readable measurements in the record, where the project site picks them up."""
import json, os, sys
from bb.core import *

NAME = 'zoo'; COST = 2
HELP = 'bb stage zoo N [3e9] [--no-record]  - zoo features + record regularity (recorded as zoo_* in the record) + decode of the record tapes; labels are observations, never proofs'

def record(n, f, r):
    """Write the structured measurements into machines/NNNNNN/meta.json (or work/NNNNNN/meta.json for a machine not yet added).
    Measurements are refreshed every run; the fine family and the prose fields are only filled when absent: a curated label is never overwritten."""
    from bb.zoo import classify as C
    new = C.structured(f, r)
    auto = dict(zoo_family_code=C.auto_family(f), zoo_measured=C.measured(f), zoo_regularity=C.reg(r), zoo_flags=[], zoo_reason='auto: side exponents (curate: C1/C2/C3/CT/BC/B2/CU/IR)')
    auto['zoo_family'] = C.FAM[auto['zoo_family_code']]; auto['zoo_proof_direction'] = C.DIR[auto['zoo_family_code']]
    from generate import store
    m = store.load(n)
    if m is not None:
        for k, v in new.items(): m[k] = v
        for k, v in auto.items(): m.setdefault(k, v)
        store.save(m); return 'machines/%06d/meta.json' % n
    p = os.path.join(ROOT, 'work', '%06d' % n, 'meta.json')
    if os.path.exists(p):
        m = json.load(open(p)); m.update(new)
        for k, v in auto.items(): m.setdefault(k, v)
        json.dump(m, open(p, 'w'), indent=1); return 'work/%06d/meta.json' % n
    return None

def run(argv):
    from bb.zoo import features, regularity
    rec = '--no-record' not in argv; argv = [a for a in argv if a != '--no-record']
    n = int(argv[0]); budget = float(argv[1]) if len(argv) > 1 else 3e9; M = machine_for(n); ensure_fastsim()
    f = features.features(FASTSIM, M, budget, 30); r = regularity.one(FASTSIM, {'index': n, 'machine': M}, budget, 30)
    wd = os.path.join(ROOT, 'work', '%06d' % n); os.makedirs(wd, exist_ok=True)
    json.dump({'features': f, 'regularity': r}, open(os.path.join(wd, 'zoo.json'), 'w'), indent=1)
    print('sides %s / %s, width exponent %s, records L %s R %s, quasi-polynomial: left=%s right=%s' % (f.get('sideL'), f.get('sideR'), f.get('exp_width'), f['rec_left'].get('law'), f['rec_right'].get('law'), r['left'], r['right']))
    if rec:
        where = record(n, f, r)
        print('recorded zoo_* measurements in %s (family only if absent; run `bb cat build` or `bb site` to refresh the site)' % where if where else 'no record to write into yet (run bb add first, then rerun with the zoo stage)')
    print('--- decode the record tapes (bb stage decode N; work/%06d/decode.json) ---' % n)
    try:
        from bb.stages import decode; decode.run([str(n), '--steps', str(int(budget))])
    except Exception as e: print('decode stage failed: %r (run `bb stage decode %d` by hand)' % (e, n))
    return 0

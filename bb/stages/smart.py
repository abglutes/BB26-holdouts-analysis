"""Stage smart: classify the machine (bouncer-like vs counter-like), run the best exact fastsim configuration for the time given (fastsim's own
autotune picks block size x phase), and look for LEADS: exact linear-recurrence fits on sweep records with a held-out check.  Evidence only:
a lead is never a halt / non-halt verdict.  Writes work/NNNNNN/smart.json."""
import argparse, json, os, sys
from bb.core import *

NAME = 'smart'; COST = 2
HELP = 'bb stage smart N [--steps 1e12] [--secs 60] [--race] [--no-leads]  - classify + best fastsim run + record-recurrence leads (tools/fastsim/smartsim.py)'

def run(argv):
    ap = argparse.ArgumentParser(prog='smart'); ap.add_argument('n', type=int); ap.add_argument('--steps', default='1e12'); ap.add_argument('--secs', type=float, default=60)
    ap.add_argument('--race', action='store_true', help='opt-in arm race (measured to be slower than plain auto; for experiments)'); ap.add_argument('--no-leads', action='store_true'); a = ap.parse_args(argv)
    M = machine_for(a.n); ensure_fastsim()
    sys.path.insert(0, FASTSIM_DIR)
    import smartsim
    rep = smartsim.analyse(M, a.steps, a.secs, 1.0, a.race, not a.no_leads); rep['list_line'] = a.n
    wd = os.path.join(ROOT, 'work', '%06d' % a.n); os.makedirs(wd, exist_ok=True)
    with open(os.path.join(wd, 'smart.json'), 'w') as f: json.dump(rep, f, indent=1)
    c = rep['class']
    print('#%d class=%s skip/op=%s status=%s steps=%.3e rate=%s Msteps/s arm=%s' % (a.n, c.get('class'), c.get('skip_per_op'), rep['status'], rep['steps'], rep.get('rate_Msteps_s'), rep['arm']))
    for l in rep.get('leads', []): print('  LEAD %s: order %d recurrence %s, exact on %d held-out sweeps, growth %s (lead only, not a verdict)' % (l['seq'], l['order'], l['coeffs'], l['held_out_exact'], l['growth']))
    if rep['status'] == 'halt': print('HALT: confirm with `python3 -m bb decide %d --only sim_halt`' % a.n)
    return 0

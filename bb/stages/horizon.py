"""Stage horizon: run fastsim to a larger budget; record the longest no-halt run in machines/NNNNNN/meta.json (horizon_log)."""
import argparse, os, subprocess, sys
from bb.core import *

NAME = 'horizon'; COST = 2
HELP = 'bb stage horizon N [--steps 1e12] [--secs 200] [--note TEXT] [--record]  - extend the no-halt horizon (status=halt prints the halting step)'

def run(argv):
    ap = argparse.ArgumentParser(prog='horizon'); ap.add_argument('n', type=int); ap.add_argument('--steps', default='1e12'); ap.add_argument('--secs', default='200')
    ap.add_argument('--note', default=''); ap.add_argument('--record', action='store_true'); a = ap.parse_args(argv)
    M = machine_for(a.n); out = fastsim(['-n', a.steps, '-t', a.secs, '--usage', '--records', '20'], M); s = summary(out)
    print('#%d status=%s steps=%.3e width=%s exponent=%s records L/R=%s/%s' % (a.n, s.get('status'), s.get('steps', 0), s.get('width'), s.get('width_exponent'), s.get('left_records'), s.get('right_records')))
    if s.get('status') == 'halt':
        print('HALT at step %d reading %s - confirm with `python3 -m bb decide %d --only sim_halt` and record as proven-halting' % (s['steps'], s.get('halt_read'), a.n)); return 0
    unread = [h for h in halt_cells(M) if h not in s.get('usage', {})]
    print('halt cell(s) unread: %s' % ('yes' if unread == halt_cells(M) else 'NO'))
    if a.record:
        note = a.note or 'fastsim horizon run: no halt, halt cell unread, width exponent %s' % s.get('width_exponent')
        subprocess.check_call([sys.executable, '-m', 'bb', 'cat', 'horizon', str(a.n), '%d' % s['steps'], note], cwd=ROOT)
    return 0

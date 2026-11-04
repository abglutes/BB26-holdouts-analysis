"""Stage horizon: extend the no-halt horizon with an escalating ladder of fastsim runs; every rung is written to work/NNNNNN/horizon.log as soon as it finishes
and recorded in machines/NNNNNN/meta.json (horizon_log) by default, so a killed run still leaves the longest completed rung behind."""
import argparse, os, signal, subprocess, sys, time
from bb.core import *

NAME = 'horizon'; COST = 2
HELP = 'bb stage horizon N [--steps 1e12] [--secs 200] [--note TEXT] [--no-record]  - ladder 1e9,1e10,.. to --steps; log per rung; records the best rung (default on)'

def run(argv):
    ap = argparse.ArgumentParser(prog='horizon'); ap.add_argument('n', type=int); ap.add_argument('--steps', default='1e12'); ap.add_argument('--secs', default='200')
    ap.add_argument('--note', default=''); ap.add_argument('--no-record', action='store_true'); ap.add_argument('--record', action='store_true', help='(default, kept for old command lines)'); a = ap.parse_args(argv)
    M = machine_for(a.n); target = float(a.steps); deadline = time.time() + float(a.secs)
    wd = os.path.join(ROOT, 'work', '%06d' % a.n); os.makedirs(wd, exist_ok=True); log = open(os.path.join(wd, 'horizon.log'), 'a', buffering=1)
    def say(msg):
        print(msg); sys.stdout.flush(); log.write(msg + '\n'); log.flush(); os.fsync(log.fileno())
    best = {}; recorded = [False]
    def record(*_):
        """write the best completed rung into the catalogue (also on SIGTERM/SIGINT, so a killed tool call is not lost)"""
        if best and not a.no_record and not recorded[0]:
            recorded[0] = True; s = best['s']; unread = [h for h in halt_cells(M) if h not in s.get('usage', {})]
            note = a.note or 'bb stage horizon (ladder to %.0e, %s s): no halt; width %s, left/right records %s/%s; halt cell %s unread.' % (target, a.secs, s.get('width'), s.get('left_records'), s.get('right_records'), ','.join(halt_cells(M)) if unread == halt_cells(M) else 'READ?')
            if best.get('killed'): note += ' [run was interrupted; this is the last completed rung]'
            subprocess.check_call([sys.executable, '-m', 'bb', 'cat', 'horizon', str(a.n), '%d' % s['steps'], note], cwd=ROOT); say('recorded horizon %.3e in machines/%06d/meta.json' % (s['steps'], a.n))
    def on_term(sig, frm): best['killed'] = True; say('interrupted by signal %d' % sig); record(); os._exit(143)
    signal.signal(signal.SIGTERM, on_term); signal.signal(signal.SIGINT, on_term)
    budgets = []; b = 1e9
    while b < target: budgets.append(b); b *= 10
    budgets.append(target)
    for bud in budgets:
        left = deadline - time.time()
        if left < 3: say('time budget used up before rung %.0e' % bud); break
        out = fastsim(['-n', '%d' % bud, '-t', '%d' % left, '--usage', '--records', '20'], M); s = summary(out)
        if not s: say('fastsim gave no summary (killed or timeout)'); break
        say('#%d rung %.0e: status=%s steps=%.3e width=%s exponent=%s records L/R=%s/%s' % (a.n, bud, s.get('status'), s.get('steps', 0), s.get('width'), s.get('width_exponent'), s.get('left_records'), s.get('right_records')))
        if s.get('status') == 'halt':
            say('HALT at step %d reading %s - confirm with `python3 -m bb decide %d --only sim_halt` and record as proven-halting' % (s['steps'], s.get('halt_read'), a.n)); return 0
        best = dict(s=s)
        if s.get('status') == 'timeout' or s.get('steps', 0) < bud * 0.99: break                 # wall clock hit: this rung is the horizon
    if best:
        s = best['s']; unread = [h for h in halt_cells(M) if h not in s.get('usage', {})]; say('halt cell(s) unread: %s' % ('yes' if unread == halt_cells(M) else 'NO')); record()
    return 0

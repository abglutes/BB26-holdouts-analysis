#!/usr/bin/env python3
"""Yield-vs-cap curve from one long-cap run.  usage: curve.py FILE.tsv [FILE2.tsv ...] [--caps=250,500,...]
A machine decided at cpu<=t would be decided by a run with cap t (same deterministic path); a machine
stopped early by a memory cap (nodes/memo) costs its stop time; everything else costs t."""
import sys, collections, math
caps = [250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000, 10000, 20000]
files = []
for a in sys.argv[1:]:
    if a.startswith('--caps='): caps = [int(x) for x in a[7:].split(',')]
    else: files.append(a)
def load(fn):
    r = {}
    for l in open(fn):
        x = l.rstrip('\n').split('\t')
        if x and x[-1] == '$': r[int(x[0])] = x
    return r
for fn in files:
    r = load(fn); n = len(r)
    maxms = max(float(x[3]) for x in r.values())
    reasons = collections.Counter()
    for x in r.values():
        kv = dict(t.split('=', 1) for t in x[4].split() if '=' in t)
        reasons[x[1] if x[1] != 'U' else kv.get('reason', '?')] += 1
    print(f'== {fn}: n={n}  outcomes: ' + ', '.join(f'{k}={v}' for k, v in reasons.most_common()))
    for t in caps:
        if t > maxms * 1.05 and t != caps[0]: break
        dec = 0; cost = 0.0
        for x in r.values():
            ms = float(x[3]); kv = x[4]
            if x[1] in 'HN' and ms <= t: dec += 1; cost += ms
            elif x[1] == 'U' and ('reason=time' not in kv) and ms <= t: cost += ms   # early memory-cap stop
            else: cost += t
        ch = cost / 3.6e6
        print(f'  cap {t:6d} ms: decided {dec:4d} ({100*dec/n:.3f}%)  avg {cost/n:7.0f} ms/machine  {dec/ch if ch else 0:7.1f} dec/core-h'
              f'  -> full list 383,564 on 2 cores: {383564*cost/n/2/3.6e6:6.1f} h wall, ~{383564*dec/n:6.0f} decisions')

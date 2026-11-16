#!/usr/bin/env python3
"""make_report.py BENCH.jsonl.. --maxrun MR.jsonl.. -> markdown on stdout (docs/ACCEL_REPORT.md body: horizon table)."""
import json, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
a = sys.argv[1:]; i = a.index('--maxrun'); bench = a[:i]; mr = a[i+1:]
prev = {}; 
for n in range(1, 55):
    try: prev[n] = float(json.load(open(f'{ROOT}/machines/{n:06d}/meta.json')).get('ran_steps') or 0)
    except Exception: pass
rows = {}
for f in mr:
    for l in open(f): d = json.loads(l); rows[d['n']] = d
print('| # | tool | steps reached (25 s) | repo horizon (fastsim) | status | extra |\n|---|---|---|---|---|---|')
for n in sorted(rows):
    d = rows[n]; s = d['steps'] or 0; r = d['raw']
    ex = []
    for k in ('level', 'nodes', 'avg_steps_per_app', 'k', 'off', 'chain_jumps', 'root_width'):
        if k in r: ex.append(f"{k}={r[k]}")
    print(f"| {n} | {d['tool']} | {s:.3e} | {prev.get(n,0):.2e} | {d['status']} | {' '.join(ex)} |")

#!/usr/bin/env python3
"""report2.py -- report of sweep 2 (new tools + 150 s runs). Writes results2/*.csv and a markdown report."""
import json, os, sys, csv, math, statistics as st
from collections import defaultdict, Counter
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); W = R + '/work'
def rows(p):
    o = []
    if os.path.exists(p):
        for l in open(p):
            try: o.append(json.loads(l))
            except Exception: pass
    return o
r1 = rows(W + '/ledger.jsonl'); r2 = rows(W + '/ledger2.jsonl')
os.makedirs(R + '/results2', exist_ok=True)
def lg(x): return math.log10(x) if x and x > 0 else 0
out = []
P = out.append
P('# BB(6) holdouts: sweep 2 (inductive prover, re-blocking, hl2, cas2)\n')
P(f'Ledger 2: {len(r2)} jobs; ledger 1: {len(r1)} jobs. Phases: ' + ', '.join(f'{k}={v}' for k, v in sorted(Counter(r["phase"] for r in r2).items())) + '\n')
cpu = sum(r.get('wall', 0) for r in r2) / 3600; P(f'Wall-clock job time summed (CPU-hours): {cpu:.1f}\n')
fl = [r for r in r2 if (r.get('status') or '') in ('halt',) or (r.get('status') or '').startswith('nonhalt')]
P('## Proofs / halts\n')
if not fl: P('No halt and no non-halt proof on any of the 608 holdouts (statuses halt / nonhalt_* never appeared in sweep 2).\n')
else:
    for r in fl: P(f'- line {r["line"]} (db {r["dbid"]}) {r["cfg"]} status={r["status"]} steps={r.get("steps")} rules={r.get("rules")}')
    P('')
# equal-wall table N1
n1 = [r for r in r2 if r['phase'] == 'N1' and r.get('steps')]
best_line = defaultdict(float)
for r in n1: best_line[r['line']] = max(best_line[r['line']], r['steps'])
old1 = defaultdict(float)
for r in r1:
    if r['phase'] == 'S1' and r.get('steps'): old1[r['line']] = max(old1[r['line']], r['steps'])
P('## N1 screen (1.5 s per job, every new config on every machine)\n')
tab = defaultdict(list); wins = Counter()
for r in n1: tab[r['cfg']].append(lg(r['steps']))
for r in n1:
    if r['steps'] == best_line[r['line']]: wins[r['cfg']] += 1
P('| config | machines | median log10 steps | best-of-new wins |\n|---|---|---|---|')
for c, v in sorted(tab.items(), key=lambda kv: -st.median(kv[1])): P(f'| {c} | {len(v)} | {st.median(v):.2f} | {wins[c]} |')
better = sum(1 for l in best_line if best_line[l] > old1.get(l, 0) * 1.0001)
P(f'\nMachines where the best new-tool 1.5 s result exceeds the best old-tool 1 s S1 result: {better} of {len(best_line)}.\n')
# prover stats
ind = [r for r in r2 if r['tool'] == 'ind']
P('## ind prover statistics (all ind jobs)\n')
for k in ('arrivals', 'candidates', 'tried', 'proved', 'jumps'): P(f'- total {k}: {sum(int(r.get(k) or 0) for r in ind)}')
why = Counter()
for r in ind:
    for a, b in r.get('why') or []: why[a] += b
WN = {11: 'stuck block', 12: 'blank chain', 13: 'stack overflow', 14: 'halt in symbolic run', 15: 'impossible constraint', 20: 'step cap', 21: 'counts differ at return', 22: 'inner event no change',
      23: 'inner rule unproved', 24: 'no inner bound', 25: 'inner bound not divisible', 26: 'inner bounds incomparable', 27: 'negative count after inner jump', 30: 'bad domain'}
P('\nWhy candidate proofs failed (symbolic executor outcome -> count): ' + ', '.join(f'{WN.get(a, a)}={b}' for a, b in sorted(why.items())) + '\n')
withr = [r for r in ind if r.get('jumps')]
P(f'ind jobs with at least one rule jump: {len(withr)}\n')
# per machine final
allr = [r for r in r1 + r2 if r.get('steps') and r['tool'] != 'symlife']
bm = {}
for r in allr:
    if r['line'] not in bm or r['steps'] > bm[r['line']]['steps']: bm[r['line']] = r
d150 = {}
for r in r2:
    if r['phase'] == 'D150' and r.get('steps') and (r['line'] not in d150 or r['steps'] > d150[r['line']]['steps']): d150[r['line']] = r
with open(R + '/results2/machines2.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['line', 'dbid', 'machine', 'best_d150_cfg', 'd150_steps', 'd150_status', 'best_n1_cfg', 'best_n1_steps', 'best_any_sweep_cfg', 'best_any_steps', 'best_any_phase'])
    for l in sorted(bm):
        n = max((r for r in n1 if r['line'] == l), key=lambda r: r['steps'], default=None); d = d150.get(l); b = bm[l]
        w.writerow([l, b['dbid'], b['machine'], d['cfg'] if d else '', d['steps'] if d else '', d['status'] if d else '', n['cfg'] if n else '', n['steps'] if n else '', b['cfg'], b['steps'], b['phase']])
P('## 150 s runs (D150)\n')
if d150:
    v = sorted(d150.values(), key=lambda r: -r['steps']); P(f'{len(d150)} machines done. Tool used: ' + ', '.join(f'{k}={n}' for k, n in Counter(r['tool'] for r in v).items()) + '.\n')
    P('Furthest 15 (150 s runs):\n\n| line | db id | cfg | steps | status |\n|---|---|---|---|---|')
    for r in v[:15]: P(f'| {r["line"]} | {r["dbid"]} | {r["cfg"]} | {r["steps"]:.3e} | {r["status"]} |')
    P('150 s result by config family (machines): ' + ', '.join(f'{k}={n}' for k, n in Counter(r['cfg'].split('-')[0] + ('-' + r['cfg'].split('-')[1] if r['cfg'].startswith('ind-') else '') for r in v).most_common()) + '\n')
    jm = sorted(l for l, r in d150.items() if r['steps'] >= 1e37)
    P(f'Machines that reached the 1e38 step cap (u128 limit) via rule jumps: {len(jm)}: lines ' + ', '.join(map(str, jm)) + '\n')
    P(f'Machines with no 150 s result at all: {608 - len(d150)}\n')
    imp = [(d150[l]['steps'] / old1[l]) for l in d150 if old1.get(l)]
    P(f'\nMedian ratio D150 steps / old 1 s S1 best: {st.median(imp):.3g}\n')
    dist = Counter(int(lg(r['steps'])) for r in d150.values()); P('Distribution of 150 s reach (floor log10): ' + ', '.join(f'1e{k}:{n}' for k, n in sorted(dist.items())) + '\n')
tops = sorted(bm.values(), key=lambda r: -r['steps'])[:20]
P('## Furthest reach over both sweeps (top 20 machines)\n\n| line | db id | tool/cfg | phase | steps |\n|---|---|---|---|---|')
for r in tops: P(f'| {r["line"]} | {r["dbid"]} | {r["cfg"]} | {r["phase"]} | {r["steps"]:.3e} |')
P(f'\nFurthest reach overall: {tops[0]["steps"]:.3e} (line {tops[0]["line"]}).' if tops else '')
open(R + '/results2/REPORT2.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[:60]))

#!/usr/bin/env python3
"""report3.py -- per-machine report of sweep 3 (work/ledger3.jsonl) -> docs/BB6_SWEEP3_REPORT.md and results3/machines3.csv"""
import json, os, csv, collections, math
import sweep3 as S
ROOT = S.ROOT; rs = S.rows(); DOC = os.path.dirname(ROOT) + '/docs/BB6_SWEEP3_REPORT.md'; os.makedirs(ROOT + '/results3', exist_ok=True)
by = collections.defaultdict(list)
for r in rs: by[r['line']].append(r)
TOOLS = ['ind3', 'pw', 'fastsim', 'hl2', 'cas2']
rows = []; stat = collections.Counter(); proofs = []; halts = []
for l in sorted(S.M):
    R = by.get(l, []); d = dict(line=l, dbid=S.M[l][0], machine=S.M[l][1], jobs=len(R), cfgs=len({r['cfg'] for r in R}))
    sim = [r for r in R if r['tool'] in TOOLS and r.get('log10') is not None and r.get('status') not in ('err', 'hard-timeout')]
    for t in TOOLS:
        v = [r['log10'] for r in sim if r['tool'] == t]; d['best_' + t] = round(max(v), 2) if v else ''
    if sim:
        b = max(sim, key=lambda r: r['log10']); d['best_cfg'] = b['cfg']; d['best_log10'] = round(b['log10'], 2); d['best_status'] = b.get('status')
    L = [r for r in sim if r['phase'] in ('L', 'L2')]
    if L: b = max(L, key=lambda r: r['log10']); d['L_cfg'] = b['cfg']; d['L_log10'] = round(b['log10'], 2); d['L_status'] = b.get('status'); d['L_secs'] = b.get('secs')
    d['ctl_proof'] = int(any(r['tool'] == 'ctl' and r.get('status') == 'nonhalt_ctl' for r in R)); d['brd_proof'] = int(any(r['tool'] == 'brd' and r.get('status') == 'nonhalt_brd' for r in R))
    d['ind3_proof'] = int(any(r['tool'] == 'ind3' and r.get('status') == 'nonhalt_inductive' for r in R))
    d['halt'] = int(any(r.get('status') == 'halt' for r in R)); d['epochs_max'] = max([r.get('epochs') or 0 for r in R if r['tool'] == 'ind3'] or [0])
    for r in R:
        if r.get('status', '').startswith('nonhalt'): proofs.append((l, r['cfg'], r['status']))
        if r.get('status') == 'halt': halts.append((l, r['cfg']))
        stat[r.get('status')] += 1
    rows.append(d)
keys = list(dict.fromkeys(k for d in rows for k in d))
with open(ROOT + '/results3/machines3.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
cfgs = collections.Counter(r['cfg'] for r in rs); toolbest = collections.defaultdict(list)
for d in rows:
    for t in TOOLS:
        if d['best_' + t] != '': toolbest[t].append(d['best_' + t])
winners = collections.Counter(d.get('best_cfg', '').split('-')[0] for d in rows)
lg = [d['best_log10'] for d in rows if 'best_log10' in d]; nL = sum(1 for d in rows if 'L_log10' in d)
o = ['# BB(6) holdout sweep 3 report', '', 'Tools: **ind3** (uncapped bignum macro/inductive prover), **pw** (periodic-word transducer accelerator, new type), **ctl** (closed tape language prover, narrow class), **brd** (backward-reasoning prover, narrow class), plus fastsim / hl2 / cas2 for reference.',
     f'Jobs: {len(rs)} over {len(by)} machines; {len(cfgs)} configs. Phases: G1 (all configs, short), G2 (6 s re-run of each machine\'s top 4), L (long run, 300 s on each machine\'s best tool; {nL}/{len(rows)} machines done).',
     f'Halts found: {len(halts)}. Non-halting proofs: {len(proofs)}.', '', '## Status counts', ''] + [f'- {k}: {v}' for k, v in stat.most_common()]
o += ['', '## Reach by tool (log10 steps, over machines where the tool ran)', '', '| tool | machines | median | max |', '|---|---|---|---|']
for t in TOOLS:
    v = sorted(toolbest[t]); o.append(f'| {t} | {len(v)} | {v[len(v)//2] if v else ""} | {v[-1] if v else ""} |')
o += ['', f'Best-tool wins (by reach): {dict(winners)}', f'Machines reaching >= 1e38: {sum(1 for x in lg if x >= 38)}; >= 1e19: {sum(1 for x in lg if x >= 19)}; median best reach log10 = {sorted(lg)[len(lg)//2] if lg else ""}', '',
      '## Configs run per machine', '', '| config | jobs |', '|---|---|'] + [f'| {c} | {n} |' for c, n in sorted(cfgs.items())]
o += ['', '## Per-machine results (all machines)', '', 'best_* columns are log10(steps). L = long run. proofs: c=ctl b=brd i=ind3.', '',
      '| line | dbid | machine | jobs | ind3 | pw | fastsim | hl2 | cas2 | best (cfg, log10, status) | long run (cfg, log10, status) | proofs |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
for d in rows:
    p = ''.join(c for c, k in (('c', 'ctl_proof'), ('b', 'brd_proof'), ('i', 'ind3_proof')) if d[k]) or '-'
    o.append(f"| {d['line']} | {d['dbid']} | `{d['machine']}` | {d['jobs']} | {d['best_ind3']} | {d['best_pw']} | {d['best_fastsim']} | {d['best_hl2']} | {d['best_cas2']} | {d.get('best_cfg','')} {d.get('best_log10','')} {d.get('best_status','')} | {d.get('L_cfg','')} {d.get('L_log10','')} {d.get('L_status','')} | {p} |")
if proofs or halts: o += ['', '## Halts / proofs', ''] + [f'- line {l}: {c} {s}' for l, c, s in proofs + [(l, c, 'halt') for l, c in halts]]
os.makedirs(os.path.dirname(DOC), exist_ok=True); open(DOC, 'w').write('\n'.join(o) + '\n'); print('wrote', DOC, len(rows), 'machines')

#!/usr/bin/env python3
"""report6.py -- build the interim / final report of the BB(6) sweep from work/ledger.jsonl (+ FLAGS.jsonl).
usage: report6.py [--out ../results] [--md OUT.md]      writes results/machines.csv, results/tool_summary.csv, results/summary.json and the markdown report.
Everything is computed from the ledger; nothing is typed by hand."""
import json, os, sys, csv, math, statistics, time, re
from collections import defaultdict, Counter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sweep
rows = sweep.ledger_rows(); M = sweep.M
out = ROOT + '/results'; mdp = None
a = sys.argv[1:]
if '--out' in a: out = a[a.index('--out') + 1]
if '--md' in a: mdp = a[a.index('--md') + 1]
os.makedirs(out, exist_ok=True)
def lg(x): return math.log10(x) if x and x > 0 else float('nan')
def fmt(x):
    if x is None: return '-'
    return f'{x:.3e}' if x >= 1e6 else str(int(x))
def cls(exp, bounded, w, steps):
    if exp is None: return '?'
    if bounded: return 'bounded-width'
    if exp < 0.12: return 'log-width (counter)'
    if exp < 0.28: return 'sub-cubic (0.12-0.28)'
    if exp < 0.40: return 'cubic-like (~1/3)'
    if exp < 0.58: return 'sqrt-like (~1/2)'
    if exp < 0.9: return 'power 0.58-0.9'
    return 'linear-like (>=0.9)'
per = defaultdict(list)
for r in rows: per[r['line']].append(r)
flags = [json.loads(l) for l in open(sweep.FLAGS)] if os.path.exists(sweep.FLAGS) else []
# ---- per-machine summary
ms = []
for l in sorted(M):
    rs = [r for r in per.get(l, []) if r['tool'] != 'symlife']
    t0 = next((r for r in rs if r['phase'] == 'T0'), None)
    run_rows = [r for r in rs if r.get('steps')]
    best = max(run_rows, key=lambda r: r['steps']) if run_rows else None
    deep = [r for r in rs if r['phase'] == 'DEEP' and r.get('steps')]
    dbest = max(deep, key=lambda r: r['steps']) if deep else None
    halts = [r for r in rs if r.get('status') == 'halt']
    bytool = {}
    for r in run_rows:
        if r['phase'] in ('T0', 'S1', 'S2'):
            k = r['tool']
            if r['steps'] > bytool.get(k, (0, ''))[0]: bytool[k] = (r['steps'], r['cfg'])
    life = {r['cfg']: r for r in per.get(l, []) if r['tool'] == 'symlife'}
    ms.append(dict(line=l, dbid=M[l][0], machine=M[l][1], n_jobs=len(rs),
        t0_steps=t0.get('steps') if t0 else None, exp=t0.get('exp') if t0 else None, bounded=t0.get('bounded') if t0 else None,
        width=t0.get('width') if t0 else None, nL=t0.get('nL') if t0 else None, nR=t0.get('nR') if t0 else None,
        klass=cls(t0.get('exp'), t0.get('bounded'), t0.get('width'), t0.get('steps')) if t0 else '?',
        best_steps=best['steps'] if best else None, best_tool=best['tool'] if best else None, best_cfg=best['cfg'] if best else None, best_phase=best['phase'] if best else None,
        best_status=best['status'] if best else None,
        deep_steps=dbest['steps'] if dbest else None, deep_cfg=dbest['cfg'] if dbest else None, deep_secs=dbest.get('wall') if dbest else None,
        fs_best=bytool.get('fastsim', (None,))[0], hl_best=bytool.get('hl', (None,))[0], cas_best=bytool.get('cas', (None,))[0], msim_best=bytool.get('msim', (None,))[0],
        halted=bool(halts), halt_steps=halts[0]['steps'] if halts else None, halt_read=halts[0].get('halt_read') if halts else None))
with open(out + '/machines.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(ms[0].keys())); w.writeheader(); [w.writerow(m) for m in ms]
# ---- per configuration summary
cfgrows = defaultdict(list)
for r in rows:
    if r['tool'] != 'symlife': cfgrows[(r['phase'], r['cfg'])].append(r)
by_line_best = {m['line']: m['best_steps'] for m in ms}
cs = []
for (ph, cfg), rs in sorted(cfgrows.items()):
    st = [r['steps'] for r in rs if r.get('steps')]
    ratios = [r['steps'] / by_line_best[r['line']] for r in rs if r.get('steps') and by_line_best.get(r['line'])]
    wins = sum(1 for r in rs if r.get('steps') and r['steps'] >= 0.999 * (by_line_best.get(r['line']) or 1e99))
    cs.append(dict(phase=ph, cfg=cfg, tool=rs[0]['tool'], jobs=len(rs), machines=len({r['line'] for r in rs}), secs_req=rs[0].get('secs_req'),
                   median_log10_steps=statistics.median([lg(s) for s in st]) if st else None, median_frac_of_best=statistics.median(ratios) if ratios else None,
                   machines_where_best=wins, errors=sum(1 for r in rs if r.get('status') in ('err', 'hard-timeout')), status_counts=dict(Counter(r.get('status') for r in rs))))
with open(out + '/tool_summary.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(cs[0].keys())); w.writeheader(); [w.writerow(c) for c in cs]
cpu = sum(r.get('wall', 0) for r in rows) / 3600
summ = dict(generated=time.strftime('%Y-%m-%d %H:%M:%S'), ledger_rows=len(rows), cpu_hours=round(cpu, 2), machines=len(M), flags=len(flags),
            halts=[(f['line'], f['dbid'], f['tool'], f['cfg'], f['steps']) for f in flags if f['flag'] == 'HALT'],
            phases=dict(Counter(r['phase'] for r in rows)), statuses=dict(Counter(r.get('status') for r in rows)))
json.dump(summ, open(out + '/summary.json', 'w'), indent=1)
# ---- markdown
L = []; P = L.append
P(f'# BB(6) holdout sweep: report (generated {summ["generated"]} from `bb6/work/ledger.jsonl`)\n')
P(f'* ledger rows (finished jobs): **{len(rows)}**; wall CPU time summed over jobs: **{cpu:.1f} h** (2 workers); machines: {len(M)}')
P(f'* phases: ' + ', '.join(f'{k}={v}' for k, v in sorted(summ['phases'].items())))
P(f'* job statuses: ' + ', '.join(f'{k}={v}' for k, v in sorted(summ['statuses'].items(), key=lambda x: -x[1])))
P(f'* **flags (halts / rigorous non-halt statuses / errors): {len(flags)}**\n')
if flags:
    P('## Flags\n\n| flag | line | db id | machine | tool/cfg | steps | status | halt read |\n|---|---|---|---|---|---|---|---|')
    for f in flags: P(f'| {f["flag"]} | {f["line"]} | {f["dbid"]} | `{f["machine"]}` | {f["tool"]}/{f["cfg"]} | {f.get("steps")} | {f.get("status")} | {f.get("halt_read")} |')
    P('')
done = [m for m in ms if m['best_steps']]
P(f'## Reach\n\nMachines with at least one exact run: {len(done)} / {len(M)}. Furthest exact step count per machine = max over every tool and every parameter set (no extrapolation; `-` = not yet run).\n')
if done:
    srt = sorted(done, key=lambda m: -m['best_steps'])
    P('### 40 furthest\n\n| line | db id | machine | furthest steps | tool/cfg | phase | class (T0 growth) | width | exp |\n|---|---|---|---|---|---|---|---|---|')
    for m in srt[:40]: P(f'| {m["line"]} | {m["dbid"]} | `{m["machine"]}` | {fmt(m["best_steps"])} | {m["best_tool"]}/{m["best_cfg"]} | {m["best_phase"]} | {m["klass"]} | {m["width"]} | {m["exp"]} |')
    P('\n### 25 least far (the hardest for every tool)\n\n| line | db id | machine | furthest steps | tool/cfg | class |\n|---|---|---|---|---|---|')
    for m in srt[-25:][::-1]: P(f'| {m["line"]} | {m["dbid"]} | `{m["machine"]}` | {fmt(m["best_steps"])} | {m["best_tool"]}/{m["best_cfg"]} | {m["klass"]} |')
    P('\n### Distribution of furthest reach\n')
    h = Counter(int(lg(m['best_steps'])) for m in done); P('| log10(steps) | machines |\n|---|---|'); [P(f'| {k}-{k+1} | {h[k]} |') for k in sorted(h)]
    P('\n### Growth classes (T0 fastsim width exponent)\n'); c = Counter(m['klass'] for m in ms if m['t0_steps']); P('| class | machines |\n|---|---|'); [P(f'| {k} | {v} |') for k, v in c.most_common()]
    P('\n### Which tool reached furthest (all phases)\n'); c = Counter(m['best_tool'] for m in done); P('| tool | machines where it is the furthest |\n|---|---|'); [P(f'| {k} | {v} |') for k, v in c.most_common()]
# ---- equal-wall comparison (S1 only: every config had the same 1 s wall limit)
s1 = defaultdict(lambda: defaultdict(int))
for r in rows:
    if r['phase'] == 'S1' and r.get('steps'): s1[r['line']][r['tool']] = max(s1[r['line']][r['tool']], r['steps'])
if s1:
    full = [l for l in s1 if len(s1[l]) == 4]
    P(f'\n## Equal-wall comparison of the four simulators (S1, {sweep.S1_SECS:g} s per configuration, best parameters of each tool; {len(full)} machines with all four)\n')
    win = Counter(); rat = defaultdict(list); byclass = defaultdict(Counter); cl = {m['line']: m['klass'] for m in ms}
    for l in full:
        b = max(s1[l].values()); w = max(s1[l], key=s1[l].get); win[w] += 1; byclass[cl[l]][w] += 1
        for t, s in s1[l].items(): rat[t].append(s / b)
    P('| tool | machines won | median fraction of the winner | machines within 10x of the winner | within 1000x |\n|---|---|---|---|---|')
    for t in ('fastsim', 'hl', 'cas', 'msim'):
        v = sorted(rat[t]); P(f'| {t} | {win[t]} | {v[len(v)//2]:.3g} | {sum(1 for x in v if x >= 0.1)} | {sum(1 for x in v if x >= 1e-3)} |')
    P('\nWinner by growth class:\n\n| class | fastsim | hl | cas | msim |\n|---|---|---|---|---|')
    for k, c in sorted(byclass.items()): P(f'| {k} | {c["fastsim"]} | {c["hl"]} | {c["cas"]} | {c["msim"]} |')

# ---- parameter sensitivity (which parameter value wins, per tool, over S1+S2 results)
bestcfg = defaultdict(lambda: defaultdict(lambda: (0, '')))
for r in rows:
    if r['phase'] in ('S1', 'S2') and r.get('steps'):
        f = sweep.family(r['cfg'])
        if r['steps'] > bestcfg[r['line']][f][0]: bestcfg[r['line']][f] = (r['steps'], r['cfg'])
sens = defaultdict(Counter)
for l, d in bestcfg.items():
    for f, (st, c) in d.items():
        top = max(v[0] for v in d.values())
        if st * 4 >= top: sens[f][c if f != 'ms' else re.sub(r'-o\d+', '', c)] += 1
P('\n## Parameter sensitivity: which setting is the best of its tool (S1+S2), counted over machines where the tool is within 4x of the best tool\n')
for f in ('fs', 'hl', 'cas', 'ms'):
    P(f'**{f}**: ' + ', '.join(f'{k}: {v}' for k, v in sens[f].most_common(14)) + '\n')
P('\n## Parameters swept (every configuration actually run)\n\n`frac` = median over machines of (steps reached by this config) / (furthest reach on that machine in any phase); `best` = machines where this config tied the furthest reach of all phases; times are the per-job wall limit.\n')
P('| phase | tool | config | jobs | machines | wall limit s | median log10 steps | median frac of furthest | best on | errors | status counts |\n|---|---|---|---|---|---|---|---|---|---|---|')
for c in cs:
    P(f'| {c["phase"]} | {c["tool"]} | {c["cfg"]} | {c["jobs"]} | {c["machines"]} | {c["secs_req"]} | {c["median_log10_steps"]:.2f} | {c["median_frac_of_best"]:.3g} | {c["machines_where_best"]} | {c["errors"]} | {c["status_counts"]} |'
      if c['median_log10_steps'] is not None and c['median_frac_of_best'] is not None else f'| {c["phase"]} | {c["tool"]} | {c["cfg"]} | {c["jobs"]} | {c["machines"]} | {c["secs_req"]} | - | - | - | {c["errors"]} | {c["status_counts"]} |')
txt = '\n'.join(L) + '\n'
if mdp: open(mdp, 'w').write(txt)
print(txt[:3000]); print('\n... wrote', out)

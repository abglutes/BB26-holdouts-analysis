#!/usr/bin/env python3
"""bench_report.py -- summarise bench.py JSONL files: per machine steps reached by every tool in the same wall budget, winner, ratio to fastsim,
and the engine that wins per growth class.  usage: bench_report.py a.jsonl b.jsonl ... > report.md"""
import json, sys, math, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
rows = collections.defaultdict(dict); status = {}
for f in sys.argv[1:]:
    for l in open(f):
        d = json.loads(l); r = d['raw']
        rows[d['n']][d['tool']] = d['steps']; status[(d['n'], d['tool'])] = r.get('status') or 'ERR'
tools = ['fastsim', 'hl3', 'hl5', 'cas6', 'cas9x', 'msim']
def lg(x): return f"{math.log10(x):.1f}" if x and x > 0 else '-'
def cls(n):
    try:
        m = json.load(open(f'{ROOT}/machines/{n:06d}/meta.json')); g = m.get('growth', '') or ''
        c = m.get('class', '') or ''
        return (c.split(':')[0][:44], m.get('status'))
    except Exception: return ('', '')
print('| # | class | ' + ' | '.join(f'log10 {t}' for t in tools) + ' | best | best/fastsim | notes |'); print('|---|---|' + '---|' * (len(tools) + 3))
wins = collections.Counter(); ratios = collections.defaultdict(list)
for n in sorted(rows):
    r = rows[n]; fsv = r.get('fastsim'); vals = {t: r.get(t) for t in tools}
    ok = {t: v for t, v in vals.items() if v and status[(n, t)] in ('timeout', 'budget', 'halt', 'nonhalt_translated_cycler', 'nonhalt_window_cycle', 'maxlevel')}
    best = max(ok, key=ok.get) if ok else '-'
    note = []
    for t in tools:
        s = status.get((n, t), '')
        if s.startswith('nonhalt') or s == 'halt': note.append(f'{t}:{s}')
        if s in ('leafcap', 'stuck', 'ERR', 'maxlevel'): note.append(f'{t}:{s}')
    ratio = ok[best] / fsv if (best != '-' and fsv) else None
    wins[best] += 1
    c, st = cls(n)
    if ratio: ratios[best].append(ratio)
    print(f"| {n} | {c} | " + ' | '.join(lg(vals[t]) for t in tools) + f" | {best} | {('%.3g' % ratio) if ratio else '-'} | {' '.join(note)} |")
print('\nWins:', dict(wins))
for t, rs in ratios.items(): rs.sort(); print(f'  {t}: n={len(rs)} median x{rs[len(rs)//2]:.3g} (best x{rs[-1]:.3g}) vs fastsim')

#!/usr/bin/env python3
"""Independent consistency check of the restated ledger (shares no code with build_restate.py). usage: check_restate.py REPO"""
import sys, gzip, glob, json, re, subprocess, collections
top = sys.argv[1]; R = top + '/holdout389503/'
L = lambda f: gzip.open(R + f, 'rt').read().split()
ids = lambda f: [int(x) for x in L(f)]
tsv = lambda f: [l.split('\t') for l in open(R + f).read().splitlines()][1:]
M = L('lists/holdout_389503.txt.gz'); assert len(M) == 389503
rows = tsv('lists/decided_cumulative.tsv'); dec = {int(r[0]): r for r in rows}; assert len(dec) == len(rows)
rem = ids('lists/current_holdout_ids.txt.gz')
assert len(set(rem)) == len(rem) and not set(rem) & set(dec) and len(rem) + len(dec) == len(M) and max(rem) < len(M)
assert L('lists/current_holdout_list.txt.gz') == [M[i] for i in rem]
assert all(r[2] == M[int(r[0])] for r in rows)
# nothing decided before the restatement was lost or altered
old = subprocess.run(['git', 'show', 'd6ac9f5:holdout389503/lists/decided_cumulative.tsv'], cwd=top, capture_output=True, text=True, check=True).stdout
old = {int(l.split('\t')[0]): l.split('\t') for l in old.splitlines()[1:]}
assert all(dec[i][1:6] == r[1:6] for i, r in old.items())
S = json.load(open(R + 'STATUS.json')); order = S['pipeline_order'][1:]
assert set(r[6] for r in rows) == set(order)
for s in order:
    mine = sorted((r for r in rows if r[6] == s), key=lambda r: int(r[0]))
    assert tsv(f'lists/decided_by_sweep/{s}.tsv') == mine, s
    d = tsv(f'sweeps/{s}/decided.tsv')
    assert {(x[0], x[1], x[2]) for x in d} == {(r[0], r[1], r[3]) for r in mine} and len(d) == len(mine), (s, 'sweep folder')
open_ = set(range(len(M))); table = []
for s in order:
    J = json.load(open(R + f'sweeps/{s}/summary.json'))
    mine = {i for i, r in dec.items() if r[6] == s}; H = sum(dec[i][1] == 'H' for i in mine)
    assert mine <= open_ and (J['covered'], J['halts'], J['nonhalts'], J['undecided']) == (len(open_), H, len(mine) - H, len(open_) - len(mine)), s
    assert open_ <= set(ids(f'sweeps/{s}/ids_covered.txt.gz')), (s, 'input not covered')
    assert S['by_sweep'][s] == len(mine)
    table.append((s, len(open_), H, len(mine) - H, len(open_) - len(mine)))
    open_ -= mine
assert open_ == set(rem)
# block-macro stages against the raw rows
raw = collections.defaultdict(dict)
for f in glob.glob(R + 'sweeps/history/G3_k6_2p2e8/results_chunk*.tsv.gz'):
    for l in gzip.open(f, 'rt'):
        x = l.rstrip('\n').split('\t')
        if x[-1] == '$': raw[6][int(x[0])] = (x[1], x[2], int(x[3]), x[4])
for f in sorted(glob.glob(R + 'restate/[PQ]??.tsv.gz')) + [R + 'restate/runcap.tsv.gz']:
    for l in gzip.open(f, 'rt'):
        x = l.rstrip('\n').split('\t'); k, i = int(x[0]), int(x[1])
        if x[2] == 'U' and i in raw[k] and raw[k][i][0] in 'HN': continue
        raw[k][i] = (x[2], x[3], int(x[4]), x[5])
flags = {int(a[0]): {3: a[1], 4: a[2], 6: a[3]} for a in (l.split() for l in gzip.open(R + 'restate/static_flags.tsv.gz', 'rt').read().splitlines()[1:])}
STG = {'F1_k3_2e7': (3, 2e7), 'F2_k4_3e7': (4, 3e7), 'F5_k6_5e7': (6, 5e7), 'G_k6_2p2e8': (6, 2.2e8)}
open_ = set(range(len(M)))
for s, (k, cap) in STG.items():
    for i in open_:
        x = raw[k].get(i); r = dec.get(i); credited = r is not None and r[6] == s
        if x is None:
            assert r and r[1] == 'N' and flags[i][k] == '0' and not credited, (s, i, 'not run')
            continue
        reached = x[0] in 'HN' and x[2] <= cap
        assert reached == credited, (s, i, x, r)
        if reached:
            assert x[0] == r[1] and (x[0] == 'N' or (x[1] == r[3] and re.search(r'u=(\S+)', x[3])[1] == r[4])), (s, i)
        elif x[0] == 'U':
            assert x[3].startswith('reason=iters') and x[2] > cap, (s, i, 'short of cap', x)
    open_ -= {i for i, r in dec.items() if r[6] == s}
    print(s, 'ok')
new = set(dec) - set(old)
ver = {}
for f in glob.glob(R + 'restate/Q??.verify.tsv.gz'):
    for l in gzip.open(f, 'rt'):
        x = l.rstrip('\n').split('\t'); ver[int(x[0])] = x
for i in new:
    v = ver[i]; assert v[1] == dec[i][1] == 'H' and v[2] == dec[i][3] and v[3] != 'UNVERIFIED', i
    assert int(dec[i][3]) > 2_200_000_512 and int(dec[i][5]) == M[i].count('---'), i
multi = {int(r[0]): r for r in tsv('lists/multi_undefined_halts_NOT_enumerated.tsv')}
assert set(multi) == {i for i, r in dec.items() if r[1] == 'H' and M[i].count('---') > 1}
assert all(r[5] == dec[i][6] for i, r in multi.items())
H = sum(r[1] == 'H' for r in rows)
assert (S['decided'], S['halts'], S['nonhalts'], S['remaining'], S['multi_undefined_halts']) == (len(dec), H, len(dec) - H, len(rem), len(multi))
for f, keys in (('README.md', table), ('reports/report_restatement.md', table)):
    t = open(R + f).read()
    for s, inp, h, n, left in keys:
        short = s.split('_')[0]
        line = next(l for l in t.splitlines() if f'| {short} |' in l and f'{inp:,}' in l)
        assert f'| {h:,} | {n:,} |' in line and f'{left:,}' in line, (f, s, line)
print('new halts', len(new), '| decided', len(dec), 'halts', H, 'remaining', len(rem), '| ALL CHECKS OK')

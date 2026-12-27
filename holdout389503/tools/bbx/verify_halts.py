#!/usr/bin/env python3
"""Second run of every halt with the reference block engine (bbx macro, macro.h), falling back to other settings.
usage: verify_halts.py BBX LIST RESULTS.tsv OUT.tsv     (restartable; OUT rows: id H steps cell configuration | id H steps cell UNVERIFIED)"""
import sys, os, subprocess
bbx, lst, res, out = sys.argv[1:5]
def rows(f):
    if not os.path.exists(f): return
    for l in open(f):
        x = l.rstrip('\n').split('\t')
        if x[-1] == '$': yield x
kv = lambda s: dict(t.split('=', 1) for t in s.split() if '=' in t)
want = {x[0]: (x[2], kv(x[4])['u']) for x in rows(res) if x[1] == 'H'}
have = set()
if os.path.exists(out):
    have = {l.split('\t')[0] for l in open(out) if 'UNVERIFIED' not in l}
need = [i for i in want if i not in have]
tmp = out + '.tmp'
found = {}
for cfg in ('macro --k=6 --off=2 --ms=3e9 --tms=100000', 'macro --k=4 --off=1 --ms=6e9 --tms=100000', 'macro --k=6 --off=3 --ms=4e9 --tms=200000',
            'macro --k=8 --off=3 --ms=3e9 --tms=200000', 'macro --k=3 --off=1 --ms=6e9 --tms=200000', 'hash --base=2 --nodes=8e6 --tms=120000'):
    left = [i for i in need if i not in found]
    if not left: break
    open(tmp + '.ids', 'w').write(''.join(i + '\n' for i in left))
    if os.path.exists(tmp): os.remove(tmp)
    subprocess.run([bbx] + cfg.split() + ['--list=' + lst, '--ids=' + tmp + '.ids', '--out=' + tmp], stderr=subprocess.DEVNULL, check=True)
    for x in rows(tmp):
        if x[1] == 'H':
            got = (x[2], kv(x[4]).get('u'))
            assert got == want[x[0]], ('CONTRADICTION', x, want[x[0]])
            found[x[0]] = cfg.split(' --ms')[0].split(' --tms')[0]
with open(out, 'a') as f:
    for i in need: f.write(f'{i}\tH\t{want[i][0]}\t{want[i][1]}\t{found.get(i, "UNVERIFIED")}\n')
for p in (tmp, tmp + '.ids'):
    if os.path.exists(p): os.remove(p)
print(f'halts {len(want)}, newly checked {len(found)}, unverified {sum(1 for i in need if i not in found)}')

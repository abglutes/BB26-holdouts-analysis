#!/usr/bin/env python3
"""Fold finished G3 chunks into the repo. usage: build_G3.py WORKDIR REPO/holdout389503
A chunk NN is folded only if every id in chunkNN.ids has a result and every halt is reproduced
(same steps and undefined cell) by a verification file WORKDIR/v*.tsv. Safe to re-run."""
import sys, os, glob, gzip, json, re
W, R = sys.argv[1:3]
NAME = 'G3_k6_2p2e8'
def rows(pat):
    for f in sorted(glob.glob(os.path.join(W, pat))):
        for l in open(f):
            x = l.rstrip('\n').split('\t')
            if x[-1] == '$': yield x
kv = lambda x: dict(t.split('=', 1) for t in x[4].split() if '=' in t)
ver = {x[0]: x for x in rows('v*.tsv') if x[1] == 'H'}
res = {x[0]: x for x in rows('c*_p*.tsv')}
chunks, covered, halts = [], [], {}
for f in sorted(glob.glob(os.path.join(W, 'chunk*.ids'))):
    ids = open(f).read().split()
    if not all(i in res for i in ids): continue
    h = {i: res[i] for i in ids if res[i][1] == 'H'}
    assert all(res[i][1] in 'HU' for i in ids)
    bad = [i for i, x in h.items() if i not in ver or ver[i][2] != x[2] or kv(ver[i])['u'] != kv(x)['u']]
    if bad: print('not folding', f, 'unverified', bad); continue
    chunks.append(int(re.search(r'chunk(\d+)', f).group(1))); covered += ids; halts.update(h)
n_chunks = len(glob.glob(os.path.join(W, 'chunk*.ids')))
FULL = len(chunks) == n_chunks
P = lambda *a: os.path.join(R, *a)
M = gzip.open(P('lists', 'holdout_389503.txt.gz'), 'rt').read().split()
hdr, *body = open(P('lists', 'decided_cumulative.tsv')).read().rstrip('\n').split('\n')
body = [l for l in body if l.split('\t')[6] != NAME]
old = {l.split('\t')[0] for l in body}
assert not (old & set(halts)), 'already decided'
new = []
for i, x in halts.items():
    k = kv(x)
    new.append([i, 'H', M[int(i)], x[2], k['u'], k['nu'], NAME, (f"macro k={kv(ver[i])['k']} off={kv(ver[i])['off']}" if 'off' in kv(ver[i]) else 'hash-life base 2') + ': same steps and cell'])
body = body + ['\t'.join(r) for r in sorted(new, key=lambda r: int(r[0]))]
open(P('lists', 'decided_cumulative.tsv'), 'w').write('\n'.join([hdr] + body) + '\n')
new.sort(key=lambda r: int(r[0]))
with open(P('lists', 'decided_by_sweep', NAME + '.tsv'), 'w') as f:
    f.write(hdr + '\n' + ''.join('\t'.join(r) + '\n' for r in new))
os.makedirs(P('sweeps', NAME), exist_ok=True)
with open(P('sweeps', NAME, 'decided.tsv'), 'w') as f:
    f.write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n')
    for r in new: f.write('\t'.join([r[0], 'H', r[3], r[4], r[5], r[2]]) + '\n')
def gz(path, text):
    with open(path, 'wb') as f, gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as g: g.write(text.encode())
gz(P('sweeps', NAME, 'ids_covered.txt.gz'), ''.join(i + '\n' for i in sorted(covered, key=int)))
gz(P('verification', 'G3_halts_macro_k6o2.tsv.gz'), ''.join('\t'.join(ver[r[0]][:5]) + '\n' for r in new))
dec = {l.split('\t')[0]: l.split('\t')[1] for l in body}
rem = [i for i in range(len(M)) if str(i) not in dec]
gz(P('lists', 'current_holdout_ids.txt.gz'), ''.join(f'{i}\n' for i in rem))
gz(P('lists', 'current_holdout_list.txt.gz'), ''.join(M[i] + '\n' for i in rem))
mp = P('lists', 'multi_undefined_halts_NOT_enumerated.tsv')
mh, *mr = open(mp).read().rstrip('\n').split('\n')
mr = [l for l in mr if not l.endswith('\t' + NAME)] + ['\t'.join([r[0], r[2], r[3], r[4], r[5], NAME]) for r in new if int(r[5]) >= 2]
open(mp, 'w').write('\n'.join([mh] + mr) + '\n')
core_h = round(len(covered) * 2 * 595 / 908 / 3600, 1)  # ~0.655 wall-s per machine on 2 cores
json.dump({'name': NAME, 'role': 'single-setting completion' if FULL else f'single-setting completion, PARTIAL ({len(chunks)} of {n_chunks} chunks)', 'kind': 'full' if FULL else 'partial',
           'note': 'k=6 off=0, 2.2e8 macro iterations, on the leftovers that G2 ran for 1 s only; shuffled seed 20261222',
           'config': {'name': NAME, 'engine': 'fastmacro', 'args': '--cap=2.2e8'}, 'chunks_complete': chunks, 'covered': len(covered),
           'halts': len(new), 'nonhalts': 0, 'undecided': len(covered) - len(new), 'core_hours': core_h},
          open(P('sweeps', NAME, 'summary.json'), 'w'), indent=1)
s = json.load(open(P('STATUS.json')))
H = sum(v == 'H' for v in dec.values())
s.update(decided=len(dec), halts=H, nonhalts=len(dec) - H, remaining=len(rem), multi_undefined_halts=len(mr))
s['by_sweep'][NAME] = len(new)
json.dump(s, open(P('STATUS.json'), 'w'), indent=1)
row = (f'| `{NAME}` | {"FULL SWEEP (completion)" if FULL else f"PARTIAL ({len(chunks)}/{n_chunks} chunks)"} | `fastmacro --cap=2.2e8` (k=6 off=0) | {len(covered):,} | {len(new)} | 0 | '
       f'{len(covered)-len(new):,} | {core_h} | single-setting completion of the G1/G2 split; halts re-run in a second configuration |')
t = [l for l in open(P('sweeps', 'TABLE.md')).read().rstrip('\n').split('\n') if NAME not in l]
open(P('sweeps', 'TABLE.md'), 'w').write('\n'.join(t + [row]) + '\n')
def sub(path, pat, rep):
    t = open(path).read(); t, n = re.subn(pat, rep, t, count=1, flags=re.M); assert n == 1, (path, pat); open(path, 'w').write(t)
pct = 100 * len(dec) / len(M)
two = P('README.md'); root = P('..', 'README.md')
sub(two, r'^\| decided \|.*$', f'| decided | **{len(dec):,}** ({H:,} halting, {len(dec)-H:,} proved non-halting) = {pct:.2f}% |')
sub(two, r'^\| \*\*remaining holdouts\*\* \|.*$', f'| **remaining holdouts** | **{len(rem):,}** (`lists/current_holdout_list.txt.gz`) |')
sub(two, r'^\| halts of machines with 2\+ undefined transitions \| \d+', f'| halts of machines with 2+ undefined transitions | {len(mr)}')
sub(root, r'^\| decided \|.*$', f'| decided | **{len(dec):,}** ({H:,} halting, {len(dec)-H:,} proved non-halting) |')
sub(root, r'^\| remaining \| \*\*[\d,]+\*\*', f'| remaining | **{len(rem):,}**')
hist = (f'| audit | G3 ({len(chunks)} of {n_chunks} chunks) | macro k=6, 2.2e8 iterations | {len(covered):,} | {len(new)} | 0 | {core_h} | {len(rem):,} | '
        f'[audit](reports/report_audit_macro_coverage.md) |')
t = [l for l in open(two).read().split('\n') if not l.startswith('| audit | G3')]
i = next(j for j, l in enumerate(t) if l.startswith('| 13 | C1')); t.insert(i + 1, hist)
open(two, 'w').write('\n'.join(t))
sub(two, r'^- A single-setting completion \(G3.*$', f'- A single-setting completion (G3, 2.2e8 iterations) is {"complete" if FULL else "partly done"}: {len(chunks)} of {n_chunks} chunks, {len(covered):,} machines, {len(new)} new halts.')
rp = P('reports', 'report_audit_macro_coverage.md')
t = open(rp).read().split('\n## G3 progress')[0].rstrip('\n')
t = re.sub(r'It is \*\*in progress[^*]*\*\*\.', 'It is **in progress**; progress is below.', t)
open(rp, 'w').write(t + f'\n\n## G3 progress\n{len(chunks)} of {n_chunks} chunks complete (chunks {chunks}): {len(covered):,} machines, **{len(new)} new halts**, all reproduced in a second configuration (mostly k=6 off=2) '
                    f'(`verification/G3_halts_macro_k6o2.tsv.gz`). Resume: `tools/run_scripts/run_G3_chunk.sh NN`, then `build_G3.py`.\n')
print(chunks, len(covered), len(new), 'decided', len(dec), 'remaining', len(rem))

#!/usr/bin/env python3
"""Fold the finished R2_rulep2 sweep into holdout389503/ (adapted from build_R1.py).
usage: build_R2.py RUN_DIR LIST_FILE SECTION_DIR
RUN_DIR is the directory of run_R2.sh (chunks/, halts.tsv). A decision counts only if verify_rulep.py passed its
certificate (chunk check files). Halting step counts come from steps_rulep.py (RUN_DIR/halts.tsv). Safe to re-run."""
import sys, glob, gzip, json, collections
RUN, LIST, OUT = sys.argv[1:4]; NAME = 'R2_rulep2'; ROLE = 'FULL SWEEP (recursive inductive rule prover, re-engineered + wider budget)'
M = [l.rstrip('\n') for l in open(LIST)]; N = len(M)

res = {}
for p in sorted(glob.glob(f'{RUN}/chunks/???.?.tsv')):
    for l in open(p):
        if l.rstrip('\n').endswith('$'):
            x = l.rstrip('\n').split('\t'); res[int(x[0])] = x
want = set()
for p in glob.glob(f'{RUN}/chunks/???.ids'): want |= set(map(int, open(p).read().split()))
assert set(res) == want, f'sweep incomplete: {len(res)}/{len(want)}'
check = {}
for p in glob.glob(f'{RUN}/chunks/???.check.tsv'):
    for l in open(p):
        x = l.rstrip('\n').split('\t'); check[int(x[0])] = x[2]
certs = {}
for p in sorted(glob.glob(f'{RUN}/chunks/???.cert.jsonl')):
    for l in open(p):
        c = json.loads(l); certs[c['id']] = (c, l)
claimed = {i: x for i, x in res.items() if x[1] != 'U'}
assert set(claimed) == set(certs) and all(certs[i][0]['code'] == M[i] for i in certs)
bad = sorted(i for i in claimed if check.get(i) != 'OK')
dec = {i: x for i, x in claimed.items() if i not in set(bad)}
halts = {}
for l in open(f'{RUN}/halts.tsv'):
    x = l.rstrip('\n').split('\t'); halts[int(x[0])] = (x[1], x[2], x[3])
assert set(halts) == {i for i, x in dec.items() if x[1] == 'H'}
assert all(int(h[0]) > 2200000512 for h in halts.values()), 'halt below the direct-simulation floor'

d = f'{OUT}/sweeps/{NAME}'; import os; os.makedirs(d, exist_ok=True)
with open(f'{d}/decided.tsv', 'w') as f:
    f.write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n')
    for i in sorted(dec):
        h = halts.get(i, ('', '', ''))
        f.write('\t'.join([str(i), dec[i][1], *h, M[i]]) + '\n')
with gzip.open(f'{d}/certificates.jsonl.gz', 'wt') as f:
    for i in sorted(dec): f.write(certs[i][1])
with gzip.open(f'{d}/ids_covered.txt.gz', 'wt') as f: f.write('\n'.join(map(str, sorted(res))) + '\n')
with gzip.open(f'{OUT}/verification/R2_certificates_check.tsv.gz', 'wt') as f:
    f.write('id\tresult\n')
    for i in sorted(claimed): f.write(f'{i}\t{check.get(i)}\n')

kv = lambda x: dict(t.split('=', 1) for t in x[4].split() if '=' in t)
reasons = collections.Counter()
for x in res.values():
    if x[1] == 'U': reasons.update(kv(x)['reason'].split('/'))
cpu = sum(float(x[3]) for x in res.values()) / 3.6e6
nh = len(halts); nn = len(dec) - nh
setting = open(f'{RUN}/frozen/setting.txt').read().strip()
summary = {'name': NAME, 'role': ROLE, 'kind': 'full', 'setting': setting,
           'covered': len(res), 'halts': nh, 'nonhalts': nn, 'undecided': len(res) - len(dec),
           'core_hours': round(cpu, 2), 'wall_hours': round((max(int(open(p).read()) for p in glob.glob(f'{RUN}/chunks/*.done')) - int(open(f'{RUN}/start.time').read())) / 3600, 2),
           'workers': 2, 'verified_independently': len(dec), 'unverified_ids': bad,
           'decided_by_method': dict(collections.Counter(kv(dec[i])['reason'] + ' k' + kv(dec[i])['k'] for i in dec).most_common()),
           'undecided_reasons_per_block_size_run': dict(reasons.most_common())}
json.dump(summary, open(f'{d}/summary.json', 'w'), indent=1)

rows = [l.rstrip('\n').split('\t') for l in open(f'{OUT}/lists/decided_cumulative.tsv')]
hdr, rows = rows[0], [r for r in rows[1:] if r[6] != NAME]
have = {int(r[0]) for r in rows}; assert not (have & set(dec))
new = []
for i in sorted(dec):
    h = halts.get(i, ('', '', ''))
    note = 'rulep2 certificate re-checked (verify_rulep.py, exact)' + ('; steps by steps_rulep.py' if h[0] else '')
    new.append([str(i), dec[i][1], M[i], *h, NAME, note])
allrows = sorted(rows + new, key=lambda r: int(r[0]))
for path, body in ((f'{OUT}/lists/decided_cumulative.tsv', allrows), (f'{OUT}/lists/decided_by_sweep/{NAME}.tsv', new)):
    with open(path, 'w') as f: f.write('\t'.join(hdr) + '\n'); f.write('\n'.join('\t'.join(r) for r in body) + '\n')
gone = {int(r[0]) for r in allrows}
with gzip.open(f'{OUT}/lists/current_holdout_list.txt.gz', 'wt') as f: f.write('\n'.join(M[i] for i in range(N) if i not in gone) + '\n')
with gzip.open(f'{OUT}/lists/current_holdout_ids.txt.gz', 'wt') as f: f.write('\n'.join(str(i) for i in range(N) if i not in gone) + '\n')
st = json.load(open(f'{OUT}/STATUS.json'))
st.update({'decided': len(allrows), 'halts': sum(r[1] == 'H' for r in allrows), 'nonhalts': sum(r[1] == 'N' for r in allrows),
           'remaining': N - len(allrows), 'by_sweep': dict(collections.Counter(r[6] for r in allrows))})
json.dump(st, open(f'{OUT}/STATUS.json', 'w'), indent=1)
tf = f'{OUT}/sweeps/TABLE.md'; lines = [l for l in open(tf).read().split('\n') if l and f'`{NAME}`' not in l]
lines.append(f'| `{NAME}` | {ROLE} | `rulep2 {setting}` | {len(res):,} | {nh} | {nn:,} | {len(res)-len(dec):,} | {cpu:.1f} | same local-rule + orthant-closure method as R1, flat shape table (~2.35x faster), block sizes 1-12, 7.5x budget; every certificate re-checked by verify_rulep.py |')
open(tf, 'w').write('\n'.join(lines) + '\n')
print(json.dumps(st, indent=1)); print(json.dumps(summary, indent=1))

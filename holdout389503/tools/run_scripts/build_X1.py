#!/usr/bin/env python3
"""Fold the finished X1_rulex sweep into holdout389503/ (adapted from build_R2.py).
usage: build_X1.py RUN_DIR LIST_FILE SECTION_DIR HALTS_TSV
RUN_DIR holds chunkNN.{ids,res,cert,verify}. A decision counts only if verify_rulex.py passed its certificate.
HALTS_TSV = output of steps_rulex.py over the H certificates. Safe to re-run."""
import sys, glob, gzip, json, collections, os
sys.set_int_max_str_digits(0)
RUN, LIST, OUT, HS = sys.argv[1:5]
NAME = 'X1_rulex'; ROLE = 'FULL SWEEP (inductive prover with big/formula exponents and group-block rules)'
M = [l.rstrip('\n') for l in open(LIST)]; N = len(M)
res, check, certs, want = {}, {}, {}, set()
for p in sorted(glob.glob(f'{RUN}/chunk??.ids')):
    b = p[:-4]; want |= set(map(int, open(p).read().split()))
    for l in open(b + '.res'):
        if l.rstrip('\n').endswith('$'):
            x = l.rstrip('\n').split('\t'); res[int(x[0])] = x
    for l in open(b + '.verify'):
        x = l.rstrip('\n').split('\t'); i = int(x[0])
        if check.get(i) != 'OK': check[i] = x[2]
    for l in open(b + '.cert'):
        c = json.loads(l); certs[c['id']] = (c, l)
assert set(res) == want, f'sweep incomplete: {len(res)}/{len(want)}'
claimed = {i: x for i, x in res.items() if x[1] != 'U'}
assert set(claimed) == set(certs) and all(certs[i][0]['code'] == M[i] and certs[i][0]['status'] == claimed[i][1] for i in certs)
bad = sorted(i for i in claimed if check.get(i) != 'OK')
dec = {i: x for i, x in claimed.items() if i not in set(bad)}
halts = {}
for l in open(HS):
    i, s = l.rstrip('\n').split('\t'); i = int(i)
    if i not in dec: continue
    assert not s.startswith('ERR'), (i, s)
    c = certs[i][0]
    # undefined cell and nonzero count are not computed for certificate replays
    halts[i] = (s, '', '')
    if s != 'formula': assert int(s) > 2200000512, ('halt below the direct-simulation floor', i)
assert set(halts) == {i for i, x in dec.items() if x[1] == 'H'}
rows = [l.rstrip('\n').split('\t') for l in open(f'{OUT}/lists/decided_cumulative.tsv')]
hdr, rows = rows[0], [r for r in rows[1:] if r[6] != NAME]
have = {int(r[0]) for r in rows}; assert not (have & set(dec))
assert want >= set(range(N)) - have, 'sweep did not cover every open machine'
d = f'{OUT}/sweeps/{NAME}'; os.makedirs(d, exist_ok=True)
with open(f'{d}/decided.tsv', 'w') as f:
    f.write('id\tstatus\tsteps_before_undefined_cell\tmachine\n')
    for i in sorted(dec): f.write('\t'.join([str(i), dec[i][1], halts.get(i, ('',))[0], M[i]]) + '\n')
with gzip.open(f'{d}/certificates.jsonl.gz', 'wt') as f:
    for i in sorted(dec): f.write(certs[i][1])
if bad:
    with gzip.open(f'{d}/unverified_certificates.jsonl.gz', 'wt') as f:
        for i in bad: f.write(certs[i][1])
with gzip.open(f'{d}/ids_covered.txt.gz', 'wt') as f: f.write('\n'.join(map(str, sorted(res))) + '\n')
with gzip.open(f'{d}/results_compact.tsv.gz', 'wt') as f:
    for i in sorted(res): f.write('\t'.join(res[i][:5]) + '\n')
with gzip.open(f'{OUT}/verification/X1_certificates_check.tsv.gz', 'wt') as f:
    f.write('id\tresult\n')
    for i in sorted(claimed): f.write(f'{i}\t{check.get(i)}\n')
kv = lambda x: dict(t.split('=', 1) for t in x[4].split() if '=' in t)
reasons = collections.Counter()
for x in res.values():
    if x[1] == 'U': reasons.update(kv(x)['reason'].split('/'))
cpu = sum(float(x[3]) for x in res.values()) / 3.6e6
nh = len(halts); nn = len(dec) - nh
setting = '--ks=2,4,1,3 --ops=30000 --work=1500000 --blocks=200 --maxshapes=30000 --tms=8000 --nest=3'
big = lambda c: any(int(b[5]) > 1 for r in c['rules'] for s in 'LR' for b in r[s])
summary = {'name': NAME, 'role': ROLE, 'kind': 'full', 'setting': setting, 'covered': len(res), 'halts': nh, 'nonhalts': nn,
    'undecided': len(res) - len(dec), 'core_hours': round(cpu, 2), 'workers': 2, 'verified_independently': len(dec), 'unverified_ids': bad,
    'decided_by_method': dict(collections.Counter(certs[i][0]['reason'] + ' k' + str(certs[i][0]['k']) for i in dec).most_common()),
    'decided_using_group_blocks': sum(bool(certs[i][0]['groups']) for i in dec),
    'decided_using_geometric_rules': sum(big(certs[i][0]) for i in dec),
    'halts_with_formula_step_count': sum(h[0] == 'formula' for h in halts.values()),
    'undecided_reasons_per_block_size_run': dict(reasons.most_common())}
json.dump(summary, open(f'{d}/summary.json', 'w'), indent=1)
new = []
for i in sorted(dec):
    h = halts.get(i, ('', '', ''))
    note = 'rulex certificate re-checked (verify_rulex.py, exact)' + ('; steps by steps_rulex.py' if h[0] else '')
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
if NAME not in st['pipeline_order']: st['pipeline_order'].append(NAME)
st['session15_note'] = 'X1_rulex: inductive prover with exact big/formula exponents over all open machines; see reports/report_session15_rulex.md'
json.dump(st, open(f'{OUT}/STATUS.json', 'w'), indent=1)
tf = f'{OUT}/sweeps/TABLE.md'; lines = open(tf).read().rstrip('\n').split('\n')
lines = [l for l in lines if f'| `{NAME}`' not in l]
k = max(j for j, l in enumerate(lines) if l.startswith('| `M1_fmc_tcyc`'))
lines.insert(k + 1, f'| `{NAME}` | {ROLE} | `rulex {setting}` | {len(res):,} | {nh} | {nn:,} | {len(res)-len(dec):,} | {cpu:.1f} | exact GMP / formula-form exponents, repeated-group blocks (nested), residue-class and geometric rules; every certificate re-checked by verify_rulex.py; report_session15_rulex.md |')
open(tf, 'w').write('\n'.join(lines) + '\n')
print(json.dumps(summary, indent=1)); print(st['decided'], st['halts'], st['nonhalts'], st['remaining'])

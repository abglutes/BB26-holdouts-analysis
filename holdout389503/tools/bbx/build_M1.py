#!/usr/bin/env python3
"""Fold the finished sweep M1_fmc_tcyc into the repo.
usage: build_M1.py CHECKPOINT_DIR REPO_HOLDOUT_DIR
Refuses to run unless every id of order.ids has a result, every N certificate is OK in the independent checker,
and no new decision overlaps an earlier one.  Halts whose second run failed are left out and listed."""
import sys, os, gzip, io, json, glob, shutil, collections
ck, repo = sys.argv[1:3]
NAME = 'M1_fmc_tcyc'
def gzr(p): return gzip.open(p, 'rt').read().splitlines()
def gzw(p, text):
    o = io.BytesIO()
    with gzip.GzipFile(fileobj=o, mode='wb', mtime=0) as g: g.write(text.encode())
    open(p, 'wb').write(o.getvalue())
M = gzr(f'{repo}/lists/holdout_389503.txt.gz')
order = [int(x) for x in gzr(f'{ck}/order.ids.gz')]
res, okN, okH = {}, set(), {}
for f in sorted(glob.glob(f'{ck}/chunk[0-9][0-9][0-9].tsv.gz')):
    for l in gzr(f):
        x = l.split('\t')
        if x[-1] == '$': res[int(x[0])] = x
    for l in gzr(f[:-7] + '.verify.tsv.gz'):
        x = l.split('\t')
        if x[1] == 'OK': okN.add(int(x[0]))
        elif x[1] == 'H' and x[4] != 'UNVERIFIED': okH[int(x[0])] = (x[2], x[3], x[4])
        elif x[1] == 'FAIL': sys.exit(f'failed certificate: {l}')
assert set(res) == set(order), f'incomplete: {len(res)} of {len(order)}'
kv = lambda s: dict(t.split('=', 1) for t in s.split() if '=' in t)
new, unverified, multi = [], [], []
for i in sorted(res):
    x = res[i]
    if x[1] == 'N':
        assert i in okN, ('unchecked certificate', i)
        new.append([str(i), 'N', M[i], '', '', '', NAME, 'translated-cycle certificate re-checked (verify_tcyc.cpp)'])
    elif x[1] == 'H':
        k = kv(x[4])
        if okH.get(i, ('', ''))[:2] != (x[2], k['u']):
            unverified.append(i); continue
        new.append([str(i), 'H', M[i], x[2], k['u'], k['nu'], NAME, f'{okH[i][2]}: same steps and cell'])
        if int(k['nu']) >= 2: multi.append([str(i), M[i], x[2], k['u'], k['nu'], NAME])
cum = f'{repo}/lists/decided_cumulative.tsv'
old = open(cum).read().splitlines()
have = {int(l.split('\t')[0]) for l in old[1:]}
assert not have & {int(r[0]) for r in new}, 'overlap with earlier decisions'
assert set(order) == set(range(len(M))) - have, 'sweep input is not the open set'
open(cum, 'a').write(''.join('\t'.join(r) + '\n' for r in new))
open(f'{repo}/lists/decided_by_sweep/{NAME}.tsv', 'w').write(old[0] + '\n' + ''.join('\t'.join(r) + '\n' for r in new))
if multi:
    open(f'{repo}/lists/multi_undefined_halts_NOT_enumerated.tsv', 'a').write(''.join('\t'.join(r) + '\n' for r in multi))
done = have | {int(r[0]) for r in new}
rem = [i for i in range(len(M)) if i not in done]
gzw(f'{repo}/lists/current_holdout_ids.txt.gz', ''.join(f'{i}\n' for i in rem))
gzw(f'{repo}/lists/current_holdout_list.txt.gz', ''.join(M[i] + '\n' for i in rem))
out = f'{repo}/sweeps/{NAME}'; os.makedirs(out, exist_ok=True)
shutil.copy(f'{ck}/SETTING.txt', out + '/SETTING.txt')
shutil.copy(f'{ck}/order.ids.gz', out + '/order.ids.gz')
open(out + '/decided.tsv', 'w').write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n' +
    ''.join('\t'.join([r[0], r[1], r[3], r[4], r[5], r[2]]) + '\n' for r in new))
gzw(out + '/ids_covered.txt.gz', ''.join(f'{i}\n' for i in sorted(res)))
gzw(out + '/results_compact.tsv.gz', 'id\tstatus\tsteps\tmacro_moves\tinfo\n' + ''.join('\t'.join(res[i][:5]) + '\n' for i in sorted(res)))
gzw(out + '/certificates.tsv.gz', 'id\tstatus\tsteps\tmacro_moves\tinfo\t$\n' + ''.join('\t'.join(res[i]) + '\n' for i in sorted(res) if res[i][1] == 'N'))
os.makedirs(f'{repo}/verification', exist_ok=True)
gzw(f'{repo}/verification/M1_certificates_check.tsv.gz', 'id\tresult\tdetail\n' + ''.join(f'{r[0]}\tOK\t{res[int(r[0])][4]}\n' for r in new if r[1] == 'N'))
gzw(f'{repo}/verification/M1_halts_reference_engine.tsv.gz', 'id\tstatus\tsteps\tcell\tconfiguration\n' +
    ''.join(f'{i}\tH\t{a}\t{b}\t{c}\n' for i, (a, b, c) in sorted(okH.items())))
H = sum(r[1] == 'H' for r in new); N = len(new) - H
types = collections.Counter(kv(res[int(r[0])][4])['type'] for r in new if r[1] == 'N')
reasons = collections.Counter(x[4].split()[0] for x in res.values() if x[1] == 'U')
hs = sorted(int(r[3]) for r in new if r[1] == 'H')
summary = dict(name=NAME, role='FULL SWEEP (block macro with generalised translated-cycler detection)', engine='fmc',
    args='--k=8 --off=0 --cap=3.5e8 --det=0.75 --win=4096', covered=len(res), halts=H, nonhalts=N, undecided=len(res) - len(new),
    nonhalts_by_type=dict(types), undecided_reasons=dict(reasons), halts_without_second_run=unverified,
    multi_undefined_halts=len(multi), halt_steps_min_median_max=[hs[0], hs[len(hs) // 2], hs[-1]] if hs else [])
json.dump(summary, open(out + '/summary.json', 'w'), indent=1)
st = json.load(open(f'{repo}/STATUS.json'))
st['decided'] += len(new); st['halts'] += H; st['nonhalts'] += N; st['remaining'] = len(rem)
st['multi_undefined_halts'] += len(multi); st['by_sweep'][NAME] = len(new); st['pipeline_order'].append(NAME)
st['session14_note'] = 'M1_fmc_tcyc: block macro with translated-cycler detection over all open machines; see reports/report_session14_fmc_tcyc.md'
json.dump(st, open(f'{repo}/STATUS.json', 'w'), indent=1)
print(json.dumps(summary, indent=1)); print('remaining', len(rem))

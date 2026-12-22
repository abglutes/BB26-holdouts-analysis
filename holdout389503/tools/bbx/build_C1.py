#!/usr/bin/env python3
"""Fold the finished cfar sweep C1_cfar into the repo.
usage: build_C1.py SWEEP_DIR REPO_HOLDOUT_DIR LIST_FILE
Reads SWEEP_DIR/res_p*.tsv (+ verification results SWEEP_DIR/verify.tsv written by verify_lfar.py), writes
  sweeps/C1_cfar/{certificates.tsv.gz,decided.tsv,ids_covered.txt.gz,results_compact.tsv.gz,summary.json,SETTING.txt}
  verification/C1_certificates_python_check.tsv.gz
  lists/decided_by_sweep/C1_cfar.tsv, lists/decided_cumulative.tsv (appended), lists/current_holdout_ids.txt.gz, lists/current_holdout_list.txt.gz
  STATUS.json
Refuses to run if any N certificate failed the independent check."""
import sys, os, gzip, json, glob, shutil, collections
sw, repo, listf = sys.argv[1:4]
M = [l.rstrip('\n') for l in open(listf) if l.strip()]
rows = {}
for f in sorted(glob.glob(f'{sw}/res_p*.tsv')):
    for line in open(f):
        if not line.endswith('$\n'): continue
        x = line.rstrip('\n').split('\t'); rows[int(x[0])] = x
order = [int(l) for l in open(f'{sw}/order.ids') if l.strip()]
assert set(rows) == set(order), f'incomplete: {len(rows)} of {len(order)}'
ver = {}
for l in open(f'{sw}/verify.tsv'):
    a = l.split('\t')
    if len(a) >= 3 and a[1] in ('OK', 'FAIL'): ver[int(a[0])] = (a[1], int(a[2]))
Nids = sorted(i for i, x in rows.items() if x[1] == 'N')
bad = [i for i in Nids if ver.get(i, ('MISSING', 0))[0] != 'OK']
if bad: sys.exit(f'{len(bad)} certificates not verified OK: {bad[:10]}')
out = f'{repo}/sweeps/C1_cfar'; os.makedirs(out, exist_ok=True)
shutil.copy(f'{sw}/SETTING.txt', out + '/SETTING.txt')
with gzip.open(out + '/certificates.tsv.gz', 'wt') as f:
    f.write('id\tstatus\tsample_steps\tcpu_ms\tinfo\t$\n')
    for i in Nids: f.write('\t'.join(rows[i]) + '\n')
with gzip.open(out + '/results_compact.tsv.gz', 'wt') as f:
    f.write('id\tstatus\tsample_steps\tcpu_ms\tinfo\n')
    for i in sorted(rows):
        x = rows[i]; f.write('\t'.join(x[:4]) + '\t' + (x[4] if x[1] == 'N' else 'reason=novariant') + '\n')
with gzip.open(out + '/ids_covered.txt.gz', 'wt') as f: f.write('\n'.join(map(str, sorted(rows))) + '\n')
with open(out + '/decided.tsv', 'w') as f:
    f.write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n')
    for i in Nids: f.write(f'{i}\tN\t\t\t\t{M[i]}\n')
os.makedirs(f'{repo}/verification', exist_ok=True)
with gzip.open(f'{repo}/verification/C1_certificates_python_check.tsv.gz', 'wt') as f:
    f.write('id\tresult\tdfa_states\n')
    for i in Nids: f.write(f'{i}\t{ver[i][0]}\t{ver[i][1]}\n')
with open(f'{repo}/lists/decided_by_sweep/C1_cfar.tsv', 'w') as f:
    f.write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n')
    for i in Nids: f.write(f'{i}\tN\t\t\t\t{M[i]}\n')
cum = f'{repo}/lists/decided_cumulative.tsv'
have = {int(l.split('\t')[0]) for l in open(cum) if l[0].isdigit()}
assert not (set(Nids) & have), 'a C1 machine was already decided'
with open(cum, 'a') as f:
    for i in Nids: f.write(f'{i}\tN\t{M[i]}\t\t\t\tC1_cfar\tFAR certificate re-checked (verify_lfar.py)\n')
decided = have | set(Nids)
rem = [i for i in range(len(M)) if i not in decided]
with gzip.open(f'{repo}/lists/current_holdout_ids.txt.gz', 'wt') as f: f.write('\n'.join(map(str, rem)) + '\n')
with gzip.open(f'{repo}/lists/current_holdout_list.txt.gz', 'wt') as f: f.write('\n'.join(M[i] for i in rem) + '\n')
# summary
cpu = sum(float(x[3]) for x in rows.values()) / 3.6e6
fam = collections.Counter(); sizes = []
for i in Nids:
    kv = dict(t.split('=', 1) for t in rows[i][4].split() if '=' in t)
    m = kv['mut']; fam['perm' if m.startswith('perm') else m] += 1; sizes.append(int(kv['n']))
sizes.sort()
summ = {'name': 'C1_cfar', 'role': 'FULL SWEEP (certificate variation FAR: transfer + tracker products of all known L1/L2/L3 certificates)', 'kind': 'full',
        'config': open(sw + '/SETTING.txt').read(), 'covered': len(rows), 'halts': 0, 'nonhalts': len(Nids), 'undecided': len(rows) - len(Nids),
        'core_hours': round(cpu, 1), 'verified_independently': len(Nids), 'unverified_ids': [],
        'decided_by_family': dict(fam), 'dfa_states_min_median_p90_max': [sizes[0], sizes[len(sizes) // 2], sizes[int(len(sizes) * .9)], sizes[-1]]}
json.dump(summ, open(out + '/summary.json', 'w'), indent=1)
st = json.load(open(f'{repo}/STATUS.json'))
st['decided'] += len(Nids); st['nonhalts'] += len(Nids); st['remaining'] = len(rem); st['by_sweep']['C1_cfar'] = len(Nids)
st['session13_note'] = 'C1_cfar: certificate-variation FAR sweep over all remaining machines; see reports/report_session13_cfar.md'
json.dump(st, open(f'{repo}/STATUS.json', 'w'), indent=1)
print('C1 decided', len(Nids), 'remaining', len(rem), 'core_h', round(cpu, 1), dict(fam))

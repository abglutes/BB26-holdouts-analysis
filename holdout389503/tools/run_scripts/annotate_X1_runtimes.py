#!/usr/bin/env python3
"""Write X1_rulex halting runtimes in decimal tetration notation (run after build_X1.py; safe to re-run).
usage: annotate_X1_runtimes.py SECTION_DIR HEIGHTS.tsv     HEIGHTS = output of tools/rulex/steps_tetr.py
Writes sweeps/X1_rulex/halting_runtimes.tsv and replaces 'formula' in the step-count column of the lists by '~10^^h'."""
import sys, gzip, json
sys.set_int_max_str_digits(0)
OUT, HT = sys.argv[1:3]
d = f'{OUT}/sweeps/X1_rulex'
H = {int(l.split('\t')[0]): float(l.split('\t')[1]) for l in open(HT)}
fmt = lambda i: f'10^^{H[i]:.5f}'
rows = [l.rstrip('\n').split('\t') for l in open(f'{d}/decided.tsv')]
halts = [r for r in rows[1:] if r[1] == 'H']
assert {int(r[0]) for r in halts} == set(H)
with open(f'{d}/halting_runtimes.tsv', 'w') as f:
    f.write('id\truntime_tetration\texact_steps_digits\tleading_digits\tmachine\n')
    for r in sorted(halts, key=lambda r: -H[int(r[0])]):
        s = r[2]
        exact = s.isdigit()
        f.write('\t'.join([r[0], fmt(int(r[0])), str(len(s)) if exact else '', s[:12] if exact else '', r[3]]) + '\n')
for path, col, idc in ((f'{d}/decided.tsv', 2, 0), (f'{OUT}/lists/decided_by_sweep/X1_rulex.tsv', 3, 0),
                       (f'{OUT}/lists/decided_cumulative.tsv', 3, 0)):
    L = open(path).read().split('\n')
    for n, l in enumerate(L):
        r = l.split('\t')
        if len(r) > col and (r[col] == 'formula' or r[col].startswith('~10^^')) and int(r[idc]) in H:
            r[col] = '~' + fmt(int(r[idc])); L[n] = '\t'.join(r)
    open(path, 'w').write('\n'.join(L))
p = f'{d}/summary.json'; s = json.load(open(p))
big = sorted(H, key=H.get, reverse=True)
s['halting_runtimes'] = {'notation': '10^^h with linear extension to real h; see halting_runtimes.tsv', 'largest': {str(i): fmt(i) for i in big[:3]}, 'smallest': {str(big[-1]): fmt(big[-1])}}
json.dump(s, open(p, 'w'), indent=1)

#!/usr/bin/env python3
"""Build the holdout389503/ section of the repo from the raw sweep results.
usage: build_section.py RUNS_DIR LIST_FILE OUT_DIR
Reads RUNS_DIR/sweeps/*/p*.tsv (result lines end with '$'), RUNS_DIR/decided_all_final.tsv
(the 3,877 machines decided before the G sweeps, with first-decider attribution).
"""
import sys, os, glob, gzip, json, collections, shutil

RUNS, LIST, OUT = sys.argv[1:4]
M = [l.rstrip('\n') for l in open(LIST)]
N = len(M)

# ---- sweep catalogue -------------------------------------------------------
# kind: full = intended to cover the whole undecided list (alone or with its completion part)
CAT = [
 # name, role, kind, note
 ('S0_direct', 'prefilter', 'full', 'direct sim 1e6 steps; decides nothing; records tape extent per machine (feature used to prioritise)'),
 ('S1_macro3', 'early sweep', 'partial-stopped', 'k=3 random order; stopped at 5,431 machines (superseded by banded S2/S4)'),
 ('S2_bandA_k4', 'targeted band', 'band-complete', 'extent 1000-1130 (band A), complete on its band'),
 ('S3_bandC_k4', 'targeted band', 'partial-stopped', 'extent 120-180; stopped at 867 of 9,228 (inefficient); remainder run as S3b'),
 ('S3b_bandC_k4', 'completion', 'band-complete', 'remainder of band C'),
 ('S4_ext1131_k4', 'targeted band', 'band-complete', 'extent >= 1131, complete on its band'),
 ('S5_deepA_k6', 'targeted band', 'band-complete', 'k=6 2e8 it 600 ms on 12,000 random band-A leftovers'),
 ('F1_k3_400', 'FULL SWEEP', 'full', 'k=3, 400 ms, whole list'),
 ('F2_k4_300', 'FULL SWEEP (part 1)', 'full', 'k=4, 300 ms, 351,436 machines'),
 ('F2b_k4_300', 'FULL SWEEP (part 2)', 'full', 'same parameters on the 35,566 undecided machines not in part 1'),
 ('F5_k6_600', 'FULL SWEEP', 'full', 'k=6, 600 ms, whole list'),
 ('G1_k6_2500', 'FULL SWEEP (part 1)', 'full', 'k=6 off=0, 2.5 s, 100,567 undecided machines with extent >= 1000'),
 ('G2_k6_1000', 'FULL SWEEP (part 2)', 'full', 'k=6 off=0, 1 s, the 285,059 undecided machines with extent < 1000'),
]
VER = ['V2_verify_k3o1','V3_verify_k6o1','V4_verify_k4o2','V5_verify_k5','V6_k6o3','V8_k2o0','V9_k4o0',
       'V_G1_k6o2','V_G1_k3o0','V_G2_k6o2','V2_k6off4','V2_k6off0','V2_k4off0','V3_k6off3','V3_k6off1','V3_k5off0','V1_k2off0','V1_k4off0','V1_k6off0','V1_k6off4']

def load(name):
    r = {}
    for p in sorted(glob.glob(f'{RUNS}/sweeps/{name}/p*.tsv')):
        for l in open(p):
            if l.rstrip('\n').endswith('$'):
                x = l.rstrip('\n').split('\t')
                r[int(x[0])] = x
    return r

def info(x):
    return dict(t.split('=', 1) for t in x[4].split() if '=' in t)

budget = json.load(open(f'{RUNS}/budget.json')) if os.path.exists(f'{RUNS}/budget.json') else {}
os.makedirs(f'{OUT}/sweeps', exist_ok=True)
os.makedirs(f'{OUT}/lists', exist_ok=True)

HDR = 'id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n'
rows_by_sweep = {}
summ = []
multi = {}  # id -> row
for name, role, kind, note in CAT:
    r = load(name)
    if not r:
        summ.append((name, role, kind, note, 0, 0, 0, 0, None, None)); continue
    cfg = {}
    cp = f'{RUNS}/sweeps/{name}/config.json'
    if os.path.exists(cp): cfg = json.load(open(cp))
    dec = {i: x for i, x in r.items() if x[1] in 'HN'}
    rows_by_sweep[name] = dec
    d = f'{OUT}/sweeps/{name}'; os.makedirs(d, exist_ok=True)
    with open(f'{d}/decided.tsv', 'w') as f:
        f.write(HDR)
        for i in sorted(dec):
            x = dec[i]; inf = info(x)
            f.write('\t'.join([str(i), x[1], x[2] if x[1] == 'H' else '', inf.get('u', ''), inf.get('nu', ''), M[i]]) + '\n')
            if x[1] == 'H' and int(inf.get('nu', '1')) >= 2:
                multi.setdefault(i, [i, M[i], x[2], inf.get('u', ''), inf.get('nu', ''), name])
    # list of all ids covered (for coverage claims)
    with gzip.open(f'{d}/ids_covered.txt.gz', 'wt') as f:
        f.write('\n'.join(map(str, sorted(r))) + '\n')
    nh = sum(1 for x in dec.values() if x[1] == 'H'); nn = len(dec) - nh
    cpu = sum(float(x[3]) for x in r.values()) / 1000 / 3600
    json.dump({'name': name, 'role': role, 'kind': kind, 'note': note, 'config': cfg, 'covered': len(r),
               'halts': nh, 'nonhalts': nn, 'undecided': len(r) - len(dec), 'core_hours': round(cpu, 2)},
              open(f'{d}/summary.json', 'w'), indent=1)
    summ.append((name, role, kind, note, len(r), nh, nn, len(r) - len(dec), cfg.get('args'), cpu))

# verification sweeps: copy configs + agreement vs. original
os.makedirs(f'{OUT}/verification', exist_ok=True)
for name in VER:
    r = load(name)
    if not r: continue
    cp = f'{RUNS}/sweeps/{name}/config.json'
    shutil.copy(cp, f'{OUT}/verification/{name}.config.json') if os.path.exists(cp) else None
    with open(f'{OUT}/verification/{name}.results.tsv', 'w') as f:
        f.write('id\tstatus\tsteps\tinfo\n')
        for i in sorted(r): f.write(f'{i}\t{r[i][1]}\t{r[i][2]}\t{r[i][4]}\n')

# ---- cumulative decided with first-decider attribution ---------------------
prev = [l.rstrip('\n').split('\t') for l in open(f'{RUNS}/decided_all_final.tsv')][1:]
allrows = {int(p[0]): p for p in prev}
for i, p in [(int(p[0]), p) for p in prev]:
    if p[5] and p[5].isdigit() and int(p[5]) >= 2 and p[1] == 'H':
        multi.setdefault(i, [i, p[2], p[3], p[4], p[5], p[6]])
for name in ['G1_k6_2500', 'F2b_k4_300', 'S3b_bandC_k4', 'G2_k6_1000']:
    for i, x in rows_by_sweep.get(name, {}).items():
        if i in allrows: continue
        inf = info(x)
        allrows[i] = [str(i), x[1], M[i], x[2] if x[1] == 'H' else '', inf.get('u', ''), inf.get('nu', ''), name, 'macro k=6 off=2 (V_G1_k6o2 / V_G2_k6o2); exceptions 356111 (k=6 off=4), 25603 (k=6 off=3)' if name.startswith(('G1','G2')) else 'none (F2b/S3b)']
AH = 'id\tstatus\tmachine\tsteps_before_undefined_cell\tundefined_cell\tnu\tdecided_by\tindependent_verification\n'
with open(f'{OUT}/lists/decided_cumulative.tsv', 'w') as f:
    f.write(AH)
    for i in sorted(allrows): f.write('\t'.join(allrows[i]) + '\n')
by = collections.defaultdict(list)
for i in sorted(allrows): by[allrows[i][6]].append(allrows[i])
os.makedirs(f'{OUT}/lists/decided_by_sweep', exist_ok=True)
for k, v in by.items():
    with open(f'{OUT}/lists/decided_by_sweep/{k}.tsv', 'w') as f:
        f.write(AH); f.write('\n'.join('\t'.join(x) for x in v) + '\n')

dec_ids = set(allrows)
with gzip.open(f'{OUT}/lists/holdout_389503.txt.gz', 'wt') as f: f.write('\n'.join(M) + '\n')
with gzip.open(f'{OUT}/lists/current_holdout_list.txt.gz', 'wt') as f:
    f.write('\n'.join(M[i] for i in range(N) if i not in dec_ids) + '\n')
with gzip.open(f'{OUT}/lists/current_holdout_ids.txt.gz', 'wt') as f:
    f.write('\n'.join(str(i) for i in range(N) if i not in dec_ids) + '\n')
with open(f'{OUT}/lists/multi_undefined_halts_NOT_enumerated.tsv', 'w') as f:
    f.write('id\tmachine\tsteps_before_undefined_cell\tundefined_cell_hit\tnu\tfound_by\n')
    for i in sorted(multi): f.write('\t'.join(map(str, multi[i])) + '\n')

# ---- tables for README -----------------------------------------------------
ntot = len(allrows); nh = sum(1 for r in allrows.values() if r[1] == 'H'); nn = ntot - nh
tab = ['| sweep | role | engine args | machines covered | halts | non-halts | undecided | core-h | notes |', '|---|---|---|---|---|---|---|---|---|']
for name, role, kind, note, cov, h, n, u, args, cpu in summ:
    tab.append(f'| `{name}` | {role} | `{args or "-"}` | {cov:,} | {h:,} | {n} | {u:,} | {cpu:.1f} | {note} |' if cov else
               f'| `{name}` | {role} | - | not yet run / no data | | | | | {note} |')
open(f'{OUT}/sweeps/TABLE.md', 'w').write('\n'.join(tab) + '\n')
json.dump({'total': N, 'decided': ntot, 'halts': nh, 'nonhalts': nn, 'remaining': N - ntot,
           'multi_undefined_halts': len(multi), 'by_sweep': {k: len(v) for k, v in by.items()}},
          open(f'{OUT}/STATUS.json', 'w'), indent=1)
print(json.dumps(json.load(open(f'{OUT}/STATUS.json')), indent=1))

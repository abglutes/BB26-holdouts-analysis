#!/usr/bin/env python3
"""Fold a finished sweep into the holdout389503/ section (session 5: D5_direct_2p2e9, d2 engine). Incremental version of build_section.py
(the raw results of sessions 1-3 are not stored, so the existing lists are the base).
usage: build_D5.py RUNS_DIR LIST_FILE SECTION_DIR SWEEP_NAME ROLE "NOTE" HALT_VERIF_GLOB N_VERIF_FILE
Reads RUNS_DIR/sweeps/SWEEP_NAME/p*.tsv and the verification sweeps RUNS_DIR/sweeps/<VERIF_NAME>/p*.tsv;
updates SECTION_DIR/{sweeps,lists,verification,STATUS.json}. Safe to re-run (idempotent for the same sweep).
"""
import sys, os, glob, gzip, json, math, collections, shutil
RUNS, LIST, OUT, NAME, ROLE, NOTE, HGLOB, NFILE = sys.argv[1:9]
M = [l.rstrip('\n') for l in open(LIST)]; N = len(M)

def load(name):
    r = {}
    for p in sorted(glob.glob(f'{RUNS}/sweeps/{name}/p*.tsv')):
        for l in open(p):
            if l.rstrip('\n').endswith('$'):
                x = l.rstrip('\n').split('\t')
                if 'reason=stop' in x[4]: continue
                r[int(x[0])] = x
    return r
info = lambda x: dict(t.split('=', 1) for t in x[4].split() if '=' in t)

res = load(NAME); cfg = json.load(open(f'{RUNS}/sweeps/{NAME}/config.json'))
assert len(res) == len(open(f'{RUNS}/sweeps/{NAME}/input.ids').read().split()), 'sweep incomplete'
dec = {i: x for i, x in res.items() if x[1] in 'HN'}
cpu = sum(float(x[3]) for x in res.values()) / 3.6e6

# --- verification (D5): halts re-run with the OLD independent engine `bbx direct` (exact step count + undefined cell);
#     translated cyclers / cyclers replayed with the plain C++ checker tools/bbx/verify_N_proofs_c.cpp -------------------------
conf = collections.defaultdict(list); contradictions = []
os.makedirs(f'{OUT}/verification', exist_ok=True)
vh = {}
for p in sorted(glob.glob(HGLOB)):
    for l in open(p):
        if l.rstrip('\n').endswith('$'):
            x = l.rstrip('\n').split('\t'); vh[int(x[0])] = x
with open(f'{OUT}/verification/D5_halts_bbx_direct.results.tsv', 'w') as f:
    f.write('id\tstatus\tsteps\tinfo\n')
    for i in sorted(vh): f.write(f'{i}\t{vh[i][1]}\t{vh[i][2]}\t{vh[i][4]}\n')
vn = {}
for l in open(NFILE):
    x = l.rstrip('\n').split('\t')
    if len(x) >= 2 and x[0].isdigit(): vn[int(x[0])] = x
with open(f'{OUT}/verification/D5_cyclers_replay_cpp.results.tsv', 'w') as f:
    f.write('id\tresult\tdetail\n')
    for i in sorted(vn): f.write('\t'.join(vn[i][:3]) + '\n')
for i, x in dec.items():
    if x[1] == 'H':
        y = vh.get(i)
        if y is None or y[1] == 'U': continue
        if y[1] != 'H' or y[2] != x[2] or info(y)['u'] != info(x)['u']: contradictions.append(('halt', i, x[2], y[2]))
        else: conf[i].append('bbx direct (old engine) exact match')
    else:
        y = vn.get(i)
        if y is None: continue
        if y[1] != 'OK': contradictions.append(('N', i, y))
        else: conf[i].append('C++ plain replay of proof (verify_N_proofs_c)')
print('contradictions:', contradictions)
assert not contradictions
NONE = 'none'

# --- sweep directory ---------------------------------------------------------------------------
HDR = 'id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n'
d = f'{OUT}/sweeps/{NAME}'; os.makedirs(d, exist_ok=True)
with open(f'{d}/decided.tsv', 'w') as f:
    f.write(HDR)
    for i in sorted(dec):
        x = dec[i]; inf = info(x)
        f.write('\t'.join([str(i), x[1], x[2] if x[1] == 'H' else '', inf.get('u', ''), inf.get('nu', ''), M[i]]) + '\n')
with gzip.open(f'{d}/ids_covered.txt.gz', 'wt') as f: f.write('\n'.join(map(str, sorted(res))) + '\n')
with gzip.open(f'{d}/results_compact.tsv.gz', 'wt') as f:   # reach (steps completed at timeout, lower bound) + stop reason for every machine
    f.write('id\tstatus\tsteps_or_reach\tcpu_ms\tinfo\n')
    for i in sorted(res):
        x = res[i]; inf = x[4] if x[1] != 'U' else ' '.join(t for t in x[4].split() if t.startswith(('reason=', 'ext=', 's=')))
        f.write('\t'.join([x[0], x[1], x[2], x[3], inf]) + '\n')
nh = sum(1 for x in dec.values() if x[1] == 'H'); nn = len(dec) - nh
und_reasons = collections.Counter(info(x).get('reason', '?') for x in res.values() if x[1] == 'U')
summary = {'name': NAME, 'role': ROLE, 'kind': 'full', 'note': NOTE, 'config': cfg, 'covered': len(res), 'halts': nh, 'nonhalts': nn,
           'undecided': len(res) - len(dec), 'core_hours': round(cpu, 2), 'undecided_reasons': dict(und_reasons),
           'verified_independently': sum(1 for i in dec if conf[i]), 'verified_by_2_or_more': sum(1 for i in dec if len(conf[i]) >= 2),
           'unverified_ids': sorted(i for i in dec if not conf[i])}
json.dump(summary, open(f'{d}/summary.json', 'w'), indent=1)
if os.path.isdir(f'{OUT}/checkpoints/{NAME}'): shutil.rmtree(f'{OUT}/checkpoints/{NAME}')   # sweep complete: checkpoint no longer needed
if os.path.isdir(f'{OUT}/checkpoints') and not os.listdir(f'{OUT}/checkpoints'): os.rmdir(f'{OUT}/checkpoints')

# --- lists ------------------------------------------------------------------------------------
AH = 'id\tstatus\tmachine\tsteps_before_undefined_cell\tundefined_cell\tnu\tdecided_by\tindependent_verification\n'
rows = [l.rstrip('\n').split('\t') for l in open(f'{OUT}/lists/decided_cumulative.tsv')][1:]
rows = [r for r in rows if r[6] != NAME]                        # idempotent
have = {int(r[0]) for r in rows}
new = []
for i in sorted(dec):
    assert i not in have, f'machine {i} already decided'
    x = dec[i]; inf = info(x)
    new.append([str(i), x[1], M[i], x[2] if x[1] == 'H' else '', inf.get('u', ''), inf.get('nu', ''), NAME, ('; '.join(conf[i]) if conf[i] else NONE)])
allrows = sorted(rows + new, key=lambda r: int(r[0]))
with open(f'{OUT}/lists/decided_cumulative.tsv', 'w') as f: f.write(AH); f.write('\n'.join('\t'.join(r) for r in allrows) + '\n')
with open(f'{OUT}/lists/decided_by_sweep/{NAME}.tsv', 'w') as f: f.write(AH); f.write('\n'.join('\t'.join(r) for r in new) + '\n')
dec_ids = {int(r[0]) for r in allrows}
with gzip.open(f'{OUT}/lists/current_holdout_list.txt.gz', 'wt') as f: f.write('\n'.join(M[i] for i in range(N) if i not in dec_ids) + '\n')
with gzip.open(f'{OUT}/lists/current_holdout_ids.txt.gz', 'wt') as f: f.write('\n'.join(str(i) for i in range(N) if i not in dec_ids) + '\n')
mf = f'{OUT}/lists/multi_undefined_halts_NOT_enumerated.tsv'
mrows = [l.rstrip('\n').split('\t') for l in open(mf)]
mrows = [r for r in mrows if r[-1] != NAME]
for i in sorted(dec):
    x = dec[i]; inf = info(x)
    if x[1] == 'H' and int(inf.get('nu', '1')) >= 2: mrows.append([str(i), M[i], x[2], inf.get('u', ''), inf.get('nu', ''), NAME])
body = sorted(mrows[1:], key=lambda r: int(r[0]))
with open(mf, 'w') as f: f.write('\t'.join(mrows[0]) + '\n'); f.write('\n'.join('\t'.join(r) for r in body) + '\n')

# --- STATUS, TABLE -----------------------------------------------------------------------------
st = json.load(open(f'{OUT}/STATUS.json'))
by = collections.Counter(r[6] for r in allrows)
st.update({'decided': len(allrows), 'halts': sum(1 for r in allrows if r[1] == 'H'), 'nonhalts': sum(1 for r in allrows if r[1] == 'N'),
           'remaining': N - len(allrows), 'multi_undefined_halts': len(body), 'by_sweep': dict(by)})
json.dump(st, open(f'{OUT}/STATUS.json', 'w'), indent=1)
tf = f'{OUT}/sweeps/TABLE.md'; lines = [l for l in open(tf).read().split('\n') if l and f'`{NAME}`' not in l]
lines.append(f'| `{NAME}` | {ROLE} | `{cfg["args"]}` | {len(res):,} | {nh:,} | {nn} | {len(res)-len(dec):,} | {cpu:.1f} | {NOTE} |')
open(tf, 'w').write('\n'.join(lines) + '\n')
print(json.dumps(st, indent=1)); print('verified:', summary['verified_independently'], 'of', len(dec), '| >=2:', summary['verified_by_2_or_more'], '| unverified:', len(summary['unverified_ids']))

#!/usr/bin/env python3
"""Fold the fixed-cap block-macro re-run (restate/) into the ledger and restate every sweep in pipeline order:
S0, F1, F2, F5, G, H1, D5, L1, P1, R1, R2, L2, L3, C1. Each machine is credited to the first stage that reaches it.

usage (from anywhere): build_restate.py REPO WORKDIR [--check]
Originals are read from git commit BASE (the state before the restatement), so the script can be re-run.
--check writes nothing: it rebuilds everything in memory and compares it with the files in REPO."""
import sys, os, re, io, gzip, glob, json, subprocess, collections
REPO, W = sys.argv[1:3]; CHECK = '--check' in sys.argv
R = os.path.join(REPO, 'holdout389503'); BASE = 'd6ac9f5'
def orig(p, binary=False):
    b = subprocess.run(['git', 'show', f'{BASE}:holdout389503/{p}'], cwd=REPO, capture_output=True, check=True).stdout
    if p.endswith('.gz'): b = gzip.decompress(b)
    return b.decode()
written = {}
def put(p, text):
    data = text.encode()
    if p.endswith('.gz'):
        o = io.BytesIO()
        with gzip.GzipFile(fileobj=o, mode='wb', mtime=0) as g: g.write(data)
        data = o.getvalue()
    written[p] = text
    if CHECK: return
    os.makedirs(os.path.dirname(os.path.join(R, p)), exist_ok=True)
    open(os.path.join(R, p), 'wb').write(data)
gzl = lambda p: gzip.open(p, 'rt').read().splitlines()

M = orig('lists/holdout_389503.txt.gz').split(); N = len(M)
dec_rows = [l.split('\t') for l in orig('lists/decided_cumulative.tsv').splitlines()]
HEAD, dec_rows = dec_rows[0], dec_rows[1:]
old = {int(r[0]): r for r in dec_rows}
flags = {int(x[0]): dict(zip((3, 4, 6), map(int, x[1:]))) for x in (l.split() for l in gzl(R + '/restate/static_flags.tsv.gz')[1:])}

# ---------------- results of the fixed-cap runs: (k, id) -> (status, steps, iterations, info) ----------------
CAPIT = {3: 20_000_000, 4: 30_000_000, 6: 220_000_000}
res = {}
def add(k, i, st, steps, it, info):
    prev = res.get((k, i))
    if prev and prev[0] in 'HN':
        assert st == 'U' or (st, steps) == prev[:2], (k, i, prev, st, steps)
        return
    if prev and st == 'U' and not prev[3].startswith('reason=runs'): return
    res[k, i] = (st, steps, int(it), info)
for f in glob.glob(R + '/sweeps/history/G3_k6_2p2e8/results_chunk*.tsv.gz') + glob.glob(R + '/sweeps/G3_k6_2p2e8/results_chunk*.tsv.gz'):
    for l in gzl(f):
        x = l.split('\t')
        if x[-1] == '$': add(6, int(x[0]), *x[1:5])
n_g3 = len(res); assert n_g3 == 187505, n_g3
for f in sorted(glob.glob(R + '/restate/[PQ]??.tsv.gz')):
    for l in gzl(f):
        x = l.split('\t'); add(int(x[0]), int(x[1]), *x[2:6])
# machines that stopped on the tape-run limit, re-run with a larger tape
if os.path.exists(W + '/runcap'):
    rows = []
    for k in (3, 4, 6):
        for l in open(f'{W}/runcap/k{k}.tsv'):
            x = l.rstrip('\n').split('\t')
            if x[-1] != '$': continue
            # bbx writes CPU ms in column 4; store the iteration count instead (mi= for decisions, cap+1 when the cap was reached)
            mi = re.search(r' mi=(\d+)', ' ' + x[4])
            assert x[1] in 'HN' or x[4].startswith('reason=iters'), x
            x[3] = mi.group(1) if mi else str(CAPIT[k] + 1)
            rows.append('\t'.join([str(k)] + x[:5]))
    rows.sort(key=lambda s: (int(s.split('\t')[0]), int(s.split('\t')[1])))
    if not CHECK: put('restate/runcap.tsv.gz', '\n'.join(rows) + '\n')
for l in gzl(R + '/restate/runcap.tsv.gz'):
    x = l.split('\t'); k, i = int(x[0]), int(x[1])
    assert res[k, i][0] == 'U' and res[k, i][3].startswith('reason=runs'), (k, i, res[k, i])
    res[k, i] = (x[2], x[3], int(x[4]), x[5])

# ---------------- first block-macro stage that reaches each machine ----------------
STAGES = [('F1_k3_2e7', 3, 20_000_000), ('F2_k4_3e7', 4, 30_000_000), ('F5_k6_5e7', 6, 50_000_000), ('G_k6_2p2e8', 6, 220_000_000)]
MACRO = [s[0] for s in STAGES]
LATER = ['H1_hl2_1300', 'D5_direct_2p2e9', 'L1_lfar', 'P1_sip', 'R1_rulep', 'R2_rulep2', 'L2_lfar_wide', 'L3_lfar_bigh', 'C1_cfar']
ORDER = MACRO + LATER
first = {}
for name, k, cap in STAGES:
    for (kk, i), (st, steps, it, info) in res.items():
        if kk == k and st in 'HN' and it <= cap and i not in first: first[i] = (name, k, st, steps, info)

# every earlier block-macro decision must be reached; every re-found decision must agree
for i, r in old.items():
    if r[6] not in LATER: assert i in first, ('old macro decision not reached', i, r[6])
    if i in first:
        name, k, st, steps, info = first[i]
        assert st == r[1], (i, st, r)
        if st == 'H': assert steps == r[3] and f' u={r[4]} ' in ' ' + info + ' ', (i, steps, info, r)

new = sorted(i for i in first if i not in old)
ver_new = {}
for f in glob.glob(R + '/restate/Q??.verify.tsv.gz'):
    for l in gzl(f):
        x = l.split('\t'); assert x[3] != 'UNVERIFIED', x; ver_new[int(x[0])] = x
for i in new: assert i in ver_new and ver_new[i][1] == first[i][2], ('new decision without second run', i)

stage_of = {i: (first[i][0] if i in first else old[i][6]) for i in set(old) | set(first)}

# halts whose only recorded second run used the very setting now credited: re-run at another grid offset
def engine(k): return f'macro k={k} off=0'
same = sorted(i for i, r in old.items() if i in first and r[1] == 'H' and r[7] == engine(first[i][1]))
RV = 'verification/restate_reverify.tsv'
if same and not os.path.exists(os.path.join(R, RV)):
    assert not CHECK
    open(W + '/rv.ids', 'w').write(''.join(f'{i}\n' for i in same))
    out = {}
    for off in (2, 3, 4):
        for k in sorted({first[i][1] for i in same}):
            need = [i for i in same if first[i][1] == k and i not in out]
            if not need: continue
            open(W + '/rv.ids', 'w').write(''.join(f'{i}\n' for i in need))
            if os.path.exists(W + '/rv.tsv'): os.remove(W + '/rv.tsv')
            subprocess.run(['/home/claude/bbx/bbx', 'macro', f'--k={k}', f'--off={off}', '--ms=3e9', '--tms=200000', f'--list={W}/list.txt',
                            f'--ids={W}/rv.ids', f'--out={W}/rv.tsv'], check=True, stderr=subprocess.DEVNULL)
            for l in open(W + '/rv.tsv'):
                x = l.rstrip('\n').split('\t'); i = int(x[0])
                if x[1] == 'H' and x[2] == old[i][3] and f'u={old[i][4]} ' in x[4]: out[i] = f'{i}\tmacro k={k} off={off}\t{x[1]}\t{x[2]}\tsame'
    out = [out.get(i, f'{i}\t-\t-\t-\tNOT REPRODUCED') for i in same]
    put(RV, '\n'.join(out) + '\n')
rv = {}
if same:
    for l in open(os.path.join(R, RV)).read().splitlines():
        x = l.split('\t'); rv[int(x[0])] = x
    assert all(rv[i][4] == 'same' for i in same), [i for i in same if rv[i][4] != 'same']

# ---------------- ledger ----------------
def nundef(i): return M[i].count('---')
rows = []
for r in dec_rows:
    r = list(r); i = int(r[0])
    if i in first:
        name, k, st = first[i][:3]
        was = r[6]; r[6] = name
        if st == 'H' and r[7].startswith('none ('):
            r[7] = f'{engine(k)}: same steps and cell (restatement run); first found by {was}'
        elif i in rv and rv[i][4] == 'same':
            r[7] = f'{rv[i][1]}: same steps and cell'
        elif was not in MACRO and was in LATER:
            r[7] = f'{engine(k)} reaches it; first found by {was}, confirmed then by: {r[7]}'
    rows.append(r)
for i in new:
    name, k, st, steps, info = first[i]
    u = re.search(r'u=(\S+)', info)
    rows.append([str(i), st, M[i], steps if st == 'H' else '', u.group(1) if st == 'H' else '', str(nundef(i)) if st == 'H' else '',
                 name, ver_new[i][3].split(' --ms')[0].replace('--', '') + (': same steps and cell' if st == 'H' else ': also proved')])
dec = {int(r[0]): r for r in rows}; assert len(dec) == len(rows)
assert all(dec[i][6] in ORDER for i in dec), collections.Counter(r[6] for r in rows)
rem = [i for i in map(int, orig('lists/current_holdout_ids.txt.gz').split()) if i not in dec]
assert set(rem) | set(dec) == set(range(N)) and not set(rem) & set(dec)
TSV = lambda head, rs: ''.join('\t'.join(x) + '\n' for x in [head] + rs)
put('lists/decided_cumulative.tsv', TSV(HEAD, rows))
for s in ORDER: put(f'lists/decided_by_sweep/{s}.tsv', TSV(HEAD, sorted((r for r in rows if r[6] == s), key=lambda r: int(r[0]))))
put('lists/current_holdout_ids.txt.gz', ''.join(f'{i}\n' for i in rem))
put('lists/current_holdout_list.txt.gz', ''.join(M[i] + '\n' for i in rem))

# ---------------- inputs of every restated sweep, and coverage ----------------
inputs, stats = {}, collections.OrderedDict()
open_ids = list(range(N))
for s in ORDER:
    inputs[s] = open_ids
    here = [dec[i] for i in open_ids if i in dec and dec[i][6] == s]
    H = sum(r[1] == 'H' for r in here)
    stats[s] = dict(input=len(open_ids), halts=H, nonhalts=len(here) - H, left=len(open_ids) - len(here))
    done = {int(r[0]) for r in here}; open_ids = [i for i in open_ids if i not in done]
assert open_ids == sorted(rem)

coverage = {}
for s, k, cap in STAGES:
    ran = unreachable = 0
    for i in inputs[s]:
        x = res.get((k, i))
        if x:
            ran += 1
            assert x[0] in 'HN' or x[3].startswith('reason=iters') and x[2] > cap, ('stopped short of the cap', s, i, x)
        else:
            assert i in dec and dec[i][1] == 'N' and flags[i][k] == 0, ('not run and not proven unreachable', s, i, dec.get(i))
            unreachable += 1
    coverage[s] = (ran, unreachable)

# ---------------- per-sweep folders ----------------
OLDNAMES = ['S1_macro3', 'S2_bandA_k4', 'S3_bandC_k4', 'S3b_bandC_k4', 'S4_ext1131_k4', 'S5_deepA_k6', 'F1_k3_400', 'F2_k4_300', 'F2b_k4_300',
            'F5_k6_600', 'G1_k6_2500', 'G2_k6_1000', 'G3_k6_2p2e8']
if not CHECK:
    os.makedirs(R + '/sweeps/history', exist_ok=True)
    for n in OLDNAMES:
        if os.path.isdir(f'{R}/sweeps/{n}'): subprocess.run(['git', 'mv', f'holdout389503/sweeps/{n}', f'holdout389503/sweeps/history/{n}'], cwd=REPO, check=True)
    for f in glob.glob(R + '/lists/decided_by_sweep/*.tsv'):
        if os.path.basename(f)[:-4] not in ORDER: os.remove(f)
DHEAD = ['id', 'status', 'steps_before_undefined_cell', 'undefined_cell', 'nu', 'machine']
def decided_tsv(s):
    return TSV(DHEAD, [[r[0], r[1], r[3], r[4], r[5], r[2]] for r in sorted((r for r in rows if r[6] == s), key=lambda r: int(r[0]))])
asrun_core = {n: json.loads(orig(f'sweeps/{n}/summary.json'))['core_hours'] for n in OLDNAMES + LATER + ['S0_direct'] if n != 'S0_direct'}
CORE = {'F1_k3_2e7': ['S1_macro3', 'F1_k3_400'], 'F2_k4_3e7': ['S2_bandA_k4', 'S3_bandC_k4', 'S3b_bandC_k4', 'S4_ext1131_k4', 'F2_k4_300', 'F2b_k4_300'],
        'F5_k6_5e7': ['S5_deepA_k6', 'F5_k6_600'], 'G_k6_2p2e8': ['G1_k6_2500', 'G2_k6_1000', 'G3_k6_2p2e8']}
NOTE = {'F1_k3_2e7': 'k=3, 2e7 macro iterations; absorbs S1 and F1', 'F2_k4_3e7': 'k=4, 3e7 macro iterations; absorbs S2, S3, S3b, S4, F2, F2b',
        'F5_k6_5e7': 'k=6, 5e7 macro iterations; absorbs S5 and F5', 'G_k6_2p2e8': 'k=6, 2.2e8 macro iterations; replaces G1, G2 and G3'}
for s, k, cap in STAGES:
    st = stats[s]; ran, un = coverage[s]
    put(f'sweeps/{s}/summary.json', json.dumps(dict(name=s, role='block-macro stage (restated)', engine='macro', args=f'--k={k} --off=0 --ms={cap}',
        note=NOTE[s], covered=st['input'], run=ran, proven_unreachable_nonhalters=un, halts=st['halts'], nonhalts=st['nonhalts'], undecided=st['left'],
        core_hours_original_sweeps=round(sum(asrun_core[n] for n in CORE[s]), 1), original_sweeps=CORE[s]), indent=1) + '\n')
    put(f'sweeps/{s}/decided.tsv', decided_tsv(s))
    put(f'sweeps/{s}/ids_covered.txt.gz', ''.join(f'{i}\n' for i in inputs[s]))
for s in LATER:
    st = stats[s]; J = json.loads(orig(f'sweeps/{s}/summary.json'))
    cov = set(map(int, orig(f'sweeps/{s}/ids_covered.txt.gz').split()))
    miss = set(inputs[s]) - cov
    assert not miss, (s, 'restated input not covered by the run', len(miss), sorted(miss)[:5])
    J['as_run'] = {x: J[x] for x in ('covered', 'halts', 'nonhalts', 'undecided')}
    J.update(covered=st['input'], halts=st['halts'], nonhalts=st['nonhalts'], undecided=st['left'])
    J['restated'] = 'covered/halts/nonhalts/undecided are in pipeline order; ids_covered.txt.gz and as_run are the run as it happened'
    for key in ('verified_independently', 'verified_by_2_or_more', 'unverified_ids', 'undecided_reasons', 'decided_by_level', 'decided_by_family'):
        if key in J and J['as_run']['halts'] + J['as_run']['nonhalts'] != st['halts'] + st['nonhalts']: J['as_run'][key] = J.pop(key)
    if s == 'H1_hl2_1300':
        J['unverified_ids'] = sorted(int(r[0]) for r in rows if r[6] == s and r[7].startswith('none ('))
    put(f'sweeps/{s}/summary.json', json.dumps(J, indent=1) + '\n')
    a = J['as_run']
    if (a['halts'], a['nonhalts']) != (st['halts'], st['nonhalts']):
        put(f'sweeps/{s}/decided_as_run.tsv', orig(f'sweeps/{s}/decided.tsv'))
        put(f'sweeps/{s}/decided.tsv', decided_tsv(s))

# ---------------- multi-undefined halts ----------------
m = [l.split('\t') for l in orig('lists/multi_undefined_halts_NOT_enumerated.tsv').splitlines()]
mh, m = m[0], m[1:]
for r in m: r[5] = dec[int(r[0])][6]
for i in new:
    if first[i][2] == 'H' and nundef(i) > 1:
        d = dec[i]; m.append([d[0], d[2], d[3], d[4], d[5], d[6]])
multi = {int(r[0]) for r in m}
assert multi == {i for i, r in dec.items() if r[1] == 'H' and nundef(i) > 1}
put('lists/multi_undefined_halts_NOT_enumerated.tsv', TSV(mh, m))

# ---------------- totals ----------------
H = sum(r[1] == 'H' for r in rows)
S = json.loads(orig('STATUS.json'))
S.update(decided=len(dec), halts=H, nonhalts=len(dec) - H, remaining=len(rem), multi_undefined_halts=len(m),
         by_sweep={s: stats[s]['halts'] + stats[s]['nonhalts'] for s in ORDER},
         pipeline_order=['S0_direct'] + ORDER,
         block_macro_note='every machine open at each of F1, F2, F5, G was run to that stage\'s iteration cap, or (proven non-halters only) shown unable to be decided by it; see reports/report_restatement.md')
put('STATUS.json', json.dumps(S, indent=1) + '\n')

moves = collections.Counter((old[i][6], dec[i][6], dec[i][1]) for i in old if old[i][6] != dec[i][6])
out = dict(stats=stats, coverage=coverage, new=len(new), new_halts=sum(first[i][2] == 'H' for i in new),
           new_by_stage=collections.Counter(first[i][0] for i in new), moves=sorted([*k, v] for k, v in moves.items()),
           reverified=len(rv), reverify_failed=[i for i, x in rv.items() if x[4] != 'same'],
           runcap=len(gzl(R + '/restate/runcap.tsv.gz')), totals=dict(decided=len(dec), halts=H, nonhalts=len(dec) - H, remaining=len(rem), multi=len(m)),
           core={s: round(sum(asrun_core[n] for n in CORE[s]), 1) for s in MACRO},
           new_steps=sorted(int(first[i][3]) for i in new if first[i][2] == 'H'))
if CHECK:
    bad = []
    for p, t in written.items():
        f = os.path.join(R, p)
        have = (gzip.open(f, 'rt') if p.endswith('.gz') else open(f)).read() if os.path.exists(f) else None
        if have != t: bad.append(p)
    extra = [f for f in glob.glob(R + '/lists/decided_by_sweep/*.tsv') if os.path.basename(f)[:-4] not in ORDER]
    print('files compared', len(written), 'differ', bad, 'stray', extra)
    assert not bad and not extra
    print('ALL CHECKS OK', out['totals'])
else:
    json.dump(out, open(W + '/restate_out.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'new_steps'}))

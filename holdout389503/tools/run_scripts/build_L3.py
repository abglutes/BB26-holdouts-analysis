#!/usr/bin/env python3
"""Fold the finished L3_lfar_bigh sweep into holdout389503/ (adapted from build_L1.py).
usage: build_L3.py RUNS_DIR LIST_FILE SECTION_DIR
Every N result is re-checked from its certificate by tools/bbx/verify_lfar.py (independent implementation); a failure aborts.
Writes SECTION_DIR/{sweeps/L3_lfar_bigh,lists,verification,STATUS.json,sweeps/TABLE.md}. Safe to re-run."""
import sys, os, glob, gzip, json, collections, shutil, multiprocessing as mp
RUNS, LIST, OUT = sys.argv[1:4]; NAME = 'L3_lfar_bigh'; ROLE = 'FULL SWEEP (learned FAR, history length h=18 re-run on L2 leftovers)'
sys.path.insert(0, os.path.join(OUT, 'tools', 'bbx'))
from verify_lfar import check, parse_info
M = [l.rstrip('\n') for l in open(LIST)]; N = len(M)
info = lambda s: dict(t.split('=', 1) for t in s.split() if '=' in t)

def vcheck(item):
    i, s = item; mir, delta, n = parse_info(s)
    try: return i, check(M[i], mir, delta, n), n
    except AssertionError: return i, False, n

if __name__ == '__main__':
    res = {}
    for p in sorted(glob.glob(f'{RUNS}/sweeps/{NAME}/p*.tsv')):
        for l in open(p):
            if l.rstrip('\n').endswith('$'):
                x = l.rstrip('\n').split('\t'); res[int(x[0])] = x
    cfg = json.load(open(f'{RUNS}/sweeps/{NAME}/config.json'))
    want = set(map(int, open(f'{RUNS}/sweeps/{NAME}/input.ids').read().split()))
    assert set(res) == want, f'sweep incomplete: {len(res)}/{len(want)}'
    assert not [i for i, x in res.items() if x[1] == 'H'], 'unexpected halt results: inspect by hand'
    dec = {i: x for i, x in res.items() if x[1] == 'N'}
    cpu = sum(float(x[3]) for x in res.values()) / 3.6e6
    with mp.Pool(os.cpu_count()) as pool: ver = pool.map(vcheck, [(i, dec[i][4]) for i in sorted(dec)], chunksize=50)
    bad = [i for i, ok, n in ver if not ok]; assert not bad, f'certificates failing the independent check: {bad[:20]} ({len(bad)})'
    os.makedirs(f'{OUT}/verification', exist_ok=True)
    with gzip.open(f'{OUT}/verification/L3_certificates_python_check.tsv.gz', 'wt') as f:
        f.write('id\tresult\tdfa_states\n')
        for i, ok, n in ver: f.write(f'{i}\tOK\t{n}\n')
    d = f'{OUT}/sweeps/{NAME}'; os.makedirs(d, exist_ok=True)
    with open(f'{d}/decided.tsv', 'w') as f:
        f.write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n')
        for i in sorted(dec): f.write(f'{i}\tN\t\t\t\t{M[i]}\n')
    with gzip.open(f'{d}/certificates.tsv.gz', 'wt') as f:      # id, info (contains mirror, n, dfa); check with verify_lfar.check
        f.write('id\tstatus\tsample_steps\tcpu_ms\tinfo\t$\n')
        for i in sorted(dec): f.write('\t'.join(dec[i][:5] + ['$']) + '\n')
    with gzip.open(f'{d}/ids_covered.txt.gz', 'wt') as f: f.write('\n'.join(map(str, sorted(res))) + '\n')
    with gzip.open(f'{d}/results_compact.tsv.gz', 'wt') as f:
        f.write('id\tstatus\tsample_steps\tcpu_ms\tinfo\n')
        for i in sorted(res):
            x = res[i]; inf = ' '.join(t for t in x[4].split() if not t.startswith('dfa='))
            f.write('\t'.join([x[0], x[1], x[2], x[3], inf]) + '\n')
    lv = collections.Counter(info(x[4])['lvl'] for x in dec.values()); ns = sorted(n for i, ok, n in ver)
    summary = {'name': NAME, 'role': ROLE, 'kind': 'full', 'config': cfg, 'covered': len(res), 'halts': 0, 'nonhalts': len(dec),
               'undecided': len(res) - len(dec), 'core_hours': round(cpu, 2), 'verified_independently': len(ver), 'unverified_ids': [],
               'decided_by_level': dict(lv.most_common()), 'dfa_states_min_median_p90_max': [ns[0], ns[len(ns)//2], ns[9*len(ns)//10], ns[-1]]}
    json.dump(summary, open(f'{d}/summary.json', 'w'), indent=1)
    if os.path.isdir(f'{OUT}/checkpoints/{NAME}'): shutil.rmtree(f'{OUT}/checkpoints/{NAME}')
    if os.path.isdir(f'{OUT}/checkpoints') and not os.listdir(f'{OUT}/checkpoints'): os.rmdir(f'{OUT}/checkpoints')

    rows = [l.rstrip('\n').split('\t') for l in open(f'{OUT}/lists/decided_cumulative.tsv')]
    hdr, rows = rows[0], [r for r in rows[1:] if r[6] != NAME]
    have = {int(r[0]) for r in rows}; assert not (have & set(dec))
    new = [[str(i), 'N', M[i], '', '', '', NAME, 'FAR certificate re-checked (verify_lfar.py)'] for i in sorted(dec)]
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
    lines.append(f'| `{NAME}` | {ROLE} | `lfar {cfg["args"]}` | {len(res):,} | 0 | {len(dec):,} | {len(res)-len(dec):,} | {cpu:.1f} | learned-DFA FAR non-halting decider; every certificate re-checked independently |')
    open(tf, 'w').write('\n'.join(lines) + '\n')
    print(json.dumps(st, indent=1)); print(json.dumps(summary, indent=1))

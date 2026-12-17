#!/usr/bin/env python3
"""Fold the finished P1_sip sweep into holdout389503/ (adapted from build_L1.py).
usage: build_P1.py RUNS_DIR LIST_FILE SECTION_DIR
Every N result is re-checked from its certificate by tools/bbx/verify_sip.py (independent exact-arithmetic implementation: exact
initial run + exact LP closure check + concrete replay of lattice points).  A certificate failing the check is NOT counted as decided
(listed in summary.json 'unverified_ids').  Writes SECTION_DIR/{sweeps/P1_sip,lists,verification,STATUS.json,sweeps/TABLE.md}. Safe to re-run."""
import sys, os, glob, gzip, json, collections, shutil, time, multiprocessing as mp
RUNS, LIST, OUT = sys.argv[1:4]; NAME = 'P1_sip'; ROLE = 'FULL SWEEP (shape-invariant prover)'
sys.path.insert(0, os.path.join(OUT, 'tools', 'bbx'))
import verify_sip as V
M = [l.rstrip('\n') for l in open(LIST)]; N = len(M)

def vcheck(item):
    i, js = item; cert = json.loads(js); cert['id'] = i; cert['machine'] = M[i]; T = V.parse(M[i]); t0 = time.time()
    try:
        if cert.get('runaway'): V.check_runaway(T); return i, True, 'runaway', 0, 0.0
        V.check_init(T, cert); nl = V.check_closure(T, cert['states']); rp = V.replay(T, cert, per_state=10, tlimit=90)
        return i, True, 'invariant', len(cert['states']), time.time() - t0
    except V.Fail as e:
        return i, False, str(e)[:80], len(cert.get('states', [])), time.time() - t0

if __name__ == '__main__':
    res = {}
    for p in sorted(glob.glob(f'{RUNS}/sweeps/{NAME}/p*.tsv')):
        for l in open(p):
            if l.rstrip('\n').endswith('$'):
                x = l.rstrip('\n').split('\t'); res[int(x[0])] = x
    cfg = json.load(open(f'{RUNS}/sweeps/{NAME}/config.json'))
    want = set(map(int, open(f'{RUNS}/sweeps/{NAME}/input.ids').read().split()))
    assert set(res) == want, f'sweep incomplete: {len(res)}/{len(want)}'
    assert not [i for i, x in res.items() if x[1] == 'H'], 'unexpected halt results'
    claimed = {i: x for i, x in res.items() if x[1] == 'N'}
    cpu = sum(float(x[3]) for x in res.values()) / 3.6e6
    items = [(i, claimed[i][4].split(' ', 1)[0][4:]) for i in sorted(claimed)]
    with mp.Pool(os.cpu_count()) as pool: ver = pool.map(vcheck, items, chunksize=4)
    bad = [i for i, ok, *_ in ver if not ok]
    dec = {i: x for i, x in claimed.items() if i not in set(bad)}
    typ = {i: t for i, ok, t, ns, dt in ver if ok}
    os.makedirs(f'{OUT}/verification', exist_ok=True)
    with gzip.open(f'{OUT}/verification/P1_certificates_exact_check.tsv.gz', 'wt') as f:
        f.write('id\tresult\ttype_or_reason\tcut_states\tcheck_s\n')
        for i, ok, t, ns, dt in ver: f.write(f'{i}\t{"OK" if ok else "FAIL"}\t{t}\t{ns}\t{dt:.1f}\n')
    d = f'{OUT}/sweeps/{NAME}'; os.makedirs(d, exist_ok=True)
    with open(f'{d}/decided.tsv', 'w') as f:
        f.write('id\tstatus\tsteps_before_undefined_cell\tundefined_cell\tnu\tmachine\n')
        for i in sorted(dec): f.write(f'{i}\tN\t\t\t\t{M[i]}\n')
    with gzip.open(f'{d}/certificates.jsonl.gz', 'wt') as f:     # one JSON per line: id, machine, init, states (sig, cons) | runaway
        for i in sorted(dec):
            c = json.loads(claimed[i][4].split(' ', 1)[0][4:]); c['id'] = i; c['machine'] = M[i]; f.write(json.dumps(c, separators=(',', ':')) + '\n')
    with gzip.open(f'{d}/ids_covered.txt.gz', 'wt') as f: f.write('\n'.join(map(str, sorted(res))) + '\n')
    with gzip.open(f'{d}/results_compact.tsv.gz', 'wt') as f:
        f.write('id\tstatus\tcpu_ms\tinfo\n')
        for i in sorted(res):
            x = res[i]; inf = x[4] if x[1] != 'N' else 'proved:' + typ.get(i, 'unverified')
            f.write('\t'.join([x[0], x[1], x[3], inf]) + '\n')
    reasons = collections.Counter(x[4].replace('reason=', '').split('(')[0] for x in res.values() if x[1] != 'N')
    ns = sorted(n for i, ok, t, n, dt in ver if ok and t == 'invariant')
    summary = {'name': NAME, 'role': ROLE, 'kind': 'full', 'config': cfg, 'covered': len(res), 'halts': 0, 'nonhalts': len(dec),
               'undecided': len(res) - len(dec), 'core_hours': round(cpu, 2), 'verified_independently': len(ver) - len(bad),
               'unverified_ids': bad, 'proof_types': dict(collections.Counter(typ.values())),
               'cut_states_min_median_max': [ns[0], ns[len(ns)//2], ns[-1]] if ns else [], 'undecided_reasons': dict(reasons.most_common())}
    json.dump(summary, open(f'{d}/summary.json', 'w'), indent=1)
    if os.path.isdir(f'{OUT}/checkpoints/{NAME}'): shutil.rmtree(f'{OUT}/checkpoints/{NAME}')
    if os.path.isdir(f'{OUT}/checkpoints') and not os.listdir(f'{OUT}/checkpoints'): os.rmdir(f'{OUT}/checkpoints')

    rows = [l.rstrip('\n').split('\t') for l in open(f'{OUT}/lists/decided_cumulative.tsv')]
    hdr, rows = rows[0], [r for r in rows[1:] if r[6] != NAME]
    have = {int(r[0]) for r in rows}; assert not (have & set(dec))
    new = [[str(i), 'N', M[i], '', '', '', NAME, 'SIP certificate re-checked (verify_sip.py, exact)'] for i in sorted(dec)]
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
    lines.append(f'| `{NAME}` | {ROLE} | `sip.py {cfg["args"]}` (SETTING in sip.py: s0=12000 macro-steps, s0maxsig=100, nmacro=60000, R=12, maxrounds=40) | {len(res):,} | 0 | {len(dec):,} | {len(res)-len(dec):,} | {cpu:.1f} | learned shape/polytope invariants closed by symbolic execution + exact LP; every certificate re-checked by an independent exact checker; includes reference machine id 61958 |')
    open(tf, 'w').write('\n'.join(lines) + '\n')
    print(json.dumps(st, indent=1)); print(json.dumps(summary, indent=1))

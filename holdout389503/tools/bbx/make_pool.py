#!/usr/bin/env python3
"""Build the deduplicated FAR-certificate pool used by cfar.
usage: make_pool.py REPO_HOLDOUT_DIR OUT.txt [sweep ...]   (default sweeps: L1_lfar L2_lfar_wide L3_lfar_bigh)
Every DFA is canonicalised (BFS relabelling from state 0, symbols in order 0..5) and the mirror flag of the source machine is DROPPED:
cfar tries every pool DFA in both tape frames of the target machine, so all certificates are treated identically.
Output line: n <TAB> row0|row1|... (rows are '.'-joined targets) <TAB> source tags (sweep:id, comma-separated, first 3)"""
import sys, gzip
root = sys.argv[1]; out = sys.argv[2]
sweeps = sys.argv[3:] or ['L1_lfar', 'L2_lfar_wide', 'L3_lfar_bigh']
pool = {}
for sw in sweeps:
    for line in gzip.open(f'{root}/sweeps/{sw}/certificates.tsv.gz', 'rt'):
        x = line.rstrip('\n').split('\t')
        if len(x) < 5 or x[1] != 'N': continue
        kv = dict(t.split('=', 1) for t in x[4].split() if '=' in t)
        delta = [[int(v) for v in r.split('.')] for r in kv['dfa'].split('|')]
        idx = {0: 0}; order = [0]; i = 0
        while i < len(order):
            d = order[i]; i += 1
            for c in range(6):
                t = delta[d][c]
                if t not in idx: idx[t] = len(order); order.append(t)
        can = tuple(tuple(idx[delta[d][c]] for c in range(6)) for d in order)
        pool.setdefault(can, []).append(f'{sw.split("_")[0]}:{x[0]}')
with open(out, 'w') as f:
    for can, src in sorted(pool.items(), key=lambda kv: (len(kv[0]), kv[0])):
        f.write(f'{len(can)}\t' + '|'.join('.'.join(map(str, r)) for r in can) + '\t' + ','.join(src[:3]) + f'\t{len(src)}\n')
print('pool', len(pool))

#!/usr/bin/env python3
"""Re-run, with a much larger tape limit, every (stage, machine) of the restatement that stopped on the engine's
tape-run limit (reason=runs, 1e6) before its iteration cap. usage: runcap_rerun.py WORKDIR REPO/holdout389503
Writes rows 'k id status steps iterations info $' to WORKDIR/runcap/k?.tsv (resumable)."""
import sys, os, gzip, glob, subprocess
W, R = sys.argv[1:3]; D = os.path.join(W, 'runcap'); os.makedirs(D, exist_ok=True)
CAP = {3: '2e7', 4: '3e7', 6: '2.2e8'}
todo = {3: set(), 4: set(), 6: set()}
for f in glob.glob(R + '/restate/[PQ]??.tsv.gz'):
    for l in gzip.open(f, 'rt'):
        x = l.rstrip('\n').split('\t')
        if x[2] == 'U' and x[5].startswith('reason=runs'): todo[int(x[0])].add(int(x[1]))
for f in glob.glob(R + '/sweeps/*/G3_k6_2p2e8/results_chunk*.tsv.gz') + glob.glob(R + '/sweeps/G3_k6_2p2e8/results_chunk*.tsv.gz'):
    for l in gzip.open(f, 'rt'):
        x = l.rstrip('\n').split('\t')
        if x[1] == 'U' and x[4].startswith('reason=runs'): todo[6].add(int(x[0]))
for k in (3, 4, 6):
    open(f'{D}/k{k}.ids', 'w').write(''.join(f'{i}\n' for i in sorted(todo[k])))
    print(k, len(todo[k]), flush=True)
    subprocess.run(['/home/claude/bbx/bbx', 'macro', f'--k={k}', f'--ms={CAP[k]}', '--runs=1e8', f'--list={W}/list.txt',
                    f'--ids={D}/k{k}.ids', f'--out={D}/k{k}.tsv'], stderr=subprocess.DEVNULL, check=True)
print('RUNCAP DONE')

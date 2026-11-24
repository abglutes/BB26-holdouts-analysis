#!/usr/bin/env python3
"""fix3.py -- D150 jobs whose hl/hl2 runs still failed (memory): run the machine's best NON-hl config for 150 s instead."""
import itertools, threading, json
import sweep2 as W
from sweep2 import S, CFG, rows, LED2, append, flag_of, CK
r1, r2 = W.ledger_all(); good = {r['line'] for r in r2 if r['phase'] == 'D150' and r.get('steps')}
bad = sorted({r['line'] for r in r2 if r['phase'] == 'D150'} - good); jobs = []
for l in bad:
    best = {}
    for r in r1 + r2:
        if r['line'] == l and r.get('steps') and r.get('cfg') in CFG and r['phase'] in ('S1', 'S2', 'N1', 'N2') and r['tool'] not in ('symlife', 'hl', 'hl2'):
            sc = r['steps'] / (1.5 if r['phase'] in ('S2', 'N2') else 1); best[r['cfg']] = max(best.get(r['cfg'], 0), sc)
    c = max(best, key=best.get) if best else 'fs-auto'; fs = CFG[c][0] == 'fastsim'
    jobs.append(dict(id=f'D150:{l}:{c}:150', phase='D150', line=l, cfg=c, secs=150, ckpt=f'{CK}/d150.{l}.{c}.ck' if fs else None, extra=[]))
print(len(jobs), 'jobs for lines', bad, flush=True)
idx = itertools.count(); lk = threading.Lock()
def worker():
    while True:
        with lk: i = next(idx)
        if i >= len(jobs): return
        append(LED2, S.run_job(jobs[i]))
ts = [threading.Thread(target=worker) for _ in range(2)]; [t.start() for t in ts]; [t.join() for t in ts]

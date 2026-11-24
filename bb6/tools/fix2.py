#!/usr/bin/env python3
"""fix2.py -- re-run failed (OOM-killed, rc -9) D150 hl/hl2 jobs with a memory-bounded variant (--maxnodes 1.2e7, address-space limit 3.4 GB per worker)."""
import sys, resource, json, itertools, threading
import sweep2 as W
from sweep2 import S, CFG, rows, LED2, append, flag_of
resource.setrlimit(resource.RLIMIT_AS, (3400 * 2**20, 3400 * 2**20))
done = {r['id'] for r in rows(LED2)}; jobs = []
for r in rows(LED2):
    if r['phase'] == 'D150' and r.get('status') in ('err', 'hard-timeout') and r['tool'] in ('hl', 'hl2'):
        tool, args = CFG[r['cfg']]; a = list(args)
        if '--maxnodes' in a: a[a.index('--maxnodes') + 1] = '1.2e7'
        n = r['cfg'].replace('-big', '') + '-m12'; CFG[n] = (tool, a)
        jid = f'D150:{r["line"]}:{n}:150'
        if jid not in done: jobs.append(dict(id=jid, phase='D150', line=r['line'], cfg=n, secs=150, ckpt=None, extra=[]))
print(len(jobs), 'fix jobs', flush=True)
idx = itertools.count(); lk = threading.Lock()
def worker():
    while True:
        with lk: i = next(idx)
        if i >= len(jobs): return
        rec = S.run_job(jobs[i]); append(LED2, rec)
        if flag_of(rec): print('ERR', rec['line'], rec['cfg'], rec.get('err', '')[-100:], flush=True)
ts = [threading.Thread(target=worker) for _ in range(2)]; [t.start() for t in ts]; [t.join() for t in ts]

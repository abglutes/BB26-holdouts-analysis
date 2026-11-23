#!/usr/bin/env python3
"""deepfix.py -- (a) re-run DEEP jobs that failed (hl OOM-killed, rc -9) with the best non-hl configuration; (b) tier-2: top-N machines by reach, N seconds more.
usage: deepfix.py fix | tier2 N SECS"""
import sys, sweep, threading, itertools
rows = sweep.ledger_rows(); done = {r['id'] for r in rows}
def run(jobs):
    idx = itertools.count(); 
    def w():
        while True:
            i = next(idx)
            if i >= len(jobs): return
            j = jobs[i]
            if j['id'] in done: continue
            rec = sweep.run_job(j); sweep.append(sweep.LEDGER, rec); print(rec['line'], rec['cfg'], rec.get('status'), rec.get('steps'), flush=True)
    ts = [threading.Thread(target=w) for _ in range(2)]; [t.start() for t in ts]; [t.join() for t in ts]
if sys.argv[1] == 'fix':
    bad = sorted({r['line'] for r in rows if r['phase'] == 'DEEP' and r.get('status') in ('err', 'hard-timeout')})
    jobs = []
    for l in bad:
        best = {}
        for r in rows:
            if r['line'] == l and r['phase'] in ('S1', 'S2') and r.get('steps') and r['tool'] in ('msim', 'cas', 'fastsim'): best[r['cfg']] = max(best.get(r['cfg'], 0), r['steps'])
        c = max(best, key=best.get) if best else 'fs-auto'
        jobs.append(dict(id=f'DEEP:{l}:{c}:20fix', phase='DEEP', line=l, cfg=c, secs=20.0, ckpt=f'{sweep.CK}/{l}.{c}.ck' if sweep.CFG[c][0] == 'fastsim' else None, extra=[]))
    print(len(bad), 'failed lines'); run(jobs)
else:
    N, S = int(sys.argv[2]), float(sys.argv[3]); best = {}
    for r in rows:
        if r.get('steps') and r['phase'] in ('S1', 'S2', 'DEEP') and r.get('status') not in ('err',): 
            if r['steps'] > best.get(r['line'], (0,))[0]: best[r['line']] = (r['steps'], r['cfg'])
    top = sorted(best, key=lambda l: -best[l][0])[:N]
    jobs = [dict(id=f'DEEP:{l}:{best[l][1]}:{int(S)}t2', phase='DEEP', line=l, cfg=best[l][1], secs=S, ckpt=f'{sweep.CK}/{l}.{best[l][1]}.ck' if sweep.CFG[best[l][1]][0] == 'fastsim' else None, extra=[]) for l in top]
    run(jobs)

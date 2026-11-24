#!/usr/bin/env python3
"""sweep2.py -- second sweep: the new tools (ind prover/re-blocking, hl2, cas2, ctr/sweeper profiles) over all 608 BB(6) holdouts, then a 150 s run per machine
on its best tool.  Reuses sweep.py (ledger format, job runner, restart logic); ledger = work/ledger2.jsonl (the first sweep's ledger is read for the best old config).
  sweep2.py plan | run --phase N1,N2,D150 [--workers 2] [--deep-secs 150] [--only ..] [--lines A-B] [--stop-after S] | status
Phases: N1 = every new config at N1_SECS;  N2 = neighbours of the best new configs per machine (within 4x of that machine's best);
        D150 = per machine best config over (sweep 1 S1/S2/DEEP, N1, N2) for --deep-secs (fastsim jobs use --ckpt and resume)."""
import sys, os, json, time, itertools, threading, fcntl, argparse
import sweep as S
from sweep import M, CFG, BIN, HERE, ROOT, WORK, CK, append, flag_of, num
S.LEDGER = WORK + '/ledger2.jsonl'; LED2 = S.LEDGER; FLAGS2 = WORK + '/FLAGS2.jsonl'; LED1 = WORK + '/ledger.jsonl'
for t in ('ind', 'hl2', 'cas2'): BIN[t] = HERE + '/' + t
S.BIN = BIN

def ind(*a): return ('ind', list(a))
def hl2(leaf, mx='2.4e7'): return ('hl2', ['--leaf', str(leaf), '--maxnodes', mx])
def cas2k(k): return ('cas2', ['--k', str(k), '--maxent', '5e6'])
def cas2lv(lv, p=4): return ('cas2', ['--levels', ','.join(map(str, lv)), '--promote', str(p), '--maxent', '2e6'])
NEW = {}
for k in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
    NEW[f'ind-sel-k{k}'] = ind('--k', str(k), '--off', str(k // 2), '--prove', 'sel')
    NEW[f'ind-agg-k{k}'] = ind('--k', str(k), '--off', str(k // 2), '--prove', 'aggr')
for k in (4, 6, 8, 12):
    NEW[f'ind-rb-k{k}'] = ind('--k', str(k), '--off', str(k // 2), '--reblock', '--prove', 'sel')
    NEW[f'ind-sw-k{k}'] = ind('--k', str(k), '--off', '0', '--reblock', '--rbt0', '0.3', '--prove', 'aggr', '--rmax', '3000')   # "sweeper": expanding tapes, frontier-arrival epochs
NEW['ind-port-sel'] = ind('--ks', '2,3,4,5,6,7,8,9,10,12', '--slice', '0.12', '--prove', 'sel')
NEW['ind-port-agg'] = ind('--ks', '2,3,4,5,6,7,8,9,10,12', '--slice', '0.12', '--prove', 'aggr')
for l in (7, 8, 9): NEW[f'hl2-{l}'] = hl2(l)
NEW['hl2-8-big'] = hl2(8, '4.5e7'); NEW['hl2-7-big'] = hl2(7, '4.5e7'); NEW['hl2-6-big'] = hl2(6, '4.5e7')   # "ctr" profiles: tight counters, huge memo, no GC pressure
for k in (32, 40, 48, 56, 60): NEW[f'cas2-k{k}'] = cas2k(k)
NEW['cas2-lv5-20-45-p4'] = cas2lv((5, 20, 45)); NEW['cas2-lv8-28-58-p4'] = cas2lv((8, 28, 58)); NEW['cas2-lv12-36-60-p8'] = cas2lv((12, 36, 60), 8)
CFG.update(NEW)
N1 = ['ind-sel-k4', 'ind-sel-k6', 'ind-sel-k7', 'ind-sel-k8', 'ind-sel-k10', 'ind-sel-k12', 'ind-agg-k5', 'ind-agg-k6', 'ind-agg-k7', 'ind-agg-k9',
      'ind-rb-k4', 'ind-rb-k8', 'ind-sw-k6', 'ind-sw-k8',
      'hl2-7', 'hl2-8', 'hl2-9', 'hl2-8-big', 'cas2-k32', 'cas2-k40', 'cas2-k48', 'cas2-k56', 'cas2-lv5-20-45-p4', 'cas2-lv8-28-58-p4']
N1_SECS, N2_SECS = 1.5, 3.0
def fam2(c): return c.split('-')[0] + ('-' + c.split('-')[1] if c.startswith('ind-') else '')
def neighbours2(c):
    t = CFG[c][0]; out = []
    if c.startswith('ind-') and c[4:].split('-')[0] in ('sel', 'agg', 'rb', 'sw'):
        kind = c.split('-')[1]; k = int(c.rsplit('-k', 1)[1]) if '-k' in c else 6
        for kk in (k - 1, k + 1, k + 2):
            if kk < 2 or kk > 14: continue
            for pre in ('sel', 'agg') if kind in ('sel', 'agg') else (kind,):
                n = f'ind-{pre}-k{kk}'
                if n not in CFG:
                    a = ['--k', str(kk), '--off', str(kk // 2)]
                    CFG[n] = ind(*a, '--prove', 'sel' if pre == 'sel' else 'aggr') if pre in ('sel', 'agg') else CFG[c]
                out.append(n)
                for off in (0, kk - 1, max(0, kk // 2 - 1)):
                    m = f'ind-{pre}-k{kk}-o{off}'
                    if m not in CFG and pre in ('sel', 'agg'): CFG[m] = ind('--k', str(kk), '--off', str(off), '--prove', 'sel' if pre == 'sel' else 'aggr')
                    if m in CFG: out.append(m)
    elif t == 'hl2':
        leaf = int(c.split('-')[1]); mx = '4.5e7' if 'big' in c else '2.4e7'
        for l in (leaf - 1, leaf + 1):
            if 5 <= l <= 9:
                n = f'hl2-{l}' + ('-big' if 'big' in c else ''); CFG.setdefault(n, hl2(l, mx)); out.append(n)
        n = f'hl2-{leaf}-xl'; CFG.setdefault(n, hl2(leaf, '9e7')); out.append(n)
    elif t == 'cas2':
        if '-k' in c and 'lv' not in c:
            k = int(c.split('-k')[1])
            for kk in (k - 8, k - 4, k + 4):
                if 12 <= kk <= 60: n = f'cas2-k{kk}'; CFG.setdefault(n, cas2k(kk)); out.append(n)
            for kl, kr in ((k // 2, k + k // 2), (k + k // 2, k // 2)):
                if kl + kr + 1 <= 125: n = f'cas2-kk{kl}-{kr}'; CFG.setdefault(n, ('cas2', ['--kl', str(kl), '--kr', str(kr), '--maxent', '5e6'])); out.append(n)
        else:
            for p in (2, 16):
                n = c.rsplit('-p', 1)[0] + f'-p{p}'; CFG.setdefault(n, cas2lv([int(x) for x in c.split('-lv')[1].rsplit('-p', 1)[0].split('-')], p)); out.append(n)
    return [x for x in dict.fromkeys(out) if x != c]
def build_cmd2(cfgname, line, secs, ckpt=None, extra=None):
    tool, args = CFG[cfgname]
    if tool in ('ind', 'hl2', 'cas2'): return [BIN[tool], '-n', '1e38', '-t', str(secs), '--json'] + (['--json'] if False else []) + args + [M[line][1]] if tool != 'ind' else [BIN['ind'], '-n', '1e38', '-t', str(secs)] + args + [M[line][1]]
    return S0_build(cfgname, line, secs, ckpt, extra)
S0_build = S.build_cmd; S.build_cmd = build_cmd2
def rows(path):
    out = []
    if os.path.exists(path):
        for l in open(path):
            try: out.append(json.loads(l))
            except Exception: pass
    return out
def ledger_all(): return rows(LED1), rows(LED2)
def jobs_N1(): return [dict(id=f'N1:{l}:{c}', phase='N1', line=l, cfg=c, secs=N1_SECS) for l in sorted(M) for c in N1]
def best_new(r2, phases):
    b = {}
    for r in r2:
        if r['phase'] in phases and r.get('steps') and r.get('cfg') in CFG: d = b.setdefault(r['line'], {}); d[r['cfg']] = max(d.get(r['cfg'], 0), r['steps'])
    return b
def jobs_N2(r1, r2):
    b = best_new(r2, ('N1',)); old = S.best_by_cfg(r1, ('S1', 'S2')); jobs = []
    for l in sorted(M):
        d = b.get(l, {});
        if not d: continue
        top = max(max(d.values()), max(old.get(l, {0: 0}).values()) if old.get(l) else 0); fb = {}
        for c, s in d.items():
            f = fam2(c)
            if s > fb.get(f, (0, ''))[0]: fb[f] = (s, c)
        for f, (s, c) in fb.items():
            if s * 4 < top: continue
            for n in neighbours2(c): jobs.append(dict(id=f'N2:{l}:{n}', phase='N2', line=l, cfg=n, secs=N2_SECS))
    return jobs
def choose(r1, r2, line):
    best = {}
    for r in r1 + r2:
        if r['line'] == line and r.get('steps') and r.get('cfg') in CFG and r['tool'] != 'symlife' and r['phase'] in ('S1', 'S2', 'N1', 'N2') and r.get('status') not in ('err', 'hard-timeout'):
            sc = r['steps'] ** (1.0)  # equal-ish short budgets; longer-budget N2 rows are discounted by their time ratio below
            if r['phase'] in ('S2', 'N2'): sc = r['steps'] / 1.5
            best[r['cfg']] = max(best.get(r['cfg'], 0), sc)
    for r in r1:    # sweep-1 DEEP results are long runs already; use them only if no short row exists
        pass
    if not best: return 'fs-auto'
    return max(best, key=best.get)
def jobs_D150(r1, r2, secs):
    jobs = []
    for l in sorted(M):
        c = choose(r1, r2, l); fs = CFG[c][0] == 'fastsim'
        jobs.append(dict(id=f'D150:{l}:{c}:{int(secs)}', phase='D150', line=l, cfg=c, secs=secs, ckpt=f'{CK}/d150.{l}.{c}.ck' if fs else None, extra=[]))
    return jobs
PH = ['N1', 'N2', 'D150']
def gen(ph, a):
    r1, r2 = ledger_all()
    if ph == 'N1': return jobs_N1()
    if ph == 'N2': return jobs_N2(r1, r2)
    if ph == 'D150': return jobs_D150(r1, r2, a.deep_secs)
    raise SystemExit('bad phase')
def cmd_plan(a):
    r2 = rows(LED2); done = {r['id'] for r in r2}
    for ph in (a.phase.split(',') if a.phase else PH):
        js = gen(ph, a); print(f'{ph:5s} jobs={len(js):6d} done={sum(1 for j in js if j["id"] in done):6d} est_cpu_h={sum(j["secs"] for j in js if j["id"] not in done)/3600:.1f}')
def cmd_run(a):
    lockf = open(WORK + '/.lock2', 'w')
    try: fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: raise SystemExit('another sweep2 run holds work/.lock2')
    t_start = time.time(); only = {int(x) for x in a.only.split(',')} if a.only else None
    if a.lines: lo, hi = map(int, a.lines.split('-')); only = set(range(lo, hi + 1)) if only is None else only & set(range(lo, hi + 1))
    for ph in a.phase.split(','):
        done = {r['id'] for r in rows(LED2)}
        jobs = [j for j in gen(ph, a) if j['id'] not in done and (only is None or j['line'] in only)]
        print(f'[{time.strftime("%H:%M:%S")}] phase {ph}: {len(jobs)} jobs', flush=True)
        idx = itertools.count(); lk = threading.Lock(); stop = [False]; nd = [0]
        def worker():
            while not stop[0]:
                with lk: i = next(idx)
                if i >= len(jobs): return
                if a.stop_after and time.time() - t_start > a.stop_after: stop[0] = True; return
                rec = S.run_job(jobs[i]); append(LED2, rec); nd[0] += 1; fl = flag_of(rec)
                if fl: append(FLAGS2, dict(rec, flag=fl)); print(f'!!!! {fl} line {rec["line"]} ({rec["dbid"]}) {rec["tool"]}/{rec["cfg"]} steps={rec.get("steps")} {rec.get("status")}', flush=True)
                if nd[0] % 100 == 0: print(f'[{time.strftime("%H:%M:%S")}] {ph}: {nd[0]}/{len(jobs)}', flush=True)
        ths = [threading.Thread(target=worker) for _ in range(a.workers)]; [t.start() for t in ths]; [t.join() for t in ths]
        print(f'[{time.strftime("%H:%M:%S")}] phase {ph}: finished {nd[0]}/{len(jobs)}', flush=True)
        if stop[0]: break
def cmd_status(a):
    r2 = rows(LED2); from collections import Counter
    print('jobs', len(r2), Counter(r['phase'] for r in r2)); print('statuses', Counter(r.get('status') for r in r2))
    best = {}
    for r in r2:
        if r.get('steps'): best[r['line']] = max(best.get(r['line'], 0), r['steps'])
    print('machines with results', len(best), 'furthest', max(best.values()) if best else 0)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd'); p.add_argument('--phase'); p.add_argument('--workers', type=int, default=2); p.add_argument('--stop-after', type=float, default=0)
    p.add_argument('--only'); p.add_argument('--lines'); p.add_argument('--deep-secs', type=float, default=150)
    a = p.parse_args(); {'plan': cmd_plan, 'run': cmd_run, 'status': cmd_status}[a.cmd](a)

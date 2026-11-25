#!/usr/bin/env python3
"""sweep3.py -- third sweep: uncapped ind3 (bignum macro/inductive prover, wide grid), pw (periodic-word accelerator), ctl and brd (narrow-class provers),
plus reference tools (fastsim/hl2/cas2) over all 608 BB(6) holdouts; then a long deep run (default 400 s) per machine on its best config(s).
  sweep3.py plan | run --phase G1,G2,L [--workers 2] [--deep-secs 400] [--lines A-B] [--only ..] [--stop-after S] | status
Ledger work/ledger3.jsonl (append-only, restartable: finished job ids are skipped).  All reach values are compared as log10(steps)."""
import sys, os, json, time, itertools, threading, fcntl, argparse, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); WORK = ROOT + '/work'; LIST = ROOT + '/BB6_holdouts_608.txt'
LED = WORK + '/ledger3.jsonl'; FLAGS = WORK + '/FLAGS3.jsonl'
M = {}
for i, l in enumerate(open(LIST)):
    p = l.split()
    if len(p) >= 2: M[i + 1] = (int(p[0]), p[1])
CFG = {}
def add(name, tool, *a): CFG[name] = (tool, [str(x) for x in a])
for k in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14):
    for off in sorted({0, k // 2, k - 1}):
        add(f'ind3-sel-k{k}-o{off}', 'ind3', '--k', k, '--off', off, '--prove', 'sel')
    add(f'ind3-agg-k{k}', 'ind3', '--k', k, '--off', k // 2, '--prove', 'aggr')
for k in (4, 6, 8): add(f'ind3-agg-k{k}-q8-r3000-s400', 'ind3', '--k', k, '--off', k // 2, '--prove', 'aggr', '--qmax', 8, '--rmax', 3000, '--symsteps', 400)
for k in (5, 7): add(f'ind3-sel-k{k}-q2', 'ind3', '--k', k, '--off', k // 2, '--prove', 'sel', '--qmax', 2)
for k in (6, 8): add(f'ind3-nochain-k{k}', 'ind3', '--k', k, '--off', k // 2, '--prove', 'sel', '--no-chain')
for mw, mp in ((16, 4), (32, 8), (64, 12), (24, 6)): add(f'pw-w{mw}-p{mp}', 'pw', '--maxw', mw, '--maxp', mp)
add('pw-nobulk', 'pw', '--nobulk')
for n in (3, 5, 7, 9, 11): add(f'ctl-{n}-{n}', 'ctl', '--nl', n, '--nr', n)
add('ctl-2-10', 'ctl', '--nl', 2, '--nr', 10); add('ctl-10-2', 'ctl', '--nl', 10, '--nr', 2); add('ctl-6-11', 'ctl', '--nl', 6, '--nr', 11); add('ctl-11-6', 'ctl', '--nl', 11, '--nr', 6)
for w in (2, 3, 4, 5, 6, 7): add(f'brd-w{w}', 'brd', '--w', w)
add('fs-auto', 'fastsim')
for l in (7, 8, 9): add(f'hl2-{l}', 'hl2', '--leaf', l, '--maxnodes', '1.2e7')
for k in (32, 48, 60): add(f'cas2-k{k}', 'cas2', '--k', k, '--maxent', '5e6')
G1 = list(CFG)
def build(cfg, line, secs, ckpt=None):
    tool, a = CFG[cfg]; m = M[line][1]
    if tool == 'fastsim': return [HERE + '/fastsim', '-n', '1e38', '-t', str(secs), '--json'] + (['--ckpt', ckpt, '--save-every', '120'] if ckpt else []) + [m]
    if tool in ('hl2', 'cas2'): return [HERE + '/' + tool, '-n', '1e38', '-t', str(secs), '--json'] + a + [m]
    if tool in ('ctl', 'brd'): return [HERE + '/' + tool, '-t', str(secs)] + a + [m]
    return [HERE + '/' + tool, '-n', '1e300', '-t', str(secs)] + a + [m]
def lg(r):
    if r.get('log10_steps') is not None: return float(r['log10_steps'])
    s = r.get('steps')
    try: s = float(s)
    except Exception: return None
    return math.log10(s) if s and s > 0 else None
def run_job(job):
    t0 = time.time(); cfg = job['cfg']; cmd = build(cfg, job['line'], job['secs'], job.get('ckpt'))
    pre = ('ulimit -v 5500000; ' if CFG[cfg][0] in ('hl2', 'cas2') else '')
    try:
        p = subprocess.run(['bash', '-c', pre + ' '.join("'" + c + "'" for c in cmd)], capture_output=True, text=True, timeout=job['secs'] * 2.5 + 60)
        r = None
        for l in p.stdout.splitlines():
            if l.startswith('{'):
                try: r = json.loads(l)
                except Exception: pass
        if r is None and CFG[cfg][0] == 'fastsim':
            st = 'halt' if 'halt' in p.stdout.lower() else 'timeout'; import re; mm = re.search(r'steps[=: ]+([0-9.e+]+)', p.stdout); r = {'status': st, 'steps': mm.group(1) if mm else None}
        if r is None: r = {'status': 'err', 'err': (p.stdout + p.stderr)[-300:], 'rc': p.returncode}
    except subprocess.TimeoutExpired: r = {'status': 'hard-timeout'}
    rec = {'id': job['id'], 'phase': job['phase'], 'line': job['line'], 'dbid': M[job['line']][0], 'machine': M[job['line']][1], 'tool': CFG[cfg][0], 'cfg': cfg,
           'secs_req': job['secs'], 'wall': round(time.time() - t0, 2), 'stamp': time.strftime('%Y-%m-%dT%H:%M:%S'), 'cmd': ' '.join(cmd[1:-1])}
    rec.update({k: v for k, v in r.items() if k not in ('machine', 'cmd', 'tool')}); rec['log10'] = lg(rec)
    return rec
_lk = threading.Lock()
def append(rec):
    with _lk, open(LED, 'a') as f: f.write(json.dumps(rec) + '\n')
def rows():
    out = []
    if os.path.exists(LED):
        for l in open(LED):
            try: out.append(json.loads(l))
            except Exception: pass
    return out
def flag_of(rec):
    st = rec.get('status') or ''
    if st == 'halt': return 'HALT'
    if st.startswith('nonhalt'): return 'NONHALT-PROOF'
    if st in ('err', 'hard-timeout'): return 'ERROR'
SECS = {'ctl': 20, 'brd': 20}
def jobs_G1(a): return [dict(id=f'G1:{l}:{c}', phase='G1', line=l, cfg=c, secs=SECS.get(CFG[c][0], a.g1_secs)) for l in sorted(M) for c in G1]
def best_cfgs(rs, line, phases, n):
    b = {}
    for r in rs:
        if r['line'] == line and r['phase'] in phases and r.get('log10') is not None and r['tool'] not in ('ctl', 'brd') and r.get('status') not in ('err', 'hard-timeout'):
            b[r['cfg']] = max(b.get(r['cfg'], 0), r['log10'])
    return [c for c, _ in sorted(b.items(), key=lambda x: -x[1])[:n]]
def jobs_G2(a):   # 6 s re-run of each machine's top 4 G1 configs
    rs = rows(); return [dict(id=f'G2:{l}:{c}', phase='G2', line=l, cfg=c, secs=a.g2_secs) for l in sorted(M) for c in best_cfgs(rs, l, ('G1',), 4)]
def jobs_L(a):    # long run: top 2 distinct-tool configs after G2
    rs = rows(); jobs = []
    for l in sorted(M):
        b = {}
        for r in rs:
            if r['line'] == l and r['phase'] in ('G1', 'G2') and r.get('log10') is not None and r['tool'] not in ('ctl', 'brd') and r.get('status') not in ('err', 'hard-timeout'):
                v = r['log10'] / (1.0 if r['phase'] == 'G1' else 1.0); k = r['tool']
                if v > b.get(k, (0, ''))[0]: b[k] = (v, r['cfg'])
        for t, (v, c) in sorted(b.items(), key=lambda x: -x[1][0])[:a.long_tools]:
            jobs.append(dict(id=f'L:{l}:{c}:{int(a.deep_secs)}', phase='L', line=l, cfg=c, secs=a.deep_secs, ckpt=(f'{ROOT}/ckpt/l3.{l}.{c}.ck' if CFG[c][0] == 'fastsim' else None)))
    return jobs
def gen(ph, a): return {'G1': jobs_G1, 'G2': jobs_G2, 'L': jobs_L}[ph](a)
def cmd_plan(a):
    done = {r['id'] for r in rows()}
    for ph in (a.phase.split(',') if a.phase else ['G1', 'G2', 'L']):
        js = gen(ph, a); print(f'{ph:3s} jobs={len(js):6d} done={sum(1 for j in js if j["id"] in done):6d} est_cpu_h={sum(j["secs"] for j in js if j["id"] not in done)/3600:.1f}')
def cmd_run(a):
    lockf = open(WORK + '/.lock3', 'w')
    try: fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: raise SystemExit('another sweep3 holds work/.lock3')
    t_start = time.time(); only = {int(x) for x in a.only.split(',')} if a.only else None
    if a.lines: lo, hi = map(int, a.lines.split('-')); only = set(range(lo, hi + 1)) if only is None else only & set(range(lo, hi + 1))
    for ph in a.phase.split(','):
        done = {r['id'] for r in rows()}; jobs = [j for j in gen(ph, a) if j['id'] not in done and (only is None or j['line'] in only)]
        print(f'[{time.strftime("%H:%M:%S")}] phase {ph}: {len(jobs)} jobs', flush=True)
        idx = itertools.count(); stop = [False]; nd = [0]
        def worker():
            while not stop[0]:
                i = next(idx)
                if i >= len(jobs): return
                if a.stop_after and time.time() - t_start > a.stop_after: stop[0] = True; return
                rec = run_job(jobs[i]); append(rec); nd[0] += 1; fl = flag_of(rec)
                if fl:
                    with _lk, open(FLAGS, 'a') as f: f.write(json.dumps(dict(rec, flag=fl)) + '\n')
                    print(f'!!!! {fl} line {rec["line"]} ({rec["dbid"]}) {rec["cfg"]} {rec.get("status")} log10={rec.get("log10")}', flush=True)
                if nd[0] % 200 == 0: print(f'[{time.strftime("%H:%M:%S")}] {ph}: {nd[0]}/{len(jobs)}', flush=True)
        ths = [threading.Thread(target=worker) for _ in range(a.workers)]; [t.start() for t in ths]; [t.join() for t in ths]
        print(f'[{time.strftime("%H:%M:%S")}] phase {ph}: finished {nd[0]}/{len(jobs)}', flush=True)
        if stop[0]: break
def cmd_status(a):
    from collections import Counter
    rs = rows(); print('jobs', len(rs), Counter(r['phase'] for r in rs)); print('statuses', Counter(r.get('status') for r in rs))
    best = {}
    for r in rs:
        if r.get('log10') is not None and r['tool'] not in ('ctl', 'brd'): best[r['line']] = max(best.get(r['line'], 0), r['log10'])
    print('machines with results', len(best), 'furthest log10', max(best.values()) if best else 0)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('cmd'); p.add_argument('--phase'); p.add_argument('--workers', type=int, default=2); p.add_argument('--stop-after', type=float, default=0)
    p.add_argument('--only'); p.add_argument('--lines'); p.add_argument('--deep-secs', type=float, default=400); p.add_argument('--g1-secs', type=float, default=1.5)
    p.add_argument('--g2-secs', type=float, default=6); p.add_argument('--long-tools', type=int, default=2)
    a = p.parse_args(); {'plan': cmd_plan, 'run': cmd_run, 'status': cmd_status}[a.cmd](a)

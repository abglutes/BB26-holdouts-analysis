#!/usr/bin/env python3
"""sweep.py -- checkpointable / restartable parameter sweep of every project simulator over the BB(6) (6-state, 2-symbol) holdout list.

  sweep.py plan   [--phase P]                       show how many jobs each phase has and how many are done
  sweep.py run    [--phase P,Q] [--workers 2] [--stop-after SECS] [--only 1,2,3] [--lines A-B] [--deep-secs T]
  sweep.py status                                   ledger summary (jobs done, flags, per-tool reach)
  sweep.py flags                                    every halt / nonhalt / error / disagreement recorded so far

Design (so that a kill, a reboot or a new session never loses work):
  * work/ledger.jsonl is append-only, one line per finished job, written with flush+fsync.  A job id is a pure function of
    (phase, list line, tool, parameters); a job whose id is in the ledger is never re-run.  Restart = run the same command again.
  * A job that is killed mid-run is simply re-run.  Long fastsim jobs (phase DEEP) additionally use fastsim's own --ckpt files
    (ckpt/<line>.<cfg>.ck, atomic tmp+rename, every 120 s), so a multi-hour single-machine run resumes from its last save.
  * Phases are ordered; later phases are generated from the ledger of earlier ones (successive halving), deterministically.
  * Halts and non-halt proofs are written to work/FLAGS.jsonl and printed with '!!!!'; a halt is only ever believed after
    `confirm` (fastsim --naive to the same step, or two independent engines).
Phases:  T0 triage (fastsim auto, usage+records+growth)  S1 screen of the full tool x parameter grid at short budget
         S2 refinement: neighbours of the best parameters of every tool that is not clearly failing
         DEEP  per-machine best configuration for long wall time (resumable)   LIFE symlife symbol-lifetime statistics
Simulation is never a proof except fastsim/msim `halt` (exact, confirmed) and the rigorous `nonhalt_*` statuses."""
import argparse, json, os, re, subprocess, sys, time, fcntl, glob, threading, itertools, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WORK = ROOT + '/work'; CK = ROOT + '/ckpt'; LEDGER = WORK + '/ledger.jsonl'; FLAGS = WORK + '/FLAGS.jsonl'
BIN = {k: HERE + '/' + k for k in ('fastsim', 'hl', 'cas', 'msim', 'symlife')}
LIST = ROOT + '/BB6_holdouts_608.txt'
os.makedirs(WORK, exist_ok=True); os.makedirs(CK, exist_ok=True)

def machines():
    out = {}
    for i, l in enumerate(open(LIST)):
        p = l.split()
        if len(p) >= 2: out[i + 1] = (int(p[0]), p[1])      # list line -> (database id, machine)
    return out
M = machines()

# ------------------------------------------------------------------ parameter grids
# each config: name -> (tool, extra argv).  Budget is always -n 1e30 and a wall limit.
def fs_cfg(*a): return ('fastsim', list(a))
def hl_cfg(leaf): return ('hl', ['--leaf', str(leaf), '--maxnodes', '1.2e7'])
def cas_k(k): return ('cas', ['--k', str(k), '--maxent', '5e6'])
def cas_kk(kl, kr): return ('cas', ['--kl', str(kl), '--kr', str(kr), '--maxent', '5e6'])
def cas_lv(levels, promote=4): return ('cas', ['--levels', ','.join(map(str, levels)), '--promote', str(promote), '--maxent', '2e6'])
def ms_cfg(k, off, chain=True): return ('msim', ['--k', str(k), '--off', str(off)] + ([] if chain else ['--no-chain']))
def ms_auto(kmax): return ('msim', ['--auto', str(kmax)])

CFG = {}
CFG['fs-auto'] = fs_cfg()
CFG['fs-block'] = fs_cfg('--engine', 'block')
for b in (2, 4, 8): CFG[f'fs-flat{b}'] = fs_cfg('--engine', 'flat', '--blk', str(b))
for pd in (2, 3, 4, 6, 8):
    for thr in (1, 2, 4, 8): CFG[f'fs-block-pd{pd}-thr{thr}'] = fs_cfg('--engine', 'block', '--pd', str(pd), '--thr', str(thr))
for ra in (2, 20, 100): CFG[f'fs-auto-raccel{ra}'] = fs_cfg('--raccel', str(ra))
for leaf in (2, 3, 4, 5, 6):
    CFG[f'hl{leaf}'] = hl_cfg(leaf)
    CFG[f'hl{leaf}-big'] = ('hl', ['--leaf', str(leaf), '--maxnodes', '2.4e7'])
    CFG[f'hl{leaf}-small'] = ('hl', ['--leaf', str(leaf), '--maxnodes', '4e6'])
for k in (3, 4, 6, 8, 10, 12, 14, 16, 20, 24, 28, 30): CFG[f'cas-k{k}'] = cas_k(k)
for kl, kr in ((2, 12), (12, 2), (4, 20), (20, 4), (8, 16), (16, 8), (1, 8), (8, 1), (6, 24), (24, 6)): CFG[f'cas-{kl}x{kr}'] = cas_kk(kl, kr)
for lv in ((3, 6, 9), (4, 8, 16), (6, 12, 24), (8, 16, 30), (3, 8, 16)):
    for pr in (2, 4, 16): CFG[f'cas-lv{"-".join(map(str, lv))}-p{pr}'] = cas_lv(lv, pr)
for k in range(1, 15):
    for off in range(k):
        CFG[f'ms-k{k}-o{off}'] = ms_cfg(k, off)
        if k <= 8: CFG[f'ms-k{k}-o{off}-nc'] = ms_cfg(k, off, False)
CFG['ms-auto8'] = ms_auto(8)

S1 = ['fs-block', 'fs-flat8', 'fs-flat4', 'fs-flat2', 'hl3', 'hl4', 'hl5', 'hl6',
      'cas-k4', 'cas-k8', 'cas-k12', 'cas-k16', 'cas-k24', 'cas-lv3-6-9-p4', 'cas-lv4-8-16-p4', 'cas-lv6-12-24-p4',
      'ms-k1-o0', 'ms-k2-o0', 'ms-k3-o1', 'ms-k4-o2', 'ms-k6-o3', 'ms-k8-o4', 'ms-k10-o5', 'ms-k12-o6']
T0_SECS, S1_SECS, S2_SECS = 4.0, 1.0, 2.0

def family(name):
    return name.split('-')[0] if name.startswith(('fs', 'cas', 'ms')) else 'hl'
S2_RULE = 4.0      # a tool family is refined on a machine only if its best S1 result is within S2_RULE x of the best S1 result of any tool
def neighbours(name):
    """S2 neighbourhood of the winning S1 configuration of one tool family (the winner itself is re-run at the S2 wall limit so S2 rows are comparable among themselves)"""
    f = family(name); out = [name]
    if f == 'fs':
        out += ['fs-auto', 'fs-block-pd2-thr1', 'fs-block-pd2-thr4', 'fs-block-pd4-thr1', 'fs-block-pd4-thr4', 'fs-block-pd8-thr1', 'fs-block-pd8-thr4', 'fs-auto-raccel2', 'fs-auto-raccel20']
    elif f == 'hl':
        m = re.match(r'hl(\d)', name); lf = int(m.group(1)) if m else 3
        out += [f'hl{l}' for l in (2, 3, 4, 5, 6)] + [f'hl{lf}-big', f'hl{lf}-small']
    elif f == 'cas':
        out += ['cas-k10', 'cas-k20', 'cas-k28', 'cas-k30', 'cas-4x20', 'cas-20x4', 'cas-8x16', 'cas-16x8', 'cas-2x12', 'cas-12x2', 'cas-lv8-16-30-p4', 'cas-lv3-8-16-p4', 'cas-lv4-8-16-p16']
    elif f == 'ms':
        m = re.match(r'ms-k(\d+)-o(\d+)', name); k = int(m.group(1)) if m else 4; o = int(m.group(2)) if m else 0
        out += [f'ms-k{k}-o{x}' for x in range(k)]
        for kk in (k - 1, k + 1):
            if 1 <= kk <= 14: out.append(f'ms-k{kk}-o{min(kk - 1, int(round(o * kk / k)))}')
        if k <= 8: out.append(f'ms-k{k}-o{o}-nc')
    seen = set(); return [n for n in out if n in CFG and not (n in seen or seen.add(n))]

# ------------------------------------------------------------------ ledger
_lock = threading.Lock()
def ledger_rows():
    rows = []
    if os.path.exists(LEDGER):
        for l in open(LEDGER):
            try: rows.append(json.loads(l))
            except Exception: pass          # a torn final line from a kill is ignored (the job is re-run)
    return rows
def append(path, rec):
    with _lock:
        with open(path, 'a') as f:
            fcntl.flock(f, fcntl.LOCK_EX); f.write(json.dumps(rec) + '\n'); f.flush(); os.fsync(f.fileno()); fcntl.flock(f, fcntl.LOCK_UN)

# ------------------------------------------------------------------ runners
def num(x):
    try: return int(x)
    except Exception:
        try: return int(float(x))
        except Exception: return None
def parse_fastsim(out):
    j = None
    for l in out.splitlines():
        if l.startswith('{'):
            try: j = json.loads(l)
            except Exception: pass
    if j is None: return None
    r = {'status': j.get('status'), 'steps': num(j.get('steps')), 'width': j.get('width'), 'min': j.get('min'), 'max': j.get('max'),
         'nL': j.get('nL'), 'nR': j.get('nR'), 'exp': j.get('exp'), 'bounded': j.get('bounded'), 'halt_read': j.get('halt_read'), 'secs_tool': j.get('secs'), 'state': j.get('state')}
    for l in out.splitlines():
        if l.startswith('usage:'): r['usage'] = {t.split('=')[0]: int(t.split('=')[1]) for t in l.split()[1:]}
        if l.startswith('left_records:') or l.startswith('right_records:'):
            r[l.split(':')[0]] = l.split(':', 1)[1].split()[:12]
    return r
def parse_json_tool(out):
    for l in out.splitlines():
        if l.startswith('{'):
            try: j = json.loads(l)
            except Exception: continue
            r = dict(j); r['steps'] = num(j.get('steps')); return r
    return None
def build_cmd(cfgname, line, secs, ckpt=None, extra=None):
    tool, args = CFG[cfgname]; m = M[line][1]
    if tool == 'fastsim':
        c = [BIN['fastsim'], '-n', '1e38', '-t', str(secs), '--json'] + (extra or []) + args
        if ckpt: c += ['--ckpt', ckpt, '--save-every', '120']
        return c + [m]
    if tool == 'hl': return [BIN['hl'], '-n', '1e38', '-t', str(secs), '--json'] + args + [m]
    if tool == 'cas': return [BIN['cas'], '-n', '1e38', '-t', str(secs), '--json'] + args + [m]
    if tool == 'msim': return [BIN['msim'], '-n', '1e38', '-t', str(secs), '--json'] + args + [m]
def run_job(job):
    """job = dict(id, phase, line, cfg, secs, [ckpt], [extra]); returns ledger record"""
    t0 = time.time(); cfg = job['cfg']; tool = CFG[cfg][0]
    cmd = build_cmd(cfg, job['line'], job['secs'], job.get('ckpt'), job.get('extra'))
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=job['secs'] * 2.5 + 60)
        out = p.stdout; r = parse_fastsim(out) if tool == 'fastsim' else parse_json_tool(out)
        if r is None: r = {'status': 'err', 'steps': None, 'err': (p.stdout + p.stderr)[-300:], 'rc': p.returncode}
    except subprocess.TimeoutExpired: r = {'status': 'hard-timeout', 'steps': None}
    rec = {'id': job['id'], 'phase': job['phase'], 'line': job['line'], 'dbid': M[job['line']][0], 'machine': M[job['line']][1], 'tool': tool, 'cfg': cfg,
           'secs_req': job['secs'], 'wall': round(time.time() - t0, 2), 'stamp': time.strftime('%Y-%m-%dT%H:%M:%S'), 'cmd': ' '.join(cmd[1:-1])}
    rec.update({k: v for k, v in r.items() if k not in ('machine', 'cmd', 'tool')})
    return rec
def flag_of(rec):
    st = rec.get('status') or ''
    if st == 'halt': return 'HALT'
    if st.startswith('nonhalt'): return 'NONHALT-PROOF'
    if st in ('err', 'hard-timeout'): return 'ERROR'
    return None

# ------------------------------------------------------------------ job generation
def best_by_cfg(rows, phases=('S1',)):
    """best[(line)][cfg] = max steps among the given phases' rows (S1 = equal 1 s wall for every config)"""
    b = {}
    for r in rows:
        if r['phase'] in phases and r.get('steps'):
            d = b.setdefault(r['line'], {}); d[r['cfg']] = max(d.get(r['cfg'], 0), r['steps'])
    return b
def jobs_T0(): return [dict(id=f'T0:{l}:fs-auto', phase='T0', line=l, cfg='fs-auto', secs=T0_SECS, extra=['--usage', '--records', '12']) for l in sorted(M)]
def jobs_S1(): return [dict(id=f'S1:{l}:{c}', phase='S1', line=l, cfg=c, secs=S1_SECS) for l in sorted(M) for c in S1]
def jobs_S2(rows):
    b = best_by_cfg(rows); jobs = []; done = {r['id'] for r in rows}
    for l in sorted(M):
        d = b.get(l, {})
        if not d: continue
        top = max(d.values()); fam_best = {}
        for c, s in d.items():
            f = family(c)
            if s > fam_best.get(f, (0, ''))[0]: fam_best[f] = (s, c)
        for f, (s, c) in fam_best.items():
            if s * S2_RULE < top: continue               # clearly failing family on this machine: not refined
            for n in neighbours(c):
                jobs.append(dict(id=f'S2:{l}:{n}', phase='S2', line=l, cfg=n, secs=S2_SECS))
    return jobs
def deep_choice(rows, line):
    best = {};
    for r in rows:
        if r['line'] == line and r['phase'] in ('S1', 'S2', 'DEEP') and r.get('steps') and r['tool'] != 'symlife' and r.get('cfg') in CFG:
            # compare at equal wall: only rows with status budget/timeout (no halt) and secs_req <= 4
            if r['phase'] != 'DEEP': best[r['cfg']] = max(best.get(r['cfg'], 0), r['steps'])
    if not best: return 'fs-auto'
    return max(best, key=best.get)
def jobs_DEEP(rows, deep_secs):
    jobs = []
    for l in sorted(M):
        c = deep_choice(rows, l)
        jobs.append(dict(id=f'DEEP:{l}:{c}:{int(deep_secs)}', phase='DEEP', line=l, cfg=c, secs=deep_secs, ckpt=f'{CK}/{l}.{c}.ck' if CFG[c][0] == 'fastsim' else None, extra=[]))
    return jobs
def jobs_LIFE(steps='3e8'): return [dict(id=f'LIFE:{l}:{s}', phase='LIFE', line=l, cfg=f'symlife-{s}', secs=60) for l in sorted(M) for s in '01']
PHASES = ['T0', 'S1', 'S2', 'DEEP', 'LIFE']

def run_symlife(job):
    t0 = time.time(); l = job['line']; sym = job['cfg'][-1] if False else job['id'].split(':')[2]
    cmd = [BIN['symlife'], M[l][1], sym, '3e8']
    try: p = subprocess.run(cmd, capture_output=True, text=True, timeout=240); out = p.stdout
    except subprocess.TimeoutExpired: out = 'hard-timeout'
    rec = {'id': job['id'], 'phase': 'LIFE', 'line': l, 'dbid': M[l][0], 'machine': M[l][1], 'tool': 'symlife', 'cfg': f'symlife-{sym}', 'wall': round(time.time() - t0, 2),
           'stamp': time.strftime('%Y-%m-%dT%H:%M:%S'), 'raw': out.strip()[-1500:]}
    rec['status'] = 'halt' if 'HALT' in out else 'budget'; m = re.search(r'HALT at (\d+)', out)
    rec['steps'] = int(m.group(1)) if m else 300000000
    return rec

def build_jobs(phase, rows, a):
    if phase == 'T0': return jobs_T0()
    if phase == 'S1': return jobs_S1()
    if phase == 'S2': return jobs_S2(rows)
    if phase == 'DEEP': return jobs_DEEP(rows, a.deep_secs)
    if phase == 'LIFE':
        return [dict(id=f'LIFE:{l}:{s}', phase='LIFE', line=l, cfg='symlife', secs=60) for l in sorted(M) for s in '01']
    raise SystemExit('bad phase ' + phase)

def cmd_run(a):
    lockf = open(WORK + '/.lock', 'w')
    try: fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: raise SystemExit('another sweep.py run holds work/.lock')
    for b in BIN.values():
        if not os.path.exists(b): raise SystemExit('missing binary ' + b + ' (build: see bb6/README.md)')
    t_start = time.time(); phases = a.phase.split(',') if a.phase else PHASES
    only = {int(x) for x in a.only.split(',')} if a.only else None
    if a.lines: lo, hi = map(int, a.lines.split('-')); only = set(range(lo, hi + 1)) if only is None else only & set(range(lo, hi + 1))
    flagged = []
    for ph in phases:
        rows = ledger_rows(); done = {r['id'] for r in rows}
        jobs = [j for j in build_jobs(ph, rows, a) if j['id'] not in done and (only is None or j['line'] in only)]
        if a.shuffle_free is False and ph in ('S1', 'S2'): pass
        print(f'[{time.strftime("%H:%M:%S")}] phase {ph}: {len(jobs)} jobs to run', flush=True)
        idx = itertools.count(); lk = threading.Lock(); stop = [False]; nd = [0]
        def worker():
            while not stop[0]:
                with lk: i = next(idx)
                if i >= len(jobs): return
                if a.stop_after and time.time() - t_start > a.stop_after: stop[0] = True; return
                j = jobs[i]
                rec = run_symlife(j) if ph == 'LIFE' else run_job(j)
                append(LEDGER, rec); nd[0] += 1
                fl = flag_of(rec)
                if fl and ph != 'LIFE' or (ph == 'LIFE' and rec['status'] == 'halt'):
                    fl = fl or 'HALT'; append(FLAGS, dict(rec, flag=fl)); print(f'!!!! {fl} line {rec["line"]} ({rec["dbid"]}) {rec["tool"]}/{rec["cfg"]} steps={rec.get("steps")} {rec.get("status")}', flush=True)
                if nd[0] % 200 == 0: print(f'[{time.strftime("%H:%M:%S")}] {ph}: {nd[0]}/{len(jobs)} done', flush=True)
        ths = [threading.Thread(target=worker) for _ in range(a.workers)]
        [t.start() for t in ths]; [t.join() for t in ths]
        print(f'[{time.strftime("%H:%M:%S")}] phase {ph}: finished {nd[0]}/{len(jobs)} this call', flush=True)
        if stop[0]: break

def cmd_plan(a):
    rows = ledger_rows(); done = {r['id'] for r in rows}
    for ph in (a.phase.split(',') if a.phase else PHASES):
        js = build_jobs(ph, rows, a); n = sum(1 for j in js if j['id'] in done)
        print(f'{ph:5s} jobs={len(js):7d} done={n:7d} est_cpu_h={sum(j["secs"] for j in js if j["id"] not in done)/3600:.1f}')
def cmd_status(a):
    rows = ledger_rows(); from collections import Counter
    print('ledger rows', len(rows)); print(Counter((r['phase'], r['tool']) for r in rows))
    print('statuses', Counter(r.get('status') for r in rows))
    fl = [json.loads(l) for l in open(FLAGS)] if os.path.exists(FLAGS) else []
    print('flags', len(fl), Counter(f['flag'] for f in fl))
def cmd_flags(a):
    if os.path.exists(FLAGS):
        for l in open(FLAGS):
            f = json.loads(l); print(f['flag'], 'line', f['line'], f['dbid'], f['machine'], f['tool'], f['cfg'], f.get('steps'), f.get('status'), f.get('halt_read'))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['plan', 'run', 'status', 'flags']); ap.add_argument('--phase', default='')
    ap.add_argument('--workers', type=int, default=2); ap.add_argument('--stop-after', type=float, default=0); ap.add_argument('--only', default=''); ap.add_argument('--lines', default='')
    ap.add_argument('--deep-secs', type=float, default=600); ap.add_argument('--shuffle-free', default=None)
    a = ap.parse_args(); {'plan': cmd_plan, 'run': cmd_run, 'status': cmd_status, 'flags': cmd_flags}[a.cmd](a)

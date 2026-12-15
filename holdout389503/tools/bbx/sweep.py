#!/usr/bin/env python3
"""sweep.py -- restartable sweep orchestrator for the bbx accelerators.

  sweep.py run --name S1 --engine macro --args "--k=3 --ms=2e5 --tms=40" [--input all|prev:S0|ids:FILE] [--workers 2]
  sweep.py summary --name S1
  sweep.py status
  sweep.py checkpoint --name S1 --out DIR      compact resumable copy (see setup.sh)

Layout (ROOT=/home/claude/runs):
  sweeps/<name>/{config.json,input.ids,p0.tsv,p1.tsv,state.json,summary.md,undecided.ids,decided.tsv}
  ledger.tsv                      every machine ever decided (H / N), first decision wins
  notes/multi_undefined_halts.tsv halts of machines with >=2 undefined transitions (NOT enumerated, just noted)
  log.md                          short summary appended after every sweep
  budget.json                     CPU seconds spent per sweep (budget: 120 core-hours)
Everything is restartable: re-running `run` with the same --name resumes (workers skip completed machine ids).
"""
import argparse, json, os, subprocess, sys, time, collections, math, signal

# Paths can be overridden with environment variables (BBX_RUNS, BBX_LIST, BBX_DIR); see tools/bbx/README.md
ROOT = os.environ.get('BBX_RUNS', '/home/claude/runs')
LIST = os.environ.get('BBX_LIST', '/home/claude/data/2x6_holdouts_389503.txt')
BBX = os.environ.get('BBX_DIR', os.path.dirname(os.path.abspath(__file__)))

def load_results(d):
    res = {}
    import glob
    for f in sorted(glob.glob(os.path.join(d, 'p*.tsv'))):   # p0..pN workers, p9 = restored checkpoint
        for l in open(f):
            if not l.rstrip('\n').endswith('$'): continue
            x = l.rstrip('\n').split('\t')
            res[int(x[0])] = x
    return res

def ledger_ids():
    s = set()
    f = os.path.join(ROOT, 'ledger.tsv')
    if os.path.exists(f):
        for l in open(f): s.add(int(l.split('\t', 1)[0]))
    return s

def read_ids(f): return [int(x) for x in open(f).read().split()]

def summarize(name):
    d = os.path.join(ROOT, 'sweeps', name); cfg = json.load(open(os.path.join(d, 'config.json')))
    ids = read_ids(os.path.join(d, 'input.ids')); res = load_results(d)
    st = collections.Counter(); cpu = 0.0; ntype = collections.Counter(); ureason = collections.Counter(); hlog = collections.Counter()
    dec = []; und = []; multi = []
    lines = None
    for i in ids:
        x = res.get(i)
        if x is None: continue
        s = x[1]; st[s] += 1; cpu += float(x[3]); info = x[4]
        kv = dict(t.split('=', 1) for t in info.split() if '=' in t)
        if s == 'N': ntype[kv.get('type', '?')] += 1; dec.append(x)
        elif s == 'H':
            dec.append(x); stp = x[2]
            hlog[(len(stp) - 1) if stp.isdigit() else 999] += 1
            if int(kv.get('nu', '1')) >= 2: multi.append(x)
        else: und.append(i); ureason[kv.get('reason', '?')] += 1
    todo = [i for i in ids if i not in res]
    complete = len(todo) == 0
    # ledger / notes
    led = ledger_ids()
    with open(os.path.join(ROOT, 'ledger.tsv'), 'a') as fl:
        for x in dec:
            if int(x[0]) not in led: fl.write(f"{x[0]}\t{x[1]}\t{x[2]}\t{name}\t{cfg['engine']}\t{x[4]}\n"); led.add(int(x[0]))
    if multi:
        global LIST
        lines = [l.strip() for l in open(LIST) if l.strip()]
        os.makedirs(os.path.join(ROOT, 'notes'), exist_ok=True)
        nf = os.path.join(ROOT, 'notes', 'multi_undefined_halts.tsv'); seen = set()
        if os.path.exists(nf): seen = {int(l.split('\t', 1)[0]) for l in open(nf)}
        with open(nf, 'a') as f:
            for x in multi:
                if int(x[0]) not in seen: f.write(f"{x[0]}\t{lines[int(x[0])]}\t{x[2]}\t{x[4]}\t{name}\n")
    with open(os.path.join(d, 'decided.tsv'), 'w') as f:
        for x in dec: f.write('\t'.join(x) + '\n')
    with open(os.path.join(d, 'undecided.ids'), 'w') as f:
        for i in und: f.write(f'{i}\n')
    ran = sum(st.values()); ndec = st['H'] + st['N']
    out = [f"# Sweep {name}", f"engine `{cfg['engine']}` args `{cfg['args']}`  input={cfg['input']} ({len(ids)} machines)",
           f"status: {'COMPLETE' if complete else f'PARTIAL ({ran}/{len(ids)} done)'}",
           f"results: H={st['H']} N={st['N']} U={st['U']}  decided={ndec} ({100*ndec/max(1,ran):.3f}%)",
           f"cpu: {cpu/1000:.1f} core-s ({cpu/3.6e6:.3f} core-h);  decisions/core-hour = {ndec/max(1e-9,cpu/3.6e6):.1f};  avg {cpu/max(1,ran):.1f} ms/machine"]
    if ntype: out.append("non-halt proofs by type: " + ', '.join(f'{k}={v}' for k, v in ntype.most_common()))
    if hlog: out.append("halt step magnitude (10^k): " + ', '.join(f'{k}:{v}' for k, v in sorted(hlog.items())))
    if multi: out.append(f"NOTE: {len(multi)} halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)")
    if ureason: out.append("undecided reasons: " + ', '.join(f'{k}={v}' for k, v in ureason.most_common()))
    txt = '\n'.join(out) + '\n'
    open(os.path.join(d, 'summary.md'), 'w').write(txt)
    if complete:
        with open(os.path.join(ROOT, 'log.md'), 'a') as f: f.write(txt + '\n')
        b = os.path.join(ROOT, 'budget.json'); bj = json.load(open(b)) if os.path.exists(b) else {}
        bj[name] = cpu / 1000.0; json.dump(bj, open(b, 'w'), indent=1)
    return txt

def run(a):
    d = os.path.join(ROOT, 'sweeps', a.name); os.makedirs(d, exist_ok=True)
    cf = os.path.join(d, 'config.json')
    if os.path.exists(cf):
        cfg = json.load(open(cf)); print('resuming', a.name)
    else:
        if a.input == 'all': ids = list(range(sum(1 for l in open(LIST) if l.strip())))
        elif a.input.startswith('prev:'):
            pd = os.path.join(ROOT, 'sweeps', a.input[5:]); ids = read_ids(os.path.join(pd, 'undecided.ids'))
            led = ledger_ids(); ids = [i for i in ids if i not in led]
        elif a.input.startswith('ids:'): ids = read_ids(a.input[4:])
        else: raise SystemExit('bad --input')
        if a.skip_decided:
            led = ledger_ids(); ids = [i for i in ids if i not in led]
        open(os.path.join(d, 'input.ids'), 'w').write('\n'.join(map(str, ids)) + '\n')
        cfg = dict(name=a.name, engine=a.engine, args=a.args, input=a.input, workers=a.workers, created=time.ctime())
        json.dump(cfg, open(cf, 'w'), indent=1)
    cfg['workers'] = a.workers or cfg['workers']
    # only machines without a result in ANY p*.tsv are handed to the workers (supports restored checkpoints / worker-count changes)
    done = load_results(d); allids = read_ids(os.path.join(d, 'input.ids'))
    open(os.path.join(d, 'todo.ids'), 'w').write('\n'.join(str(i) for i in allids if i not in done) + '\n')
    procs = []
    for p in range(cfg['workers']):
        out = os.path.join(d, f'p{p}.tsv')
        base = ['--list=' + LIST, '--ids=' + os.path.join(d, 'todo.ids'), '--out=' + out, f'--part={p}', f'--nparts={cfg["workers"]}']
        extra = cfg['args'].split()
        if cfg['engine'] == 'ind': cmd = ['python3', '-I', os.path.join(BBX, 'ind.py')] + base + extra
        elif cfg['engine'] == 'd2': cmd = [os.path.join(BBX, 'd2')] + base + extra      # multi-lane direct simulator (session 5)
        elif cfg['engine'] == 'sip': cmd = ['python3', '-I', os.path.join(BBX, 'sip.py')] + base + extra    # shape-invariant prover (session 7)
        elif cfg['engine'] == 'lfar': cmd = [os.path.join(BBX, 'lfar')] + base + extra  # learned-FAR non-halting decider (session 6)
        else: cmd = [os.path.join(BBX, 'bbx'), cfg['engine']] + base + extra
        procs.append(subprocess.Popen(cmd, stderr=open(os.path.join(d, f'p{p}.log'), 'a')))
    json.dump(dict(status='running', pids=[p.pid for p in procs], started=time.ctime()), open(os.path.join(d, 'state.json'), 'w'))
    def term(*_):
        for p in procs: p.terminate()
    signal.signal(signal.SIGTERM, term); signal.signal(signal.SIGINT, term)
    for p in procs: p.wait()
    txt = summarize(a.name)
    json.dump(dict(status='finished', ended=time.ctime()), open(os.path.join(d, 'state.json'), 'w'))
    print(txt)

def checkpoint(name, out):
    """compact copy of an in-progress sweep for the repo: config, input ids, results (info kept only for decided machines)"""
    import gzip, shutil
    d = os.path.join(ROOT, 'sweeps', name); os.makedirs(out, exist_ok=True); res = load_results(d)
    shutil.copy(os.path.join(d, 'config.json'), out)
    with open(os.path.join(d, 'input.ids'), 'rb') as fi, gzip.open(os.path.join(out, 'input.ids.gz'), 'wb') as fo: shutil.copyfileobj(fi, fo)
    with gzip.open(os.path.join(out, 'results.tsv.gz'), 'wt') as f:
        for i in sorted(res):
            x = res[i]
            if 'reason=stop' in x[4]: continue          # interrupted machines are re-run on resume
            f.write('\t'.join([x[0], x[1], x[2], x[3], x[4] if x[1] != 'U' else ' '.join(t for t in x[4].split() if t.startswith('reason=')), '$']) + '\n')
    print(f'checkpoint {name}: {len(res)} results -> {out}')

def status():
    sd = os.path.join(ROOT, 'sweeps')
    for n in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
        d = os.path.join(sd, n)
        try:
            cfg = json.load(open(os.path.join(d, 'config.json'))); ids = read_ids(os.path.join(d, 'input.ids')); res = load_results(d)
            st = collections.Counter(x[1] for x in res.values())
            print(f"{n:14s} {cfg['engine']:7s} {len(res)}/{len(ids)}  H={st['H']} N={st['N']} U={st['U']}  {cfg['args']}")
        except Exception as e: print(n, 'err', e)
    b = os.path.join(ROOT, 'budget.json')
    if os.path.exists(b): print('cpu used (core-h):', sum(json.load(open(b)).values()) / 3600, 'of 120')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd')
    ap.add_argument('--name'); ap.add_argument('--engine'); ap.add_argument('--args', default=''); ap.add_argument('--input', default='all')
    ap.add_argument('--workers', type=int, default=2); ap.add_argument('--out', default=''); ap.add_argument('--skip-decided', action='store_true')
    a = ap.parse_args()
    os.makedirs(ROOT, exist_ok=True)
    if a.cmd == 'run': run(a)
    elif a.cmd == 'checkpoint': checkpoint(a.name, a.out)
    elif a.cmd == 'summary': print(summarize(a.name))
    elif a.cmd == 'status': status()

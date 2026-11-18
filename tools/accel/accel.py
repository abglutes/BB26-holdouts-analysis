#!/usr/bin/env python3
"""accel.py -- front end of the accelerator toolkit (tools/accel/).  Builds the C tools on demand.
  accel.py build                         compile hl, cas, msim (gcc -O3)
  accel.py run  MACHINE [-t 30] [--tool fastsim|hl|cas|msim|rule|auto]   run one tool; 'auto' = probe_all then continue with the winner
  accel.py probe MACHINE [-t 2]          2-second race of the portfolio (fastsim, hl3, hl5, cas6, cas9x, msim); prints steps reached by each, picks the winner
  accel.py validate [-n 3e6]             every tool vs the naive stepper on the 43 undecided machines (exactness check)
MACHINE = machine string or a catalogue number 1..54 (looked up in machines_undecided.txt / machines/NNNNNN/meta.json).
Heuristic (data: docs/ACCEL_REPORT.md): see CHOICE below; probe is the fallback and costs ~12 s."""
import subprocess, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); FS = os.path.join(HERE, '..', 'fastsim', 'fastsim')
def build():
    for c in ('hl', 'cas', 'msim'):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-o', os.path.join(HERE, c), os.path.join(HERE, c + '.c')])
    if not os.path.exists(FS): subprocess.check_call(['gcc', '-O3', '-march=native', '-o', FS, FS + '.c', '-lm'])
def machine(x):
    if x.isdigit():
        for l in open(os.path.join(HERE, 'machines_undecided.txt')):
            n, m = l.split()
            if n == x: return m
        for d in ('machines', 'work'):      # catalogued machines, else the work/ scaffold of `make machine N=`
            f = os.path.join(HERE, '..', '..', d, f'{int(x):06d}', 'meta.json')
            if os.path.exists(f): return json.load(open(f))['machine']
        raise SystemExit('machine %s not in tools/accel/machines_undecided.txt, machines/ or work/' % x)
    return x
def cmd(tool, m, t):
    T = {'fastsim': [FS, '-n', '1e30', '-t', str(t), '--json', m],
         'hl3': [HERE+'/hl', '-n', '1e30', '-t', str(t), '--leaf', '3', '--maxnodes', '1.2e7', '--json', m],
         'hl5': [HERE+'/hl', '-n', '1e30', '-t', str(t), '--leaf', '5', '--maxnodes', '1.2e7', '--json', m],
         'cas6': [HERE+'/cas', '--k', '6', '-n', '1e30', '-t', str(t), '--maxent', '1e7', '--json', m],
         'cas9x': [HERE+'/cas', '--levels', '3,6,9', '--promote', '4', '-n', '1e30', '-t', str(t), '--maxent', '4e6', '--json', m],
         'msim': [HERE+'/msim', '--auto', '6', '-n', '1e30', '-t', str(t), '--json', m]}
    return T[tool]
def run1(tool, m, t):
    p = subprocess.run(cmd(tool, m, t), capture_output=True, text=True, timeout=t*3+30)
    for l in p.stdout.splitlines():
        if l.startswith('{'): return json.loads(l)
    return {'err': p.stdout[-200:] + p.stderr[-200:]}
def probe(m, t=2):
    res = {}
    for tool in ('fastsim', 'hl3', 'hl5', 'cas6', 'cas9x', 'msim'):
        j = run1(tool, m, t); s = j.get('steps')
        res[tool] = float(s) if s else 0.0
        st = j.get('status', '')
        if st == 'halt' or st.startswith('nonhalt'): print(f'  {tool}: {st} at {s}'); 
        print(f'  {tool:8s} {res[tool]:.3g} steps in {t}s')
    best = max(res, key=res.get); print('winner:', best); return best, res
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    if a[0] == 'build': build()
    elif a[0] == 'probe': probe(machine(a[1]), float(a[a.index('-t')+1]) if '-t' in a else 2)
    elif a[0] == 'run':
        m = machine(a[1]); t = float(a[a.index('-t')+1]) if '-t' in a else 30; tool = a[a.index('--tool')+1] if '--tool' in a else 'auto'
        if tool == 'auto': tool, _ = probe(m, 2)
        print(json.dumps(run1(tool, m, t)))
    elif a[0] == 'validate':
        n = a[a.index('-n')+1] if '-n' in a else '3e6'; bad = 0
        for l in open(os.path.join(HERE, 'machines_undecided.txt')):
            num, m = l.split()
            for c in ([HERE+'/hl', '--check', '-n', n, '--leaf', '3', m], [HERE+'/cas', '--k', '5', '-n', n, m], [HERE+'/msim', '--k', '3', '--off', '1', '-n', n, '--check', m]):
                env = dict(os.environ, CAS_CHECK='1'); p = subprocess.run(c, capture_output=True, text=True, env=env, timeout=120)
                if 'CHECK OK' not in p.stdout: bad += 1; print('FAIL', num, os.path.basename(c[0]), p.stdout[-150:])
        print('validate: mismatches/missing checks =', bad); sys.exit(1 if bad else 0)

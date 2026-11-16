#!/usr/bin/env python3
"""bench.py -- run every accelerator on every machine of machines_undecided.txt with an equal wall budget; JSONL out.
usage: bench.py OUT.jsonl [secs=6] [first last] [--tools fastsim,hl,cas,msim,...]"""
import subprocess, sys, json, os, time, re
HERE = os.path.dirname(os.path.abspath(__file__)); FS = os.path.join(HERE, '..', 'fastsim', 'fastsim')
TOOLS = {
 'fastsim': lambda m, t: [FS, '-n', '1e30', '-t', str(t), '--json', m],
 'hl3':     lambda m, t: [HERE+'/hl', '-n', '1e30', '-t', str(t), '--leaf', '3', '--maxnodes', '1.2e7', '--json', m],
 'hl5':     lambda m, t: [HERE+'/hl', '-n', '1e30', '-t', str(t), '--leaf', '5', '--maxnodes', '1.2e7', '--json', m],
 'cas6':    lambda m, t: [HERE+'/cas', '--k', '6', '-n', '1e30', '-t', str(t), '--maxent', '1e7', '--json', m],
 'cas9x':   lambda m, t: [HERE+'/cas', '--levels', '3,6,9', '--promote', '4', '-n', '1e30', '-t', str(t), '--maxent', '4e6', '--json', m],
 'msim':    lambda m, t: [HERE+'/msim', '--auto', '6', '-n', '1e30', '-t', str(t), '--json', m],
}
def run(tool, mach, t):
    t0 = time.time()
    try:
        p = subprocess.run(TOOLS[tool](mach, t), capture_output=True, text=True, timeout=t*3+20)
        out = p.stdout.strip().splitlines()
        j = None
        for line in out:
            if line.startswith('{'): j = json.loads(line)
        if j is None: return {'err': (p.stdout+p.stderr)[-200:]}
        return j
    except subprocess.TimeoutExpired:
        return {'err': 'hard-timeout'}
def steps_of(j):
    for k in ('steps', 'ran_steps', 'step'):
        if k in j: 
            try: return float(j[k])
            except: pass
    return None
if __name__ == '__main__':
    out = sys.argv[1]; secs = float(sys.argv[2]) if len(sys.argv) > 2 else 6
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0; hi = int(sys.argv[4]) if len(sys.argv) > 4 else 999
    tools = list(TOOLS)
    if '--tools' in sys.argv: tools = sys.argv[sys.argv.index('--tools')+1].split(',')
    ms = [l.split() for l in open(HERE+'/machines_undecided.txt')]
    done=set()
    if os.path.exists(out):
        for l in open(out):
            d=json.loads(l); done.add((d['n'],d['tool']))
    with open(out, 'a') as f:
        for n, m in ms:
            n = int(n)
            if n < lo or n > hi: continue
            for tool in tools:
                if (n,tool) in done: continue
                j = run(tool, m, secs); s = steps_of(j) if 'err' not in j else None
                f.write(json.dumps({'n': n, 'machine': m, 'tool': tool, 'secs': secs, 'steps': s, 'raw': j}) + '\n'); f.flush()

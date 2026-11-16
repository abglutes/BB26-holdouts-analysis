#!/usr/bin/env python3
"""maxrun_accel.py -- longest exact horizon per machine: run the per-machine best accelerator (from bench JSONL) for SECS seconds.
usage: maxrun_accel.py OUT.jsonl SECS BENCH1.jsonl [BENCH2.jsonl ..] [--only 1,2,3]   (appends; skips machines already in OUT)
Any status halt / nonhalt_* is flagged on stderr and must be confirmed with fastsim --naive before it is believed."""
import json, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bench import TOOLS, run, steps_of
out, secs = sys.argv[1], float(sys.argv[2]); files = [a for a in sys.argv[3:] if a.endswith('.jsonl')]
only = set(map(int, sys.argv[sys.argv.index('--only')+1].split(','))) if '--only' in sys.argv else None
best = {}; mach = {}
for f in files:
    for l in open(f):
        d = json.loads(l); mach[d['n']] = d['machine']
        s = d['steps'] or 0
        if s > best.get(d['n'], ('', 0))[1]: best[d['n']] = (d['tool'], s)
done = set()
if os.path.exists(out): done = {json.loads(l)['n'] for l in open(out)}
with open(out, 'a') as fo:
    for n in sorted(best):
        if n in done or (only and n not in only): continue
        tool = best[n][0]; j = run(tool, mach[n], secs)
        rec = {'n': n, 'machine': mach[n], 'tool': tool, 'secs': secs, 'steps': steps_of(j), 'status': j.get('status') or j.get('err'), 'raw': j}
        fo.write(json.dumps(rec) + '\n'); fo.flush()
        st = rec['status'] or ''
        if st == 'halt' or st.startswith('nonhalt') or st == 'leafloop': print('FLAG', n, tool, st, rec['steps'], file=sys.stderr, flush=True)

#!/usr/bin/env python3
"""maxrun: time-boxed maximal fastsim run of every undecided machine (2 workers), results appended to work/maxrun/<tag>.jsonl.
usage: tools/maxrun.py TAG --secs 100 [--only 1,2,3] [--workers 2] [--stop-after 540]   (resumable: machines already in the jsonl for this TAG are skipped;
no new job is started after --stop-after seconds, so one call fits a 10 min tool limit).  A halt is reported loudly and never overwritten."""
import argparse, json, os, subprocess, sys, time, glob, concurrent.futures as cf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from bb.core import summary, FASTSIM, ensure_fastsim

ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--secs', type=float, default=100); ap.add_argument('--only', default='')
ap.add_argument('--workers', type=int, default=2); ap.add_argument('--stop-after', type=float, default=540); a = ap.parse_args()
ensure_fastsim(); out = os.path.join(ROOT, 'work', 'maxrun'); os.makedirs(out, exist_ok=True); path = os.path.join(out, a.tag + '.jsonl')
done = {json.loads(l)['n'] for l in open(path)} if os.path.exists(path) else set()
ms = []
for f in sorted(glob.glob(os.path.join(ROOT, 'machines', '*', 'meta.json'))):
    m = json.load(open(f))
    if str(m.get('status', '')).startswith('proven'): continue
    ms.append((m['index'], m['machine'], float(m.get('ran_steps') or 0)))
if a.only: keep = {int(x) for x in a.only.split(',')}; ms = [x for x in ms if x[0] in keep]
ms = [x for x in ms if x[0] not in done]; t0 = time.time()
def job(x):
    n, M, prev = x
    if time.time() - t0 > a.stop_after: return None
    t = time.time(); r = subprocess.run([FASTSIM, '-n', '1e19', '-t', '%d' % a.secs, '--usage', '--records', '20', M], capture_output=True, text=True)
    s = summary(r.stdout); s.pop('usage', None); u = summary(r.stdout).get('usage', {})
    s.update(n=n, machine=M, prev_ran=prev, wall=round(time.time() - t, 1), budget_secs=a.secs, usage_total=sum(u.values()), cells_used=len(u))
    open(path, 'a').write(json.dumps(s) + '\n')
    print('#%d %s steps=%.3e (prev %.2e, x%.2f) width=%s L/R=%s/%s' % (n, s.get('status'), s.get('steps', 0), prev, s.get('steps', 0) / prev if prev else 0, s.get('width'), s.get('left_records'), s.get('right_records')), flush=True)
    if s.get('status') == 'halt': print('!!!! HALT #%d at %d' % (n, s['steps']), flush=True)
    return s
with cf.ThreadPoolExecutor(a.workers) as ex: list(ex.map(job, ms))
print('remaining:', len([x for x in ms if x[0] not in {json.loads(l)['n'] for l in open(path)}]))

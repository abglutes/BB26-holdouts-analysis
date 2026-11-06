"""bb - command line for the BB(2,6) holdout project.   python3 -m bb <command> ...   (run from the repo root)

  show N                       compact record of machine N from machines/NNNNNN/meta.json (status, evidence, claims, files)
  machine N [triage args]      stage 0/1: lookup, halt-symbol facts, validate fastsim, triage, scaffold work/NNNNNN/meta.json
  decide N [--only a,b] [--max-cost 1|2|3] [--budget 1e10] [--secs 60] [--record]
                               run the deciders cheapest-first; stop at the first rigorous verdict (halts / nonhalting at level proven)
  deciders | stages            list the plug-ins (bb/deciders/*.py, bb/stages/*.py)
  stage NAME N [args]          run one analysis stage (triage, horizon, symlife, zoo, ...)
  add N                        add/replace machine N: work/NNNNNN/meta.json -> machines/NNNNNN/meta.json, rebuild generated/
  cat ...                      pass through to generate/catalogue.py (build, check, next, set, claim, horizon, phalt)
  site [--strict] [--out DIR]  build the project website (also done by `cat build`): generated/site/index.html
  lint                         structural checks: machine folders complete, files registered, no dead/old references
  project-summary N [N ...]    one short per-session summary for the claude.ai project, generated from meta.json (generated/project_summary.md)
  verify [N ...]               run machines/NNNNNN/proof/check.py as listed in data/verify.json (default: all)
"""
import json, os, subprocess, sys
from bb.core import *

def cmd_show(a):
    n = int(a[0]); m = catalogue_record(n)
    if not m: print('#%d is not catalogued. Next free: %s' % (n, subprocess.run([sys.executable, '-m', 'bb', 'cat', 'next'], capture_output=True, text=True, cwd=ROOT).stdout.strip())); return 1
    print('#%d %s  halt %s' % (m['index'], m['machine'], ','.join(m['halt_cells'])))
    print('status=%s evidence=%s difficulty=%s p_halt=%s ran_steps=%.2e family=%s' % (m['status'], m['evidence'], m['difficulty'], m.get('p_halt'), m['ran_steps'], m.get('zoo_family_code')))
    print('class: ' + m['class']); print('growth: ' + m['growth_law']); print('summary: ' + m['summary'][:400])
    for k in ('proven', 'computed', 'open'):
        for c in m['claims'][k][:5]: print('  [%s] %s' % (k, c[:170]))
        if len(m['claims'][k]) > 5: print('  [%s] ... +%d more (machines/%06d/meta.json)' % (k, n, len(m['claims'][k]) - 5))
    for h in m.get('horizon_log', [])[-2:]: print('  [horizon %s %.2e] %s' % (h['date'], h['steps'], h['note'][:200]))
    print('next: ' + ' | '.join(x[:160] for x in m['next_steps']))
    d = machine_dir(n); pd = proof_dir(n); print('files: ' + (', '.join(sorted(os.listdir(d))) if os.path.isdir(d) else 'none') + (' | proof/: ' + ', '.join(sorted(os.listdir(pd))) if os.path.isdir(pd) else '') + '  (machines/%06d/)' % n)
    return 0

def cmd_decide(a):
    import argparse
    ap = argparse.ArgumentParser(prog='decide'); ap.add_argument('n', type=int); ap.add_argument('--only'); ap.add_argument('--max-cost', type=int, default=3)
    ap.add_argument('--budget', default='1e10'); ap.add_argument('--secs', default='60'); ap.add_argument('--record', action='store_true'); o = ap.parse_args(a)
    M = machine_for(o.n); ctx = dict(n=o.n, budget=o.budget, secs=o.secs); only = set(o.only.split(',')) if o.only else None
    verdict = None; results = {}
    for name, mod in discover('deciders').items():
        if only and name not in only: continue
        if mod.COST > o.max_cost: continue
        if hasattr(mod, 'applies') and not mod.applies(M): continue
        r = mod.run(M, ctx); results[name] = dataclasses.asdict(r)
        print('%-20s cost %d  %-10s %-11s %s' % (name, mod.COST, r.verdict, r.level, r.detail))
        if r.verdict != 'unknown' and r.level == 'proven': verdict = (name, r); break
    wd = os.path.join(ROOT, 'work', '%06d' % o.n); os.makedirs(wd, exist_ok=True)
    json.dump(results, open(os.path.join(wd, 'decisions.json'), 'w'), indent=1, default=str)
    if verdict:
        name, r = verdict; st = 'proven-halting' if r.verdict == 'halts' else 'proven-nonhalting'
        print('\nDECIDED by %s: %s' % (name, st))
        cmd = [sys.executable, '-m', 'bb', 'cat', 'set', str(o.n), 'status=' + st, 'evidence=proven']
        if o.record and catalogue_record(o.n):
            subprocess.check_call(cmd, cwd=ROOT); subprocess.check_call([sys.executable, '-m', 'bb', 'cat', 'claim', str(o.n), 'proven', '%s: %s' % (name, r.detail)], cwd=ROOT)
        else: print('record with: ' + ' '.join(cmd[2:]) + ('   (machine not catalogued: use `bb add %d` first)' % o.n if not catalogue_record(o.n) else '   or rerun with --record'))
    else: print('\nno rigorous decision; see docs/PIPELINE.md for the next step')
    return 0

def cmd_list(kind):
    for name, mod in discover(kind).items(): print('%-20s cost %s  %s' % (name, getattr(mod, 'COST', '-'), getattr(mod, 'DOC', None) or getattr(mod, 'HELP', '')))
    return 0

def cmd_verify(a):
    spec = verify_spec(); ns = [str(x) for x in a] or sorted(spec, key=int); ensure_fastsim(); bad = 0
    for n in ns:
        chk = os.path.join(proof_dir(int(n)), 'check.py'); sp = spec.get(n, {}); args = [x.replace('{FASTSIM}', FASTSIM) for x in sp.get('args', [])]
        r = subprocess.run([sys.executable, chk] + args, capture_output=True, text=True, env=dict(os.environ, **sp.get('env', {})), cwd=ROOT)
        print('#%-5s %s  %s' % (n, 'ok  ' if r.returncode == 0 else 'FAIL', (r.stdout.strip().splitlines() or [''])[-1][:100])); bad += r.returncode != 0
    return 1 if bad else 0

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    c, rest = a[0], a[1:]
    if c == 'show': return cmd_show(rest)
    if c == 'machine': return discover('stages')['triage'].run(rest)
    if c == 'decide': return cmd_decide(rest)
    if c == 'deciders': return cmd_list('deciders')
    if c == 'stages': return cmd_list('stages')
    if c == 'stage': return discover('stages')[rest[0]].run(rest[1:])
    if c == 'add':
        w = os.path.join(ROOT, 'work', '%06d' % int(rest[0]), 'meta.json'); return subprocess.call([sys.executable, '-m', 'bb', 'cat', 'add', w], cwd=ROOT)
    if c == 'cat':
        sys.argv = ['catalogue'] + rest; import runpy; runpy.run_module('generate.catalogue', run_name='__main__'); return 0
    if c == 'verify': return cmd_verify(rest)
    if c == 'project-summary': import bb.summary; return bb.summary.run(rest)
    if c == 'site': import generate.site as S; o = rest[rest.index('--out') + 1] if '--out' in rest else os.path.join(ROOT, 'generated', 'site'); S.build(o, '--strict' in rest); return 0
    if c == 'lint': import bb.lint; return bb.lint.main(rest)
    print(__doc__); return 1

if __name__ == '__main__': sys.exit(main())

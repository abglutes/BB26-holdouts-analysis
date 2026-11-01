"""Decider: re-run the machine's own checker (machines/NNNNNN/proof/check.py) and report what the catalogue claims it supports."""
import os, subprocess, sys
from bb.core import *

NAME = 'proof_check'
COST = 2
DOC = 'runs machines/NNNNNN/proof/check.py with the quick arguments from data/verify.json; passing + catalogue status proven-nonhalting -> nonhalting at level proof-draft'

def run(M, ctx):
    n = ctx.get('n')
    if n is None: return Result('unknown', 'evidence', 'needs a list line number')
    chk = os.path.join(proof_dir(n), 'check.py')
    if not os.path.exists(chk): return Result('unknown', 'evidence', 'no machines/%06d/proof/check.py' % n)
    spec = verify_spec().get(str(n), {}); args = [a.replace('{FASTSIM}', FASTSIM) for a in spec.get('args', [])]
    env = dict(os.environ, **spec.get('env', {}))
    ensure_fastsim()
    r = subprocess.run([sys.executable, chk] + args, capture_output=True, text=True, env=env, cwd=ROOT)
    tail = (r.stdout.strip().splitlines() or [''])[-1]
    if r.returncode != 0: return Result('unknown', 'evidence', 'checker FAILED (exit %d): %s' % (r.returncode, tail), {'stderr': r.stderr[-500:]})
    rec = catalogue_record(n)
    if rec and rec['status'] == 'proven-nonhalting': return Result('nonhalting', 'proof-draft', 'checker passed; catalogue: proof-draft (%s). Paper proof in machines/%06d/proof/proof.md' % (tail, n))
    if rec and rec['status'] == 'proven-halting': return Result('halts', 'proven', 'checker passed (%s)' % tail)
    return Result('unknown', 'evidence', 'checker passed (%s) - structure only, no proof' % tail)

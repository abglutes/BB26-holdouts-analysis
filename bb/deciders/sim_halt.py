"""Decider: exact simulation with fastsim.  A halt is a complete proof; a translated cycler is a complete non-halting proof of that pattern."""
import re
from bb.core import *

NAME = 'sim_halt'
COST = 1
DOC = 'fastsim to ctx[budget] steps: status=halt -> halts (confirmed by the naive engine when feasible); nonhalt_translated_cycler -> nonhalting; otherwise unknown + horizon reached'

def run(M, ctx):
    budget = str(ctx.get('budget', '1e10')); secs = str(ctx.get('secs', 60))
    out = fastsim(['-n', budget, '-t', secs, '--usage'], M)
    s = summary(out)
    if s.get('status') == 'halt':
        n = s['steps']; conf = ''
        if n <= 6e9:
            o2 = fastsim(['--naive', '--no-detect', '-n', str(n + 1)], M, timeout=900); s2 = summary(o2)
            conf = '; naive engine %s' % ('AGREES (steps %d)' % s2['steps'] if s2.get('status') == 'halt' and s2['steps'] == n else 'DISAGREES: %s' % s2)
            if not (s2.get('status') == 'halt' and s2['steps'] == n): return Result('unknown', 'evidence', 'fast halt not confirmed' + conf, s)
        return Result('halts', 'proven', 'halt at step %d reading %s, pos %s extent [%s,%s]%s. Also confirm with an independent simulator (see machines/000014/proof/check.py).' % (n, s.get('halt_read'), s.get('pos'), s.get('min'), s.get('max'), conf), s)
    if s.get('status') == 'nonhalt_translated_cycler':
        return Result('nonhalting', 'proven', 'translated cycler detected at step %d' % s.get('steps', 0), s)
    return Result('unknown', 'evidence', 'no halt to %.3e steps (%s); width exponent %s' % (s.get('steps', 0), s.get('status'), s.get('width_exponent')), s)

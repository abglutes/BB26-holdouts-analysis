"""Decider: the halt cell can never be reached by a static argument (halt state never entered, or halt symbol never writable)."""
from bb.core import *

NAME = 'static_unreachable'
COST = 1
DOC = 'proves non-halting when every halt cell (state s reading symbol c) is statically unreachable: s is never entered, or c is never written (and c != blank)'

def run(M, ctx):
    tab, S, K = parse(M)
    entered = {0} | {v[2] for v in tab.values() if v}
    written = {0} | {v[0] for v in tab.values() if v}
    halts = [(s, c) for (s, c), v in sorted(tab.items()) if v is None]
    if not halts: return Result('unknown', 'evidence', 'no halt cell: machine never halts by construction (not a holdout)')
    dead = [(s, c) for (s, c) in halts if s not in entered or c not in written]
    if len(dead) == len(halts):
        return Result('nonhalting', 'proven', 'every halt cell is unreachable: ' + ', '.join('%s (%s)' % (cell_name(s, c), 'state never entered' if s not in entered else 'symbol never written') for s, c in dead))
    return Result('unknown', 'evidence', 'halt cell(s) statically reachable: ' + ', '.join(cell_name(s, c) for s, c in halts))

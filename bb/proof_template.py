#!/usr/bin/env python3
"""TEMPLATE for machines/NNNNNN/proof/check.py (copy it there; fix the three-level `..` in sys.path stays the same).   NOT runnable until the TODOs are filled.
Conventions (each one cost a session once):
  * sections are numbered '0', '1', ...; quiet mode prints one summary line per section, so a section with 0 checks shows up as VACUOUS (and fails).
  * every rule is tested for BOTH parities / every residue class of every parameter (c.residues) AND in the negative direction (wrong parity, wrong prefix, just outside
    the domain must halt or fail).  #36: my first negative check assumed odd n failed; the rule held with floor(n/2).
  * rules come from a GRID of abstract configurations run with the naive stepper (grid), never from the orbit; include 0/1/empty values.
  * pass lemmas are inductions: macro_run + skeleton_report (constant skeleton and jumps == sub-calls).  A skeleton that GROWS means a missing sub-lemma.
  * a grid is a regression test of a paper argument, not the argument.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = 'TODO'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()

# family(n, v) -> (tape digit string, offset of its first cell, head position, state letter);   rule(n, v) -> (steps, tape string expected at the arrival cell)
def family(n, v): return ('TODO', 0, 0, 'A')
def rule(n, v): return (0, 'TODO')

CK.section('0 ground truth')            # naive run: halt cell never read, orbit hits the family at the expected time
# check('0 naive 3e6 steps: halt cell never read', ...)

CK.section('1 macro rule on a grid')
ns = [1, 2, 3, 4, 5, 6]; vs = list(range(0, 64))          # degenerate values and BOTH parities
CK.residues('1 n', ns, 2); CK.residues('1 v', vs, 2)
R = grid(M, family, [(n, v) for n in ns for v in vs], side=-1, bound=-2)
for (n, v), a in R.items():
    st, tp = rule(n, v); check('1 rule n=%d v=%d' % (n, v), a.kind == 'ARR' and a.steps == st and a.tape == tp, a)

CK.section('2 negative checks')         # which parameter values must FAIL / HALT, tested on the complement as well
# for (n, v) in ...: check('2 excluded n=%d v=%d halts' % (n, v), arrive(...).kind == 'HALT')

CK.section('3 pass lemma by macro-jump skeleton')
# def lemma(t, pos, q, T): ... return (cost, {cell: symbol}, new_pos, new_q, label) or None
# series = [(m, macro_run(M, tape(m), 0, 0, 'A', lemma, side=-1).explicit) for m in range(3, 33, 2)]
# skeleton_report(CK, 'pass', series)

CK.section('4 orbit vs fastsim')
if FS: pass                              # records / --at snapshots against the closed form (parse_records, parse_at)
sys.exit(CK.summary())

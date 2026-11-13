#!/usr/bin/env python3
"""Holdout #50 - law checker (rebuilt 2026-11-12 from the 2026-11-10 session summary; the original staged files were never pushed).
1RB3LA4RA0LB2LA3RA_2LA2LA5RA4LB0LA---   (halt cell B5)

Cubic-time bouncer with a doubling hierarchy; no macro rule is known.  What is checked:
 (1) the left record times t_1, t_2, ... satisfy t_{n+3} - 3t_{n+2} + 3t_{n+1} - t_n = 12 (third differences) EXCEPT for a transient (indices 0..5) and
     triples (2^k+16, 16, -(2^k+8)) at third-difference index i_k = 2^(k-1) + k - 4  (k >= 4), over 3000 fastsim left records (t up to ~5e10);
 (2) table facts: symbol 5 is written only by B2 = 5RA, the halt cell is B5, B enters only from A0 (1RB), A3 (0LB) and B3 (4LB);
 (3) the context 'B2 executed with a 3 on its right' (A then reads 3, A3=0LB steps back onto the new 5 in state B) never occurs in 6e6 naive steps
     (right neighbour in {0,2,4}); B3 never sees a 5 on its left.
Status: LAW only.  Nothing is proved: inner mechanism, right-record law (pairs (t,t+1)) and the halting reduction for all time are open.
Usage: python3 check.py [--fastsim PATH] [--quick]
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3LA4RA0LB2LA3RA_2LA2LA5RA4LB0LA---'
CK = Checker(); quick = '--quick' in sys.argv; FS = fs_arg()
T = table(M)
CK.section('1 table facts')
CK.check('1 halt cell is B5 only', [k for k, v in T.items() if v is None] == [(1, 5)])
CK.check('1 symbol 5 is written only by B2 = 5RA (state A, move right)', [(k, v) for k, v in T.items() if v and v[0] == 5] == [((1, 2), (5, 1, 0))])
CK.check('1 B is entered only from A0 (1RB), A3 (0LB) and B3 (4LB)', sorted(k for k, v in T.items() if v and v[2] == 1) == [(0, 0), (0, 3), (1, 3)])
CK.section('2 halting contexts in 6e6 naive steps')
if not quick:
    tp = defaultdict(int); pos = q = 0; b2 = defaultdict(int); b3 = defaultdict(int); halted = False
    for n in range(6 * 10**6):
        s = tp.get(pos, 0)
        if q == 1 and s == 2: b2[tp.get(pos + 1, 0)] += 1
        if q == 1 and s == 3: b3[tp.get(pos - 1, 0)] += 1
        r = T[(q, s)]
        if r is None: halted = True; break
        tp[pos] = r[0]; pos += r[1]; q = r[2]
    CK.check('2 no halt in 6e6 steps', not halted)
    CK.check('2 B2 right neighbour only in {0,2,4} (counts %s); never 3' % dict(b2), set(b2) <= {0, 2, 4} and b2[3] == 0 and sum(b2.values()) > 1000)
    CK.check('2 B3 never has a 5 on its left (counts %s)' % dict(b3), b3[5] == 0 and sum(b3.values()) > 100)
else: CK.check('2 (skipped: --quick)', True)
CK.section('3 left record third differences over 3000 records (needs --fastsim)')
if FS and not quick:
    o = fs(FS, M, ['-n', '2e11', '--records', 3000]); left, right = parse_records(o); t = [tt for p, tt in left]
    CK.check('3 3000 left records present, record -k at k-th position', len(t) >= 3000 and all(p == -(i + 1) for i, (p, tt) in enumerate(left[:3000])))
    d3 = [t[i + 3] - 3*t[i + 2] + 3*t[i + 1] - t[i] for i in range(len(t) - 3)]
    exp = {i: 12 for i in range(len(d3))}
    for i in range(0, 6): exp[i] = d3[i]                      # transient (not predicted)
    k = 4
    while 2**(k - 1) + k - 4 + 2 < len(d3):
        i = 2**(k - 1) + k - 4; exp[i], exp[i + 1], exp[i + 2] = 2**k + 16, 16, -(2**k + 8); k += 1
    bad = [(i, d3[i], exp[i]) for i in range(len(d3)) if d3[i] != exp[i]]
    CK.check('3 d3 = 12 except the transient and triples (2^k+16, 16, -(2^k+8)) at i_k=2^(k-1)+k-4, k=4..%d (%d third differences)' % (k - 1, len(d3)), not bad and k - 1 >= 11, bad[:3])
    CK.check('3 the transient is only indices 0..5 (values %s)' % d3[:6], d3[6] == 12 and d3[7] == 12)
else: CK.check('3 (skipped: no --fastsim or --quick)', True)
sys.exit(CK.summary())

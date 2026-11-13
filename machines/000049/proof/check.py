#!/usr/bin/env python3
"""Holdout #49 - checker (rebuilt 2026-11-12 from the 2026-11-10 session summary; the original staged files were never pushed).
1RB3LA0LB4RA1RA0LA_2LA3RB1LB3RB5LA---   (halt cell B5)

F(m) = [A:0] 3^m 2   (head in A on a blank cell, everything left blank, then 3^m 2, then blank).
First-arrival rules (naive stepper on a grid of abstract configurations):
    m odd :  F(m) -> F(m+2) in (2^(m+5) - 6m - 7)/3 steps         (first move to the left of the start cell)
    m even >= 2 :  the run from F(m) HALTS (state B reading 5 on cell m+1) after (2^(m+5) - 3m + 1)/3 steps; its first left arrival is `0 3^(m+1) 5`
Orbit: the blank tape reaches F(1) at step 3 (left record -1); left record -n is F(2n-1) at t_n = (4^(n+2) - 18n^2 + 15n - 34)/9 ;
right record n+1 at t_n + 2n + 3.  Odd m stays odd under m -> m+2, so the orbit never meets an even m.
Status of this checker: LAW + conditional theorem (rules for all odd m imply never halts).  The 2026-11-10 paper proof of the rules (increment rules of the
base-2 counter, cost 2k+3/3/4, phase (2^(m+1)-2) mod 3) was in files that were lost; it is NOT re-derived here.
Usage: python3 check.py [--fastsim PATH] [--quick]
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3LA0LB4RA1RA0LA_2LA3RB1LB3RB5LA---'
CK = Checker(); quick = '--quick' in sys.argv; FS = fs_arg()
F = lambda m: '0' + '3'*m + '2'
fam = lambda m: (F(m), 0, 0, 'A')
step = lambda m: (2**(m+5) - 6*m - 7) // 3
hal = lambda m: (2**(m+5) - 3*m + 1) // 3
tL = lambda n: (4**(n+2) - 18*n*n + 15*n - 34) // 9

CK.section('1 odd m: F(m) -> F(m+2)')
odd = list(range(1, 16, 2)); R = grid(M, fam, odd, side=-1, bound=0)
CK.check('1 tape F(m+2), state A, steps (2^(m+5)-6m-7)/3 for odd m <= 15 (all (2^(m+5)-6m-7) divisible by 3)', all(R[(m,)].kind == 'ARR' and R[(m,)].state == 'A' and R[(m,)].tape == F(m+2) and R[(m,)].steps == step(m) and (2**(m+5) - 6*m - 7) % 3 == 0 for m in odd))
CK.section('2 even m: halting time and first arrival (negative for the family)')
ev = list(range(2, 17, 2)); R = grid(M, fam, ev, side=-1, bound=0)
CK.check('2 even m: first left arrival is 0 3^(m+1) 5 in state A (leaves the family F)', all(R[(m,)].kind == 'ARR' and R[(m,)].tape == '0' + '3'*(m+1) + '5' for m in ev))
T = table(M); ok = True; info = ''
for m in ev:
    tp = mk(F(m)[0:], 0); pos = 0; q = 0; n = 0
    while n < 10**8:
        r = T[(q, tp.get(pos, 0))]
        if r is None: break
        tp[pos] = r[0]; pos += r[1]; q = r[2]; n += 1
    else: ok = False
    if not (r is None and n == hal(m) and pos == m + 1 and q == 1 and tp.get(pos, 0) == 5): ok = False; info = (m, n, pos, q)
CK.check('2 even m in 2..16: halts in B reading 5 on cell m+1 after exactly (2^(m+5)-3m+1)/3 steps', ok, info)
CK.residues('1/2 m mod 2 over the tested parameters', odd + ev, 2)
CK.section('3 closed form along the orbit (exact integers)')
t = 3; okc = True
for n in range(1, 3000):
    okc &= (t == tL(n)); t += step(2*n - 1)
CK.check('3 t_{n+1} = t_n + step(2n-1) reproduces (4^(n+2)-18n^2+15n-34)/9 for n < 3000; odd m stays odd', okc)
CK.section('4 orbit vs naive stepper from the blank tape')
tp = defaultdict(int); pos = q = n = mn = mx = 0; Lr = {}; Rr = {}
while len(Lr) < 11 and n < 10**7:
    r = T[(q, tp.get(pos, 0))]; tp[pos] = r[0]; pos += r[1]; q = r[2]; n += 1
    if pos < mn: mn = pos; Lr[-mn] = (n, q, dense(tp, mn))
    if pos > mx: mx = pos; Rr[mx] = n
CK.check('4 left records 1..11: step t_n, state A, tape F(2n-1)', all(k in Lr and Lr[k] == (tL(k), 0, F(2*k - 1)) for k in range(1, 12)), Lr.get(1))
CK.check('4 right record n+1 at t_n + 2n + 3 for n = 1..10', all(Rr.get(k + 1) == tL(k) + 2*k + 3 for k in range(1, 11)), [(k + 1, Rr.get(k + 1)) for k in range(1, 4)])
CK.section('5 fastsim records (needs --fastsim)')
if FS and not quick:
    o = fs(FS, M, ['-n', '1e10', '--records', 40]); left, right = parse_records(o)
    CK.check('5 left records of fastsim (%d) equal t_n' % len(left), len(left) >= 16 and all(tL(-p) == tt for p, tt in left), left[:2])
    CK.check('5 right records n+1 at t_n+2n+3 (%d records)' % len(right), all(tL(p - 1) + 2*(p - 1) + 3 == tt for p, tt in right if 2 <= p <= len(left)), right[:3])
    s = parse_at(fs(FS, M, ['-n', tL(15) + 1, '--at', tL(15), '--dense']))
    CK.check('5 snapshot n=15 at step %d is F(29), head A on the left edge' % tL(15), s is not None and s['state'] == 'A' and s['pos'] == s['lo'] == -15 and s['word'] == F(29), s and (s['state'], s['pos'], s['word'][:40]))
else: CK.check('5 (skipped: no --fastsim or --quick)', True)
sys.exit(CK.summary())

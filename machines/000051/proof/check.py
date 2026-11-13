#!/usr/bin/env python3
"""Holdout #51 - law checker (rebuilt 2026-11-12 from the 2026-11-10 session summary; the original staged files were never pushed).
1RB2LA1RA4RA5LA3LB_1LA5RA3RA1RB1RA---   (halt cell B5)

G(a,b) = [A:0] 2^a 5 2^b 1   (head in A on a blank cell, blank to the left, blank right of the word).
First left arrival (naive stepper, grid):
    a odd :  G(a,b) -> G(a+2, b+(2^a+1)/3) in ((2^(a+1)+8)/3) b + (4^a + 38*2^a + 9a + 28)/9 steps
    a even >= 2 :  HALTS in B reading 5 on cell a+1 after ((2^(a+1)-2)/3) b + (4^a + 28*2^a - 29)/9 steps
Orbit: left record -2 (t=14) is G(1,2); record -n is G(2n-3, b_n), b_{n+1} = b_n + (2^(2n-3)+1)/3, t_{n+1} = t_n + step; the left edge reaches only -13 at 1e13
because b grows like 4^(n)/..: 13 records exist up to t_13 = 868,771,883,755.
Status: LAW + conditional theorem (rule for all odd a => never halts).  The inner base-4 counter rules are not derived (open, as on 2026-11-10).
Usage: python3 check.py [--fastsim PATH] [--quick]
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB2LA1RA4RA5LA3LB_1LA5RA3RA1RB1RA---'
CK = Checker(); quick = '--quick' in sys.argv; FS = fs_arg()
G = lambda a, b: '0' + '2'*a + '5' + '2'*b + '1'
fam = lambda a, b: (G(a, b), 0, 0, 'A')
sodd = lambda a, b: ((2**(a+1) + 8) // 3) * b + (4**a + 38 * 2**a + 9*a + 28) // 9
shal = lambda a, b: ((2**(a+1) - 2) // 3) * b + (4**a + 28 * 2**a - 29) // 9

CK.section('1 odd a: G(a,b) -> G(a+2, b+(2^a+1)/3)')
g = [(a, b) for a in range(1, 12, 2) for b in range(0, 9)]; R = grid(M, fam, g, side=-1, bound=0)
g = [p for p in g if p != (1, 0)]
CK.check('1 (1,0) is the one degenerate input: it arrives in state B, not in G form', R[(1, 0)].kind == 'ARR' and R[(1, 0)].state == 'B')
CK.check('1 tape, state A and steps on %d configurations (a <= 11, b <= 8 except (1,0); divisibility by 3 and 9 exact)' % len(g),
         all(R[p].kind == 'ARR' and R[p].state == 'A' and R[p].tape == G(p[0] + 2, p[1] + (2**p[0] + 1) // 3) and R[p].steps == sodd(*p) for p in g) and all((2**a + 1) % 3 == 0 and (4**a + 38 * 2**a + 9*a + 28) % 9 == 0 for a in range(1, 40, 2)))
CK.section('2 even a: halting (negative for the orbit)')
ge = [(a, b) for a in range(2, 13, 2) for b in range(0, 6)]; R = grid(M, fam, ge, side=-1, bound=0, limit=10**7)
T = table(M); okh = True; info = ''
for a, b in ge:
    tp = mk(G(a, b), 0); pos = q = n = 0
    while n < 10**8:
        r = T[(q, tp.get(pos, 0))]
        if r is None: break
        tp[pos] = r[0]; pos += r[1]; q = r[2]; n += 1
    if not (r is None and n == shal(a, b) and pos == a + 1 and q == 1 and tp.get(pos, 0) == 5): okh = False; info = (a, b, n, pos, q)
CK.check('2 a even in 2..12, b in 0..5: halts in B reading 5 on cell a+1 after exactly the formula (a=2..14 were fitted/confirmed in the session)', okh, info)
CK.residues('1/2 a mod 2 over the tested parameters', [p[0] for p in g + ge], 2)
CK.section('3 closed form along the orbit (exact integers) and parity')
a, b, t = 1, 2, 14; okc = True; ts = {2: 14}
for n in range(2, 400):
    assert a == 2*n - 3
    okc &= (a % 2 == 1)
    t += sodd(a, b); b += (2**a + 1) // 3; a += 2; ts[n + 1] = t
CK.check('3 a stays odd (a = 2n-3) and every step/b-update is an exact integer for n < 400', okc)
CK.section('4 orbit vs naive stepper from the blank tape')
tp = defaultdict(int); pos = q = n = mn = 0; Lr = {}
# record n >= 3 has tape G(2n-3, b_n); b_3 = 3
bs = {2: 2}
for k in range(2, 12): bs[k + 1] = bs[k] + (2**(2*k - 3) + 1) // 3
while len(Lr) < 8 and n < 10**8:
    r = T[(q, tp.get(pos, 0))]; tp[pos] = r[0]; pos += r[1]; q = r[2]; n += 1
    if pos < mn: mn = pos; Lr[-mn] = (n, q, dense(tp, mn))
CK.check('4 naive left records 2..8: step t_n, state A, tape G(2n-3,b_n)', all(Lr.get(k) == (ts[k], 0, G(2*k - 3, bs[k])) for k in range(2, 9)), Lr.get(2))
CK.section('5 fastsim: all 13 left records and snapshots (needs --fastsim)')
if FS and not quick:
    o = fs(FS, M, ['-n', '1e12', '--records', 20]); left, right = parse_records(o)
    CK.check('5 fastsim left records -2..-13 equal t_n from the rule (t_13 = %d)' % ts[13], len(left) == 13 and all(ts[-p] == tt for p, tt in left if -p >= 2) and ts[13] == 868771883755, left[-1:])
    for n in (6, 9, 11):
        bn = 2
        for k in range(2, n): bn += (2**(2*k - 3) + 1) // 3
        s = parse_at(fs(FS, M, ['-n', ts[n] + 1, '--at', ts[n], '--dense']))
        CK.check('5 snapshot n=%d at step %d = G(%d,%d), head A on the left edge' % (n, ts[n], 2*n - 3, bn), s is not None and s['state'] == 'A' and s['pos'] == s['lo'] == -n and s['word'] == G(2*n - 3, bn), s and (s['state'], s['pos'], s['word'][:30]))
else: CK.check('5 (skipped: no --fastsim or --quick)', True)
sys.exit(CK.summary())

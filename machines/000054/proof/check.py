#!/usr/bin/env python3
"""Holdout #54 - verified-law checker.   1RB3RA4LB1LA1LB3LB_2LA5RB---4LA3RA4RB   (halt cell B2)

Left arrivals (head in A on a fresh blank cell, left edge) alternate between
    X(a,b) = 0 1^a 4 1^b 4      and      Y(a,b) = 0 1^a 4 1^b.
Macro rules (exact, found with the naive stepper on a grid of abstract configurations, NOT from the orbit):
    R1  X(3m,b) -> Y(b+2m, m+2)      in (2m+4)b + 2m^2 + 18m + 7 steps
    R2  Y(3m,b) -> X(b+2m+1, m+1)    in (2m+4)b + 2m^2 + 20m + 13 steps
Orbit: X_n = X(3n,n) -> Y_n = Y(3n,n+2) -> X_{n+1}, entered from the blank tape at X_0 = X(0,0) after 5 steps; left record k=2n+1 (X_n), 2n+2 (Y_n).
Round time X_n -> X_{n+1}: 8n^2 + 50n + 28.  t(X_n) = 5 + sum_{i<n}(8i^2+50i+28).
What this does NOT prove: R1/R2 are grid-checked, the inner multi-level sweep mechanism is not derived, so this is verified-law, not a proof.
Conditional theorem: if R1 and R2 hold for all (m,b) then the machine never halts (every pass ends in the next left arrival).
Usage: python3 check.py [--fastsim PATH] [--quick]     exit 0 = all checks passed
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3RA4LB1LA1LB3LB_2LA5RB---4LA3RA4RB'
CK = Checker(); ok = CK.ok
quick = '--quick' in sys.argv; FS = fs_arg()
def fam(a, b, e): return ('0' + '1'*a + '4' + '1'*b + ('4' if e else ''), 0, 0, 'A')
def T1(m, b): return (2*m+4)*b + 2*m*m + 18*m + 7
def T2(m, b): return (2*m+4)*b + 2*m*m + 20*m + 13
def tX(n): return 5 + sum(8*i*i + 50*i + 28 for i in range(n))
def tY(n): return tX(n) + T1(n, n)

CK.section('1 rule R1: X(3m,b) -> Y(b+2m,m+2), grid m<=%d, b<=%d (naive stepper)' % (24, 40))
grid1 = [(3*m, b, 1) for m in range(0, 25) for b in range(0, 41)]
R = grid(M, fam, grid1, side=-1, bound=0)
bad = [p for p in grid1 if not (R[p].kind == 'ARR' and R[p].state == 'A' and R[p].steps == T1(p[0]//3, p[1]) and R[p].tape == '0' + '1'*(p[1] + 2*(p[0]//3)) + '4' + '1'*(p[0]//3 + 2))]
CK.check('1 R1 tape and step count on %d configurations' % len(grid1), not bad, bad[:3])
CK.section('2 rule R2: Y(3m,b) -> X(b+2m+1,m+1)')
grid2 = [(3*m, b, 0) for m in range(0, 25) for b in range(0, 41)]
R = grid(M, fam, grid2, side=-1, bound=0)
bad = [p for p in grid2 if not (R[p].kind == 'ARR' and R[p].state == 'A' and R[p].steps == T2(p[0]//3, p[1]) and R[p].tape == '0' + '1'*(p[1] + 2*(p[0]//3) + 1) + '4' + '1'*(p[0]//3 + 1) + '4')]
CK.check('2 R2 tape and step count on %d configurations' % len(grid2), not bad, bad[:3])
CK.section('3 negative: a not = 0 mod 3 leaves the family (head arrives in state B)')
CK.residues('3 a mod 3 over the positive (R1/R2) and negative grids together', [a for a in range(0, 25)], 3)
neg = [(a, b, e) for a in range(1, 25) if a % 3 for b in range(0, 8) for e in (0, 1)]
R = grid(M, fam, neg, side=-1, bound=0)
bad = [p for p in neg if not (R[p].kind == 'ARR' and R[p].state == 'B')]
CK.check('3 every a%%3 in {1,2} input arrives in B, not in A (%d configs; none halts)' % len(neg), not bad, bad[:3])
CK.section('4 closed form: composition of R1, R2 along the orbit, exact integers')
okc = True
for n in range(0, 3000):
    a1, b1 = 3*n + 0, n          # X_n
    ya, yb = b1 + 2*n, n + 2     # R1 output
    # R2 on Y(3m,b) needs ya = 3m: here ya = 3n, m = n, b = n+2
    xn_a, xn_b = (n + 2) + 2*n + 1, n + 1   # R2 output = X(3n+3, n+1) = X_{n+1}
    okc &= (ya == 3*n and xn_a == 3*(n+1) and xn_b == n + 1 and T1(n, n) + T2(n, n+2) == 8*n*n + 50*n + 28)
CK.check('4 X_n -> Y_n -> X_{n+1} closes and the round time is 8n^2+50n+28 for n < 3000', okc)
CK.section('5 orbit vs naive stepper from the blank tape')
L = {}; t = mk('', 0); T = table(M); pos = 0; q = 0; mn = 0; step = 0; exp = []
for n in range(0, 12):
    exp += [(2*n + 1, tX(n), '0' + '1'*(3*n) + '4' + '1'*n + '4'), (2*n + 2, tY(n), '0' + '1'*(3*n) + '4' + '1'*(n+2))]
seen = {}
tp = defaultdict(int)
while len(seen) < len(exp) and step < 10**7:
    r = T[(q, tp.get(pos, 0))]
    if r is None: break
    tp[pos] = r[0]; pos += r[1]; q = r[2]; step += 1
    if pos < mn:
        mn = pos; seen[-mn] = (step, q, dense(tp, mn))
CK.check('5 naive run: left records k=1..%d at the predicted step, in state A, with the predicted tape' % len(exp),
         all(k in seen and seen[k][0] == t_ and seen[k][1] == 0 and seen[k][2] == w for k, t_, w in exp), [(k, seen.get(k)) for k, _, _ in exp][:2])
CK.section('6 fastsim: all left records and tape snapshots (needs --fastsim)')
if FS and not quick:
    o = fs(FS, M, ['-n', '3e9', '--records', 1500]); left, right = parse_records(o)
    pred = {}
    for n in range(0, 800): pred[2*n + 1] = tX(n); pred[2*n + 2] = tY(n)
    bad = [(-p, tt) for p, tt in left if pred.get(-p) is not None and pred[-p] != tt]
    CK.check('6 %d left records of fastsim equal the closed form' % len(left), len(left) > 1000 and not bad, bad[:3])
    for n in (50, 200, 700):
        for name, tt, w in (('X', tX(n), '0' + '1'*(3*n) + '4' + '1'*n + '4'), ('Y', tY(n), '0' + '1'*(3*n) + '4' + '1'*(n+2))):
            s = parse_at(fs(FS, M, ['-n', tt + 1, '--at', tt, '--dense']))
            CK.check('6 snapshot %s_%d at step %d = rule tape, head A on its left edge' % (name, n, tt), s is not None and s['state'] == 'A' and s['pos'] == s['lo'] == s['min'] and s['word'] == w, s and (s['state'], s['pos'], s['word'][:40]))
else:
    CK.check('6 (skipped: no --fastsim or --quick)', True)
sys.exit(CK.summary())

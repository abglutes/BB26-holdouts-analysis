#!/usr/bin/env python3
"""Holdout #53 - verified-law checker.   1RB3RB---2RB5LA0RB_2LA4RB4RB2LB5RB3LB   (halt cell A2)

Left arrivals (head in A on a fresh blank cell at the left edge): G(a,b,d) = 0 2 3^a 2^b 5^d 2.
Macro rule (exact, found with the naive stepper on a grid of abstract configurations, not from the orbit):
    R   G(a,b,1) -> G(a+1, a, b-a+2)   in 4a^2 + 14a + 19 + 6b steps,   valid for b >= a-2
Orbit: record -k is the arrival G(k,k-1,1) (k >= 1; first arrival at step 19 from the blank tape), so G(k,k-1,1) -> G(k+1,k,1) in 4k^2+20k+13 steps and
    t_k = 19 + sum_{i=1}^{k-1} (4i^2 + 20i + 13).
What this does NOT prove: R is grid-checked; the inner nested-sweep mechanism (B sweeps over 3^a 2^b turning them into 5s and 4s, three phases per round) is not derived.
Verified-law, not a proof.  Conditional theorem: if R holds for all (a, b=a-1) then the machine never halts.
Usage: python3 check.py [--fastsim PATH] [--quick]     exit 0 = all checks passed
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3RB---2RB5LA0RB_2LA4RB4RB2LB5RB3LB'
CK = Checker(); ok = CK.ok
quick = '--quick' in sys.argv; FS = fs_arg()
def fam(a, b, d): return ('02' + '3'*a + '2'*b + '5'*d + '2', 0, 0, 'A')
def G(a, b, d): return '02' + '3'*a + '2'*b + '5'*d + '2'
def TR(a, b): return 4*a*a + 14*a + 19 + 6*b
def tL(k): return 19 + sum(4*i*i + 20*i + 13 for i in range(1, k))

CK.section('1 rule R on the grid a<=26, a-2<=b<=a+14 (naive stepper, off the orbit too)')
g1 = [(a, b, 1) for a in range(0, 27) for b in range(max(0, a-2), a+15)]
R = grid(M, fam, g1, side=-1, bound=0)
bad = [p for p in g1 if not (R[p].kind == 'ARR' and R[p].state == 'A' and R[p].steps == TR(p[0], p[1]) and R[p].tape == G(p[0]+1, p[0], p[1]-p[0]+2)[0:])]
CK.check('1 tape and step count on %d configurations' % len(g1), not bad, [(p, R[p].tape[:30], R[p].steps) for p in bad[:2]])
CK.residues('1 a mod 2 over the grid', [p[0] for p in g1], 2); CK.residues('1 b-a mod 2 over the grid', [p[1] - p[0] for p in g1], 2)
CK.section('2 negative: the domain b >= a-2 is genuine, and d >= 2 leaves the family')
g2 = [(a, b, 1) for a in range(3, 22) for b in range(0, a-2)]
R = grid(M, fam, g2, side=-1, bound=0)
wrong = [p for p in g2 if R[p].kind == 'ARR' and R[p].steps == TR(p[0], p[1])]   # the rule would need a negative number of 5s
CK.check('2 for b < a-2 the rule R fails (%d configs: step count never equals the R formula; none halts)' % len(g2), not wrong and all(R[p].kind == 'ARR' for p in g2), wrong[:3])
g3 = [(a, b, d) for a in range(0, 12) for b in range(0, 12) for d in (2, 3)]
R = grid(M, fam, g3, side=-1, bound=0)
CK.check('2 d=2,3 inputs (%d configs) arrive but not in the G(a+1,a,.) form' % len(g3), all(R[p].kind == 'ARR' and R[p].tape != G(p[0]+1, p[0], p[1]-p[0]+2) for p in g3))
CK.section('3 closed form along the orbit, exact integers')
okc = True
for k in range(1, 4000):
    a, b = k, k-1
    okc &= (b >= a - 2 and b - a + 2 == 1 and a + 1 == k + 1 and TR(a, b) == 4*k*k + 20*k + 13)
CK.check('3 G(k,k-1,1) -> G(k+1,k,1) in 4k^2+20k+13 for k < 4000 (b=a-1 is in the domain, d stays 1)', okc)
CK.section('4 orbit vs naive stepper from the blank tape')
T = table(M); tp = defaultdict(int); pos = 0; q = 0; mn = 0; step = 0; seen = {}
while len(seen) < 24 and step < 10**7:
    r = T[(q, tp.get(pos, 0))]
    if r is None: break
    tp[pos] = r[0]; pos += r[1]; q = r[2]; step += 1
    if pos < mn: mn = pos; seen[-mn] = (step, q, dense(tp, mn))
CK.check('4 naive run: left records k=1..24 at t_k, in state A, tape G(k,k-1,1)', all(k in seen and seen[k] == (tL(k), 0, G(k, k-1, 1)) for k in range(1, 25)), seen.get(1))
CK.section('5 fastsim: all left records and tape snapshots (needs --fastsim)')
if FS and not quick:
    o = fs(FS, M, ['-n', '3e9', '--records', 1200]); left, right = parse_records(o)
    bad = [(p, tt) for p, tt in left if tL(-p) != tt]
    CK.check('5 %d left records of fastsim equal the closed form' % len(left), len(left) > 1000 and not bad, bad[:3])
    for k in (40, 150, 600, 1100):
        tt = tL(k); s = parse_at(fs(FS, M, ['-n', tt + 1, '--at', tt, '--dense']))
        CK.check('5 snapshot k=%d at step %d = G(k,k-1,1), head A on the left edge' % (k, tt), s is not None and s['state'] == 'A' and s['pos'] == s['lo'] == s['min'] == -k and s['word'] == G(k, k-1, 1), s and (s['state'], s['pos'], s['word'][:40]))
else:
    CK.check('5 (skipped: no --fastsim or --quick)', True)
sys.exit(CK.summary())

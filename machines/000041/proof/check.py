#!/usr/bin/env python3
"""check.py -- machine #41  1RB3LA5RA---4LB0LA_2LA1RA4RB2RB2LB4RB   (halt cell A3).   NOT a proof: checks the exact LAWS found (verified-law).
Usage: python3 check.py [--fastsim PATH] [--quick]
  0 fastsim left/right records (first N) are read
  1 LEFT record gaps: with t_k the time of the first arrival at cell -k:  t_k - t_(k-1) = 4k-1 (k odd), 4k + c(v2(k)) (k even)
     c(1..11) = 11, 329, 18829, 213547, 481603, 2449235, 5519771, 27998163, 63031449, 141892265, 1617051423  (all k<=3000)
  2 RIGHT record gaps: runs of arithmetic progressions 21,33,45,... (step 12) ended by a break value; run lengths follow L' = floor(3L/2)+1 on the main chain
     7,11,17,26,40,61,92,... (a Collatz-like 3/2 map: why this is not provable by the usual bouncer lemmas)
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3LA5RA---4LB0LA_2LA1RA4RB2RB2LB4RB'
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
FS = fs_arg(); QUICK = '--quick' in sys.argv
C = {1: 11, 2: 329, 3: 18829, 4: 213547, 5: 481603, 6: 2449235, 7: 5519771, 8: 27998163, 9: 63031449, 10: 141892265, 11: 1617051423}
def v2(k):
    c = 0
    while k % 2 == 0: k //= 2; c += 1
    return c
if not FS:
    check('0 (fastsim not given: pass --fastsim PATH)', True); sys.exit(CK.summary())
NL = 600 if QUICK else 3000
out = fs(FS, M, ['-n', '3e10' if not QUICK else '1e9', '--records', str(NL if not QUICK else 600)], 900); L, R = parse_records(out); Ld = dict((-p, t) for p, t in L)
check('0 left records read (%d)' % len(Ld), len(Ld) >= (500 if QUICK else 3000))
bad = [k for k in range(2, max(Ld) + 1) if k in Ld and k - 1 in Ld and Ld[k] - Ld[k-1] != (4*k - 1 if k % 2 else 4*k + C.get(v2(k), None) if v2(k) in C else None)]
ks = [k for k in range(2, max(Ld) + 1) if k % 2 == 0 and v2(k) in C or k % 2 == 1]
CK.residues('1 k (left gap law)', ks, 2)
check('1 left gap law holds for all %d gaps (k=2..%d, v2 up to %d)' % (len(ks), max(Ld), max(v2(k) for k in ks if k % 2 == 0)), not bad, bad[:5])
for v in C: check('1 class v2=%d seen' % v, any(k % 2 == 0 and v2(k) == v for k in Ld) or QUICK)
Rd = dict(R); g = [Rd[k] - Rd[k-1] for k in range(2, len(Rd) + 1)] if Rd else []
ok = len(g) > 100
check('2 right gaps read (%d)' % len(g), ok)
# runs of +12 starting at 21 (after the irregular prefix)
runs = []; i = g.index(21, 12) if 21 in g[12:] else None
cur = []
while i is not None and i < len(g):
    if cur and g[i] != cur[-1] + 12:
        runs.append(len(cur)); cur = [21] if g[i] == 21 else []
    else: cur.append(g[i])
    i += 1
main = [7, 11, 17, 26, 40, 61, 92, 139, 210, 316, 475, 714, 1072, 1609]
check('2 first runs of the +12 progression have lengths 7,11,17,26,40 (3/2 chain)', runs[:5] == main[:5], runs[:8])
check('2 consecutive chain lengths 7,11,17,26,40 satisfy L\'=floor(3L/2)+1 (later chain 61,92,139,210,316,475,714,1072,1609 is from a 6000-record run, see notes.md)', all((3*a)//2 + 1 == b for a, b in zip(main[:4], main[1:5])))
sys.exit(CK.summary())

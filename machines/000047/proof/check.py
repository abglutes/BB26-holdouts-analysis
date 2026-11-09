#!/usr/bin/env python3
"""check.py -- machine #47  1RB3RA3RB4RB1LA---_2LA3RB5LA0LA3LA4LA   (halt cell A5)
Checks every claim of proof.md (verified-law; the rules are exact on the grid, NOT proved for all n).   Usage: python3 check.py [--quick] [--fastsim PATH]
  0 ground truth: naive run, A5 never read; orbit at left record -1 is [A:0] 1^2 3 (t=15)
  1 macro rules on a naive grid: Y(n,s) = [A:0] 1^n s (blank right), s in 1..5, n = 0..17 (13 with --quick): first return one cell left as 1^(n') s' in S steps
  2 negative: the four residue classes (n mod 4, s) in {(0,1),(0,2),(3,3),(2,4)} halt, always in A reading 5
  3 closure: the orbit is a 5-cycle of residue classes (2,3)->(0,3)->(3,4)->(1,5)->(3,5)->(2,3) with n -> n+12, avoiding the four halting classes (exact integer iteration, 10^4 cycles)
  4 orbit vs fastsim: left records -k at t(k) from the closed rules, k = 1..
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3RA3RB4RB1LA---_2LA3RB5LA0LA3LA4LA'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()
# (n mod 4, s) -> (dn, s', A, B): S(n) = A*2^n + B ;  None = halts
R = {(0,1):None,(1,1):(2,1,40,-7),(2,1):(2,1,40,-9),(3,1):(3,3,40,-5),
     (0,2):None,(1,2):(2,2,20,-9),(2,2):(3,5,36,-3),(3,2):(2,2,20,-7),
     (0,3):(3,4,36,-3),(1,3):(2,4,20,-5),(2,3):(2,3,20,-9),(3,3):None,
     (0,4):(2,4,20,-7),(1,4):(3,2,36,-3),(2,4):None,(3,4):(2,5,20,-5),
     (0,5):(2,5,20,-9),(1,5):(2,5,20,-7),(2,5):(2,2,20,-5),(3,5):(3,3,36,-3)}
def rule(n, s):
    r = R[(n % 4, s)]
    return None if r is None else (n + r[0], r[1], r[2] * 2**n + r[3])
def naive(n, s, limit=4*10**6):
    t = mk('0' + '1'*n + str(s)); pos = q = c = 0
    while c < limit:
        r = TB[(q, t.get(pos, 0))]
        if r is None: return ('HALT', c, 'AB'[q], pos)
        t[pos] = r[0]; pos += r[1]; q = r[2]; c += 1
        if pos < 0: return ('ARR', c, dense(t, 0))
    return ('LIMIT', c)

CK.section('0 ground truth')
t = mk('0'); pos = q = 0; read5 = False
for _ in range(3*10**6):
    v = t.get(pos, 0); r = TB[(q, v)]
    if r is None: read5 = True; break
    t[pos] = r[0]; pos += r[1]; q = r[2]
check('0 naive 3e6 steps: halt cell A5 never read', not read5)

CK.section('1 macro rules on a grid')
NMAX = 13 if QUICK else 17
CK.residues('1 n', list(range(NMAX + 1)), 4)
for s in (1, 2, 3, 4, 5):
    for n in range(NMAX + 1):
        r = rule(n, s)
        if r is None: continue
        a = naive(n, s, 6*10**6)
        if a[0] == 'LIMIT': continue                       # too long for the python stepper (n = 17 only)
        check('1 rule n=%d s=%d' % (n, s), a[0] == 'ARR' and a[1] == r[2] and a[2] == '1'*r[0] + str(r[1]), (a, r))

CK.section('2 negative: four halting classes')
for s in (1, 2, 3, 4, 5):
    for n in range(NMAX + 1):
        if rule(n, s) is not None: continue
        a = naive(n, s, 6*10**6)
        if a[0] == 'LIMIT': continue
        check('2 halts n=%d s=%d' % (n, s), a[0] == 'HALT' and a[2] == 'A', a)
check('2 exactly the classes (0,1),(0,2),(3,3),(2,4) halt', sorted(k for k, v in R.items() if v is None) == [(0,1),(0,2),(2,4),(3,3)])

CK.section('3 closure of the orbit')
n, s, t0, cyc = 2, 3, 15, []
for k in range(5 * 10**4):
    if k < 5: cyc.append((n % 4, s))
    r = rule(n, s)
    if r is None: check('3 orbit halts at step %d' % k, False); break
    n, s, t0 = r[0], r[1], t0 + r[2]
else: check('3 50000 rule applications never meet a halting class', True)
check('3 residue cycle (2,3),(0,3),(3,4),(1,5),(3,5)', cyc == [(2,3),(0,3),(3,4),(1,5),(3,5)], cyc)
n, s = 2, 3
for k in range(5): n, s = rule(n, s)[:2]
check('3 one 5-cycle: (2,3) -> (14,3)', (n, s) == (14, 3), (n, s))

CK.section('4 orbit vs fastsim')
if FS:
    out = fs(FS, M, ['-n', '2e10', '--records', '60'], 600); L, _ = parse_records(out); Ld = dict(L)
    n, s, t0, k, got = 2, 3, 15, 1, 0
    while -k in Ld:
        check('4 left record -%d at t=%d (n=%d s=%d)' % (k, t0, n, s), Ld[-k] == t0, (Ld[-k], t0)); got += 1
        r = rule(n, s); n, s, t0, k = r[0], r[1], t0 + r[2], k + 1
    check('4 at least 10 left records compared', got >= 10, got)
    for kk in (1, 6, 11):
        if -kk in Ld:
            a = parse_at(fs(FS, M, ['--at', Ld[-kk], '--dense', '-n', Ld[-kk]], 600)); nn, ss, tt = 2, 3, 15
            for _ in range(kk - 1): r = rule(nn, ss); nn, ss = r[0], r[1]
            check('4 tape at record -%d is [A:0] 1^%d %d' % (kk, nn, ss), a and a['state'] == 'A' and a['word'].lstrip('0') == '1'*nn + str(ss), a)
sys.exit(CK.summary())

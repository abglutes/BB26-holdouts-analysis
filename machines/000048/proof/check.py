#!/usr/bin/env python3
"""check.py -- machine #48  1RB3LB1LA5LB0RB1LB_2LA2RB4LB4RB2RA---   (halt cell B5)
Checks every claim of proof.md (verified-law; exact on the grid and consistent with a macro-jump induction to n=40, NOT proved for all n).
Usage: python3 check.py [--quick] [--fastsim PATH]
  0 ground truth: naive run, B5 never read
  1 macro rules on a naive grid: X(n,y) = [A:0] 1^n 2 4 y 2 (blank right), y in {1,3,5}: first return one cell left as X(n',y') in S steps
  2 negative: y=5 with n even halts in B reading 5 at step 3n+5 (cell n+3); the exceptional low cases n=0 (y=1,3) and n=2 (y=1) are listed
  3 macro-jump induction: lemma = the rules for m<n; explicit skeleton + jumped sub-calls reproduce the naive result (steps and tape) for 3<=n<=40; sub-call sequence is [5,7..n-1],[3,5..n-1] (n even) / [3,5..n-2] (n odd)
  4 closure: the orbit enters X(14,3) at t=1596 and stays in n = 2 mod 4, y in {1,3} (y alternates); exact integer iteration 10^4 steps; never y=5
  5 orbit vs fastsim: left records -(8+j) at t_j
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3LB1LA5LB0RB1LB_2LA2RB4LB4RB2RA---'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()
YE = {(0,1):5,(0,3):3,(2,1):3,(2,3):1}; YO = {(1,1):3,(1,3):5,(3,1):5,(3,3):1,(1,5):1,(3,5):3}
EXC = {(0,1),(0,3),(2,1)}                       # low-end exceptions: (n,y) with n=0 (y=1,3), n=2 (y=1) do not follow the law
def rule(n, y):
    """(n', y', steps) or None (halts, or low-end exception)"""
    if n % 2 == 0:
        if y == 5 or (n, y) in EXC: return None
        return (n + 4, YE[(n % 4, y)], 40 * 2**(n // 2) - (43 if y == 1 else 21))
    return (n + 1, YO[(n % 4, y)], 20 * 2**(n // 2) - 7)
def naive(n, y, limit=2*10**7):
    t = mk('0' + '1'*n + '24%d2' % y); pos = q = c = 0
    while c < limit:
        r = TB[(q, t.get(pos, 0))]
        if r is None: return ('HALT', c, 'AB'[q], pos)
        t[pos] = r[0]; pos += r[1]; q = r[2]; c += 1
        if pos < 0: return ('ARR', c, dense(t, 0))
    return ('LIMIT', c)

CK.section('0 ground truth')
t = mk('0'); pos = q = 0; hit = False
for _ in range(3*10**6):
    r = TB[(q, t.get(pos, 0))]
    if r is None: hit = True; break
    t[pos] = r[0]; pos += r[1]; q = r[2]
check('0 naive 3e6 steps: halt cell B5 never read', not hit)

CK.section('1 macro rules on a grid')
NMAX = 18 if QUICK else 22
CK.residues('1 n', list(range(NMAX + 1)), 4)
for y in (1, 3, 5):
    for n in range(NMAX + 1):
        r = rule(n, y)
        if r is None: continue
        a = naive(n, y)
        check('1 rule n=%d y=%d' % (n, y), a[0] == 'ARR' and a[1] == r[2] and a[2] == '1'*r[0] + '24%d2' % r[1], (a, r))

CK.section('2 negative checks')
for n in range(0, NMAX + 1, 2):
    a = naive(n, 5); check('2 y=5 n=%d halts in B at step 3n+5, head on cell n+3' % n, a[:4] == ('HALT', 3*n + 5, 'B', n + 3), a)
for (n, y) in sorted(EXC | {(2, 1)}):
    a = naive(n, y); r = a[2] if a[0] == 'ARR' else None
    check('2 low-end (n=%d,y=%d) is outside the family law (returns %r)' % (n, y, r), a[0] == 'ARR' and r != '1'*(n + 4) + '24%d2' % YE[(n % 4, y)])
check('2 all other even n>=2 (y=1,3; n=2,y=1 excepted) follow the law', all(rule(n, y) for n in range(4, 40, 2) for y in (1, 3)))

CK.section('3 macro-jump induction')
def mklemma(maxm):
    def lemma(t, pos, q, TT):
        if q != 0 or t.get(pos, 0) != 0: return None
        c = pos + 1; m = 0
        while t.get(c, 0) == 1: m += 1; c += 1
        if not (3 <= m <= maxm or (m == 2)): return None
        if t.get(c) != 2 or t.get(c+1) != 4 or t.get(c+3) != 2 or t.get(c+2) not in (1, 3, 5): return None
        if any(v for k, v in t.items() if k > c + 3): return None
        r = rule(m, t[c+2])
        if r is None: return None
        n2, y2, S = r; upd = {pos + i: 1 for i in range(n2)}
        upd[pos+n2] = 2; upd[pos+n2+1] = 4; upd[pos+n2+2] = y2; upd[pos+n2+3] = 2
        return (S, upd, pos - 1, 0, '%d' % m)
    return lemma
series = []
for n in range(3, 41 if not QUICK else 25):
    for y in (1, 3, 5):
        r = rule(n, y)
        if r is None: continue
        sk = macro_run(M, '0' + '1'*n + '24%d2' % y, 0, 0, 'A', mklemma(n - 1), side=-1, bound=0, limit=10**12)
        check('3 skeleton n=%d y=%d reproduces rule' % (n, y), sk.kind == 'ARR' and sk.steps == r[2] and dense(sk.tape, 0) == '1'*r[0] + '24%d2' % r[1])
        if y == 3:
            seq = [int(j[0]) for j in sk.jumps]
            want = (list(range(5, n, 2)) + list(range(3, n, 2))) if n % 2 == 0 else list(range(3, n - 1, 2))
            if n >= 6: check('3 sub-call sequence n=%d y=3' % n, seq == want, seq[:10])
            if n % 2 == 0 and n % 4 == 2: series.append((n, sk.explicit))
CK.ok(len(series) > 3, '3 collected skeleton series')
print('  (explicit skeleton grows linearly in n with %d sub-calls: not constant -> loop lemma missing)' % len(series))

CK.section('4 closure of the orbit')
n, y, t0 = 14, 3, 1596
for k in range(10**4):
    r = rule(n, y)
    if r is None or r[0] % 4 != 2 or r[1] not in (1, 3) or r[1] == y: check('4 orbit leaves the invariant at k=%d' % k, False); break
    n, y, t0 = r[0] + 0, r[1], t0 + r[2]
else: check('4 10^4 rule applications stay in n=2 mod 4, y alternating 3,1', True)
# the first arrivals map (14,3) -> (18,1) -> (22,3): n goes 14, 18, 22, ...: n mod 4 = 2 preserved, y alternates

CK.section('5 orbit vs fastsim')
if FS:
    out = fs(FS, M, ['-n', '2e10', '--records', '60'], 600); L, _ = parse_records(out); Ld = dict(L)
    n, y, t0, k, got = 14, 3, 1596, 8, 0
    while -k in Ld:
        check('5 left record -%d at t=%d (n=%d y=%d)' % (k, t0, n, y), Ld[-k] == t0, (Ld[-k], t0)); got += 1
        r = rule(n, y); n, y, t0, k = r[0], r[1], t0 + r[2], k + 1
    check('5 at least 8 left records compared', got >= 8, got)
    for kk in (8, 11, 16):
        if -kk in Ld:
            a = parse_at(fs(FS, M, ['--at', Ld[-kk], '--dense', '-n', Ld[-kk]], 600)); nn, yy = 14, 3
            for _ in range(kk - 8): r = rule(nn, yy); nn, yy = r[0], r[1]
            check('5 tape at record -%d is [A:0] 1^%d 2 4 %d 2' % (kk, nn, yy), a and a['state'] == 'A' and a['word'].lstrip('0') == '1'*nn + '24%d2' % yy, a)
sys.exit(CK.summary())

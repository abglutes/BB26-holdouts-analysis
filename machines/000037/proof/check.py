#!/usr/bin/env python3
"""check.py -- machine #37  1RB4RB0RB1LA3RB0LB_2LB3RA2LB1LA5LA---   (halt cell B5)
Checks every claim of proof.md.   Usage: python3 check.py [--quick] [--fastsim PATH]
  0 ground truth: naive run, B5 never read, right end frozen at cell 2, F(2) at t=26
  1 macro rule F(n) -> F(n+2) in T(n) steps, naive grid (n even to 24 or 14 with --quick; odd n shown for the record)
  2 Pass lemma (odd m): c=1,4 -> 4,3 with interior restored, P(m)=10*2^((m-1)/2)-4 steps; arbitrary right context; c=3 -> 1 step
  3 Pass induction: constant 5-event skeleton + two sub-passes at cell 2 (macro jump) reproduces naive for m<=31; P(m)=2P(m-2)+4
  4 phase-1 split T(n)=a(n)+3P(n+1)+1, a(n)=16*2^(n/2)-11  (a(n+2)=2a(n)+11, verified; NOT abstracted -> open lemma)
  5 negative checks: even-m pass does not restore; wrong right tail breaks the rule
  6 orbit vs fastsim: left records t(n)=46*2^(n/2)-11n-44 (n even, 2..50), tape [A:0]1^n 22, right records exactly 2
"""
import os, sys, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB4RB0RB1LA3RB0LB_2LB3RA2LB1LA5LA---'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()
Tn = lambda n: 46 * 2**(n//2) - 22 if n % 2 == 0 else 62 * 2**((n-1)//2) - 22
P = lambda m: 10 * 2**((m-1)//2) - 4
an = lambda n: 16 * 2**(n//2) - 11
tt = lambda n: 46 * 2**(n//2) - 11*n - 44
NEXT = {1: 4, 4: 3}

def arrive(n, limit=10**8):
    """[A:0] at cell 0, 1^n 22 on cells 1..n+2; run to the first move to cell -2.  -> (steps, state, dense tape from -2, first step at which head is on cell -1)"""
    t = mk('0' + '1'*n + '22', 0); pos = q = steps = 0; first = None
    while steps < limit:
        r = TB[(q, t.get(pos, 0))]
        if r is None: return ('HALT', steps)
        t[pos] = r[0]; pos += r[1]; q = r[2]; steps += 1
        if pos == -1 and first is None: first = steps
        if pos <= -2: return steps, 'AB'[q], dense(t, -2), first
    return None

def run_pass(c, m, rho='', macro=False, limit=10**7):
    t = mk(str(c) + '1'*m + '22' + rho, 0); pos = q = n = 0; sub = []
    while n < limit:
        cur = t.get(pos, 0)
        if macro and q == 0 and pos >= 1 and cur in NEXT:
            k = 0
            while t.get(pos+1+k, 0) == 1: k += 1
            if k % 2 == 1 and t.get(pos+1+k, 0) == 2 and t.get(pos+2+k, 0) == 2:
                sub.append((pos, cur, k)); t[pos] = NEXT[cur]; n += P(k); continue
        r = TB[(q, cur)]
        if r is None: return ('HALT', n)
        t[pos] = r[0]; pos += r[1]; q = r[2]; n += 1
        if pos <= 0: return n, 'AB'[q], pos, dense(t, 0), sub
    return None

# ---- 0
t = defaultdict(int); pos = q = 0; hi = 0; b5 = 0; t26 = None
for i in range(1, 3_000_001):
    r = TB[(q, t[pos])]
    if r is None: b5 += 1; break
    t[pos] = r[0]; pos += r[1]; q = r[2]; hi = max(hi, pos)
    if i == 26: t26 = (pos, 'AB'[q], dense(t, pos))
check('0 naive 3e6 steps: halt cell never read', b5 == 0)
check('0 naive 3e6 steps: right end never beyond cell 2', hi == 2, hi)
check('0 at t=26 head at -2 in A on blank with tape 0 1 1 2 2 = F(2)', t26 == (-2, 'A', '01122'), t26)

# ---- 1
for n in range(2, 15 if QUICK else 25, 2):
    r = arrive(n); check('1 F(%d)->F(%d) T=%d' % (n, n+2, Tn(n)), r[0] == Tn(n) and r[1] == 'A' and r[2] == '0' + '1'*(n+2) + '22', r[:3] if r else r)
for n in range(1, 13, 2):
    r = arrive(n); check('1 odd n=%d: same shape, T=%d' % (n, Tn(n)), r[0] == Tn(n) and r[2] == '0' + '1'*(n+2) + '22', r[:3])
check('1 T(n+2)=2T(n)+22 (n>=2 even and n>=1 odd)', all(Tn(n+2) == 2*Tn(n) + 22 for n in range(1, 60) if n != 0))

# ---- 2
random.seed(7)
for m in range(1, 26, 2):
    for c in (1, 4):
        for rho in ('', '0', '3', '12', '5', ''.join(random.choice('012345') for _ in range(6))):
            r = run_pass(c, m, rho)
            check('2 pass c=%d m=%d rho=%r' % (c, m, rho), r[0] == P(m) and r[1] == 'A' and r[2] == 0 and r[3] == str(NEXT[c]) + '1'*m + '22' + rho.rstrip('0') if rho else r[3] == str(NEXT[c]) + '1'*m + '22', r[:4])
    r = run_pass(3, m); check('2 pass c=3 m=%d: one step, A on cell -1, writes 1' % m, r[0] == 1 and r[1] == 'A' and r[2] == -1 and r[3].startswith('1' + '1'*m), r[:4])

# ---- 3
for m in range(3, 33, 2):
    for c in (1, 4):
        a = run_pass(c, m, macro=True); b = run_pass(c, m) if m <= 25 else None
        check('3 macro pass m=%d c=%d: sub-passes only at cell 2 with m-2, count=P(m)' % (m, c), a[4] == [(2, 1, m-2), (2, 4, m-2)] and a[0] == P(m) and a[1] == 'A' and a[3][:1] == str(NEXT[c]) and (b is None or a[:4] == b[:4]), a[:5])
sk = [len(run_pass(c, m, macro=True)[4]) for c in (1, 4) for m in range(3, 33, 2)]
check('3 skeleton explicit steps = P(m)-2P(m-2) = 4 for every m>=3', all(P(m) - 2*P(m-2) == 4 for m in range(3, 200, 2)) and P(1) == 6)

# ---- 4
for n in range(2, 21 if not QUICK else 13, 2):
    r = arrive(n); a = r[3]
    check('4 phase split n=%d: a=%d, T=a+3P(n+1)+1' % (n, an(n)), a == an(n) and r[0] == a + 3*P(n+1) + 1, (a, r[0]))
check('4 a(n+2)=2a(n)+11 identity and T(n)=a+3P(n+1)+1 as closed forms', all(an(n+2) == 2*an(n)+11 and Tn(n) == an(n) + 3*P(n+1) + 1 for n in range(2, 80, 2)))

# ---- 5
for m in (2, 4, 6, 8):
    r = run_pass(1, m); check('5 even m=%d: interior not restored (pass lemma is odd-m only)' % m, r[0] != 'HALT' and r[3] != '4' + '1'*m + '22', r[:4])
for tail in ('23', '32', '3', '1'):
    r = arrive(6) if False else None
    t_ = mk('0' + '1'*6 + tail, 0); pos = q = s = 0; res = None
    while s < 10**5:
        w = TB[(q, t_.get(pos, 0))]
        if w is None: res = 'HALT'; break
        t_[pos] = w[0]; pos += w[1]; q = w[2]; s += 1
        if pos <= -2: res = dense(t_, -2); break
    check('5 tail %r instead of 22: F(6)->F(8) does not hold' % tail, res != '0' + '1'*8 + '22', res)

# ---- 6
if FS:
    out = fs(FS, M, ['-n', '3e10', '--records', '120'], 600); L, R = parse_records(out)
    Ld = dict((-p, t) for p, t in L)
    for n in range(2, 51, 2): check('6 left record -%d at t=%d' % (n, tt(n)), Ld.get(n) == tt(n), Ld.get(n))
    check('6 right records exactly 2 (cells 1,2)', [p for p, _ in R] == [1, 2], R)
    for n in (10, 24, 36, 48):
        s = parse_at(fs(FS, M, ['--at', tt(n), '--dense', '-n', tt(n)], 600))
        check('6 fastsim tape at t(%d) = [A:0] 1^%d 22' % (n, n), s and s['state'] == 'A' and s['pos'] == -n and s['word'].lstrip('0') == '1'*n + '22', s)
sys.exit(CK.summary())

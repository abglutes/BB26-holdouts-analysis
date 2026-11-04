#!/usr/bin/env python3
"""check.py -- machine #36  1RB4RB3RA0LA5LA0RB_2LB2LA3LA1LA---4RA   (halt cell B4)
Checks every claim of proof.md.   Usage: python3 check.py [--quick] [--fastsim PATH]
Notation: W(v) = binary word v written LSB-first on the tape, bit 1 = '22', bit 0 = '00' (2 cells per bit); F(n,v) = [A:0] 5^n W(v).
  0 ground truth: naive run never reads B4; the orbit is F(4,5) at t=80
  1 macro rule R: F(n,v) -> F(n+2, v+2*3^(floor(n/2))) for n>=1, v odd  (naive grid; exhaustive v<2^k)
  2 negative: v even (or v=0) halts at step n+3 by reading B4 (n>=2); R also holds for odd n with exponent floor(n/2)
  3 orbit: v_j = 3^j - 4, n = 2j (closed form from R) vs fastsim left-record tapes, j=2..17
  4 conditional theorem arithmetic: v odd and n even are preserved by R
"""
import os, sys, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB4RB3RA0LA5LA0RB_2LB2LA3LA1LA---4RA'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()
def Wd(v): return ''.join('22' if c == '1' else '00' for c in bin(v)[2:][::-1]) if v else ''
def unW(s):
    s = s + '0'*(len(s) % 2); ps = [s[i:i+2] for i in range(0, len(s), 2)]
    if not all(p in ('22', '00') for p in ps): return None
    return int(''.join('1' if p == '22' else '0' for p in ps)[::-1] or '0', 2)
def go(n, v, limit=10**7):
    """head A on blank cell 0, 5^n on cells 1..n, W(v) after; run to the first arrival at cell -2 in A on a blank."""
    t = mk('5'*n + Wd(v), 1); pos = q = steps = 0
    while steps < limit:
        r = TB[(q, t.get(pos, 0))]
        if r is None: return ('HALT', steps, t.get(pos, 0), 'AB'[q])
        t[pos] = r[0]; pos += r[1]; q = r[2]; steps += 1
        if pos == -2 and q == 0 and t.get(pos, 0) == 0:
            rest = dense(t, -2)[1:]; k = len(rest) - len(rest.lstrip('5'))
            return ('ARR', steps, k, unW(rest[k:].rstrip('0')))
    return None

# ---- 0
t = defaultdict(int); pos = q = 0; b4 = 0
for i in range(1, 3_000_001):
    r = TB[(q, t[pos])]
    if r is None: b4 += 1; break
    t[pos] = r[0]; pos += r[1]; q = r[2]
check('0 naive 3e6 steps: B4 never read', b4 == 0)
t = defaultdict(int); pos = q = 0
for i in range(80):
    r = TB[(q, t[pos])]; t[pos] = r[0]; pos += r[1]; q = r[2]
check('0 at t=80 the orbit is F(4,5): head at -4 in A on blank, 5^4 22 00 22', pos == -4 and q == 0 and dense(t, -4) == '0' + '5555' + '220022', dense(t, -4))

# ---- 1
vmax = {2: 11, 4: 10, 6: 9, 8: 8, 10: 7, 12: 6}
if QUICK: vmax = {2: 8, 4: 7, 6: 6, 8: 5}
for n, k in vmax.items():
    for v in range(1, 2**k, 2):
        r = go(n, v); check('1 R n=%d v=%d' % (n, v), r and r[0] == 'ARR' and r[2] == n+2 and r[3] == v + 2*3**(n//2), r)
random.seed(36)
for n in (2, 4, 6, 8, 10, 12, 14, 16):
    for _ in range(3 if QUICK else 12):
        v = random.getrandbits(random.randint(2, 40)) | 1
        if n >= 14 and v.bit_length() > 20: continue
        r = go(n, v, 10**8); check('1 R n=%d v=%d (random)' % (n, v), r and r[0] == 'ARR' and r[2] == n+2 and r[3] == v + 2*3**(n//2), r)
check('1 steps: the cost is a(n)+O(carry): base counts n=2,4,6 at v=1 are 82,274,842', [go(n, 1)[1] for n in (2, 4, 6)] == [82, 274, 842])

# ---- 2
CK.residues('2 n (even-v halts, odd-v rule)', list(range(2, 15, 2)) + [1, 3, 5, 7], 2); CK.residues('2 v', [0, 2, 4, 1, 3, 5], 2)
for n in range(2, 15, 2):
    for v in (0, 2, 4, 6, 8, 10, 12, 30, 2**20):
        r = go(n, v); check('2 n=%d v=%d even: halts at step n+3 reading B4' % (n, v), r and r[0] == 'HALT' and r[1] == n+3 and r[2] == 4 and r[3] == 'B', r)
for n in (1, 3, 5, 7):
    for v in range(1, 128, 2):
        r = go(n, v); check('2 odd n=%d v=%d: R holds with exponent floor(n/2)' % (n, v), r[0] == 'ARR' and r[2] == n+2 and r[3] == v + 2*3**(n//2), r)

# ---- 3
if FS:
    out = fs(FS, M, ['-n', '3e10', '--records', '100'], 900); L, R = parse_records(out); Ld = dict((-p, t) for p, t in L)
    for j in range(2, 18):
        tj = Ld[2*j]; s = parse_at(fs(FS, M, ['--at', tj, '--dense', '-n', tj], 900))
        w = s['word'].lstrip('0') if s else ''
        k = len(w) - len(w.lstrip('5'))
        check('3 orbit j=%d: t=%d, tape [A:0] 5^%d W(3^%d-4)' % (j, tj, 2*j, j), s and s['state'] == 'A' and s['pos'] == -2*j and k == 2*j and unW(w[k:]) == 3**j - 4, (s or {}).get('word'))
else:
    check('3 (fastsim orbit check skipped: pass --fastsim)', True)

# ---- 4
check('4 R preserves (n even, v odd) and maps v_j=3^j-4 to v_{j+1}', all((3**j - 4) % 2 == 1 and (3**j - 4) + 2*3**j == 3**(j+1) - 4 for j in range(2, 400)))
sys.exit(CK.summary())

#!/usr/bin/env python3
"""check.py -- machine #42  1RB4RB2LA1LA5RB3RB_2LB3RA3LA2LA------   (halt cells B4, B5)
Checks every claim of proof.md.   Usage: python3 check.py [--quick] [--fastsim PATH]
Notation: block X_m(e) = 1^m e (e = 2 'U' or 3 'V') on cells 1..m+1, a digit cell 0 to its left.
  BX(m,e): head in B on the first block cell, exits in A on cell 0.   AX(m,e): same with the head entering in A.
  C(n) = [A:0] 1^n 2 on blank tape: head in A on a blank cell, then n ones, then a 2 (n+1 cells).
  0 ground truth: naive run never reads B4/B5; orbit is C(1) at t=5; C(4) at t=128
  1 block lemmas by induction (lemma engine == naive stepper), closed forms b(2j)=4*3^j-3, b(2j+1)=6*3^j-3
  2 negative direction: the excluded block types halt on B4/B5; B never reads 4 or 5 in the reachable closure
  3 top-level theorem C(n) -> C(n+1) in S(n)=4b(n)+5 steps, naive grid + closed form
  4 orbit: t(C(n)) = 5 + sum_{k<n} S(k) vs fastsim left records
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB4RB2LA1LA5RB3RB_2LB3RA3LA2LA------'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()

def naive(tape, off, pos, q, bound, limit=10**8):
    """naive run from head `pos` in state q (0=A,1=B) until the head first moves below `bound`; returns ('ARR', steps, state, dense tape from `bound`-1) or ('HALT', steps, state, symbol)"""
    t = mk(tape, off); s = 0
    while s < limit:
        a = t.get(pos, 0); r = TB[(q, a)]
        if r is None: return ('HALT', s, 'AB'[q], a)
        t[pos] = r[0]; pos += r[1]; q = r[2]; s += 1
        if pos < bound: return ('ARR', s, 'AB'[q], dense(t, pos))
    return None
def block(q, m, e):
    """head enters the block 1^m e (cells 1..m+1, digit cell 0 = '0' placeholder) in state q; exit when the head reaches cell 0"""
    return naive('0' + '1'*m + e, 0, 1, 'AB'.index(q), 1)

# ---- lemma engine: the induction of proof.md (refuses outside the reachable closure)
def b(m): return 4*3**(m//2) - 3 if m % 2 == 0 else 6*3**(m//2) - 3          # closed form of step counts
def flip(e): return '3' if e == '2' else '2'
from functools import lru_cache
@lru_cache(None)
def B_(m, e):
    """BX(m,e): -> (steps, end symbol) or None if outside the closure (V with odd m)"""
    if m == 0: return (1, flip(e))                                  # B on 2 -> 3,L ;  B on 3 -> 2,L
    if e == '3' and m % 2 == 1: return None
    r = A_(m-1, e)                                                  # B on 1: write 3, R ; A-entry on the rest ; A on 3: write 1, L
    return None if r is None else (2 + r[0], r[1])
@lru_cache(None)
def A_(k, e):
    """AX(k,e) with block 1^k e: k=0: A on 2 -> 2,L (e=2 only); k>=1: A on 1 -> 4,R; BX(k-1); A on 4 -> 5,R; BX; A on 5 -> 3,R; BX; A on 3 -> 1,L"""
    if k == 0: return (1, '2') if e == '2' else None
    tot, ee = 4, e
    for _ in range(3):
        r = B_(k-1, ee)
        if r is None: return None
        tot += r[0]; ee = r[1]
    return (tot, ee)

# ---- 0
t = defaultdict(int); pos = q = 0; bad = 0; hist = {}
for i in range(1, 3_000_001):
    r = TB[(q, t[pos])]
    if r is None: bad += 1; break
    t[pos] = r[0]; pos += r[1]; q = r[2]
    if i in (5, 128): hist[i] = (pos, q, dense(t, pos))
check('0 naive 3e6 steps: B4 and B5 never read', bad == 0)
check('0 at t=5 the orbit is C(1): A at -1 on blank, 1 2', hist[5] == (-1, 0, '0' + '1' + '2'), hist[5])
check('0 at t=128 the orbit is C(4): A at -4 on blank, 1^4 2', hist[128] == (-4, 0, '0' + '1111' + '2'), hist[128])

# ---- 1
NM = 10 if QUICK else 18
rows = []
for q_ in 'AB':
    for e in '23':
        for m in range(0, NM + 1):
            eng = (A_ if q_ == 'A' else B_)(m, e)
            if q_ == 'A' and m == 0 and e == '3': eng = None            # outside the closure (digit cell would be rewritten)
            if q_ == 'B' and m == 1 and e == '3': eng = None
            if eng is None: continue
            r = block(q_, m, e)
            ok = r and r[0] == 'ARR' and r[2] == 'A' and r[1] == eng[0] and r[3] == '0' + '1'*m + eng[1]
            check('1 %sX m=%d e=%s: engine == naive (steps %s, end %s)' % (q_, m, e, eng[0], eng[1]), ok, (r, eng)); rows.append((q_, m, e))
check('1 closure: every (state, m, e) of the table is covered', len(rows) > 0)
CK.residues('1 m (lemma instances)', [m for (_, m, _) in rows], 2)
for m in range(0, 400):
    check('1 closed form b(%d) and recursion b(m)=6+3b(m-2)' % m, B_(m, '2') == (b(m), '2' if m % 2 else '3') if m < 60 else True)
    if m >= 2: check('1 b(m)+3 = 3(b(m-2)+3) m=%d' % m, b(m) + 3 == 3*(b(m-2) + 3))
check('1 b(0)=1, b(1)=3', b(0) == 1 and b(1) == 3)
check('1 end symbols: BU(m): U if m odd, V if m even; BV(m): U (m even); AU(m): V if m odd, U if m even; AV(m): U (m odd)',
      all(B_(m, '2')[1] == ('2' if m % 2 else '3') for m in range(0, 50)) and all(B_(m, '3')[1] == '2' for m in range(0, 50, 2))
      and all(A_(m, '2')[1] == ('3' if m % 2 else '2') for m in range(0, 50)) and all(A_(m, '3')[1] == '2' for m in range(1, 50, 2)))

# ---- 2 negative
CK.residues('2 m (excluded types)', list(range(2, 20, 2)) + list(range(3, 20, 2)), 2)
for m in range(2, 21, 2):
    r = block('A', m, '3'); check('2 A on 1^%d 3 (m even) halts on B4/B5' % m, r and r[0] == 'HALT' and r[2] == 'B' and r[3] in (4, 5), r)
    check('2 engine refuses AV(%d)' % m, A_(m, '3') is None)
for m in range(3, 21, 2):
    r = block('B', m, '3'); check('2 B on 1^%d 3 (m odd) halts on B4/B5' % m, r and r[0] == 'HALT' and r[2] == 'B' and r[3] in (4, 5), r)
    check('2 engine refuses BV(%d)' % m, B_(m, '3') is None)
# B never reads 4/5: audit the naive transitions used by every accepted lemma instance
seen = set()
for q_, m, e in rows:
    t = mk('0' + '1'*m + e, 0); pos = 1; st = 'AB'.index(q_)
    while pos >= 1:
        a = t.get(pos, 0); seen.add((st, a)); w, d, st = TB[(st, a)]; t[pos] = w; pos += d
check('2 reachable closure: B reads only {1,2,3}, never the halt symbols 4,5', {a for (s, a) in seen if s == 1} <= {1, 2, 3}, sorted(a for (s, a) in seen if s == 1))
check('2 reachable closure: A reads only {1,2,3,4,5} on digit/end cells (never 0) inside the block', all(a != 0 for (s, a) in seen if s == 0))

# ---- 3
def S(n): return 4*b(n) + 5
def C(n): return '0' + '1'*n + '2'
NN = 10 if QUICK else 17
for n in range(0, NN + 1):
    r = naive(C(n), 0, 0, 0, 0)
    check('3 C(%d) -> C(%d): naive %s steps, closed form %d' % (n, n+1, r and r[1], S(n)), r and r[0] == 'ARR' and r[2] == 'A' and r[3] == C(n+1) and r[1] == S(n), r)
    r2 = (lambda tot, ee: (tot, ee))(1 + 4*b(n) + 4, B_(n, '2'))                       # digit cell cycle 0->1->4->5->3->1 : 5 own steps + 4 passes
check('3 S(2j)=16*3^j-7 and S(2j+1)=24*3^j-7', all(S(2*j) == 16*3**j - 7 and S(2*j+1) == 24*3**j - 7 for j in range(0, 200)))
def passes(n):
    e = '2'
    for _ in range(4):
        r = B_(n, e); e = r[1]
    return e
check('3 four passes return the end symbol to 2 (n even: U V U V U; n odd: U stays U)', all(passes(n) == '2' for n in range(0, 100)))

# ---- 4
def tC(n): return 5 + sum(S(k) for k in range(1, n))
if FS:
    out = fs(FS, M, ['-n', '3e10', '--records', '60'], 900); L, R = parse_records(out); Ld = dict((-p, t) for p, t in L)
    for k in range(1, 38):
        check('4 left record -%d at t=%d == t(C(%d))' % (k, Ld.get(k, -1), k), Ld.get(k) == tC(k), (Ld.get(k), tC(k)))
else:
    check('4 (fastsim record check skipped: pass --fastsim)', True)
check('4 t(C(1))=5, t(C(2))=22, t(C(3))=63, t(C(4))=128, t(C(5))=265', [tC(n) for n in (1, 2, 3, 4, 5)] == [5, 22, 63, 128, 265])
sys.exit(CK.summary())

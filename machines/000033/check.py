#!/usr/bin/env python3
"""
holdout33_proof_check.py -- machine #33  1RB2RA3LB4LB---2LB_2LA5RB1RA1LB1LA1LA   (halt cell A4)
Checks every claim of holdout33_PROOF.md.  Pure python, no dependencies.  Usage:
    python3 holdout33_proof_check.py [--quick] [--fastsim PATH [--jmax N]]
Sections
  0 ground truth: naive run, never reads A4, A3 count == B4 count
  1 sweep lemmas RA, RB, ALT5, DL: one-iteration identities with arbitrary neighbours (finite, exhaustive)
  2 macro rules E->D, D->E, D(a,0)->F, D(a,1)->F, F->G, G->P, P->E: exact outputs and step counts on grids
  3 shape stability of D(a,k): loop skeleton constant, loop counts affine in (a/3,k)
  4 outer loop: P(n)->P(n') closed map on odd n>=17 and exact cycle-time formulas, vs naive run
"""
import sys, re, subprocess, itertools
from collections import defaultdict
from fractions import Fraction as Fr
M = '1RB2RA3LB4LB---2LB_2LA5RB1RA1LB1LA1LA'
def parse(M):
    T = {}
    for s, part in enumerate(M.split('_')):
        for c in range(len(part)//3):
            e = part[3*c:3*c+3]
            T[(s, c)] = None if e == '---' else (int(e[0]), 1 if e[1] == 'R' else -1, ord(e[2])-65)
    return T
TB = parse(M)
E = lambda a, k: '12'+'1'*6+'12'*5+'1'*a+'12'*k+'2'
D = lambda a, k: '1'*15+'12'*2+'1'*a+'12'*k+'2'
P = lambda n: '1'*n
F = lambda X: '111'+'12'*8+'1'*X
G = lambda X: '12'+'1'*12+'12'*3+'1'*X
def mk(s, off=0):
    t = defaultdict(int)
    for i, c in enumerate(s): t[i+off] = int(c)
    return t
def dense(t, lo):
    hi = max([k for k, v in t.items() if v]+[lo])
    return ''.join(str(t[k]) for k in range(lo, hi+1))
def arrive(s, limit=10**7, events=False):
    """head in state A on blank cell 0, string s on cells 1..; run until first move onto a cell <0.
    returns (state, string from cell -1, steps[, event list]); raises on halt (A4 read)."""
    t = mk(s, 1); pos = 0; q = 0; n = 0; ev = []
    while n < limit:
        r = TB[(q, t[pos])]
        if r is None: raise RuntimeError('HALT reached')
        if events: ev.append('AB'[q]+str(t[pos]))
        w, d, q = r; t[pos] = w; pos += d; n += 1
        if pos < 0:
            out = ('AB'[q], dense(t, -1), n)
            return out+(ev,) if events else out
    raise RuntimeError('limit')
FAIL = []
def check(name, cond):
    print(('ok   ' if cond else 'FAIL ')+name)
    if not cond: FAIL.append(name)

# ---------------------------------------------------------------- 0
def sec0(N=3_000_000):
    t = defaultdict(int); pos = 0; q = 0; a3 = b4 = a4 = 0; lo = hi = 0
    for n in range(N):
        s = t[pos]
        if q == 0 and s == 3: a3 += 1
        if q == 1 and s == 4: b4 += 1
        r = TB[(q, s)]
        if r is None: a4 += 1; break
        t[pos] = r[0]; pos += r[1]; q = r[2]; lo = min(lo, pos); hi = max(hi, pos)
    check('0 naive %d steps: A4 never read' % N, a4 == 0)
    check('0 every written 4 is read by B at once (A3 reads == B4 reads, +-1)', abs(a3-b4) <= 1)
    return lo, hi

# ---------------------------------------------------------------- 1 lemmas
def run_from(t, pos, q, steps):
    for _ in range(steps):
        w, d, q = TB[(q, t[pos])]; t[pos] = w; pos += d  # q reassigned below
    return pos
def step(t, pos, q):
    w, d, nq = TB[(q, t[pos])]; t[pos] = w; return pos+d, nq
def sec1():
    syms = range(6)
    ok = True
    # RA: A over a 1 writes 2 and moves right staying in A -> A 1^x = 2^x A
    ok &= TB[(0, 1)] == (2, 1, 0)
    check('1 RA  A1 -> 2RA', ok)
    check('1 RB  B1 -> 5RB', TB[(1, 1)] == (5, 1, 1))
    # ALT5 (heading left): A on 5 -> 2LB, B on 5 -> 1LA. two cells per iteration, writes 2 then 1.
    check('1 ALT5 A5 -> 2LB and B5 -> 1LA', TB[(0, 5)] == (2, -1, 1) and TB[(1, 5)] == (1, -1, 0))
    # DL: A at c on '2', cells c-2..c = 2 2 2, any neighbours: exactly 11 steps -> cells c-2..c = 1 1 1, head c-3 state A,
    # reads only c-2..c, never touches c+1.. or c-3..  (the arbitrary cells c-3 and c+1 are checked unchanged).
    good = True
    for left, right in itertools.product(syms, syms):
        t = defaultdict(int)
        for c in (-2, -1, 0): t[c] = 2
        t[-3] = left; t[1] = right
        pos, q = 0, 0; seen = set()
        for n in range(11):
            seen.add(pos); pos, q = step(t, pos, q)
        good &= (pos == -3 and q == 0 and [t[c] for c in (-2, -1, 0)] == [1, 1, 1]
                 and t[-3] == left and t[1] == right and seen <= {-2, -1, 0})
    check('1 DL  11-step identity, A on last of 2 2 2 -> 1 1 1, head 3 cells left in A, arbitrary neighbours', good)

# ---------------------------------------------------------------- 2 rules
def sec2(quick):
    A = 24 if quick else 45; K = 16 if quick else 30
    ok = True
    for a in range(0, A+1):
        for k in range(0, K+1):
            r = arrive(E(a, k)); ok &= (r[0] == 'A' and r[1] == '0'+D(a, k) and r[2] == 151)
    check('2 E(a,k)->D(a,k) in 151 steps (a<=%d,k<=%d)' % (A, K), ok)
    ok = True
    for a in range(0, A+1, 3):
        for k in range(2, K+1):
            r = arrive(D(a, k)); ok &= (r[0] == 'A' and r[1] == '0'+E(a+6, k-2) and r[2] == 137+Fr(28*a, 3))
    check('2 D(a,k)->E(a+6,k-2) in 137+28a/3 steps, a=0 mod 3, k>=2', ok)
    ok0 = ok1 = True
    for a in range(0, 2*A+1, 3):
        r = arrive(D(a, 0)); ok0 &= (r[0] == 'A' and r[1] == '0'+F(a+6) and r[2] == 111+14*a)
        r = arrive(D(a, 1)); ok1 &= (r[0] == 'A' and r[1] == '0'+F(a+4) and r[2] == 91+Fr(28*a, 3))
    check('2 D(a,0)->F(a+6) in 111+14a steps', ok0)
    check('2 D(a,1)->F(a+4) in 91+28a/3 steps', ok1)
    ok = True
    for X in range(0, 100):
        r = arrive(F(X)); ok &= (r[0] == 'A' and r[1] == '0'+G(X) and r[2] == 141)
    check('2 F(X)->G(X) in 141 steps', ok)
    ok = True
    for X in range(0, 100):
        r = arrive(G(X)); ok &= (r[0] == 'A' and r[1] == '0'+P(X+21) and r[2] == 235)
    check('2 G(X)->P(X+21) in 235 steps', ok)
    ok = True
    for n in range(17, 300, 2):
        r = arrive(P(n)); ok &= (r[0] == 'A' and r[1] == '0'+E(0, (n-17)//2) and r[2] == 2*n+55)
    check('2 P(n)->E(0,(n-17)/2) in 2n+55 steps, odd n>=17', ok)


def a3_left_neighbours(s):
    t = mk(s, 1); pos = 0; q = 0; c = defaultdict(int)
    while True:
        sym = t[pos]
        if q == 0 and sym == 3: c[t[pos-1]] += 1
        w, d, q = TB[(q, sym)]; t[pos] = w; pos += d
        if pos < 0: return c
def sec2b():
    """Halting reduction: A reads a 4 only if A3 (4LB) has a 2 on its left (B2=1RA steps A onto the 4).
    In every rule run the left neighbour at each A3 is a 1 (B1=5RB, then B4=1LA erases the 4)."""
    tot = defaultdict(int)
    ins = [P(n) for n in range(17, 200, 2)] + [D(a, k) for a in range(0, 61, 3) for k in range(0, 8)] + \
          [E(a, k) for a in range(0, 25) for k in range(8)] + [F(x) for x in range(40)] + [G(x) for x in range(40)]
    for s in ins:
        for key, v in a3_left_neighbours(s).items(): tot[key] += v
    check('2b every A3 event inside every rule run has a 1 on its left (%d events); so A4 is never read' % sum(tot.values()), set(tot) == {1})

# ---------------------------------------------------------------- 3 shapes
def events(s): return arrive(s, events=True)[3]
def compress(ev, minrep=2, maxp=14):
    i = 0; out = []
    while i < len(ev):
        best = None
        for p in range(1, maxp+1):
            r = 1
            while ev[i+r*p:i+(r+1)*p] == ev[i:i+p] and i+(r+1)*p <= len(ev): r += 1
            if r >= minrep+(1 if p == 1 else 0) and (best is None or r*p > best[0]*best[1]): best = (r, p)
        if best:
            r, p = best; out.append(('L', ' '.join(ev[i:i+p]), r)); i += r*p
        else: out.append(('s', ev[i])); i += 1
    shape = []; cnt = []
    for o in out:
        if o[0] == 's': shape.append(o[1])
        else: shape.append('{'+o[1]+'}'); cnt.append(o[2])
    return tuple(shape), cnt
def sec3(quick):
    A = 45 if quick else 90
    for kk in (0, 1, 2, 3, 6):
        pts = {}
        for a in range(6, A+1, 3):
            pts[a//3] = compress(events(D(a, kk)))
        shapes = {s for s, c in pts.values()}
        ok = len(shapes) == 1
        if ok:
            keys = sorted(pts); i0, i1 = keys[0], keys[1]
            for j in range(len(pts[i0][1])):
                sl = Fr(pts[i1][1][j]-pts[i0][1][j], i1-i0)
                ok &= all(pts[i][1][j]-pts[i0][1][j] == sl*(i-i0) for i in keys)
        check('3 D(3i,%d), 2<=i<=%d: one loop skeleton (%d items), loop counts affine in i' % (kk, A//3, len(next(iter(shapes)))), ok)
    for a in (6, 9, 15, 30):
        pts = {k: compress(events(D(a, k))) for k in range(2, 30)}
        ok = len({s for s, c in pts.values()}) == 1
        for j in range(len(pts[2][1])):
            sl = pts[3][1][j]-pts[2][1][j]
            ok &= all(pts[k][1][j]-pts[2][1][j] == sl*(k-2) for k in pts)
        check('3 D(%d,k), 2<=k<=29: one skeleton, loop counts affine in k' % a, ok)

# ---------------------------------------------------------------- 4 outer loop
def macro_next(n):
    """P(n) -> P(n') via the rules; returns (n', steps)."""
    assert n >= 17 and n % 2 == 1
    k0 = (n-17)//2; t = 2*n+55; a = 0; k = k0
    t += 151                      # E(0,k0)->D(0,k0)
    while True:
        if k >= 2:
            t += 137+28*(a//3)+151; a += 6; k -= 2     # D->E then E->D
        else: break
    if k == 0: t += 111+14*a; X = a+6
    else: t += 91+28*(a//3); X = a+4
    t += 141+235                 # F->G->P
    return X+21, t
def sec4(quick):
    # closure and the closed maps
    ok = True
    for n in range(17, 20001, 2):
        n2, _ = macro_next(n)
        want = (3*n+3)//2 if n % 4 == 1 else (3*n-7)//2
        ok &= (n2 == want and n2 % 2 == 1 and n2 >= 17)
    check('4 odd n>=17: n=1 mod 4 -> (3n+3)/2, n=3 mod 4 -> (3n-7)/2, result odd and >=17', ok)
    ok = True
    for n in range(17, 3000, 2):
        _, t = macro_next(n)
        n7 = n
        if n % 10 == 7:
            m = (n-7)//10
            f = 175*m*m+390*m-9 if m % 2 == 0 else 175*m*m+530*m+22
            ok &= (t == f)
    check('4 cycle time = 175m^2+390m-9 (m even) / 175m^2+530m+22 (m odd) for n=7+10m', ok)
    # macro orbit vs naive: each P(n)->P(n') step is a real arrival at the next pure block
    ok = True; n = 27; tot = 0; chain = []
    while n < (200 if quick else 700):
        n2, t = macro_next(n)
        tot += t; chain.append(n)
        # naive: from P(n) chain E..F..G..P by arrive() composition
        s = P(n); tt = 0
        while True:
            r = arrive(s); tt += r[2]; s = r[1][1:]
            if re.fullmatch('1*', s) and len(s) == n2: break
            if tt > 10**8: raise RuntimeError
        ok &= (tt == t)
        n = n2
    check('4 macro orbit from P(27) (%d cycles) matches naive arrive() chain: sizes and exact step counts' % len(chain), ok)
    # global: naive run reaches P(27) at t=715 and every later P(n) at predicted times
    t = defaultdict(int); pos = 0; q = 0; leftmin = 0; ts = 715; targets = {}; n = 27; T = 715
    for _ in range(6):
        targets[T] = n; n, d = macro_next(n); T += d
    pos = 0; q = 0; found = {}
    for st in range(max(targets)+1):
        if st in targets:
            # head should be on blank cell left of the 1^n block, in state A
            L = targets[st]
            found[st] = (q == 0 and t[pos] == 0 and all(t[pos+1+i] == 1 for i in range(L)) and t[pos+1+L] == 0 and pos <= leftmin)
        w, d, q2 = TB[(q, t[pos])]; t[pos] = w; pos += d; q = q2; leftmin = min(leftmin, pos)
    check('4 naive run is in state A on a fresh blank cell in front of 1^n at t=715 (n=27) and at the next 5 predicted (t,n)', all(found.values()) and len(found) == 6)


# ---------------------------------------------------------------- 5 fastsim (optional)
def sec5(path, jmax):
    """fastsim --at T --dense must show state A, head on the fresh blank, tape 1^n at each predicted (T,n)."""
    n = 27; T = 715; ok = True; cnt = 0
    for j in range(jmax+1):
        if j >= 1:
            r = subprocess.run([path, '-n', str(T), '--at', str(T), '--dense', '-t', '100', M], capture_output=True, text=True)
            m = re.search(r'at (\d+) state=(\w) pos=(-?\d+) min=(-?\d+) max=(-?\d+)\ndense (-?\d+) (-?\d+) (\d+)', r.stdout)
            good = bool(m) and m.group(2) == 'A' and int(m.group(3)) == int(m.group(4)) == int(m.group(6)) and m.group(8) == '0'+'1'*n
            ok &= good; cnt += 1
        n2, d = macro_next(n); T += int(d); n = n2
    check('5 fastsim exact tape 1^n at %d predicted cycle times (last t=%d)' % (cnt, T), ok)

if __name__ == '__main__':
    quick = '--quick' in sys.argv
    sec0(300_000 if quick else 3_000_000); sec1(); sec2(quick); sec2b(); sec3(quick); sec4(quick)
    if '--fastsim' in sys.argv:
        sec5(sys.argv[sys.argv.index('--fastsim')+1], int(sys.argv[sys.argv.index('--jmax')+1]) if '--jmax' in sys.argv else 16)
    print('\nALL CHECKS PASSED' if not FAIL else '\nFAILED: %s' % FAIL)
    sys.exit(1 if FAIL else 0)

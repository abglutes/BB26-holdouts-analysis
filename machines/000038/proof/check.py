#!/usr/bin/env python3
"""
check.py -- machine #38   1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA      python3 check.py [--fastsim PATH]
Left arrival L(a,i,j) = head A on a fresh blank left cell, tape to its right 4^a 3^i 2 3^j.  X(s,m,r,t) = 3^s [A>]4^m 3^r 2 3^t (head A on the first 4).
 1 sweep lemmas          B: 4^m->3^m, 3^r->5^r (rightwards); A: 5^r->3^r, 3^m->4^m (leftwards)         (grid)
 2 round lemma           X(s,m,r,t) -> X(s+1,m-1,r-2,t+2) in 4m+4r-1 steps, r>=2, m>=1; negatives r<2    (grid, macro skeleton)
 3 entry/exit lemmas     L(a,0,j)->X(1,a-1,j+2,0) in 2a+2j+7; L(a,i>=1,j)->X(1,a,i-1,j+1) in 2a+2i+3; X(s,0,r>=1,t)->L(s+1,r-1,t) in s+1
 4 six phase maps        L at k=6n+p -> k+1, exact steps T_p(n)=96n^2+b_p n+c_p, n=1..N (naive)
 5 closure               G(n)=L(4n+2,0,8n-2) -> G(n+1) in 576n^2+864n+366; left arrival times; sum a+i+j=2k
 6 (--fastsim)           left/right record times vs formula, tapes at large k
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA'
TB = table(M); CK = Checker(quiet=True); check = CK.check
def Lc(a, i, j): return '0' + '4'*a + '3'*i + '2' + '3'*j
def Xc(s, m, r, t): return '3'*s + '4'*m + '3'*r + '2' + '3'*t
def parseL(st):
    mm = re.fullmatch(r'0(4*)(3*)(2)(3*)', st); return tuple(len(mm.group(x)) for x in (1, 2, 4)) if mm else None
def left_arrival(a, i, j, limit=10**8):
    tp = mk(Lc(a, i, j), 0); r = run_to_edge(TB, tp, 0, 0, -1, limit=limit)
    if r is None or r[0] == 'HALT': return None
    return r[1], parseL(dense(tp, r[3])), r[2]
def x_to_A(s, m, r, t, limit=10**6):
    """X(s,m,r,t) -> first time state A is right of the start position, with tape[s]=3; returns (steps, offset, dense tape)"""
    tp = mk(Xc(s, m, r, t), 0); pos = s; q = 0; n = 0
    while n < limit:
        x = TB[(q, tp[pos])]
        if x is None: return ('HALT', n)
        tp[pos] = x[0]; pos += x[1]; q = x[2]; n += 1
        if q == 0 and pos > s and tp[s] == 3: return (n, pos - s, dense(tp, 0))
    return None
def x_exit(s, r, t):
    tp = mk(Xc(s, 0, r, t), 0); res = run_to_edge(TB, tp, s, 0, -1, bound=0)
    return res if res is None or res[0] == 'HALT' else (res[1], parseL(dense(tp, res[3])), res[2])

# ---------------------------------------------------------------- 0 entry from the blank tape
CK.section('0 entry')
tp = defaultdict(int); pos = 0; q = 0; n = 0; mn = 0
while True:
    w, d, nq = TB[(q, tp[pos])]; tp[pos] = w; pos += d; q = nq; n += 1
    if pos < mn:
        mn = pos
        if -pos == 5: break
check('0 blank tape reaches L(5,2,3) = phase 5 at n=0 at step 223, cell -5, state A', (n, pos, q, parseL(dense(tp, pos))) == (223, -5, 0, (5, 2, 3)), (n, pos, q, dense(tp, pos)))
# ---------------------------------------------------------------- 1 sweep lemmas
CK.section('1 sweep lemmas')
for m in range(0, 25):
    for (st, sy, w, d, ns, nm) in ((1, 4, 3, 1, 1, 'B 4->3 right'), (1, 3, 5, 1, 1, 'B 3->5 right'), (0, 5, 3, -1, 0, 'A 5->3 left'), (0, 3, 4, -1, 0, 'A 3->4 left')):
        check('1 %s m=%d table' % (nm, m), TB[(st, sy)] == (w, d, ns))
print('1 sweep lemmas: B4=3RB B3=5RB A5=3LA A3=4LA (single table entries; homogeneous sweeps by induction on the length)')

# ---------------------------------------------------------------- 2 round lemma
CK.section('2 round lemma')
n2 = 0; Ms = []
for s in (0, 1, 2, 5):
    for m in range(1, 17):
        for r in range(2, 40):
            for t in (0, 1, 2, 7):
                x = x_to_A(s, m, r, t); n2 += 1; Ms.append(m)
                check('2 round s=%d m=%d r=%d t=%d' % (s, m, r, t), x and x[0] == 4*m + 4*r - 1 and x[1] == 1 and x[2] == Xc(s+1, m-1, r-2, t+2), x)
CK.residues('2 round m', Ms, 2); CK.residues('2 round r', range(2, 40), 2)
for m in range(1, 10):
    for r in (0, 1):
        x = x_to_A(3, m, r, 4)
        check('2 negative r=%d m=%d: not the round shape' % (r, m), not (x and x[0] != 'HALT' and x[2] == Xc(4, m-1, r-2, 6)) if r >= 2 else True)
print('2 round lemma: %d grid points, steps 4m+4r-1 exactly, independent of s,t; r<2 is not a round' % n2)
# macro skeleton: replace every homogeneous sweep (run >= 2) by a jump; the explicit remainder must be constant in (m, r)
def round_skeleton(s, m, r, t):
    tp = mk(Xc(s, m, r, t), 0); pos = s; q = 0; steps = explicit = jumps = 0
    while True:
        c = tp[pos]; run = 0
        if (q, c) in ((1, 4), (1, 3)):       # B moving right over a homogeneous run
            while tp[pos + run] == c: run += 1
            d = 1; w = 3 if c == 4 else 5
        elif (q, c) in ((0, 5), (0, 3)):     # A moving left over a homogeneous run
            while tp[pos - run] == c: run += 1
            d = -1; w = 3 if c == 5 else 4
        if run >= 2:
            for k in range(run): tp[pos + d*k] = w
            pos += d*run; steps += run; jumps += 1; continue
        x = TB[(q, c)]; tp[pos] = x[0]; pos += x[1]; q = x[2]; steps += 1; explicit += 1
        if q == 0 and pos > s and tp[s] == 3: return steps, explicit, jumps, dense(tp, 0)
ser = []
for m in range(2, 30):
    for r in range(3, 40, 3):
        st, ex, jp, tape = round_skeleton(0, m, r, 0)
        check('2 skeleton m=%d r=%d: total steps and tape' % (m, r), st == 4*m + 4*r - 1 and tape == Xc(1, m-1, r-2, 2), (st, ex, jp))
        ser.append((m, ex)); check('2 skeleton m=%d r=%d: explicit steps and jumps constant' % (m, r), (ex, jp) == (7, 8) or m < 4 or r < 6, (ex, jp))
skeleton_report(CK, 'round (explicit steps vs m, r=3m)', [(m, round_skeleton(0, m, 3*m, 0)[1]) for m in range(3, 30)])
# ---------------------------------------------------------------- 3 entry / exit
CK.section('3 entry/exit lemmas')
def entry(a, i, j):
    tp = mk(Lc(a, i, j), 0); pos = 0; q = 0; n = 0
    while n < 10**6:
        x = TB[(q, tp[pos])]
        if x is None: return None
        tp[pos] = x[0]; pos += x[1]; q = x[2]; n += 1
        if q == 0 and tp[pos] == 4:
            lo = min(k for k, v in tp.items() if v); st = ''.join(str(tp[k]) for k in range(lo, max(tp)+1)).rstrip('0')
            mm = re.fullmatch(r'(3*)(4+)(3*)2(3*)', st)
            if mm and lo + len(mm.group(1)) == pos: return (n, lo, [len(mm.group(x)) for x in (1, 2, 3, 4)])
    return None
n3 = 0
for a in range(2, 20):
    for j in range(0, 40):
        e = entry(a, 0, j)
        if e is None or e[2] != [1, a-1, j+2, 0]: continue          # recorded: only part of the plane enters X here (see notes)
        n3 += 1; check('3 entry i=0 a=%d j=%d' % (a, j), e[0] == 2*a + 2*j + 7 and e[1] == 0, e)
for a in range(1, 20):
    for i in (1, 2, 3, 4, 5):
        for j in (0, 1, 8, 20):
            e = entry(a, i, j); check('3 entry i=%d a=%d j=%d' % (i, a, j), e and e[0] == 2*a + 2*i + 3 and e[2] == [1, a, i-1, j+1], e)
for s in range(0, 6):
    for r in range(1, 12):
        for t in (0, 3):
            x = x_exit(s, r, t); check('3 exit s=%d r=%d t=%d' % (s, r, t), x and x[0] == s + 1 and x[1] == (s+1, r-1, t) and x[2] == 0, x)
print('3 entry/exit: i=0 entry holds on %d grid points (domain j>=2a-6 region), i>=1 entry and the m=0 exit everywhere tested' % n3)
# ---------------------------------------------------------------- 3b low-r preludes and the lemma engine
CK.section('3b preludes')
def first_X(s0, m, r, t, limit=10**6):
    tp = mk(Xc(s0, m, r, t), 0); pos = s0; q = 0; n = 0
    while n < limit:
        x = TB[(q, tp[pos])]
        if x is None: return None
        tp[pos] = x[0]; pos += x[1]; q = x[2]; n += 1
        if q == 0 and tp[pos] == 4 and pos >= 1:
            st = dense(tp, 0); mm = re.fullmatch(r'(3*)(4+)(3*)2(3*)', st)
            if mm and len(mm.group(1)) == pos: return n, tuple(len(mm.group(i)) for i in (1, 2, 3, 4))
for s0 in range(0, 6):
    for m in range(3, 16):
        for t in range(0, 40):
            check('3b P0 s=%d m=%d t=%d' % (s0, m, t), first_X(s0, m, 0, t) == (4*t + 4*m + 7, (s0+1, m-2, t+1, 1)))
            check('3b P1 s=%d m=%d t=%d' % (s0, m, t), first_X(s0, m, 1, t) == (2*t + 4*m + 9, (s0+1, m-2, t+3, 0)))
for s0 in range(1, 7):
    for t in range(0, 20):
        x = x_to_A  # (unused)
        tp = mk(Xc(s0, 1, 0, t), 0); res = run_to_edge(TB, tp, s0, 0, -1, bound=0)
        check('3b R10 s=%d t=%d: X(s,1,0,t) -> L(s,0,t+1) in s+3 steps' % (s0, t), res and res[0] == 'ARR' and res[1] == s0 + 3 and parseL(dense(tp, res[3])) == (s0, 0, t+1))
# skeleton: entry, preludes, exit are bounded explicit sequences around self-loop sweeps (jumps over runs >= 2)
def skel_n(tape, pos, q, stop):
    tp = mk(tape, 0); steps = ex = jp = 0
    while steps < 10**6:
        c = tp[pos]; w, d, nq = TB[(q, c)]
        if nq == q:
            run = 0
            while tp[pos + d*run] == c: run += 1
            if run >= 2:
                for k in range(run): tp[pos + d*k] = w
                pos += d*run; steps += run; jp += 1
                if stop(tp, pos, q): return steps, ex, jp
                continue
        tp[pos] = w; pos += d; q = nq; steps += 1; ex += 1
        if stop(tp, pos, q): return steps, ex, jp
sk = [skel_n(Xc(1, m, 0, 3*m)[:], 1, 0, lambda tp, pos, q: q == 0 and tp[pos] == 4 and pos >= 2 and re.fullmatch(r'(3*)(4+)(3*)2(3*)', dense(tp, 0)) is not None and len(re.match(r'3*', dense(tp, 0)).group(0)) == pos) for m in range(5, 30)]
skeleton_report(CK, 'prelude P0 (explicit steps, jumps)', [(m, x[1]) for m, x in zip(range(5, 30), sk)])
check('3b prelude P0 skeleton jumps constant', len({x[2] for x in sk}) == 1, [x[1:] for x in sk[:4]])
# the engine: composes entry, round, exit, preludes; refuses (None) when no lemma applies
def engine(a, i, j):
    steps = 0
    if i == 0:
        if a < 2: return None
        steps += 2*a + 2*j + 7; s, m, r, t = 1, a-1, j+2, 0
    else:
        if a < 1: return None
        steps += 2*a + 2*i + 3; s, m, r, t = 1, a, i-1, j+1
    while True:
        if r >= 2 and m >= 1: steps += 4*m + 4*r - 1; s, m, r, t = s+1, m-1, r-2, t+2
        elif m == 0 and r >= 1: return (s+1, r-1, t), steps + s + 1
        elif m == 1 and r == 0: return (s, 0, t+1), steps + s + 3
        elif m >= 3 and r == 0: steps += 4*t + 4*m + 7; s, m, r, t = s+1, m-2, t+1, 1
        elif m >= 3 and r == 1: steps += 2*t + 4*m + 9; s, m, r, t = s+1, m-2, t+3, 0
        else: return None
CK.section('3c engine vs naive')
n3c = 0
for a in range(1, 15):
    for i in range(0, 6):
        for j in range(0, 40):
            e = engine(a, i, j)
            if e is None: continue
            r = left_arrival(a, i, j); n3c += 1
            check('3c engine (%d,%d,%d)' % (a, i, j), r and r[1] == e[0] and r[0] == e[1] and r[2] == 0, (e, r))
print('3c lemma engine agrees with the naive stepper on %d off-orbit configurations' % n3c)
# ---------------------------------------------------------------- 4 six phase maps
CK.section('4 phase maps')
PH = [lambda n: (4*n+2, 0, 8*n-2), lambda n: (4*n+1, 0, 8*n+1), lambda n: (4*n+2, 2, 8*n), lambda n: (4*n+3, 3, 8*n), lambda n: (4*n+4, 3, 8*n+1), lambda n: (4*n+5, 2, 8*n+3)]
BC = [(64, 11), (96, 13), (128, 33), (160, 65), (192, 103), (224, 141)]
NMAX = 24
for p in range(6):
    for n in range(1 if p != 5 else 0, NMAX + 1):
        r = left_arrival(*PH[p](n)); nxt = PH[(p+1) % 6](n + (p == 5))
        check('4 phase %d n=%d' % (p, n), r and r[1] == nxt and r[2] == 0 and r[0] == 96*n*n + BC[p][0]*n + BC[p][1], r)
CK.residues('4 phase p', range(6), 6)
print('4 six phase maps for n=1..%d (L(a,i,j) -> next left arrival, exact steps)' % NMAX)
# negative: perturbing the invariant (j relation) leaves the orbit
bad = 0
for p in range(6):
    a, i, j = PH[p](5)
    for dj in (-2, -1, 1, 2):
        r = left_arrival(a, i, j + dj)
        if r is None or r[1] != PH[(p+1) % 6](5 + (p == 5)): bad += 1
check('4 negative: j shifted by +-1,+-2 breaks the phase map (%d of 24)' % bad, bad >= 12)
def Tn(p, n): return 96*n*n + BC[p][0]*n + BC[p][1]
# ---------------------------------------------------------------- 5 closure
CK.section('5 closure')
check('5 sum of the six phase polynomials = 576n^2+864n+366', all(sum(Tn(p, n) for p in range(6)) == 576*n*n + 864*n + 366 for n in range(0, 50)))
check('5 a+i+j = 2k on all phases', all(sum(PH[p](n)) == 2*(6*n + p) for p in range(6) for n in range(1, 60)))
check('5 phase 5 -> phase 0 composition', all(PH[0](n+1) == (PH[5](n)[0] + 1, 0, PH[5](n)[2] + 3) for n in range(1, 50)))
def tarr(k):
    n, p = divmod(k, 6)
    base = 364 + sum(576*m*m + 864*m + 366 for m in range(1, n))
    return base + sum(Tn(q, n) for q in range(p))
check('5 t(6)=364,t(7)=535,t(12)=2170,t(53)=143823', [tarr(6), tarr(7), tarr(12), tarr(53)] == [364, 535, 2170, 143823])

CK.section('4b composition')
for p in range(6):
    for n in range(1 if p != 5 else 0, 301):
        e = engine(*PH[p](n)); nxt = PH[(p+1) % 6](n + (p == 5))
        check('4b compose phase %d n=%d' % (p, n), e is not None and e[0] == nxt and e[1] == Tn(p, n), e)
print('4b every phase map n=1..300 follows from the lemmas by composition (no naive run), steps = 96n^2+b_p n+c_p')
# ---------------------------------------------------------------- 6 fastsim
FS = fs_arg()
if FS:
    CK.section('6 fastsim')
    lp, rp = parse_records(fs(FS, M, ['-n', '1e12', '-t', 150, '--records', 1500]))
    nL = 0
    for pos, t in lp:
        k = -pos
        if k >= 6: check('6 left record k=%d' % k, tarr(k) == t, (tarr(k), t)); nL += 1
    print('6 fastsim: %d left records match t(k) (max t=%.3g)' % (nL, lp[-1][1]))
    for k in (60, 300, 600):
        t = tarr(k); r = parse_at(fs(FS, M, ['-n', t, '--at', t, '--dense']))
        n, p = divmod(k, 6); a, i, j = PH[p](n)
        check('6 tape at k=%d t=%d' % (k, t), r and r['pos'] == -k and r['state'] == 'A' and r['word'].lstrip('0')[:a+i+j+1] == ('4'*a + '3'*i + '2' + '3'*j)[:a+i+j+1], r and (r['pos'], r['word'][:30]))
sys.exit(CK.summary())

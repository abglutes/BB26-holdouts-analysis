#!/usr/bin/env python3
"""
holdout29_proof_check.py  --  machine #29   1RB3RA4LA1LA5LB0LA_2LA1RB---2LA1LB5LA
Self-contained exact checker for the proof draft in holdout29_PROOF.md.
   python3 holdout29_proof_check.py [--fastsim PATH]
Naive one-step stepper = ground truth.  Checks:
  0  entry: blank tape --5 steps--> C(1,0) (head on a new left cell, state A)
  1  setup lemma   C(a,b) -> P(a+1,0,5^b) in a+6 steps               (grid)
  2  round rules   P(j,m,E) -> P(j-1,m',E') in T steps, E in {5^c,0 5^c,'',4 5^c,2 5^c}   (grid, exact steps)
  3  final rules   P(0,m,E) -> left arrival; E=2 5^c gives C(m+1,c); E=4 5^c gives 1^m 2 5^(c+1) which HALTS (B reads 2)
  4  superround    C(a,b), a-b odd -> C((a+3b+3)/2,(a-b+1)/2) in macro-time T(a,b); a-b even halts  (grid vs naive)
  5  closure/algebra: a'-b' = 2b+1 odd; orbit of C(1,0) stays on a in {3b-1,3b+1}; T = 12n^2+18n+7 / 12n^2+30n+19; t_k = (k+1)^3 - 3
  6  macro orbit vs naive tape at every left arrival up to ~4e6 steps
  7  (--fastsim) exact tape at t_k, k up to 9999 (t ~ 1e12) and the left/right record formulas vs fastsim --records
"""
import sys, re, subprocess
from collections import defaultdict
M = '1RB3RA4LA1LA5LB0LA_2LA1RB---2LA1LB5LA'
def parse(M):
    T = {}
    for s, part in enumerate(M.split('_')):
        for c in range(len(part)//3):
            e = part[3*c:3*c+3]
            T[(s, c)] = None if e == '---' else (int(e[0]), 1 if e[1] == 'R' else -1, ord(e[2])-65)
    return T
TB = parse(M)
fails = []
def check(name, cond, info=''):
    if not cond: fails.append(name); print('FAIL', name, info)
    return cond

# ---------------------------------------------------------------- naive primitives
def run_until(tape, pos, q, stop, limit=10**8):
    """step naively from (tape dict, pos, state q) until stop(pos,q,n,last_dir,tape) returns a result; 'HALT' result if undefined cell"""
    n = 0; last = None
    while n < limit:
        t = TB[(q, tape[pos])]
        if t is None: return ('HALT', n, pos)
        w, d, ns = t; tape[pos] = w; pos += d; q = ns; n += 1
        r = stop(pos, q, n, last, d, tape)
        if r is not None: return r
        last = d
    return None
def dense(tape, lo=0):
    hi = max([k for k, v in tape.items() if v] + [lo])
    return ''.join(str(tape[k]) for k in range(lo, hi+1))
def mk(s, off=0):
    t = defaultdict(int)
    for i, c in enumerate(s): t[i+off] = int(c)
    return t

def C(a, b): return '1'*a + '4' + '5'*b
def left_arrive(a, b):
    """C(a,b): head state A on the blank cell left of the string (string at cells 1..).  Run to first step onto a cell < 0.
    returns (string starting at the old blank cell 0, state, steps) or ('HALT',n,pos)"""
    t = mk(C(a, b), 1)
    def stop(pos, q, n, last, d, tape):
        if pos < 0: return (dense(tape, 0), 'AB'[q], n)
    return run_until(t, 0, 0, stop)

# ---------------------------------------------------------------- the macro system (paper rules)
def norm(E): return E.rstrip('0')
def pivot_next(j, m, E):
    """P(j,m,E), j >= 1  ->  (j-1, m', E', T)"""
    E = norm(E)
    if E == '':                                  return (j-1, m+2, '4', 2*m+7)
    if E[0] == '5':                              return (j-1, m+1, norm('0'+E[1:]), 2*m+3)
    if E[0] == '0':                              return (j-1, m+2, norm('0'+E[2:]) if len(E) > 2 else '', 2*m+7)
    if E[0] == '4' and set(E[1:]) <= {'5'}:      return (j-1, m, '2'+E[1:]+'5', 2*m+3)
    if E[0] == '2' and set(E[1:]) <= {'5'}:      return (j-1, m+1, '4'+E[1:], 2*m+3)
    raise ValueError(E)
def final(m, E):
    """P(0,m,E) -> ('C', a', b', T) or ('G', garbage string, T)"""
    E = norm(E)
    if E[:1] == '2' and set(E[1:]) <= {'5'}: return ('C', m+1, len(E)-1, 2*m+2)
    if E[:1] == '4' and set(E[1:]) <= {'5'}: return ('G', '1'*m+'2'+'5'*len(E), 2*m+2)
    return ('O', E, 2*m+2)                       # other end word: only reachable from a < b (off the orbit)
def super_macro(a, b):
    """C(a,b) -> next left arrival by the paper rules.  returns ('C',a',b',T) or ('G',string,T)"""
    T = a+6; j = a+1; m = 0; E = '5'*b if b else '2'
    while j >= 1:
        j, m, E, dt = pivot_next(j, m, E); T += dt
    r = final(m, E)
    return r[:-1] + (T + r[-1],)

# ---------------------------------------------------------------- 0 entry
tp = defaultdict(int); pos = 0; q = 0
for n in range(5):
    w, d, ns = TB[(q, tp[pos])]; tp[pos] = w; pos += d; q = ns
check('entry', pos == -1 and q == 0 and dense(tp, 0) == C(1, 0) and tp[-1] == 0, (pos, q, dense(tp, -1)))
print('0 entry: after 5 steps head is at -1 (new left cell), state A, tape right of it = %s = C(1,0)' % dense(tp, 0))

# ---------------------------------------------------------------- 1 setup lemma
def pivot_form(tape, pos, q, j_expected=None):
    s = dense(tape, 0); mm = re.fullmatch(r'(1*)3(1*)([^13].*|)', s)
    if q == 0 and mm and pos == len(mm.group(1))+1: return (len(mm.group(1)), len(mm.group(2)), norm(mm.group(3)))
def first_pivot(tape, pos, q):
    def stop(p, qq, n, last, d, tp_):
        if p < 0: return ('ARR', n)
        if last == -1 and d == 1 and qq == 0:
            pf = pivot_form(tp_, p, qq)
            if pf: return ('P',) + pf + (n,)
    return run_until(tape, pos, q, stop)
ns_ = 0
for a in range(0, 41):
    for b in range(0, 26):
        r = first_pivot(mk(C(a, b), 1), 0, 0)
        want = ('P', a+1, 0, '5'*b if b else '2', a+6)
        check(f'setup C({a},{b})', r == want, (r, want)); ns_ += 1
print('1 setup lemma C(a,b) -> P(a+1,0,5^b) [P(a+1,0,2) if b=0] in a+6 steps: %d grid points ok' % ns_)

# ---------------------------------------------------------------- 2 round rules
def pivot_run(j, m, E):
    t = mk('1'*j + '3' + '1'*m + E, 0)
    def stop(p, qq, n, last, d, tp_):
        if p < 0: return ('ARR', dense(tp_, 0), 'AB'[qq], n)
        if last == -1 and d == 1 and qq == 0:
            pf = pivot_form(tp_, p, qq)
            if pf and pf[0] == j-1: return ('P',) + pf + (n,)
    return run_until(t, j+1, 0, stop)        # head just right of the lone 3, state A
Es = ['5'*c for c in range(1, 8)] + ['0'+'5'*c for c in range(1, 8)] + [''] + ['4'+'5'*c for c in range(0, 8)] + ['2'+'5'*c for c in range(0, 8)]
nr = 0
for E in Es:
    for j in range(1, 11):
        for m in range(0, 26):
            r = pivot_run(j, m, E); want = ('P',) + pivot_next(j, m, E)
            check(f'round P({j},{m},{E!r})', r == want, (r, want)); nr += 1
print('2 round rules (5 families, E up to 7 fives, j 1..10, m 0..25): %d grid points ok (exact steps T = 2m+3 or 2m+7)' % nr)
# round-time shape: independent of j and of the number of 5s
for E in ['5555', '05555', '', '4555', '2555']:
    ts = {pivot_run(j, 6, E)[-1] for j in range(1, 15)}
    check('T independent of j '+E, len(ts) == 1, ts)

# ---------------------------------------------------------------- 3 final rules + halting
nf = 0
for E in ['2'+'5'*c for c in range(0, 8)] + ['4'+'5'*c for c in range(0, 8)]:
    for m in range(0, 30):
        r = pivot_run(0, m, E) if False else None
        t = mk('3' + '1'*m + E, 0)
        def stop(p, qq, n, last, d, tp_):
            if p < 0: return (dense(tp_, 0), 'AB'[qq], n)
        res = run_until(t, 1, 0, stop)
        f = final(m, E)
        if f[0] == 'C': ok = res[0] == C(f[1], f[2]) and res[1] == 'A' and res[2] == f[3]
        else:           ok = res[0] == f[1] and res[1] == 'A' and res[2] == f[2]
        check(f'final P(0,{m},{E!r})', ok, (res, f)); nf += 1
        if f[0] == 'G':       # garbage tape 1^m 2 5^(c+1), head on the blank left of it, state A: B reaches the 2 -> halts
            g = mk(f[1], 1); hres = run_until(g, 0, 0, lambda *x: None, limit=10**5)
            check(f'garbage halts {m} {E}', hres and hres[0] == 'HALT' and hres[1] == m+1, hres)
print('3 final rules: %d grid points ok;  4 5^c leaves 1^m 2 5^(c+1) and the next sweep halts after exactly m+1 steps (B2 = HALT)' % nf)

# ---------------------------------------------------------------- 4 superround
nsr = 0
for a in range(0, 41):
    for b in range(0, 26):
        res = left_arrive(a, b); mac = super_macro(a, b)
        if mac[0] == 'C':
            ok = res[0] != 'HALT' and res[0] == C(mac[1], mac[2]) and res[1] == 'A' and res[2] == mac[3]
            check(f'super C({a},{b})', ok and (a-b) % 2 == 1 and mac[1] == (a+3*b+3)//2 and mac[2] == (a-b+1)//2, (res, mac))
        elif mac[0] == 'G':
            ok = res[0] != 'HALT' and res[0] == mac[1] and res[2] == mac[2]
            check(f'super garbage ({a},{b})', ok and (a-b) % 2 == 0, (res, mac))
        else:
            check(f'out of domain ({a},{b}) has a < b', a < b, mac)
        nsr += 1
print('4 superround C(a,b)->C((a+3b+3)/2,(a-b+1)/2) for a-b odd, time = macro sum; a-b even -> garbage (then halts): %d grid points ok' % nsr)

# ---------------------------------------------------------------- 5 closure and algebra
def Tfam(n, odd):   # time of C(3n-1,n)->C(3n+1,n)  (odd=False) and C(3n+1,n)->C(3n+2,n+1) (odd=True)
    return 12*n*n+30*n+19 if odd else 12*n*n+18*n+7
for n in range(1, 200):
    r1 = super_macro(3*n-1, n); r2 = super_macro(3*n+1, n)
    check(f'family n={n}', r1 == ('C', 3*n+1, n, Tfam(n, False)) and r2 == ('C', 3*n+2, n+1, Tfam(n, True)), (r1, r2))
r0 = super_macro(1, 0); check('family n=0', r0 == ('C', 2, 1, 19), r0)
for a in range(0, 60):
    for b in range(0, 60):
        if (a-b) % 2 == 1 and a > b:      # domain D = {a > b, a-b odd}; closed: a'-b' = 2b+1 >= 1 odd
            r = super_macro(a, b); check('domain D closed', r[0] == 'C' and (r[1]-r[2]) == 2*b+1 and r[1] > r[2])
# polynomial identities (cubic: 4 points suffice, check 30)
for n in range(0, 30):
    check('t odd step', (2*n+3)**3 - (2*n+2)**3 == 12*n*n+30*n+19 and (2*n+2)**3 - (2*n+1)**3 == 12*n*n+18*n+7)
orb = (1, 0); t = 5; k = 1; ok = True
while k < 3000:
    check(f'left record k={k}', t == (k+1)**3 - 3 and orb == ((3*(k-1))//2 + 1, k//2), (k, t, orb))
    r = super_macro(*orb); orb = (r[1], r[2]); t += r[3]; k += 1
print('5 closure: a-b odd always; entry C(1,0) -> C(2,1) -> C(4,1) -> C(5,2) ...; C_k=(floor(3(k-1)/2)+1, floor(k/2)); left record k at t=(k+1)^3-3 (macro, k<3000, polynomial identity)')

# ---------------------------------------------------------------- 6 macro orbit vs naive
LIM = 4_000_000
tape = defaultdict(int); pos = 0; q = 0; steps = 0; k = 1; t = 5; orb = (1, 0); nb = 0
while t <= LIM:
    while steps < t:
        w, d, ns = TB[(q, tape[pos])]; tape[pos] = w; pos += d; q = ns; steps += 1
    s = dense(tape, pos)
    check(f'orbit k={k}', pos == -k and q == 0 and s == '0' + C(*orb), (pos, q, s[:30]))
    r = super_macro(*orb); orb = (r[1], r[2]); t += r[3]; k += 1; nb += 1
print('6 macro orbit vs naive tape/state/head at %d left arrivals up to t=%d: ok' % (nb, t))

# ---------------------------------------------------------------- 7 fastsim
if '--fastsim' in sys.argv:
    FS = sys.argv[sys.argv.index('--fastsim')+1]
    for k in (10, 100, 1000, 3000, 6000, 9999):
        t = (k+1)**3 - 3; a, b = (3*(k-1))//2 + 1, k//2
        o = subprocess.run([FS, '-n', str(t), '--at', str(t), '--dense', M], capture_output=True, text=True).stdout
        m1 = re.search(r'at (\d+) state=(\w) pos=(-?\d+)', o); d = re.search(r'dense (-?\d+) (-?\d+) (\S+)', o)
        good = m1 and m1.group(2) == 'A' and int(m1.group(3)) == -k and d.group(3) == '0' + C(a, b) and int(d.group(1)) == -k
        check(f'fastsim k={k}', good, (m1 and m1.groups(), d and d.group(3)[:40]))
        print('7 fastsim t=%d (k=%d): tape = 0 1^%d 4 5^%d, head %d, state A  %s' % (t, k, a, b, -k, 'OK' if good else 'BAD'))
    o = subprocess.run([FS, '-n', '1e13', '-t', '120', '--records', '4000', M], capture_output=True, text=True).stdout
    L = re.search(r'left_records:(.*)', o).group(1).split(); R = re.search(r'right_records:(.*)', o).group(1).split()
    lp = [(int(x.split('@')[0]), int(x.split('@')[1])) for x in L]; rp = [(int(x.split('@')[0]), int(x.split('@')[1])) for x in R]
    nL = sum(1 for (p, s) in lp if s == (-p+1)**3 - 3); nR = 0
    for (p, s) in rp:
        k = p
        want = k**3 + (k*k)//2 + 2*k - 4 if k % 2 == 0 else k**3 + (k*k - 1)//2 + 3*k - 3   # k^2/2 (+1/2 correction) see PROOF
        nR += (s == want)
    check('left record formula', nL == len(lp) and len(lp) >= 1000, (nL, len(lp)))
    check('right record formula', nR == len(rp) and len(rp) >= 1000, (nR, len(rp)))
    print('7 fastsim records: %d left records t=(k+1)^3-3 and %d right records (quasi-cubic, period 2) all match' % (nL, nR))
print()
print('ALL CHECKS PASSED' if not fails else f'{len(fails)} FAILURES: {fails[:10]}')
sys.exit(1 if fails else 0)

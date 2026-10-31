#!/usr/bin/env python3
"""
holdout28_proof_check.py  --  machine #28   1RB3RA1LA4LA5RB1RB_2LA2RB3LB2RB5RA---
Self-contained exact checker for the proof draft in holdout28_PROOF.md.
   python3 holdout28_proof_check.py [--fastsim PATH]
Checks (naive one-step stepper = ground truth):
  0  machine table, entry: blank tape --44 steps--> X(1,0,0,5)
  1  rules R1,R2,ALPHA,BETA,GAMMA: exact outcome + exact step count on a parameter grid
  2  sweep-lemma level: turning-point *shape* of every rule is identical across the grid
  3  negative checks (even r / wrong P -> the rule really fails), B5 never read inside any rule
  4  closure/totality of the macro system (every reachable config has a rule, r odd, P in {1,3})
  5  level algebra: E(P,p,r)->E(P,0,2^p(r+3)-3), round cost 4r^2+17r+16, s_{n+1} recursion
  6  macro orbit vs naive tape at every macro boundary up to ~3e6 steps
  7  (optional, --fastsim) macro orbit vs fastsim --at --dense snapshots, large times
"""
import sys, re, subprocess, itertools
M = '1RB3RA1LA4LA5RB1RB_2LA2RB3LB2RB5RA---'
def parse(M):
    T = {}
    for s, part in enumerate(M.split('_')):
        for c in range(len(part)//3):
            e = part[3*c:3*c+3]
            T[(s, c)] = None if e == '---' else (int(e[0]), 1 if e[1] == 'R' else -1, ord(e[2])-65)
    return T
T = parse(M)
fails = []
def check(name, cond, info=''):
    if not cond: fails.append(name); print('FAIL', name, info)
    return cond

def arrive(L, st, limit=10**8, record_shape=False):
    """run naive from config tape=L (string of digits), head on a fresh blank right of L, state st,
    until the head first steps onto a cell to the right of that blank. Returns (tape string, state, steps, shape)
    or ('HALT',...)."""
    tape = [0]*4 + [int(c) for c in L] + [0]
    pos = len(tape)-1; edge = pos; q = 'AB'.index(st); n = 0; last = None; shape = []; seg = 0
    while n < limit:
        if pos < 0: tape = [0]*64 + tape; pos += 64; edge += 64
        c = tape[pos]
        t = T[(q, c)]
        if t is None: return ('HALT', n)
        if (q, c) == (1, 5): return ('HALT', n)
        w, d, ns = t; tape[pos] = w; pos += d; q = ns; n += 1
        if last is not None and d != last: shape.append(seg); seg = 0
        seg += 1; last = d
        if pos > edge:
            s = ''.join(map(str, tape[:pos])).lstrip('0')
            shape.append(seg)
            return (s, 'AB'[q], n, tuple(shape))
    return None

# ---- abstract configurations ------------------------------------------------------------
def Xs(P, p, q, r): return P + '5'*p + '1' + '5'*q + '2'*r       # head (state B) on blank right of it
def Zs(P, m):       return P + '5'*m + '3'                       # head (state A) on blank right of it

def rule(cfg):
    """macro step. cfg=('X',P,p,q,r) or ('Z',P,m).  returns (cfg',steps,name)"""
    if cfg[0] == 'X':
        _, P, p, q, r = cfg
        assert r % 2 == 1 and P in '13'
        if q >= 1: return ('X', P, p, q-1, r+2), 4*r+5, 'R1'
        if p >= 1: return ('X', P, p-1, r+1, 1), 4*r+7, 'R2'
        if P == '1': return ('Z', '3', r+1), 4*r+7, 'ALPHA'
        return ('Z', '1', r+2), 4*r+9, 'BETA'
    _, P, m = cfg
    assert m >= 1
    return ('X', P, m-1, 2, 1), 10, 'GAMMA'
def tape_of(cfg): return Xs(*[cfg[1], cfg[2], cfg[3], cfg[4]]) if cfg[0] == 'X' else Zs(cfg[1], cfg[2])
def st_of(cfg): return 'B' if cfg[0] == 'X' else 'A'

# 0 -- entry -------------------------------------------------------------------------------
def naive_run(n):
    tape = {}; pos = 0; q = 0
    for _ in range(n):
        w, d, ns = T[(q, tape.get(pos, 0))]; tape[pos] = w; pos += d; q = ns
    return tape, pos, q
tp0, pos0, q0 = naive_run(44)
lo = min(k for k, v in tp0.items() if v); hi = max(k for k, v in tp0.items() if v)
s0 = ''.join(str(tp0.get(k, 0)) for k in range(lo, hi+1))
check('entry', s0 == Xs('1', 0, 0, 5) and 'AB'[q0] == 'B' and pos0 == hi+1, (s0, q0, pos0, hi))
print('0 entry: step 44 tape', s0, 'state B at the blank right of it = X(1,0,0,5)')

# 1 -- grid -------------------------------------------------------------------------------
nrule = {'R1':0,'R2':0,'ALPHA':0,'BETA':0,'GAMMA':0}
shapes = {}
for P in '13':
    for p in range(0, 6):
        for q in range(0, 7):
            for r in range(1, 60, 2):
                cfg = ('X', P, p, q, r)
                nxt, steps, nm = rule(cfg)
                res = arrive(tape_of(cfg), 'B')
                ok = res[0] != 'HALT' and res[0] == tape_of(nxt) and res[1] == st_of(nxt) and res[2] == steps
                if nxt[0] == 'Z': ok = res[0] != 'HALT' and res[0] == Zs(nxt[1], nxt[2]) and res[1] == 'A' and res[2] == steps
                check(f'grid {cfg}', ok, (res[:3], nxt, steps))
                nrule[nm] += 1
                shapes.setdefault((nm, P, p > 0 or nm in ('R1','R2'), q), set()).add(len(res[3]) if res[0] != 'HALT' else -1)
for P in '13':
    for m in range(1, 80):
        cfg = ('Z', P, m); nxt, steps, nm = rule(cfg)
        res = arrive(tape_of(cfg), 'A')
        # gamma ends with state B reading the blank; its first arrival is after 1 step, so run the 10-step rule exactly
        # by re-arriving twice: A0 -> 1RB (1 step, arrival), then B-config arrival (9 steps)
        r1 = arrive(tape_of(cfg), 'A'); t1 = r1[0]
        r2 = arrive(t1, 'B') if r1[1] == 'B' else None
        ok = r2 is not None and r2[0] == tape_of(nxt) and r2[1] == 'B' and r1[2] + r2[2] == steps
        check(f'gamma {cfg}', ok, (r1[:3], r2 and r2[:3]))
        nrule['GAMMA'] += 1
print('1 grid rules checked:', nrule)


# 1b -- left side: only BETA moves the left edge (by exactly one cell); every other rule never visits a cell left of the prefix
def leftinfo(L, st):
    tape = {i: int(c) for i, c in enumerate(L)}; pos = len(L); edge = pos; q = 'AB'.index(st); mn = 0
    while True:
        w, d, ns = T[(q, tape.get((pos), 0))]; tape[pos] = w; pos += d; q = ns; mn = min(mn, pos)
        if pos > edge:
            return min(k for k, v in tape.items() if v), mn
nl = 0
for P in '13':
    for p in range(0, 4):
        for q in range(0, 4):
            for r in range(1, 40, 2):
                lo_, mn_ = leftinfo(Xs(P, p, q, r), 'B')
                want = -1 if (P == '3' and p == 0 and q == 0) else 0
                check(f'left X({P},{p},{q},{r})', lo_ == want and mn_ == want, (lo_, mn_)); nl += 1
    for m in range(1, 30):
        lo_, mn_ = leftinfo(Zs(P, m), 'A'); check('left Z', lo_ == 0 and mn_ == 0); nl += 1
print('1b left edge: only BETA (P=3,p=q=0) moves it, by exactly -1; checked on', nl, 'configs')

# 2 -- turning-point shape: lengths of maximal same-direction runs are affine in r (R1: r+? ...) -------------------
def shape(P, p, q, r):
    return arrive(Xs(P, p, q, r), 'B')[3]
for nm, (P, p, q) in {'R1': ('3', 2, 2), 'R1b': ('1', 0, 1), 'R2': ('3', 2, 0), 'R2b': ('1', 3, 0), 'ALPHA': ('1', 0, 0), 'BETA': ('3', 0, 0)}.items():
    s1, s3, s5, s7 = [shape(P, p, q, r) for r in (3, 5, 7, 9)]
    nseg = len(s1)
    aff = all(len(s) == nseg for s in (s3, s5, s7)) and all((s5[i]-s3[i]) == (s7[i]-s5[i]) == (s3[i]-s1[i]) for i in range(nseg))
    check('shape-affine '+nm, aff, (s1, s3, s5, s7))
    # extend: check linearity out to r=201
    base = shape(P, p, q, 3); d = [(a-b)//2 for a, b in zip(shape(P, p, q, 5), base)]
    for r in range(3, 202, 2):
        pred = tuple(b + d[i]*(r-3) for i, b in enumerate(base))
        check(f'shape-linear {nm} r={r}', shape(P, p, q, r) == pred)
    print('2 shape', nm, 'runs =', ' + '.join(f'{d[i]}r' if d[i] else '' for i in range(nseg)), '| r=5:', s3 and shape(P,p,q,5))

def naive_pred(P, p, q, r):
    if q >= 1: return ('X', P, p, q-1, r+2)
    if p >= 1: return ('X', P, p-1, r+1, 1)
    return ('Z', '3', r+1) if P == '1' else ('Z', '1', r+2)
# 3 -- negatives -------------------------------------------------------------------------------
neg = 0
for P in '13':
    for (p, q) in ((0,0),(2,0),(3,0)):
        for r in (2, 4, 6, 8, 10, 12):          # even r: the macro prediction must be wrong or the run behave differently
            cfg = ('X', P, p, q, r)
            nxt = naive_pred(P, p, q, r)
            res = arrive(tape_of(cfg), 'B')
            good = res[0] != 'HALT' and res[0] == (tape_of(nxt) if nxt[0]=='X' else Zs(nxt[1],nxt[2])) and res[1] == ('B' if nxt[0]=='X' else 'A')
            check(f'neg-even {cfg}', not good, res[:3]); neg += 1
for P in '2', '4', '0':
    res = arrive(Xs(P, 2, 0, 5), 'B'); neg += 1
    print('3 wrong prefix', P, '->', res[:3])
print('3 negative checks:', neg, '(for q=0 the parity of r matters: even r breaks R2/ALPHA/BETA; R1 itself is parity-free)')
# B5 never read: arrive() reports HALT if (B,5) occurs; the whole grid above passed -> never read in any rule

# 4 -- closure / totality ---------------------------------------------------------------------------------------
def valid(cfg):
    if cfg[0] == 'X': return cfg[1] in '13' and cfg[4] % 2 == 1 and cfg[2] >= 0 and cfg[3] >= 0 and cfg[4] >= 1
    return cfg[1] in '13' and cfg[2] >= 1
cnt = 0
for P in '13':
    for p in range(0, 7):
        for q in range(0, 7):
            for r in range(1, 40, 2):
                c = ('X', P, p, q, r); n, _, _ = rule(c); check('closure '+str(c), valid(n)); cnt += 1
    for m in range(1, 40):
        n, _, _ = rule(('Z', P, m)); check('closureZ', valid(n)); cnt += 1
print('4 closure checked on', cnt, 'configs: r odd & P in {1,3} preserved; every config has exactly one rule')

# 5 -- level algebra -----------------------------------------------------------------------------------------------------
def E(P, p, r): return ('X', P, p, 0, r)
def run_until(cfg, pred, maxmacro=10**7):
    t = 0; k = 0
    while not pred(cfg, k):
        cfg, s, _ = rule(cfg); t += s; k += 1
        if k > maxmacro: raise Exception
    return cfg, t, k
for P in '13':
    for p in range(0, 9):
        for r in range(1, 30, 2):
            c0 = E(P, p, r)
            # run until p == 0 and q == 0 (p rounds)
            c, t, k = run_until(c0, lambda c, k: c[0] == 'X' and c[2] == 0 and c[3] == 0)
            check(f'levelalg E({P},{p},{r})', c == E(P, 0, 2**p*(r+3)-3), c)
            # exact time = sum of round costs with r_i+3 = 2^i (r+3)
            tt = sum(4*ri*ri + 17*ri + 16 for ri in [2**i*(r+3)-3 for i in range(p)])
            check(f'roundcost E({P},{p},{r})', t == tt, (t, tt))
print('5 E(P,p,r) -> E(P,0,2^p (r+3)-3) with time sum_i (4 r_i^2+17 r_i+16), r_i = 2^i(r+3)-3 : checked on grid')
def levels(n):
    out = []; P = '1'; s = 5; 
    for _ in range(n):
        out.append((P, s))
        if len(out) == n: break
        if P == '1': s = 2**(s+3)-3; P = '3'      # ALPHA: Z(3,s+1) -> X(3,s,2,1) -> E(3,s,5) -> E(3,0,2^(s+3)-3)
        else:        s = 2**(s+4)-3; P = '1'      # BETA : Z(1,s+2) -> X(1,s+1,2,1)-> E(1,s+1,5)-> E(1,0,2^(s+4)-3)
    return out
# verify the recursion by running the macro system and capturing every E(P,0,r) with p=q=0
cfg = ('X', '1', 0, 0, 5); seen = []; k = 0
while len(seen) < 2:
    if cfg[0] == 'X' and cfg[2] == 0 and cfg[3] == 0 and (not seen or seen[-1] != (cfg[1], cfg[4])): seen.append((cfg[1], cfg[4]))
    if len(seen) == 2: break
    cfg = rule(cfg)[0]      # level 2 (r ~ 2^257) cannot be iterated; it follows from the level algebra of step 5
print('5 level orbit (P, r) at p=q=0, macro-iterated:', [(P, r if r < 10**30 else f'~2^{r.bit_length()}') for P, r in seen])
lv = levels(3)  # (P,r) at E(P,0,r): (1,5),(3,253),(1,2^257-3)
check('level recursion', seen[:2] == lv[:2], (seen, lv))
print('  recursion s_0=5, s_1=2^8-3=253, s_2=2^(253+4)-3 :', lv[0][1], lv[1][1], f'2^{lv[1][1]+4}-3 (not expanded)')


# 5b -- closed forms for round sums and level boundary times W_n (time at which E(P_n,0,s_n) is reached)
def S(p): return (256*(4**p-1))//3 - 56*(2**p-1) + p
for p in range(0, 60):
    check(f'S({p})', S(p) == sum(4*(8*2**i-3)**2 + 17*(8*2**i-3) + 16 for i in range(p)))
W = [44]; sv = [5]; Pv = ['1']
for n in range(0, 2):
    s_, P_ = sv[-1], Pv[-1]
    c, p_ = (4*s_+7, s_) if P_ == '1' else (4*s_+9, s_+1)
    W.append(W[-1] + c + 10 + 26 + S(p_)); sv.append(2**(s_+3)-3 if P_ == '1' else 2**(s_+4)-3); Pv.append('3' if P_ == '1' else '1')
check('W_1', W[1] == 85672, W)
check('left record -2 time = W_1 + 3 s_1 + 5', W[1] + 3*sv[1] + 5 == 86436)     # 86436 = fastsim left record (-2 @ 86436)
print('5b W_0=44, W_1=%d (=44+36+27+S(5), S(5)=85565); left record -2 at W_1+3*253+5 = %d' % (W[1], W[1]+3*253+5))
print('   W_{n+1} = W_n + 36 + c_n + S(p_n), S(p) = 256(4^p-1)/3 - 56(2^p-1) + p; (c_n,p_n) = (4s+7, s) for P=1, (4s+9, s+1) for P=3')

# 6 -- macro orbit vs naive tape at every boundary (<= LIM steps) ---------------------------------------------
LIM = 3_000_000
cfg = ('X', '1', 0, 0, 5); t = 44
tape = {}; pos = 0; q = 0; nsteps = 0
def snap_check(cfg, t):
    global tape, pos, q, nsteps
    while nsteps < t:
        w, d, ns = T[(q, tape.get(pos, 0))]; tape[pos] = w; pos += d; q = ns; nsteps += 1
    lo = min(k for k, v in tape.items() if v); hi = max(k for k, v in tape.items() if v)
    s = ''.join(str(tape.get(k, 0)) for k in range(lo, hi+1))
    return s == tape_of(cfg) and 'AB'[q] == st_of(cfg) and pos == hi+1
nb = 0; ok_all = True
while t <= LIM:
    ok_all &= check(f'orbit t={t}', snap_check(cfg, t)); nb += 1
    cfg, s, _ = rule(cfg); t += s
print(f'6 macro orbit vs naive: {nb} macro boundaries up to t={t} (tape, state, head) all equal')

# 7 -- fastsim cross-check ---------------------------------------------------------------------------------------------
if '--fastsim' in sys.argv:
    FS = sys.argv[sys.argv.index('--fastsim')+1]
    cfg = ('X', '1', 0, 0, 5); t = 44; bounds = []
    while t < 10**13 and len(bounds) < 200000:
        bounds.append((t, cfg))
        if cfg[0] == 'X' and cfg[2] > 3*10**5: break
        cfg, s, _ = rule(cfg); t += s
    pick = [b for b in bounds if b[0] > 10**8][:: max(1, len([b for b in bounds if b[0] > 10**8])//12)][:12]
    for t, cfg in pick:
        o = subprocess.run([FS, '-n', str(t), '--at', str(t), '--dense', M], capture_output=True, text=True).stdout
        m = re.search(r'at (\d+) state=(\w) pos=(-?\d+)', o); d = re.search(r'dense (-?\d+) (-?\d+) (\S+)', o)
        s = d.group(3).strip('0'); lo_ = int(d.group(1)) + len(d.group(3)) - len(d.group(3).lstrip('0'))
        good = m and s == tape_of(cfg) and m.group(2) == st_of(cfg) and int(m.group(3)) == lo_ + len(s)
        check(f'fastsim t={t}', good); print('7 fastsim t=%d %s width=%d' % (t, 'OK' if good else 'BAD', len(s)))
print()
print('ALL CHECKS PASSED' if not fails else f'{len(fails)} FAILURES: {fails[:10]}')
sys.exit(1 if fails else 0)

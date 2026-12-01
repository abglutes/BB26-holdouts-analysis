#!/usr/bin/env python3
import sys as _s; _s.set_int_max_str_digits(0)
"""ind.py -- inductive accelerator for 2x6 Turing machines.

Concrete engine: RLE block-macro machine (block size k, grid offset off) with exact Python big integers.
Rule learning: at head bounces the engine symbolically executes the macro machine from the *current* configuration
(all run counts become variables), following the path the concrete witness takes and recording path constraints
(linear inequalities / congruences).  If the symbolic configuration returns to the same run-shape the result is a
PROVEN rule  shape(v) -> shape(f(v)),  cost(v)  valid on a domain {v : constraints}.
Rules found earlier are used *inside* later symbolic executions (symbolic repeat counts K, residue classes), which
gives multi-level rules (counter-of-counters ...).  Concrete application of a rule uses closed forms:
  - pure translation rules (v -> v+d): K applications at once, polynomial cost summed exactly (Newton differences);
  - affine rules with monotone constraints (e.g. doubling): K applications via integer matrix power + binary search.
A rule valid forever (no decreasing constraint) is a proof of non-halting.
Params: --k 2,3 --off 0 --iters N --tms ms --maxbits B --rules 0/1 --lvl L (max rule nesting) --maxsym S
"""
import sys, time, argparse, math
from fractions import Fraction

sys.setrecursionlimit(10000)

# ---------------------------------------------------------------- polynomials (counts are affine, costs polynomial)
class P:
    __slots__ = ('t',)
    def __init__(s, t=None): s.t = t if t is not None else {}
    @staticmethod
    def const(c): return P({(): Fraction(c)} if c else {})
    @staticmethod
    def var(i): return P({(i,): Fraction(1)})
    def copy(s): return P(dict(s.t))
    def __add__(s, o):
        if not isinstance(o, P): o = P.const(o)
        r = dict(s.t)
        for m, c in o.t.items():
            n = r.get(m, 0) + c
            if n: r[m] = n
            else: r.pop(m, None)
        return P(r)
    __radd__ = __add__
    def __neg__(s): return P({m: -c for m, c in s.t.items()})
    def __sub__(s, o):
        if not isinstance(o, P): o = P.const(o)
        return s + (-o)
    def __rsub__(s, o): return P.const(o) - s
    def __mul__(s, o):
        if not isinstance(o, P):
            o = Fraction(o)
            return P({m: c * o for m, c in s.t.items()}) if o else P()
        r = {}
        for m1, c1 in s.t.items():
            for m2, c2 in o.t.items():
                m = tuple(sorted(m1 + m2)); n = r.get(m, 0) + c1 * c2
                if n: r[m] = n
                else: r.pop(m, None)
        return P(r)
    __rmul__ = __mul__
    def ev(s, vals):
        tot = 0
        for m, c in s.t.items():
            x = c
            for v in m: x = x * vals[v]
            tot += x
        return tot
    def subst(s, ps):  # compose: replace var i by polynomial ps[i]
        r = P()
        for m, c in s.t.items():
            x = P.const(c)
            for v in m: x = x * ps[v]
            r = r + x
        return r
    def deg(s): return max((len(m) for m in s.t), default=0)
    def is_const(s): return all(len(m) == 0 for m in s.t)
    def cval(s): return s.t.get((), Fraction(0))
    def key(s): return tuple(sorted(s.t.items()))
    def lin_coef(s, i): return s.t.get((i,), Fraction(0))

# ---------------------------------------------------------------- machine / blocks
class TM:
    def __init__(s, line):
        s.w = [0] * 12; s.d = [0] * 12; s.n = [-1] * 12
        for st in range(2):
            for a in range(6):
                c = line[st * 19 + a * 3: st * 19 + a * 3 + 3]; i = st * 6 + a
                if c[0] == '-': s.n[i] = -1
                else: s.w[i] = int(c[0]); s.d[i] = 1 if c[1] == 'R' else -1; s.n[i] = ord(c[2]) - 65
        s.nundef = line.count('---')

class Blocks:
    def __init__(s, tm, k, icap=None):
        s.tm = tm; s.k = k; s.memo = {}
        bound = 2 * k * 6 ** k + 2; s.icap = min(bound, 3_000_000) if icap is None else icap; s.proof = s.icap >= bound
    def run(s, st, pos, v):
        tm = s.tm; k = s.k; c = []
        for _ in range(k): c.append(v % 6); v //= 6
        n = 0
        while True:
            if pos < 0 or pos >= k: break
            a = c[pos]; i = st * 6 + a
            if tm.n[i] < 0: return (0, 0, st, n, 1, (st, a), 0)
            c[pos] = tm.w[i]; pos += tm.d[i]; st = tm.n[i]; n += 1
            if n > s.icap: return (0, 0, st, n, 0, None, 1)
        nv = 0
        for x in reversed(c): nv = nv * 6 + x
        return (nv, 1 if pos >= k else -1, st, n, 0, None, 0)
    def edge(s, st, side, v):  # (newv, dir, ns, steps, halt, ua, loop)
        key = (v * 2 + side) * 2 + st; r = s.memo.get(key)
        if r is None:
            r = s.run(st, (s.k - 1) if side else 0, v); s.memo[key] = r
        return r

# ---------------------------------------------------------------- rules
class Rule:
    __slots__ = ('s', 'd', 'blk', 'exact', 'nv', 'cons', 'cong', 'out', 'cost', 'lvl', 'pure', 'dvec', 'kinds', 'mono', 'uses', 'nid')
    # blk[side] = tuple of blocks top-first (side 0 = left stack, 1 = right stack); vars numbered L-top-first then R-top-first
    # out = list of P (new counts, same order as vars); cons: list of P (>=0); cong: list of (P, mod, rem)

def analyse(rule):
    """classify vars (DEC/CONST/INC), purity and monotonic constraint types for closed-form iteration"""
    nv = rule.nv; out = rule.out
    pure = True; dvec = []
    for i in range(nv):
        d = out[i] - P.var(i)
        if d.is_const(): dvec.append(d.cval())
        else: pure = False; dvec.append(None)
    rule.pure = pure; rule.dvec = dvec if pure else None
    kinds = []; ok = True
    for i in range(nv):
        o = out[i]; ai = o.lin_coef(i)
        others = [(m, c) for m, c in o.t.items() if m != (i,) and m != ()]
        b = o.cval()
        if any(len(m) != 1 for m, c in others) or not rule.cost.deg() <= 1 and False: ok = False
        if ai == 1 and not others and b == 0: kinds.append('C')
        elif ai == 1 and not others and b < 0: kinds.append('D')
        elif ai >= 1 and all(c >= 0 for m, c in others) and b >= 0 and all(len(m) == 1 for m, c in others): kinds.append('I')
        else: kinds.append('?'); ok = False
    rule.kinds = kinds
    mono = ok
    ctypes = []
    if ok:
        for g in rule.cons:
            dec = inc = True  # nonincreasing / nondecreasing possible
            for m, c in g.t.items():
                if m == (): continue
                if len(m) != 1: dec = inc = False; break
                kd = kinds[m[0]]
                if kd == 'D':
                    if c > 0: inc = False
                    if c < 0: dec = False
                elif kd == 'I':
                    if c > 0: dec = False
                    if c < 0: inc = False
            if inc and dec: ctypes.append('C')
            elif inc: ctypes.append('U')
            elif dec: ctypes.append('D')
            else: mono = False; break
    rule.mono = mono and len(ctypes) == len(rule.cons)
    rule.uses = ctypes if rule.mono else None
    if rule.cong: rule.mono = False if rule.cong else rule.mono

def newton_sum(g, K, deg):
    """sum_{j<K} g(j) where g is polynomial of degree <= deg given as callable on ints"""
    vals = [g(j) for j in range(deg + 1)]
    S = [0]
    for v in vals: S.append(S[-1] + v)  # S[0..deg+1]
    # Newton forward differences of S at 0
    diffs = []; row = S[:]
    while row:
        diffs.append(row[0]); row = [row[i + 1] - row[i] for i in range(len(row) - 1)]
    tot = 0
    for i, dv in enumerate(diffs): tot += dv * math.comb(K, i)
    return tot

class Fail(Exception): pass

def lin_floor_div(a, b): return a // b

def matpow_apply(rule, vals, K):
    """apply affine rule K times (out is affine in vars). returns (newvals, cost_total) using augmented matrix power"""
    n = rule.nv; N = n + 2  # vars, 1, cost accumulator
    M = [[Fraction(0)] * N for _ in range(N)]
    for i in range(n):
        o = rule.out[i]
        for m, c in o.t.items():
            if m == (): M[i][n] = c
            else: M[i][m[0]] = c
    M[n][n] = Fraction(1)
    # cost row: cost' = cost + cost(vars)
    for m, c in rule.cost.t.items():
        if m == (): M[n + 1][n] += c
        else: M[n + 1][m[0]] += c
    M[n + 1][n + 1] = Fraction(1)
    # scale to integers
    den = 1
    for r in M:
        for x in r: den = den * x.denominator // math.gcd(den, x.denominator)
    # exact rational matrix power by repeated squaring on Fractions is slow; use ints (M*den) with den power tracking only when den==1
    if den != 1: raise Fail('frac')
    Mi = [[int(x) for x in r] for r in M]
    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(N) if A[i][k] and B[k][j]) for j in range(N)] for i in range(N)]
    R = [[int(i == j) for j in range(N)] for i in range(N)]; Bm = Mi; e = K
    while e:
        if e & 1: R = mm(R, Bm)
        e >>= 1
        if e: Bm = mm(Bm, Bm)
    vec = list(vals) + [1, 0]
    res = [sum(R[i][j] * vec[j] for j in range(N)) for i in range(N)]
    return res[:n], res[n + 1]

class Engine:
    def __init__(s, tm, k, off, opts):
        s.tm = tm; s.k = k; s.off = off; s.B = Blocks(tm, k); s.o = opts
        s.rules = {}  # (s,d) -> list of rules
        s.attempts = {}; s.sigcnt = {}; s.nrules = 0; s.nattempt = 0; s.fails = 0
        s.t0 = time.process_time(); s.deadline = 1e18
    def chk(s):
        if time.process_time() > s.deadline: raise Fail('time')

    # ---- matching -------------------------------------------------------------------------------------------
    def match_shape(s, rule, st0, st1):
        for side, stk in ((0, st0), (1, st1)):
            blk = rule.blk[side]; dep = len(blk)
            if len(stk) < dep or (rule.exact[side] and len(stk) != dep): return False
            for j in range(dep):
                if stk[-1 - j][0] != blk[j]: return False
        return True

    # ---- concrete rule application --------------------------------------------------------------------------
    def apply_concrete(s, rule, stk):
        """returns (K, cost) or 'INF' or None (not applicable)."""
        vals = []
        for side in (0, 1):
            for j in range(len(rule.blk[side])): vals.append(stk[side][-1 - j][1])
        for g in rule.cons:
            if g.ev(vals) < 0: return None
        for (g, m, r) in rule.cong:
            if g.ev(vals) % m != r: return None
        K = 1; cost = None; newvals = None
        if rule.pure and rule.cong == []:
            d = rule.dvec; slopes = []
            for g in rule.cons:
                sl = sum(g.lin_coef(i) * d[i] for i in range(rule.nv)) if all(len(m) <= 1 for m in g.t) else None
                if sl is None: slopes = None; break
                slopes.append(sl)
            if slopes is not None:
                kk = None
                for g, sl in zip(rule.cons, slopes):
                    if sl < 0:
                        gv = g.ev(vals); q = int(gv // (-sl)) + 1
                        kk = q if kk is None else min(kk, q)
                if kk is None:
                    if any(d[i] != 0 for i in range(rule.nv)) or rule.cost.cval() > 0 or True: return 'INF'
                K = kk
                newvals = [vals[i] + K * d[i] for i in range(rule.nv)]
                dg = rule.cost.deg()
                def gcost(j, vals=vals, d=d): return rule.cost.ev([vals[i] + j * d[i] for i in range(rule.nv)])
                cost = newton_sum(gcost, K, dg)
        elif rule.mono and not rule.cong and rule.cost.deg() <= 1 and not rule.pure:
            # affine non-pure, monotone constraints: binary search the number of applications
            def state_at(j):
                nv_, c_ = matpow_apply(rule, vals, j); return nv_, c_
            def valid(j):
                nv_, _ = state_at(j)
                return all(g.ev(nv_) >= 0 for g in rule.cons)
            has_dec = any(t == 'D' for t in rule.uses)
            if not has_dec: return 'INF'
            lo, hi = 1, 2  # valid(0) true; find largest j valid -> K = j+1
            amax = max([o_.lin_coef(i_) for i_, o_ in enumerate(rule.out)] + [Fraction(1)])
            maxk = 1 << 40
            if amax > 1: maxk = min(maxk, max(2, int(s.o['maxbits'] / math.log2(amax))))
            while hi < maxk and valid(hi):
                s.chk()
                lo = hi; hi *= 2
                if lo.bit_length() > 40: break
            if hi >= maxk and valid(hi): raise Fail('K too large')
            while hi - lo > 1:
                s.chk()
                mid = (lo + hi) // 2
                if valid(mid): lo = mid
                else: hi = mid
            K = lo + 1
            nv_, cost = matpow_apply(rule, vals, K); newvals = nv_
        if newvals is None:
            newvals = [o.ev(vals) for o in rule.out]; cost = rule.cost.ev(vals); K = 1
        for x in newvals:
            if isinstance(x, Fraction):
                if x.denominator != 1: raise Fail('nonint')
        newvals = [int(x) for x in newvals]; cost = int(cost)
        # write back
        idx = 0
        for side in (0, 1):
            dep = len(rule.blk[side]); stk_ = stk[side]
            for j in range(dep): stk_[-1 - j][1] = newvals[idx + j]
            idx += dep
        return (K, cost)

    # ---- symbolic execution (rule learning) -----------------------------------------------------------------
    def learn(s, st, d, stk, maxsym):
        B = s.B; init = [[b[:] for b in stk[0]], [b[:] for b in stk[1]]]
        sym = [[], []]; W = []; vid = 0
        for side in (0, 1):
            for b in init[side]:
                sym[side].append([b[0], P.var(vid)]); W.append(b[1]); vid += 1
        nvar = vid; ilen = [len(init[0]), len(init[1])]
        lo = [ilen[0], ilen[1]]; exact = [False, False]
        cons = []; cong = []; cost = P(); one = P.const(1)
        s0 = st; d0 = d
        shape0 = (st, d, tuple(b[0] for b in sym[0]), tuple(b[0] for b in sym[1]))
        def touch(side):
            n = len(sym[side])
            if n == 0: exact[side] = True; lo[side] = 0
            else: lo[side] = min(lo[side], n - 1)
        def push(side, v, c):
            touch(side); sl = sym[side]
            if sl and sl[-1][0] == v: sl[-1][1] = sl[-1][1] + c
            elif not (not sl and v == 0): sl.append([v, c])
        def ev(p): return p.ev(W)
        steps = 0; level = 0
        while steps < maxsym:
            steps += 1
            if (steps & 15) == 0: s.chk()
            src = sym[d]; v2 = src[-1][0] if src else 0
            touch(d)
            r = B.edge(st, 0 if d else 1, v2)
            if r[4] or r[6]: raise Fail('halt/loop')
            nd = 1 if r[1] > 0 else 0
            if nd == d and r[2] == st:
                if not src: raise Fail('runaway')
                blk, c = src.pop(); cost = cost + c * r[3]; push(1 - d, r[0], c); continue
            if src:
                blk, c = src[-1]; cw = ev(c)
                if cw == 1:
                    if not c.is_const(): cons.append(c - 1); cons.append(1 - c)
                    src.pop()
                else:
                    if not (c.is_const()): cons.append(c - 2)
                    src[-1][1] = c - 1
            cost = cost + r[3]; push(1 - nd, r[0], one)
            changed = nd != d; d = nd; st = r[2]
            if not changed: continue
            # bounce event: shape check, then try existing rules
            while True:
                shape = (st, d, tuple(b[0] for b in sym[0]), tuple(b[0] for b in sym[1]))
                if shape == shape0 and (steps > 0):
                    return s.finish(init, sym, lo, exact, cons, cong, cost, W, nvar, ilen, d0)
                applied = False
                for rule in s.rules.get((st, d), ()):
                    if rule.lvl >= s.o['lvl'] + 1: continue
                    if not s.match_shape(rule, sym[0], sym[1]): continue
                    res = s.apply_symbolic(rule, sym, W, cons, cong)
                    if res is None: continue
                    cost = cost + res; applied = True; steps += 4; break
                if not applied or steps >= maxsym: break
                s.chk()
        raise Fail('maxsym')

    def apply_symbolic(s, rule, sym, W, cons, cong):
        # collect the symbolic counts of the matched runs
        vals = []
        for side in (0, 1):
            for j in range(len(rule.blk[side])): vals.append(sym[side][-1 - j][1])
        wv = [v.ev(W) for v in vals]
        gv = [g.subst(vals) for g in rule.cons]
        gw = [g.ev(W) for g in gv]
        if any(x < 0 for x in gw):
            # rule does not apply at witness: record negation of the first violated constraint (keeps decisions uniform)
            i = next(i for i, x in enumerate(gw) if x < 0)
            cons.append(-gv[i] - 1); return None
        for (g, m, r) in rule.cong:
            gp = g.subst(vals)
            if gp.ev(W) % m != r:
                return None  # (non-pure congruence rules: not supported symbolically)
        if rule.cong or not rule.pure:
            # single application only
            for g in gv: cons.append(g)
            new = [o.subst(vals) for o in rule.out]; c = rule.cost.subst(vals)
            idx = 0
            for side in (0, 1):
                for j in range(len(rule.blk[side])): sym[side][-1 - j][1] = new[idx + j]
                idx += 1 if False else 0
            # (re-index properly)
            idx = 0
            for side in (0, 1):
                dep = len(rule.blk[side])
                for j in range(dep): sym[side][-1 - j][1] = new[idx + j]
                idx += dep
            return c
        d = rule.dvec; slopes = []
        for g in rule.cons:
            if not all(len(m) <= 1 for m in g.t): raise Fail('nonlin cons')
            slopes.append(sum(g.lin_coef(i) * d[i] for i in range(rule.nv)))
        best = None
        for i, (g, sl) in enumerate(zip(rule.cons, slopes)):
            if sl < 0:
                q = gw[i] // (-sl)
                if best is None or q < best[0]: best = (q, i)
        if best is None: raise Fail('infinite rule inside symbolic')
        qi = best[1]; m = -slopes[qi]; r = gw[qi] % m
        if m != 1 or True:
            cong.append((gv[qi], int(m), int(r)))
        q = (gv[qi] - int(r)) * Fraction(1, int(m))   # symbolic floor quotient
        for i, (g, sl) in enumerate(zip(rule.cons, slopes)):
            if i == qi: continue
            if sl < 0: cons.append(gv[i] - q * int(-sl))
            else: cons.append(gv[i])
        K = q + 1
        new = [vals[i] + K * d[i] for i in range(rule.nv)]
        # cost: sum_{j<K} cost(vals + j d): polynomial in K -> use Newton form symbolically via Faulhaber on j-poly
        cj = rule.cost; dg = cj.deg()
        # build P(j) coefficients: cost(vals + j*d) as polynomial in j with P coefficients
        J = 'J'; coeff = [P() for _ in range(dg + 1)]
        # expand by evaluating at j = 0..dg symbolically then interpolate (Lagrange in j) -- simple: use finite differences
        fvals = [cj.subst([vals[i] + j * d[i] for i in range(rule.nv)]) for j in range(dg + 1)]
        S = [P()]
        for fv in fvals: S.append(S[-1] + fv)
        diffs = []; row = S[:]
        while row:
            diffs.append(row[0]); row = [row[i + 1] - row[i] for i in range(len(row) - 1)]
        tot = P()
        # C(K,i) as polynomial in K (symbolic): K(K-1)...(K-i+1)/i!
        Kp = K; binom = P.const(1)
        for i, dv in enumerate(diffs):
            tot = tot + dv * binom
            binom = binom * (Kp - i) * Fraction(1, i + 1)
        idx = 0
        for side in (0, 1):
            dep = len(rule.blk[side])
            for j in range(dep): sym[side][-1 - j][1] = new[idx + j]
            idx += dep
        return tot

    def finish(s, init, sym, lo, exact, cons, cong, cost, W, nvar, ilen, d0):
        # touched portions
        blk = [[], []]; outs = []; varmap = []
        vbase = [0, ilen[0]]
        order = []  # (side, original run index) top-first within side
        for side in (0, 1):
            dep = ilen[side] - lo[side]
            if exact[side]: dep = ilen[side]
            for j in range(dep): order.append((side, ilen[side] - 1 - j))
        # verify untouched bottoms are unchanged
        for side in (0, 1):
            dep = ilen[side] - (0 if exact[side] else lo[side])
            keep = ilen[side] - dep
            if len(sym[side]) < keep: raise Fail('shape')
            for i in range(keep):
                if sym[side][i][0] != init[side][i][0] or sym[side][i][1].key() != P.var(vbase[side] + i).key(): raise Fail('untouched changed')
        newvar = {}
        for pos, (side, ri) in enumerate(order): newvar[vbase[side] + ri] = pos
        nv = len(order)
        # final touched runs, top-first
        fin = [[], []]
        for side in (0, 1):
            dep = ilen[side] - (0 if exact[side] else lo[side]); keep = ilen[side] - dep
            fin[side] = list(reversed(sym[side][keep:]))
            blk[side] = tuple(init[side][ilen[side] - 1 - j][0] for j in range(dep))
            if tuple(b[0] for b in fin[side]) != blk[side]: raise Fail('shape2')
        # remap variables (drop untouched ones: must not appear)
        def remap(p):
            r = {}
            for m, c in p.t.items():
                nm = []
                for v in m:
                    if v not in newvar: raise Fail('untouched var used')
                    nm.append(newvar[v])
                r[tuple(sorted(nm))] = c
            return P(r)
        rule = Rule()
        rule.s = None; rule.blk = blk; rule.exact = exact[:]; rule.nv = nv
        outl = []
        for side in (0, 1):
            for b in fin[side]: outl.append(remap(b[1]))
        rule.out = outl; rule.cost = remap(cost)
        cs = []; seen = set()
        for g in cons:
            gg = remap(g)
            if gg.is_const():
                if gg.cval() < 0: raise Fail('false constraint')
                continue
            kk = gg.key()
            if kk in seen: continue
            seen.add(kk); cs.append(gg)
        for i in range(nv):  # counts >= 1
            gg = P.var(i) - 1; kk = gg.key()
            if kk not in seen: seen.add(kk); cs.append(gg)
        rule.cons = cs
        rule.cong = [(remap(g), m, r) for (g, m, r) in cong]
        # normalise pinned variables (equalities from 'run count == c' decisions): treat as constants
        pins = {}
        for g in rule.cons:
            if len(g.t) <= 2 and all(len(m) <= 1 for m in g.t):
                h = -g
                if any(h.key() == g2.key() for g2 in rule.cons):
                    vs = [m for m in g.t if m != ()]
                    if len(vs) == 1:
                        v = vs[0][0]; pins[v] = -g.cval() / g.t[vs[0]]
        if pins:
            ps = [P.const(pins[i]) if i in pins else P.var(i) for i in range(nv)]
            newout = []
            for i in range(nv):
                o_ = rule.out[i].subst(ps)
                if i in pins and o_.is_const() and o_.cval() == pins[i]: o_ = P.var(i)
                newout.append(o_)
            rule.out = newout; rule.cost = rule.cost.subst(ps)
        # lvl: nesting
        rule.lvl = 1
        return rule

# ---------------------------------------------------------------- main concrete run
def fmt(x):
    b = x.bit_length()
    return str(x) if b < 4000 else f"~2^{b}"

def run_machine(tm, k, off, o):
    E = Engine(tm, k, off, o); B = E.B
    iters_max = o['iters']; tms = o['tms']; maxbits = o['maxbits']
    total = 0
    r0 = B.run(0, off, 0); total += r0[3]
    if r0[4]: return 'H', total, f"u={'AB'[r0[5][0]]}{r0[5][1]} nu={tm.nundef} k={k}"
    if r0[6]: return ('N', 0, 'type=blockloop') if B.proof else ('U', 0, 'reason=blockcap')
    d = 1 if r0[1] > 0 else 0; st = r0[2]
    stk = [[], []]
    if r0[0] != 0: stk[1 - d].append([r0[0], 1])
    it = 0; rulefires = 0; maxlvl = 0
    E.deadline = time.process_time() + tms / 1000.0 * 1.2
    tag = f" k={k} off={off} rules={E.nrules} fires={rulefires}"
    t0 = time.process_time()
    while True:
        it += 1
        if it > iters_max: return 'U', total, f"reason=iters rules={E.nrules} fires={rulefires} bits={total.bit_length()} k={k} off={off}"
        if (it & 255) == 0 and time.process_time() - t0 > tms / 1000.0: return 'U', total, f"reason=time rules={E.nrules} fires={rulefires} bits={total.bit_length()} k={k} off={off}"
        if total.bit_length() > maxbits: return 'U', total, f"reason=huge bits={total.bit_length()} rules={E.nrules} k={k} off={off}"
        src = stk[d]; v2 = src[-1][0] if src else 0
        r = B.edge(st, 0 if d else 1, v2)
        if r[4]:
            total += r[3]
            return 'H', total, f"u={'AB'[r[5][0]]}{r[5][1]} nu={tm.nundef} rules={E.nrules} fires={rulefires} k={k} off={off}"
        if r[6]: return ('N', 0, 'type=blockloop') if B.proof else ('U', 0, 'reason=blockcap')
        nd = 1 if r[1] > 0 else 0
        if nd == d and r[2] == st:
            if not src: return 'N', 0, f"type=runaway k={k} off={off}"
            blk, c = src.pop(); total += c * r[3]
            dst = stk[1 - d]
            if dst and dst[-1][0] == r[0]: dst[-1][1] += c
            else: dst.append([r[0], c])
            continue
        total += r[3]
        if src:
            src[-1][1] -= 1
            if src[-1][1] == 0: src.pop()
        dst = stk[1 - nd]
        if dst and dst[-1][0] == r[0]: dst[-1][1] += 1
        elif not (not dst and r[0] == 0): dst.append([r[0], 1])
        changed = nd != d; d = nd; st = r[2]
        if not changed or not o['rules']: continue
        # bounce event: try rules (repeat while something fires), else maybe learn
        fired = True; guard = 0
        while fired and guard < 64:
            fired = False; guard += 1
            for rule in E.rules.get((st, d), ()):
                if not E.match_shape(rule, stk[0], stk[1]): continue
                try: res = E.apply_concrete(rule, stk)
                except Fail: res = None
                if res is None: continue
                if res == 'INF': return 'N', 0, f"type=rule_inf lvl={rule.lvl} rules={E.nrules} fires={rulefires} k={k} off={off}"
                K, cost = res; total += cost; rulefires += 1; fired = True; break
        if fired: continue
        sig = (st, d, tuple(b[0] for b in stk[0][-3:]), tuple(b[0] for b in stk[1][-3:]), len(stk[0]) > 3, len(stk[1]) > 3)
        c = E.sigcnt.get(sig, 0) + 1; E.sigcnt[sig] = c
        if c >= 2 and (c & (c - 1)) == 0 or c == 3:
            if E.nattempt < o['maxattempt']:
                E.nattempt += 1
                try:
                    rule = E.learn(st, d, stk, o['maxsym'])
                    rule.s = st; rule.d = d
                    analyse(rule)
                    # lvl = 1 + max lvl of rules used (tracked coarsely: after first rule exists, new ones are lvl+1)
                    rule.lvl = 1 + max([r_.lvl for l_ in E.rules.values() for r_ in l_] or [0]) if E.rules else 1
                    if rule.lvl > o['lvl'] + 1: raise Fail('lvl')
                    E.rules.setdefault((st, d), []).append(rule); E.nrules += 1
                    # apply it right away on next loop pass: re-run check
                    try:
                        res = E.apply_concrete(rule, stk)
                    except Fail: res = None
                    if res == 'INF': return 'N', 0, f"type=rule_inf lvl={rule.lvl} rules={E.nrules} fires={rulefires} k={k} off={off}"
                    if res: total += res[1]; rulefires += 1
                except Fail as e:
                    E.fails += 1
                except RecursionError:
                    E.fails += 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', required=True); ap.add_argument('--ids'); ap.add_argument('--out', required=True)
    ap.add_argument('--part', type=int, default=0); ap.add_argument('--nparts', type=int, default=1)
    ap.add_argument('--k', default='3'); ap.add_argument('--off', default='0')
    ap.add_argument('--iters', type=float, default=2e5); ap.add_argument('--tms', type=float, default=2000)
    ap.add_argument('--maxbits', type=int, default=200000); ap.add_argument('--rules', type=int, default=1)
    ap.add_argument('--lvl', type=int, default=3); ap.add_argument('--maxsym', type=int, default=200)
    ap.add_argument('--maxattempt', type=int, default=400); ap.add_argument('--limit', type=float, default=float('inf'))
    a = ap.parse_args()
    lines = [l.strip() for l in open(a.list) if l.strip()]
    ids = [int(x) for x in open(a.ids).read().split()] if a.ids else list(range(len(lines)))
    done = set()
    try:
        for l in open(a.out):
            if l.rstrip('\n').endswith('$'): done.add(int(l.split('\t', 1)[0]))
    except FileNotFoundError: pass
    o = dict(iters=int(a.iters), tms=a.tms, maxbits=a.maxbits, rules=a.rules, lvl=a.lvl, maxsym=a.maxsym, maxattempt=a.maxattempt)
    ks = [int(x) for x in a.k.split(',')]; offs = [int(x) for x in a.off.split(',')]
    fo = open(a.out, 'a'); cnt = 0; stats = {'H': 0, 'N': 0, 'U': 0}; tot = 0.0
    import signal
    stop = [False]
    signal.signal(signal.SIGTERM, lambda *_: stop.__setitem__(0, True)); signal.signal(signal.SIGINT, lambda *_: stop.__setitem__(0, True))
    for n, idx in enumerate(ids):
        if stop[0] or cnt >= a.limit: break
        if n % a.nparts != a.part or idx in done: continue
        tm = TM(lines[idx]); t0 = time.process_time(); res = None
        for k in ks:
            for off in offs:
                if off >= k: continue
                try: res = run_machine(tm, k, off, o)
                except Fail as e: res = ('U', 0, f'reason=fail:{e}')
                if res[0] != 'U': break
            if res and res[0] != 'U': break
        ms = (time.process_time() - t0) * 1000; tot += ms; cnt += 1
        stats[res[0]] += 1
        fo.write(f"{idx}\t{res[0]}\t{fmt(res[1]) if res[0] != 'N' else 0}\t{ms:.2f}\t{res[2]}\t$\n"); fo.flush()
    sys.stderr.write(f"[ind part {a.part}/{a.nparts}] ran={cnt} H={stats['H']} N={stats['N']} U={stats['U']} cpu={tot/1000:.1f}s\n")

if __name__ == '__main__':
    main()

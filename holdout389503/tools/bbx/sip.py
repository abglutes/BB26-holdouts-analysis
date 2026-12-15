#!/usr/bin/env python3
"""sip.py -- shape-invariant prover (SIP), non-halting decider for 2-state/6-symbol TMs (session 7).

Idea.  A *shape* is (state, symbol under head, symbols of the run-length blocks left of the head, same on the right),
the tape beyond being blank.  A *cut state* is a shape plus a polytope of block counts (a_1..a_k >= 1, linear constraints).
The tape is executed symbolically with *macro-steps*: one transition, followed by the whole-block acceleration of
self-loop passes (state unchanged, same direction).  Block counts are affine expressions of the k parameters of the starting
cut state, case splits (block exhausted or not) are decided by LP entailment.  The proof object is a family of cut states
such that
  (1) the initial (blank) configuration reaches a cut state inside its polytope,
  (2) from every cut state, every symbolic path reaches (within MAXSTEPS macro-steps) a cut state whose polytope contains the
      image (or runs off on blank forever),
  (3) no feasible path reaches an undefined (halting) transition.
Then the machine never halts.  The polytopes are *learned* from the machine's own run (template bounds that are stable over the
sample, facet pruning) and widened until closed; learning is heuristic, only the closure check matters.
Certificate = list of cut states (shape, constraint rows).  `verify_sip.py` re-checks it in exact rational arithmetic with an
independent implementation.

CLI (same TSV protocol as the other engines):  sip.py --list F --ids F --out F [--part i --nparts n]
   id <TAB> status(N|U) <TAB> 0 <TAB> ms <TAB> info <TAB> $
"""
import sys, time, argparse, json, itertools
import numpy as np
from scipy.optimize import linprog

class Giveup(Exception):
    pass

INF = float('inf')
DEADLINE = [INF]

def tick():
    if time.time() > DEADLINE[0]: raise Giveup('timeout')

# ------------------------------------------------------------------ machine
def parse(s):
    a, b = s.strip().split('_')
    T = []
    for row in (a, b):
        r = []
        for i in range(6):
            t = row[3 * i:3 * i + 3]
            r.append(None if t == '---' else (int(t[0]), 1 if t[1] == 'R' else -1, 'AB'.index(t[2])))
        T.append(r)
    return T


# ------------------------------------------------------------------ affine expressions: tuples (c_1..c_k, const)
def eadd(a, b): return tuple(x + y for x, y in zip(a, b))
def eneg(a): return tuple(-x for x in a)

class Ctx:
    """conjunction of affine constraints  c.p + c0 >= 0  over k parameters (all parameters >= 1 are among them)."""
    __slots__ = ('k', 'cons', 'memo', 'lps')
    def __init__(s, k, cons, stats=None):
        s.k = k; s.cons = cons; s.memo = {}
    def add(s, c): return Ctx(s.k, s.cons + [c])

    def lp(s, obj):
        """min obj.p  (obj length k) -> value, -INF (unbounded), or None (infeasible)."""
        k = s.k
        tick()
        if k == 0:
            return 0.0 if all(c[0] >= 0 for c in s.cons) else None
        A = np.array([[-x for x in c[:k]] for c in s.cons], float); b = np.array([c[k] for c in s.cons], float)
        r = linprog(np.array(obj, float), A_ub=A, b_ub=b, bounds=[(None, None)] * k, method='highs')
        STATS['lp'] += 1
        if r.status == 0: return float(r.fun)
        if r.status == 2: return None
        if r.status == 3: return -INF
        raise Giveup('lp status %d' % r.status)

    def feasible(s):
        if 'F' not in s.memo: s.memo['F'] = s.lp([0] * s.k) is not None
        return s.memo['F']

    def lb(s, e):
        """lower bound of affine expression e over the context (float; -INF if unbounded)."""
        k = s.k
        if all(x == 0 for x in e[:k]): return e[k]
        if e in s.memo: return s.memo[e]
        v = sum(e[:k]) + e[k] if all(x >= 0 for x in e[:k]) else -INF     # parameters are >= 1 (sufficient test only)
        if v < 1:
            v = s.lp(e[:k]); v = None if v is None else v + e[k]
            if v is None: v = INF                      # infeasible context: vacuous
        s.memo[e] = v
        return v

STATS = {'lp': 0}
EPS = 1e-7

# ------------------------------------------------------------------ tape lists: tuples of (sym, expr), nearest to head first
def canon(lst):
    while lst and lst[-1][0] == 0: lst = lst[:-1]
    return lst

def push(lst, sym, e):
    if not lst:
        return () if sym == 0 else ((sym, e),)
    if lst[0][0] == sym:
        return ((sym, eadd(lst[0][1], e)),) + lst[1:]
    return ((sym, e),) + lst

def pop(lst, ctx, one):
    """pop one cell: list of (sym, newlist, ctx) (case splits when the block may be exhausted)."""
    if not lst: return [(0, lst, ctx)]
    z, e = lst[0]
    e1 = eadd(e, one_neg(one))
    out = []
    if ctx.lb(e1) >= 1 - EPS:
        out.append((z, ((z, e1),) + lst[1:], ctx))
    elif ctx.lb(eneg(e1)) >= -EPS:                     # e1 <= 0, e1 >= 0 known (block >= 1): exactly 0
        out.append((z, canon(lst[1:]), ctx))
    else:
        c1 = ctx.add(e1[:-1] + (e1[-1] - 1,))          # e1 >= 1
        if c1.feasible(): out.append((z, ((z, e1),) + lst[1:], c1))
        c0 = ctx.add(eneg(e1))                          # e1 <= 0
        if c0.feasible(): out.append((z, canon(lst[1:]), c0))
    return out

def one_neg(one): return eneg(one)

def macro(T, cfg, ctx, one):
    """one macro-step from (st, cur, L, R); returns 'HALT' | 'RUN' | list of (cfg, ctx)."""
    st, cur, L, R = cfg
    tr = T[st][cur]
    if tr is None: return 'HALT'
    w, d, ns = tr
    far, opp = (R, L) if d == 1 else (L, R)
    opp = push(opp, w, one)
    if ns == st:
        while far:
            z, e = far[0]
            t2 = T[st][z]
            if t2 is not None and t2[2] == st and t2[1] == d:
                opp = push(opp, t2[0], e); far = far[1:]
            else:
                break
        if not far:
            t2 = T[st][0]
            if t2 is not None and t2[2] == st and t2[1] == d: return 'RUN'   # blank forever in one direction
        far = canon(far)
    res = []
    for z, far2, c2 in pop(far, ctx, one):
        L2, R2 = (opp, far2) if d == 1 else (far2, opp)
        res.append(((ns, z, L2, R2), c2))
    return res

def sig_of(cfg):
    st, cur, L, R = cfg
    return (st, cur, tuple(b[0] for b in L), tuple(b[0] for b in R))

def cfg_from_sig(sig):
    """symbolic configuration with one parameter per block (L blocks first, then R)."""
    st, cur, Ls, Rs = sig
    k = len(Ls) + len(Rs)
    def var(i):
        e = [0] * (k + 1); e[i] = 1; return tuple(e)
    L = tuple((s, var(i)) for i, s in enumerate(Ls)); R = tuple((s, var(len(Ls) + i)) for i, s in enumerate(Rs))
    return (st, cur, L, R), k

# ------------------------------------------------------------------ concrete sampling (k = 0)
def sample_run(T, nmacro):
    """concrete macro-step run from the blank tape; returns list of (sig, counts, is_turn) for the first nmacro macro-steps
    (the configuration after each macro-step) or ('RUN'/'HALT', ...) markers."""
    ctx = Ctx(0, [(0,)]); one = (1,)
    cfg = (0, 0, (), ()); out = []; lastd = 0
    for it in range(nmacro):
        if it & 255 == 0: tick()
        r = macro(T, cfg, ctx, one)
        if r == 'HALT': return out, 'HALT'
        if r == 'RUN': return out, 'RUN'
        cfg = r[0][0]
        if len(cfg[2]) + len(cfg[3]) > MAXBLOCKS: raise Giveup('too many blocks')
        out.append(cfg)
    return out, None

def turn_flags(T, trace):
    """a macro-step 'turns' if the direction of the transition just taken differs from the one before."""
    # direction of the step that produced trace[i] is the direction of T applied to trace[i-1]; initial config = blank
    flags = []; prev = 0; cur_cfg = (0, 0, (), ())
    for cfg in trace:
        d = T[cur_cfg[0]][cur_cfg[1]][1]
        flags.append(d != prev); prev = d; cur_cfg = cfg
    return flags

def counts_of(cfg):
    return tuple(int(b[1][0]) for b in cfg[2]) + tuple(int(b[1][0]) for b in cfg[3])

# ------------------------------------------------------------------ symbolic execution from a cut state
MAXSTEPS = 60
MAXBLOCKS = 40
MAXPARAMS = 10
MAXSTATES = 300
MAXLEAVES = 40

def exec_state(T, sig, cons, cutsigs):
    """symbolic execution of one cut state; returns (leaves, halt) with leaves = [(target sig, [affine exprs], ctx)]"""
    cfg, k = cfg_from_sig(sig)
    ctx = Ctx(k, list(cons))
    one = tuple([0] * k + [1])
    if not ctx.feasible(): return [], False
    stack = [(cfg, ctx, 0)]; leaves = []; halt = False
    budget = 0
    while stack:
        cfg, ctx, n = stack.pop()
        budget += 1; tick()
        if budget > 4 * MAXSTEPS * MAXLEAVES: raise Giveup('exec budget')
        r = macro(T, cfg, ctx, one)
        if r == 'HALT': return leaves, True
        if r == 'RUN': continue
        for c2, ctx2 in r:
            s2 = sig_of(c2)
            if s2 in cutsigs:
                leaves.append((s2, [b[1] for b in c2[2]] + [b[1] for b in c2[3]], ctx2))
                if len(leaves) > MAXLEAVES: raise Giveup('too many leaves')
            else:
                if n + 1 >= MAXSTEPS: raise Giveup('path too long')
                stack.append((c2, ctx2, n + 1))
    return leaves, halt

# ------------------------------------------------------------------ learning the polytopes
def directions(k, big=True):
    D = []
    for i in range(k):
        for s in (1, -1):
            v = [0] * k; v[i] = s; D.append(tuple(v))
    for i in range(k):
        for j in range(i + 1, k):
            for (a, b) in ((1, 1), (1, 2), (2, 1)):
                for sa in (1, -1):
                    for sb in (1, -1):
                        v = [0] * k; v[i] = sa * a; v[j] = sb * b; D.append(tuple(v))
    if k <= 7:
        for i, j, l in itertools.combinations(range(k), 3):
            for sg in itertools.product((1, -1), repeat=3):
                v = [0] * k; v[i], v[j], v[l] = sg; D.append(tuple(v))
    return D

def learn_poly(S):
    """S: array (n,k) of sample count vectors.  Returns (pool, list of constraint tuples (c.p + c0 >= 0))."""
    n, k = S.shape
    U = np.unique(S, axis=0)
    Dl = directions(k)
    D = np.array(Dl, float).T                       # k x m
    vals = S @ D
    hi = vals.max(axis=0)
    cut = max(1, int(0.6 * n))
    stable = vals[:cut].max(axis=0) >= hi - 1e-9
    d = np.linalg.matrix_rank(U - U.mean(axis=0), tol=1e-8) if len(U) > 1 else 0
    uv = U @ D
    rows = []                                        # kept constraints
    eqs = []                                         # equality directions (tight at all samples)
    seenmask = set(); eqbasis = []
    order = sorted(range(len(Dl)), key=lambda j: (sum(abs(x) for x in Dl[j]), j))
    for j in order:
        if j % 60 == 0: tick()
        if not stable[j]: continue
        tight = uv[:, j] >= hi[j] - 1e-9
        nt = int(tight.sum())
        if nt == len(U):                             # equality
            M = np.array(eqbasis + [list(Dl[j])], float)
            if np.linalg.matrix_rank(M) > len(eqbasis):
                eqbasis.append(list(Dl[j]))
                rows.append((Dl[j], int(round(hi[j]))))
            continue
        if nt < 1: continue
        T_ = U[tight]
        key = tight.tobytes()
        if key in seenmask: continue
        seenmask.add(key)
        rows.append((Dl[j], int(round(hi[j]))))
    # equalities: add the reverse direction too
    cons = []
    eqs = []
    for w, b in rows:
        cons.append(tuple(-x for x in w) + (b,))     # b - w.p >= 0
    for w in eqbasis:
        b = int(round(float(np.max(S @ np.array(w, float)))))
        cons.append(tuple(w) + (-b,))               # w.p - b >= 0
        eqs.append((tuple(w), b))
    return cons, eqs

def cluster(S, maxdistinct=16, maxclusters=60, maxsingle=300, mincover=0.3):
    """Partition time-ordered samples into 'phase' clusters by a greedy decision tree: pick the template form whose few
    most frequent values (each seen >= 4 times in the late half, <= maxdistinct of them, no new values late) cover the most
    samples; split the covered samples by that form's value (recursing), recurse on the uncovered rest.  Tiny leaves become
    exact singleton states.  Returns (labels, number of non-singleton clusters)."""
    n, k = S.shape
    Dl = directions(k)
    D = np.array(Dl, float).T
    V = S @ D
    groups = []; singles = []

    def best_form(idx):
        m = len(idx); sub = V[idx]; late = sub[m // 2:]; q3 = (3 * m) // 4
        best = None
        for j in range(len(Dl)):
            if j % 40 == 0: tick()
            vals, cnt = np.unique(late[:, j], return_counts=True)
            keep = cnt >= 4
            if keep.sum() < 2: continue
            vals, cnt = vals[keep], cnt[keep]
            o = np.argsort(-cnt)[:maxdistinct]
            cov = cnt[o].sum() / len(late)
            if cov < mincover: continue
            lv, lc = np.unique(sub[q3:, j], return_counts=True)
            if not set(lv[lc >= 4].tolist()) <= set(sub[:q3, j].tolist()): continue
            sc = (cov, -len(o), -sum(abs(x) for x in Dl[j]))
            if best is None or sc > best[0]: best = (sc, j, set(vals[o].tolist()))
        return best

    def rec(idx, depth):
        m = len(idx)
        if m < 12 or depth > 8:
            if m >= 4 and depth > 8: groups.append(list(idx))
            else: singles.extend(idx)
            return
        b = best_form(idx)
        if b is None:
            groups.append(list(idx)); return
        _, j, top = b
        byv = {}; rest = []
        for i in idx:
            v = V[i, j]
            if v in top: byv.setdefault(v, []).append(i)
            else: rest.append(i)
        for g in byv.values(): rec(g, depth + 1)
        if rest:
            if len(rest) == m: groups.append(rest)
            else: rec(rest, depth + 1)
    rec(list(range(n)), 0)
    lab = np.full(n, -1)
    c = 0
    for g in groups:
        if len(g) < 4: singles.extend(g); continue
        for i in g: lab[i] = c
        c += 1
    nmain = c
    uniq = {}
    for i in singles:
        row = tuple(S[i]); lab[i] = nmain + uniq.setdefault(row, len(uniq))
    if nmain > maxclusters or len(uniq) > maxsingle: raise Giveup('clustering too fragmented (%d,%d)' % (nmain, len(uniq)))
    return lab, nmain

# ------------------------------------------------------------------ the prover
def evalcons(cons, point):
    k = len(point)
    return all(sum(c[i] * point[i] for i in range(k)) + c[k] >= 0 for c in cons)

class Result:
    pass

def _prove(tm_str, nmacro=60000, R=12, maxrounds=40, tlimit=60.0, verbose=False):
    T = parse(tm_str)
    t0 = time.time()
    trace, end = sample_run(T, nmacro)
    if end == 'HALT': return None, 'halts-in-sample'
    if end == 'RUN': return {'init': [], 'states': [], 'runaway': True}, 'runaway'
    flags = turn_flags(T, trace)
    # signatures at turn events
    from collections import defaultdict
    samples = defaultdict(list)
    for cfg, f in zip(trace, flags):
        if f: samples[sig_of(cfg)].append(counts_of(cfg))
    cutsigs = {s for s, v in samples.items() if len(v) >= R}
    samples = defaultdict(list)                       # all arrivals at cut shapes (turn or not)
    for cfg in trace:
        sg = sig_of(cfg)
        if sg in cutsigs: samples[sg].append(counts_of(cfg))
    if not cutsigs: return None, 'no-recurring-shape'
    if any(len(sg[2]) + len(sg[3]) > MAXPARAMS for sg in cutsigs): return None, 'wide-shape'
    if len(cutsigs) > 400: return None, 'too-many-shapes(%d)' % len(cutsigs)
    # initial run to the first cut shape (concrete)
    first = None
    for cfg in trace:
        if sig_of(cfg) in cutsigs:
            first = cfg; break
    if first is None: return None, 'init-no-cut'
    # per-state polytopes
    states = {}; eqinfo = {}; bysig = defaultdict(list)
    for s in cutsigs:
        S = np.array(samples[s], float)
        k = S.shape[1]
        base = [tuple(1 if j == i else 0 for j in range(k)) + (-1,) for i in range(k)]    # p_i >= 1
        lab, nmain = cluster(S)
        for c in sorted(set(lab.tolist())):
            Sc = S[lab == c]
            try:
                lc, eqs = learn_poly(Sc)
            except np.linalg.LinAlgError:
                lc, eqs = [], []
            key = (s, c)
            states[key] = base + lc; eqinfo[key] = eqs; bysig[s].append(key)
    if verbose: print('cut shapes', len(cutsigs), 'sample points', sum(len(samples[s]) for s in cutsigs), file=sys.stderr)
    # fixpoint
    pool_relax = defaultdict(int); ecache = {}
    initcfg = first
    init_exprs = [b[1] for b in first[2]] + [b[1] for b in first[3]]
    init_leaf = (sig_of(first), init_exprs, Ctx(0, [(0,)]))

    def match(t, exprs, ctx):
        """cluster of shape t whose equalities are entailed by the image."""
        kt = len(exprs); k = ctx.k
        for key in bysig[t]:
            ok = True
            for (w, val) in eqinfo[key]:
                e = [0] * (k + 1)
                for i2 in range(kt):
                    if w[i2]:
                        for j2 in range(k + 1): e[j2] += w[i2] * exprs[i2][j2]
                e[k] -= val
                if ctx.lb(tuple(e)) < -EPS or ctx.lb(eneg(tuple(e))) < -EPS: ok = False; break
            if ok: return key
        return None

    def absorb(leaf, srcname):
        """make the target cluster contain the image of the leaf (relax / drop constraints); True if something changed."""
        t, exprs, ctx = leaf
        if not ctx.feasible(): return False
        key = match(t, exprs, ctx)
        if key is None:
            # no sampled cluster contains this image: open a new catch-all state whose polytope is the template hull of the image
            if len(states) >= MAXSTATES: raise Giveup('too many states')
            kt = len(exprs); k = ctx.k
            rows = [tuple(1 if j == i else 0 for j in range(kt)) + (-1,) for i in range(kt)]
            forms = []
            for i in range(kt):
                for sg in (1, -1):
                    forms.append({i: sg})
            for i in range(kt):
                for j in range(i + 1, kt):
                    for sa in (1, -1):
                        for sb in (1, -1): forms.append({i: sa, j: sb})
            for fm in forms:
                e = [0] * (k + 1)
                for i2, cf in fm.items():
                    for j2 in range(k + 1): e[j2] += cf * exprs[i2][j2]
                lbv = ctx.lb(tuple(e))
                if lbv > -INF and lbv < INF and lbv > -1e6:
                    rows.append(tuple(fm.get(i2, 0) for i2 in range(kt)) + (-int(np.floor(lbv + 1e-9)),))
            key = (t, 1000 + len(bysig[t]))
            states[key] = rows; eqinfo[key] = []; bysig[t].append(key)
            return True
        k = ctx.k; kt = len(exprs); new = []; ch = False
        for c in states[key]:
            e = [0] * (k + 1)
            for i2 in range(kt):
                if c[i2]:
                    for j2 in range(k + 1): e[j2] += c[i2] * exprs[i2][j2]
            e[k] += c[kt]
            lbv = ctx.lb(tuple(e))
            if lbv >= -EPS:
                new.append(c)
            else:
                ch = True
                pool_relax[(key, c[:kt])] += 1
                if lbv > -INF and pool_relax[(key, c[:kt])] <= 2 and lbv > -1e6:
                    new.append(c[:kt] + (c[kt] - int(np.floor(lbv + 1e-9)),))
        states[key] = new
        return ch

    for rnd in range(maxrounds):
        if time.time() - t0 > tlimit: return None, 'timeout'
        changed = False
        try:
            if absorb(init_leaf, 'init'): changed = True
        except Giveup as e:
            return None, 'giveup:%s' % e
        for key in list(states):
            try:
                ck = tuple(states[key])
                if key in ecache and ecache[key][0] == ck: leaves, halt = ecache[key][1], ecache[key][2]
                else:
                    leaves, halt = exec_state(T, key[0], states[key], cutsigs); ecache[key] = (ck, leaves, halt)
            except Giveup as e:
                if verbose: print('GIVEUP', rnd, key, e, file=sys.stderr)
                return None, 'giveup:%s' % e
            if halt:
                if verbose: print('HALT', rnd, key, file=sys.stderr)
                return None, 'halt-reachable'
            for leaf in leaves:
                try:
                    if absorb(leaf, key): changed = True
                except Giveup as e:
                    return None, 'giveup:%s' % e
        if not changed: break
    else:
        return None, 'no-fixpoint'
    res = {'init': [list(map(int, counts_of(first))), [sig_of(first)[0], sig_of(first)[1], list(sig_of(first)[2]), list(sig_of(first)[3])]],
           'states': [{'sig': [k_[0][0], k_[0][1], list(k_[0][2]), list(k_[0][3])], 'cluster': k_[1], 'cons': [list(c) for c in cons]} for k_, cons in states.items()]}
    return res, 'ok rounds=%d states=%d shapes=%d lps=%d' % (rnd, len(states), len(cutsigs), STATS['lp'])

# the single setting used by the sweep (see report): all values are fixed, every machine gets the same arguments
SETTING = dict(s0=12000, s0maxsig=100, nmacro=60000, R=12, maxrounds=40, tlimit=12.0)

def prove(tm_str, **kw):
    """Full pipeline with hard time limit.  Stage S0: 12000 macro-steps; if the run visits more than s0maxsig distinct shapes at
    direction reversals it is rejected at once.  Stage S1: sample 60000 macro-steps, learn cut states, close by widening, done."""
    o = dict(SETTING); o.update(kw)
    t0 = time.time(); DEADLINE[0] = t0 + o['tlimit']
    try:
        T = parse(tm_str)
        tr, end = sample_run(T, o['s0'])
        if end == 'HALT': return None, 'halts-in-sample'
        if end is None:
            fl = turn_flags(T, tr); seen = set()
            for cfg, f in zip(tr, fl):
                if f:
                    seen.add(sig_of(cfg))
                    if len(seen) > o['s0maxsig']: return None, 's0-many-shapes'
        res, info = _prove(tm_str, nmacro=o['nmacro'], R=o['R'], maxrounds=o['maxrounds'], tlimit=o['tlimit'], verbose=kw.get('verbose', False))
        return res, info
    except Giveup as e:
        return None, 'giveup:%s' % e
    except Exception as e:                              # never let one machine kill the worker
        return None, 'error:%s' % type(e).__name__

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', required=True); ap.add_argument('--ids'); ap.add_argument('--out', required=True)
    ap.add_argument('--part', type=int, default=0); ap.add_argument('--nparts', type=int, default=1)
    ap.add_argument('--tlimit', type=float, default=None); ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args()
    lines = [l.strip() for l in open(a.list) if l.strip()]
    ids = [int(x) for x in open(a.ids).read().split()] if a.ids else list(range(len(lines)))
    done = set()
    try:
        for l in open(a.out):
            if l.rstrip('\n').endswith('$'): done.add(int(l.split('\t', 1)[0]))
    except FileNotFoundError: pass
    import signal
    stop = [False]
    signal.signal(signal.SIGTERM, lambda *_: stop.__setitem__(0, True)); signal.signal(signal.SIGINT, lambda *_: stop.__setitem__(0, True))
    kw = {}
    if a.tlimit: kw['tlimit'] = a.tlimit
    fo = open(a.out, 'a'); cnt = 0; nN = 0; tot = 0.0
    for n, idx in enumerate(ids):
        if stop[0]: break
        if n % a.nparts != a.part or idx in done: continue
        t0 = time.process_time()
        res, info = prove(lines[idx], **kw)
        ms = (time.process_time() - t0) * 1000; tot += ms; cnt += 1
        if res:
            nN += 1
            fo.write('%d\tN\t0\t%.2f\t%s\t$\n' % (idx, ms, 'sip=' + json.dumps(res, separators=(',', ':')) + ' ' + info))
        else:
            fo.write('%d\tU\t0\t%.2f\treason=%s\t$\n' % (idx, ms, info.replace(' ', '_').replace('\t', '_')))
        fo.flush()
    sys.stderr.write('[sip part %d/%d] ran=%d N=%d cpu=%.1fs\n' % (a.part, a.nparts, cnt, nN, tot / 1000))

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""verify_sip.py -- independent exact checker for sip.py certificates (non-halting proofs).

Re-implemented from scratch (no code shared with sip.py): exact rational arithmetic, exact LP by a Bland two-phase simplex on
the dual (k rows only), its own symbolic executor.  It checks, for a certificate {machine, init, states:[{sig, cons}]}:
  (A) the blank configuration, run by plain micro-steps on an explicit tape, reaches a configuration that lies in some cut
      state (shape equal, all constraint rows satisfied);
  (B) closure: for every cut state S, symbolic execution of the *macro-step* semantics from the generic configuration of S
      (counts = parameters constrained by S's rows, all parameters >= 1) reaches, along every feasible path, a configuration
      whose shape is a cut shape and whose count vector, as an affine image, satisfies ALL rows of at least one cut state of
      that shape (entailment decided exactly), or runs off on blank forever; no feasible path reaches an undefined transition.
Semantics (what a cut state means): the set of concrete configurations  state q, head symbol c, tape = blocks to the left
L_1^a_1 .. and to the right R_1^b_1 .., blank elsewhere, with all counts >= 1 and rows satisfied.
Macro-step: one transition; if the state does not change, continue over every following whole block whose first cell is again a
self-loop in the same direction (state unchanged, same direction), then read the next cell.
Usage: verify_sip.py CERTS.jsonl [--replay N]   -> prints one line per certificate: id OK|FAIL reason
"""
import sys, json, random, time
from fractions import Fraction as Fr

# ---------------------------------------------------------------- exact LP
def simplex_max(M, r, d):
    """max d.y  s.t.  M y = r, y >= 0.   M: list of rows (Fractions), r >= 0 enforced by sign flip.
    returns ('opt', value) | ('inf',) infeasible | ('unb',)"""
    m = len(M); n = len(M[0]) if m else len(d)
    M = [row[:] for row in M]; r = r[:]
    for i in range(m):
        if r[i] < 0:
            M[i] = [-x for x in M[i]]; r[i] = -r[i]
    # tableau with artificials
    T = [M[i] + [Fr(1) if j == i else Fr(0) for j in range(m)] + [r[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    N = n + m

    def pivot(pr, pc):
        pv = T[pr][pc]
        T[pr] = [x / pv for x in T[pr]]
        for i in range(m):
            if i != pr and T[i][pc] != 0:
                f = T[i][pc]
                T[i] = [a - f * b for a, b in zip(T[i], T[pr])]
        basis[pr] = pc

    def run(cost, allowed):
        # maximise cost.y over current tableau (Bland)
        while True:
            # reduced costs
            z = [Fr(0)] * (N + 1)
            for i in range(m):
                cb = cost[basis[i]]
                if cb != 0:
                    z = [a + cb * b for a, b in zip(z, T[i])]
            enter = None
            for j in range(N):
                if j in allowed and basis.count(j) == 0 and cost[j] - z[j] > 0:
                    enter = j; break
            if enter is None: return 'opt', z[N]
            row = None; best = None
            for i in range(m):
                if T[i][enter] > 0:
                    ratio = T[i][N] / T[i][enter]
                    if best is None or ratio < best or (ratio == best and basis[i] < basis[row]):
                        best = ratio; row = i
            if row is None: return 'unb', None
            pivot(row, enter)

    c1 = [Fr(0)] * n + [Fr(-1)] * m + [Fr(0)]
    st, val = run(c1, set(range(N)))
    if val != 0: return ('inf',)
    # drive artificials out of the basis if possible
    for i in range(m):
        if basis[i] >= n:
            for j in range(n):
                if T[i][j] != 0:
                    pivot(i, j); break
    c2 = [Fr(x) for x in d] + [Fr(0)] * m + [Fr(0)]
    st, val = run(c2, set(range(n)))
    if st == 'unb': return ('unb',)
    return ('opt', val)

class Poly:
    """{p in R^k : rows[i].p + rows[i][k] >= 0}"""
    def __init__(self, k, rows):
        self.k = k; self.rows = [tuple(Fr(x) for x in r) for r in rows]; self._f = None; self._memo = {}
    def with_row(self, row): return Poly(self.k, [tuple(r) for r in self.rows] + [tuple(Fr(x) for x in row)])
    def feasible(self):
        if self._f is None:
            k = self.k
            if k == 0: self._f = all(r[0] >= 0 for r in self.rows)
            else:
                # infeasible iff exists lam>=0: sum lam_i a_i = 0, sum lam_i b_i < 0  (b_i = row const).  bound sum lam <= 1.
                m = len(self.rows)
                Mx = [[self.rows[i][j] for i in range(m)] + [Fr(0)] for j in range(k)]
                Mx.append([Fr(1)] * m + [Fr(1)])                       # sum lam + slack = 1
                rr = [Fr(0)] * k + [Fr(1)]
                d = [-self.rows[i][k] for i in range(m)] + [Fr(0)]
                res = simplex_max(Mx, rr, d)
                self._f = not (res[0] == 'opt' and res[1] > 0)
        return self._f
    def min(self, e):
        """min over polytope of e.p + e0 ; Fraction, or None when unbounded below.  Requires feasible()."""
        k = self.k
        e = tuple(Fr(x) for x in e)
        if k == 0 or all(x == 0 for x in e[:k]): return e[k]
        if e in self._memo: return self._memo[e]
        # primal min c.p, A p + b >= 0 (A = rows[:k], b = rows[k]);  dual: max sum lam_i*(-b_i)... derive:
        # lam>=0, A^T lam = c  =>  c.p >= -lam.b ; so min c.p = max_lam (-b.lam)
        m = len(self.rows)
        Mx = [[self.rows[i][j] for i in range(m)] for j in range(k)]
        res = simplex_max(Mx, list(e[:k]), [-self.rows[i][k] for i in range(m)])
        v = None if res[0] != 'opt' else res[1] + e[k]
        self._memo[e] = v
        return v
    def entails_ge(self, e, c):
        v = self.min(e)
        return v is not None and v >= c

# ---------------------------------------------------------------- machine and symbolic tape
def parse(s):
    a, b = s.split('_'); T = []
    for row in (a, b):
        T.append([None if row[3*i:3*i+3] == '---' else (int(row[3*i]), 1 if row[3*i+1] == 'R' else -1, 'AB'.index(row[3*i+2])) for i in range(6)])
    return T

def add(a, b): return tuple(x + y for x, y in zip(a, b))
def neg(a): return tuple(-x for x in a)

class Fail(Exception): pass

def norm_side(side):
    side = list(side)
    while side and side[-1][0] == 0: side.pop()
    return tuple(side)

def put(side, sym, cnt):
    if not side: return () if sym == 0 else ((sym, cnt),)
    if side[0][0] == sym: return ((sym, add(side[0][1], cnt)),) + side[1:]
    return ((sym, cnt),) + side

def take1(side, P, k):
    """remove the first cell of side; returns list of (symbol, new side, polytope)."""
    if not side: return [(0, side, P)]
    z, e = side[0]
    one = tuple([0] * k + [1])
    rem = add(e, neg(one))                              # count after removal, >= 0 since e >= 1
    out = []
    P_pos = P if P.entails_ge(rem, 1) else None
    if P_pos is None:
        cand = P.with_row(add(rem, neg(one)))           # rem - 1 >= 0
        if cand.feasible(): P_pos = cand
    if P_pos is not None: out.append((z, ((z, rem),) + side[1:], P_pos))
    if P.entails_ge(neg(rem), 0): P_zero = P         # rem <= 0
    else:
        cand = P.with_row(neg(rem)); P_zero = cand if cand.feasible() else None
    if P_zero is not None and not (P_pos is P):         # if rem>=1 is entailed the zero case is infeasible
        out.append((z, norm_side(side[1:]), P_zero))
    return out

def macro(T, cfg, P, k):
    q, c, L, R = cfg
    tr = T[q][c]
    if tr is None: return 'halt'
    w, d, q2 = tr
    one = tuple([0] * k + [1])
    ahead, behind = (R, L) if d == 1 else (L, R)
    behind = put(behind, w, one)
    if q2 == q:
        while ahead:
            z, e = ahead[0]
            t2 = T[q][z]
            if t2 is not None and t2[2] == q and t2[1] == d:
                behind = put(behind, t2[0], e); ahead = ahead[1:]
            else: break
        if not ahead:
            t2 = T[q][0]
            if t2 is not None and t2[2] == q and t2[1] == d: return 'runaway'
    ahead = norm_side(ahead)
    outs = []
    for z, ah, P2 in take1(ahead, P, k):
        L2, R2 = (behind, ah) if d == 1 else (ah, behind)
        outs.append(((q2, z, L2, R2), P2))
    return outs

def shape(cfg):
    q, c, L, R = cfg
    return (q, c, tuple(b[0] for b in L), tuple(b[0] for b in R))

def check_closure(T, states, maxsteps=200, log=None):
    shapes = {}
    for s in states:
        sg = (s['sig'][0], s['sig'][1], tuple(s['sig'][2]), tuple(s['sig'][3]))
        shapes.setdefault(sg, []).append([[Fr(x) for x in r] for r in s['cons']])
    nleaf = 0
    for sg, clist in shapes.items():
        for rows in clist:
            q, c, Ls, Rs = sg
            k = len(Ls) + len(Rs)
            if any(len(r) != k + 1 for r in rows): raise Fail('bad row length')
            def var(i):
                e = [0] * (k + 1); e[i] = 1; return tuple(e)
            cfg = (q, c, tuple((s_, var(i)) for i, s_ in enumerate(Ls)), tuple((s_, var(len(Ls) + i)) for i, s_ in enumerate(Rs)))
            P0 = Poly(k, rows + [[1 if j == i else 0 for j in range(k)] + [-1] for i in range(k)])
            if not P0.feasible(): continue
            stack = [(cfg, P0, 0)]
            while stack:
                cfg, P, n = stack.pop()
                r = macro(T, cfg, P, k)
                if r == 'halt': raise Fail('halting transition reachable from %s' % (sg,))
                if r == 'runaway': continue
                for cfg2, P2 in r:
                    if not P2.feasible(): continue
                    sg2 = shape(cfg2)
                    if sg2 in shapes:
                        img = [b[1] for b in cfg2[2]] + [b[1] for b in cfg2[3]]
                        ok = False
                        for trow in shapes[sg2]:
                            good = True
                            for row in trow:
                                e = [Fr(0)] * (k + 1)
                                for i, im in enumerate(img):
                                    if row[i]:
                                        for j in range(k + 1): e[j] += row[i] * im[j]
                                e[k] += row[len(img)]
                                if not P2.entails_ge(tuple(e), 0): good = False; break
                            if good: ok = True; break
                        if not ok: raise Fail('image of %s not inside any state of %s' % (sg, sg2))
                        nleaf += 1
                    else:
                        if n + 1 >= maxsteps: raise Fail('path too long from %s' % (sg,))
                        stack.append((cfg2, P2, n + 1))
    return nleaf

# ---------------------------------------------------------------- concrete helpers (explicit tape)
def rle_shape(tape, pos, q, lo, hi):
    """tape: dict pos->sym (nonzero only); returns (state, cur, L blocks[(sym,count)], R blocks) or None if extent huge."""
    cur = tape.get(pos, 0)
    def side(step, a, b):
        out = []; p = pos + step
        # blocks until all remaining cells blank
        cells = []
        rng = range(p, b + step, step) if step == 1 else range(p, a - 1, step)
        for x in rng: cells.append(tape.get(x, 0))
        while cells and cells[-1] == 0: cells.pop()
        for s_ in cells:
            if out and out[-1][0] == s_: out[-1][1] += 1
            else: out.append([s_, 1])
        return [(s, c) for s, c in out]
    return q, cur, side(-1, lo, hi), side(1, lo, hi)

def in_state(states_by_shape, sh):
    q, c, L, R = sh
    sg = (q, c, tuple(b[0] for b in L), tuple(b[0] for b in R))
    if sg not in states_by_shape: return False
    pt = [b[1] for b in L] + [b[1] for b in R]
    for rows in states_by_shape[sg]:
        if all(sum(r[i] * pt[i] for i in range(len(pt))) + r[len(pt)] >= 0 for r in rows) and all(x >= 1 for x in pt):
            return True
    return False

def run_until(T, tape, pos, q, states_by_shape, maxsteps, skip_first=False, deadline=None):
    lo = hi = pos
    for t in range(maxsteps):
        if deadline and t % 64 == 0 and time.time() > deadline: return t, 'skipped'
        if t > 0 or not skip_first:
            if tape:
                lo = min(tape) - 1; hi = max(tape) + 1
            lo = min(lo, pos - 1); hi = max(hi, pos + 1)
            if in_state(states_by_shape, rle_shape(tape, pos, q, lo, hi)): return t, 'in'
        c = tape.get(pos, 0)
        tr = T[q][c]
        if tr is None: return t, 'halt'
        w, d, q = tr
        if w: tape[pos] = w
        else: tape.pop(pos, None)
        pos += d
    return maxsteps, 'timeout'

def sbs(states):
    d = {}
    for s in states:
        sg = (s['sig'][0], s['sig'][1], tuple(s['sig'][2]), tuple(s['sig'][3]))
        d.setdefault(sg, []).append([[int(x) for x in r] for r in s['cons']])
    return d

def check_init(T, cert):
    d = sbs(cert['states'])
    t, res = run_until(T, {}, 0, 0, d, 200000)
    if res != 'in': raise Fail('initial run: %s after %d steps' % (res, t))
    return t

def replay(T, cert, per_state=30, bound=9, maxsteps=300000, seed=1, tlimit=None):
    """concrete property test: random lattice points of each cut state must reach (without halting) a cut state."""
    rnd = random.Random(seed); d = sbs(cert['states']); tested = 0; t_start = time.time()
    for s in cert['states']:
        q, c, Ls, Rs = s['sig'][0], s['sig'][1], s['sig'][2], s['sig'][3]
        k = len(Ls) + len(Rs); rows = s['cons']
        pts = []
        for _ in range(4000):
            pt = [rnd.randint(1, bound) for _ in range(k)]
            if all(sum(r[i] * pt[i] for i in range(k)) + r[k] >= 0 for r in rows): pts.append(pt)
            if len(pts) >= per_state: break
        # also lattice points with larger coordinates near the orbit: scaled variants
        for pt in pts:
            if tlimit and time.time() - t_start > tlimit: return tested
            tape = {}; pos = 0
            p = 1
            for i in range(len(Ls)):
                for _ in range(pt[i]):
                    tape[-p] = Ls[i]; p += 1
            p = 1
            for i in range(len(Rs)):
                for _ in range(pt[len(Ls) + i]):
                    tape[p] = Rs[i]; p += 1
            if c: tape[0] = c
            tape = {x: v for x, v in tape.items() if v}
            t, res = run_until(T, tape, 0, q, d, maxsteps, skip_first=True, deadline=(t_start + tlimit) if tlimit else None)
            if res == 'skipped': return tested
            if res != 'in': raise Fail('replay %s from %s point %s' % (res, (q, c, Ls, Rs), pt))
            tested += 1
    return tested

def check_runaway(T, maxsteps=2000000):
    """certificate {'runaway': true}: plain micro-simulation from the blank tape reaches a configuration with the head on a blank
    cell, everything beyond it (in direction d) blank, and transition (state, blank) = (w, d, same state): it then repeats
    forever without ever reading a non-blank cell, so the machine never halts."""
    tape = {}; pos = 0; q = 0
    for t in range(maxsteps):
        c = tape.get(pos, 0); tr = T[q][c]
        if tr is None: raise Fail('runaway: machine halts at step %d' % t)
        w, d, q2 = tr
        if c == 0 and q2 == q:
            if (d == 1 and all(x <= pos for x in tape)) or (d == -1 and all(x >= pos for x in tape)): return t
        if w: tape[pos] = w
        else: tape.pop(pos, None)
        pos += d; q = q2
    raise Fail('runaway not reached')

def main():
    path = sys.argv[1]; nrep = 0
    if '--replay' in sys.argv: nrep = int(sys.argv[sys.argv.index('--replay') + 1])
    bad = 0
    for line in open(path):
        cert = json.loads(line); T = parse(cert['machine']); t0 = time.time()
        try:
            if cert.get('runaway'):
                print(cert['id'], 'OK runaway@%d' % check_runaway(T)); continue
            t = check_init(T, cert)
            nl = check_closure(T, cert['states'])
            msg = 'OK init@%d leaves=%d' % (t, nl)
            if nrep: msg += ' replay=%d' % replay(T, cert, per_state=nrep)
            print(cert['id'], msg, '%.1fs' % (time.time() - t0))
        except Fail as e:
            bad += 1; print(cert['id'], 'FAIL', e)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""steps_rulex.py -- exact number of transitions before the undefined cell for rulex H certificates.

Replays a certificate with verify_rulex's configuration engine and carries the base-machine step count along:
ints for the concrete run, polynomials (Fraction coefficients) in the rule variables inside rule proofs.
A rule applied K times costs sum_{j<K} C(x(j)), done in closed form (Faulhaber) for additive rules and by
iteration for geometric ones (K <= 10^6).  Values held as formulas are reported as 'formula'.
Usage: steps_rulex.py CERTS.jsonl [...]   prints  id <tab> steps | formula | error"""
import sys, json, os, gzip
from fractions import Fraction
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_rulex as V


class P(dict):
    """polynomial: {sorted tuple of variable indices: Fraction}"""
    def __add__(s, o):
        r = P(s)
        for k, v in poly(o).items():
            r[k] = r.get(k, 0) + v
        return P({k: v for k, v in r.items() if v})
    __radd__ = __add__

    def __mul__(s, o):
        r = P()
        for a, u in s.items():
            for b, v in poly(o).items():
                k = tuple(sorted(a + b))
                r[k] = r.get(k, 0) + u * v
        return P({k: v for k, v in r.items() if v})
    __rmul__ = __mul__


def poly(x):
    if isinstance(x, P):
        return x
    if type(x) is tuple:                      # linear form of the checker
        r = P()
        if x[0]:
            r[()] = Fraction(x[0])
        for i, c in enumerate(x[1:]):
            if c:
                r[(i,)] = Fraction(c)
        return r
    if type(x) is V.F:
        raise V.Bad('formula')
    return P({(): Fraction(x)} if x else {})


def bernoulli(n):
    B = [Fraction(1)]
    for m in range(1, n + 1):
        B.append(-sum(comb(m + 1, k) * B[k] for k in range(m)) / (m + 1))
    return B


def power_sum(p, K):
    """sum_{j=0}^{K-1} j^p with K a polynomial"""
    B = bernoulli(p)                          # B1 = -1/2 convention gives the sum below K
    out = P()
    for i in range(p + 1):
        term = poly(1)
        for _ in range(p + 1 - i):
            term = term * K
        out = out + term * (comb(p + 1, i) * B[i] / (p + 1))
    return out


class M2(V.Machine):
    def cost_cells(self, cells, q, d):
        """transitions made until the head leaves the window or meets the undefined cell"""
        pos, st, n = (0 if d == 1 else len(cells) - 1), q, 0
        while 0 <= pos < len(cells):
            tr = self.t[6 * st + cells[pos]]
            if tr is None:
                return n
            cells[pos], mv, st = tr
            pos += mv
            n += 1
            V.need(n < 20_000_000, 'window run too long')
        return n


class Counter(V.Ctx):
    def __init__(s, cert):
        super().__init__(cert)
        s.M.__class__ = M2
        s.cost = P()
        s.rc = []                             # cost polynomial of each rule, in its own variables
        s.cc = {}

    def unit(s, q, d, sym):
        key = (q, d, sym)
        if key not in s.cc:
            cells = bytearray(s.cells[sym - V.GBASE] if sym >= V.GBASE else s.M.cells_of(sym))
            s.cc[key] = s.M.cost_cells(cells, q, d)
        return s.cc[key]

    def macro(s, c, one):
        x, q, d = c.d, c.q, c.d
        st = c.side[x]
        sym, e = (st[-1] if st else (0, one))
        r = super().macro(c, one)
        if r == 'ok':
            u = s.unit(q, d, sym)
            sweep = c.q == q and c.d == d        # the whole run was crossed
            s.cost = s.cost + (poly(e) * u if sweep else poly(u))
        return r

    def apply(s, rid, c):
        r = s.rules[rid]
        infos, limits, preserve = [], [], True
        for x in (0, 1):
            st = c.side[x]
            for j, (sym, var, mn, dl, step, mult) in enumerate(r['p'][x]):
                if not var:
                    continue
                e = st[len(st) - 1 - j][1]
                infos.append((e, mn, dl, step, mult))
                if mult == 1 and dl % step:
                    preserve = False
                if mult == 1 and dl < 0:
                    g = -dl
                    limits.append(((e[0] - mn) // g + 1,) + tuple(v // g for v in e[1:]) if type(e) is tuple else (e - mn) // g + 1)
        res = super().apply(rid, c)               # validates and changes the configuration
        if res != 'ok':
            return res
        # variable order of the rule proof: left side bottom-up, then right side bottom-up
        order = []
        idx = 0
        for x in (0, 1):
            vs = [b for b in r['p'][x] if b[1]]
            order.append(len(vs))
        symbolic = bool(infos) and type(infos[0][0]) is tuple
        one = V.K(1) if symbolic else 1
        if not limits or not preserve:
            k = one
        elif symbolic:
            k = [a for a in limits if all(all(u <= v for u, v in zip(a, b)) for b in limits)][0]
        else:
            k = min(limits)
        C = s.rc[rid]                             # polynomial in the rule's variables
        varmap = r['varmap']                      # for every entry of infos: its variable number in the proof
        geo = any(i[4] != 1 for i in infos)
        if geo:
            V.need(type(k) is int and k <= 10 ** 6, 'formula')
            cur = [i[0] for i in infos]
            tot = Fraction(0)
            for _ in range(k):
                xs = {varmap[n]: Fraction(cur[n] - i[1], i[3]) for n, i in enumerate(infos)}
                for mono, coef in C.items():
                    t = coef
                    for v in mono:
                        t *= xs[v]
                    tot += t
                cur = [i[4] * cur[n] + i[2] for n, i in enumerate(infos)]
                V.need(max(a.bit_length() for a in cur) < 200000, 'formula')
            s.cost = s.cost + tot
        else:
            # x_v(j) = a_v + j * b_v
            lin = {}
            for n, (e, mn, dl, step, mult) in enumerate(infos):
                lin[varmap[n]] = ((poly(e) + poly(-mn)) * Fraction(1, step), Fraction(dl, step))
            bypow = {}
            for mono, coef in C.items():
                terms = {0: poly(coef)}
                for v in mono:
                    a, b = lin[v]
                    nxt = {}
                    for p, t in terms.items():
                        nxt[p] = nxt.get(p, P()) + t * a
                        if b:
                            nxt[p + 1] = nxt.get(p + 1, P()) + t * b
                    terms = nxt
                for p, t in terms.items():
                    bypow[p] = bypow.get(p, P()) + t
            K = poly(k)
            for p, t in bypow.items():
                s.cost = s.cost + t * power_sum(p, K)
        return res

    def add_rule(s, r):
        saved, s.cost = s.cost, P()
        V.prove(s, r)
        s.rc.append(s.cost)
        s.cost = saved
        # proof variable numbers, in the order apply() walks the pattern (top first on each side)
        rule = s.rules[-1]
        nums, nv = {}, 0
        for x in (0, 1):
            for j in range(len(rule['p'][x]) - 1, -1, -1):
                if rule['p'][x][j][1]:
                    nums[x, j] = nv
                    nv += 1
        rule['varmap'] = [nums[x, j] for x in (0, 1) for j in range(len(rule['p'][x])) if rule['p'][x][j][1]]


def steps(cert):
    ctx = Counter(cert)
    for r in cert['rules']:
        ctx.add_rule(r)
    c = V.start(cert, ctx)
    ctx.cost = P()
    _, forever = ctx.replay(c, cert['top'], 1)
    V.need(not forever and cert['status'] == 'H', 'not a halting certificate')
    sym = c.side[c.d][-1][0] if c.side[c.d] else 0
    V.need(ctx.macro(c, 1) == 'halt', 'does not halt')
    total = ctx.cost + ctx.unit(c.q, c.d, sym) + cert['pre']
    t = total.get((), Fraction(0))
    V.need(set(total) <= {()} and t.denominator == 1, 'step count not an integer')
    return t.numerator


if __name__ == '__main__':
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    for fn in sys.argv[1:]:
        with (gzip.open if fn.endswith('.gz') else open)(fn, 'rt') as f:
            for line in f:
                cert = json.loads(line)
                if cert['status'] != 'H':
                    continue
                try:
                    out = str(steps(cert))
                except V.Bad as e:
                    out = 'formula' if str(e) == 'formula' else 'ERR ' + str(e)
                except Exception as e:
                    out = 'ERR ' + repr(e)
                print(cert['id'], out, sep='\t', flush=True)

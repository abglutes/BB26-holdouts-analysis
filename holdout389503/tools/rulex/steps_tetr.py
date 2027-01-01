#!/usr/bin/env python3
"""steps_tetr.py -- halting step counts of rulex H certificates in decimal tetration notation 10^^h.

h(x) = log10(x) for 1 <= x < 10, and 1 + h(log10 x) above (the linear extension of tetration to real heights,
as in sligocki.com/2022/06/25/ext-up-notation.html).

Replays the certificate like steps_rulex.py, but carries the top-level step count as its leading term
c * b^X (c an exact rational, X an int or a verify_rulex formula).  A term is dropped only when it is below
2^-300 of the one it is added to, so the result is the step count to far more digits than are printed.
Rule proofs (the per-application cost polynomials) stay exact.
Usage: steps_tetr.py CERTS.jsonl[.gz] [--all-big]   prints  id <tab> h <tab> digits-check
--all-big also prints, for certificates whose exact step count is available, h of that integer (a cross-check)."""
import sys, json, os, gzip
from fractions import Fraction
from mpmath import mp, mpf, log

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_rulex as V
import steps_rulex as S

mp.dps = 60
BASE = [None]                                   # the one power base of the current certificate
DROP = 300
FEW = 3000                                      # geometric rules: up to this many applications are summed one by one (>= 400)


def lg2(c):
    return log(abs(c.numerator), 2) - log(c.denominator, 2)


def base():
    return BASE[0] or 2


class B:
    """c * base^X, the leading term of a value"""
    __slots__ = ('c', 'X')

    def __init__(s, c, X=0):
        s.c, s.X = Fraction(c), X

    def __add__(s, o):
        o = big(o)
        if not o.c:
            return s
        if not s.c:
            return o
        b = base()
        d = s.X - o.X
        if type(d) is int and abs(d) < 10 ** 7:
            gap = d * log(b, 2) + lg2(s.c) - lg2(o.c)
            if gap > DROP:
                return s
            if gap < -DROP:
                return o
            return B(s.c + o.c * Fraction(b) ** (-d), s.X)
        up = d > 0 if type(d) is int else d.sign() > 0
        far = d - 10 ** 7 if up else -d - 10 ** 7
        V.need(far > 0 if type(far) is int else far.sign() > 0, 'terms too close to order')
        return s if up else o
    __radd__ = __add__

    def __mul__(s, o):
        o = big(o)
        if not s.c or not o.c:
            return B(0)
        return B(s.c * o.c, s.X + o.X)
    __rmul__ = __mul__


def big(x):
    if isinstance(x, B):
        return x
    if type(x) is V.F:
        out = B(Fraction(x.c0, x.den))
        for (m, e), c in x.t.items():
            if BASE[0] is None:
                BASE[0] = m
            V.need(m == BASE[0], 'two power bases')
            out = out + B(Fraction(c, x.den), e)
        return out
    return B(x)


def power_sum(p, K):
    Bn = S.bernoulli(p)
    out = B(0)
    for i in range(p + 1):
        term = B(1)
        for _ in range(p + 1 - i):
            term = term * K
        out = out + term * (S.comb(p + 1, i) * Bn[i] / (p + 1))
    return out


def log_base(m):
    """q with base^q == m"""
    if BASE[0] is None:
        BASE[0] = next((b for b in range(2, m) if b ** round(float(log(m, b))) == m), m)
    q, t = 0, 1
    while t < m:
        t, q = t * BASE[0], q + 1
    V.need(t == m, 'multiplier is not a power of the base')
    return q


class Lead(S.Counter):
    top = False                                 # False while rules are being proved
    many = 0                                    # uses of the many-applications sum
    geo = 0                                     # applications of geometric rules: (k)

    def macro(s, c, one):
        if not s.top:
            return super().macro(c, one)
        x, q, d = c.d, c.q, c.d
        st = c.side[x]
        sym, e = (st[-1] if st else (0, one))
        r = V.Ctx.macro(s, c, one)
        if r == 'ok':
            u = s.unit(q, d, sym)
            sweep = c.q == q and c.d == d
            s.total = s.total + (big(e) * u if sweep else B(u))
        return r

    def apply(s, rid, c):
        if not s.top:
            return super().apply(rid, c)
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
                    limits.append((e - mn) // (-dl) + 1)
        res = V.Ctx.apply(s, rid, c)
        if res != 'ok':
            return res
        k = 1 if not limits or not preserve else min(limits)
        C, varmap = s.rc[rid], r['varmap']
        nv = {varmap[n]: i for n, i in enumerate(infos)}
        geo = {v for v, i in nv.items() if i[4] != 1}
        lin = {v: (big(e + (-mn)) * Fraction(1, step), Fraction(dl, step))
               for v, (e, mn, dl, step, mult) in nv.items() if mult == 1}

        def additive(monos, K):
            bypow = {}
            for mono, coef in monos:
                terms = {0: B(coef)}
                for v in mono:
                    a, b = lin[v]
                    nxt = {}
                    for p, t in terms.items():
                        nxt[p] = nxt.get(p, B(0)) + t * a
                        if b:
                            nxt[p + 1] = nxt.get(p + 1, B(0)) + t * b
                    terms = nxt
                for p, t in terms.items():
                    bypow[p] = bypow.get(p, B(0)) + t
            for p, t in bypow.items():
                s.total = s.total + t * power_sum(p, K)

        if not geo:
            additive(C.items(), big(k))
            return res
        if type(k) is int and k <= FEW:           # few applications: add them one by one
            cur = [i[0] for i in infos]
            for _ in range(k):
                xs = {varmap[n]: big(cur[n] + (-i[1])) * Fraction(1, i[3]) for n, i in enumerate(infos)}
                s.total = s.total + evaluate(C.items(), xs)
                cur = [V.power(i[4], 1) * cur[n] + i[2] if i[4] != 1 else cur[n] + i[2] for n, i in enumerate(infos)]
            return res
        s.many += 1
        # many applications: monomials with a geometric variable grow by >= 2 per step, so the last 400 terms suffice
        additive([(m, c_) for m, c_ in C.items() if not geo & set(m)], big(k))
        grow = [(m, c_) for m, c_ in C.items() if geo & set(m)]
        for back in range(1, 401):
            j = k + (-back)
            xs = {}
            for v, (e, mn, dl, step, mult) in nv.items():
                if mult == 1:
                    xs[v] = big((e + (-mn)) + j * dl) * Fraction(1, step)
                else:                             # e(j) = mult^j (e0 + t) - t,  t = dl / (mult - 1)
                    t = Fraction(dl, mult - 1)
                    xs[v] = (B(1, j * log_base(mult)) * (big(e) + t) + (-t - mn)) * Fraction(1, step)
            s.total = s.total + evaluate(grow, xs)
        return res


def evaluate(monos, xs):
    tot = B(0)
    for mono, coef in monos:
        t = B(coef)
        for v in mono:
            t = t * xs[v]
        tot = tot + t
    return tot


def h(x):
    """tetration height of a positive real x >= 1"""
    n = 0
    while x >= 10:
        x, n = log(x, 10), n + 1
    return n + log(x, 10)


def h_linear(mult, X, add):
    """h(mult * X + add), X an int or formula"""
    if type(X) is int:
        return h(mult * mpf(X) + add)
    lead = big(X)                                 # a formula is beyond 2^200000, so add is negligible
    V.need(lead.c > 0, 'negative exponent')
    return 1 + h_linear(log(base(), 10), lead.X, log(mult, 10) + lg2(lead.c) * log(2, 10))


def height_of(v):
    return 1 + h_linear(log(base(), 10), v.X, lg2(v.c) * log(2, 10))


STATS = {}


def tetration_height(cert):
    BASE[0] = None
    ctx = Lead(cert)
    for r in cert['rules']:
        ctx.add_rule(r)
    c = V.start(cert, ctx)
    ctx.top, ctx.total = True, B(cert['pre'])
    _, forever = ctx.replay(c, cert['top'], 1)
    V.need(not forever and cert['status'] == 'H', 'not a halting certificate')
    sym = c.side[c.d][-1][0] if c.side[c.d] else 0
    V.need(ctx.macro(c, 1) == 'halt', 'does not halt')
    total = ctx.total + ctx.unit(c.q, c.d, sym)
    V.need(total.c > 0, 'non-positive step count')
    STATS.update(many=ctx.many)
    return height_of(total)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    fn = sys.argv[1]
    for line in (gzip.open(fn, 'rt') if fn.endswith('.gz') else open(fn)):
        cert = json.loads(line)
        if cert['status'] != 'H':
            continue
        try:
            out = [mp.nstr(tetration_height(cert), 20)]
        except V.Bad as e:
            out = ['ERR ' + str(e)]
        if '--all-big' in sys.argv:
            try:
                out.append(mp.nstr(h(mpf(S.steps(cert))), 20))
            except V.Bad as e:
                out.append(str(e))
        print(cert['id'], *out, sep='\t', flush=True)

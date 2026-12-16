"""MINIMAL STAND-IN FOR SymPy (not SymPy). Only what inductive_all.py's checkers call:
exact polynomials in the two symbols n,k with rational coefficients."""
from fractions import Fraction as F

class E:
    __slots__ = ('t',)
    def __init__(s, t=None): s.t = {m: c for m, c in (t or {}).items() if c}
    @staticmethod
    def of(x):
        if isinstance(x, E): return x
        if isinstance(x, (int, F)): return E({(0, 0): F(x)})
        raise TypeError(repr(x))
    def __add__(a, b):
        t = dict(a.t)
        for m, c in E.of(b).t.items(): t[m] = t.get(m, 0) + c
        return E(t)
    __radd__ = __add__
    def __neg__(a): return E({m: -c for m, c in a.t.items()})
    def __sub__(a, b): return a + (-E.of(b))
    def __rsub__(a, b): return E.of(b) + (-a)
    def __mul__(a, b):
        t = {}
        for (i, j), c in a.t.items():
            for (p, q), d in E.of(b).t.items(): t[i+p, j+q] = t.get((i+p, j+q), 0) + c*d
        return E(t)
    __rmul__ = __mul__
    def __truediv__(a, b):
        b = E.of(b); assert set(b.t) == {(0, 0)}
        return E({m: c / b.t[0, 0] for m, c in a.t.items()})
    def __eq__(a, b):
        try: return a.t == E.of(b).t
        except TypeError: return NotImplemented
    def __hash__(a): return hash(a._const()) if a._isconst() else hash(frozenset(a.t.items()))
    def _isconst(a): return all(m == (0, 0) for m in a.t)
    def _const(a):
        assert a._isconst(); return a.t.get((0, 0), F(0))
    def __gt__(a, b): return (a - b)._const() > 0
    def __ge__(a, b): return (a - b)._const() >= 0
    def __lt__(a, b): return (a - b)._const() < 0
    def __le__(a, b): return (a - b)._const() <= 0
    def __int__(a):
        c = a._const(); assert c.denominator == 1; return int(c)
    __index__ = __int__
    @property
    def is_Integer(a): return a._isconst() and a._const().denominator == 1
    def is_polynomial(a, *s): return True
    def has(a, *s): return any(m[x.idx] for x in s for m in a.t)
    def subs(a, sym, val):
        val = E.of(val); res = E()
        for m, c in a.t.items():
            rest = list(m); d = rest[sym.idx]; rest[sym.idx] = 0
            term = E({tuple(rest): c})
            for _ in range(d): term = term * val
            res = res + term
        return res
    def __repr__(a): return 'E(%r)' % a.t

class Sym(E):
    def __init__(s, idx):
        super().__init__({(1, 0) if idx == 0 else (0, 1): F(1)}); s.idx = idx

def symbols(names, **kw): return tuple(Sym(i) for i in range(len(names.split())))
def Integer(x): return E.of(int(x))
def expand(x): return E.of(x)
def diff(x, s):
    out = {}
    for m, c in E.of(x).t.items():
        if m[s.idx]:
            r = list(m); r[s.idx] -= 1; out[tuple(r)] = out.get(tuple(r), 0) + c*m[s.idx]
    return E(out)

class Poly:
    def __init__(p, x, *s): p.x = E.of(x); p.s = s
    def total_degree(p): return max((i+j for i, j in p.x.t), default=0)
    def degree(p): return max((m[p.s[0].idx] for m in p.x.t), default=0)
    def nth(p, d): return E({(0, 0): p.x.t.get((d, 0), 0)})

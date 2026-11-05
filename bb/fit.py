"""bb.fit - exact (Fraction) sequence fitting shared by the decode stage and the proof helpers.

  fit_sequence(v, j0=0)   -> list of human-readable exact laws that hold on the WHOLE sequence v[0..]   (needs >= 5 terms for the 2nd-order fit)
  affine_fit(v)           -> (a, c) with v[j+1] = a*v[j] + c for all j, or None
  closed_affine(v, a, c)  -> text of v_j = A*a^j + C   (C = -c/(a-1), the fixed point)
  growth_ratios(xs)       -> [x[i+1]/x[i]] as floats
"""
from fractions import Fraction

def _solve(rows, rhs):
    """Gaussian elimination over Fractions; returns the unique solution or None."""
    n = len(rows[0]); A = [[Fraction(x) for x in r] + [Fraction(b)] for r, b in zip(rows, rhs)]; r = 0
    for c in range(n):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None: return None
        A[r], A[p] = A[p], A[r]; A[r] = [x / A[r][c] for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0: A[i] = [x - A[i][c] * y for x, y in zip(A[i], A[r])]
        r += 1
    return [A[i][n] for i in range(n)] if all(all(x == 0 for x in A[i]) for i in range(n, len(A))) else None

def affine_fit(v):
    if len(v) < 4: return None
    d = v[1] - v[0]
    if v[0] == v[1]: return None
    a = Fraction(v[2] - v[1], v[1] - v[0]) if v[1] != v[0] else None
    if a is None: return None
    c = v[1] - a * v[0]
    return (a, c) if all(v[j+1] == a * v[j] + c for j in range(len(v) - 1)) else None

def closed_affine(v, a, c):
    if a == 1: return 'v_j = v_0 + %s*j' % c
    C = -c / (a - 1); A = v[0] - C
    return 'v_j = %s*%s^j %s %s' % (A, a, '+' if C >= 0 else '-', abs(C))

def linear2_fit(v):
    """v[j+2] = p*v[j+1] + q*v[j] + r (Fibonacci/Pell/Lucas type with an offset)"""
    if len(v) < 6: return None
    s = _solve([[v[j+1], v[j], 1] for j in range(len(v) - 2)], [v[j+2] for j in range(len(v) - 2)])
    return tuple(s) if s else None

def fit_sequence(v):
    v = [int(x) for x in v]; out = []
    if len(v) < 4: return ['too few terms (%d) to fit' % len(v)]
    d = [v[j+1] - v[j] for j in range(len(v) - 1)]
    if len(set(d)) == 1: out.append('arithmetic: v_j = %d + %d*j' % (v[0], d[0]))
    af = affine_fit(v)
    if af: out.append("affine recurrence v' = %s*v + %s  ->  %s" % (af[0], af[1], closed_affine(v, *af)))
    l2 = linear2_fit(v)
    if l2 and not af: out.append("2nd-order recurrence v'' = %s*v' + %s*v + %s" % l2)
    # perfect powers with an offset: v_j + k = c*b^j  (k small)
    for b in (2, 3, 4, 5, 6, 7, 10):
        for k in range(-200, 201):
            w = [x + k for x in v]
            if all(x > 0 for x in w) and all(w[j+1] == b * w[j] for j in range(len(w) - 1)) : out.append('v_j %+d = %d*%d^j' % (k, w[0], b)); break
    if all(x > 0 for x in v):
        r = [_ratio(v[j+1], v[j]) for j in range(len(v) - 1)]
        out.append('ratios v_{j+1}/v_j: first %.4f, last %.4f (%s)' % (r[0], r[-1], 'converging' if abs(r[-1] - r[-2]) < abs(r[1] - r[0]) else 'not converging'))
    return out or ['no exact law found']

def _ratio(a, b):
    """a/b as float; inf when the quotient of huge ints does not fit a float (was an OverflowError for #40)"""
    try: return a / b
    except OverflowError: return float('inf')

def growth_ratios(xs): return [_ratio(xs[i+1], xs[i]) for i in range(len(xs) - 1) if xs[i]]

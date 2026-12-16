#!/usr/bin/env python3
"""steps_rulep.py -- exact base-machine step count of a rulep halting certificate.
Run verify_rulep.py first (this file assumes the certificate is valid). Costs are exact polynomials in the
rule variables; a rule applied K times costs sum_{j<K} cost(e + j*delta), done by Faulhaber summation."""
import sys, json
from fractions import Fraction as F
from functools import lru_cache
from math import comb
import verify_rulep as V

# polynomial: {sorted tuple of (var, power): Fraction}
def padd(a, b, s=1):
    r = dict(a)
    for m, c in b.items(): r[m] = r.get(m, 0) + s * c
    return {m: c for m, c in r.items() if c}
def pmul(a, b):
    r = {}
    for m, c in a.items():
        for n, d in b.items():
            e = dict(m)
            for v, p in n: e[v] = e.get(v, 0) + p
            k = tuple(sorted(e.items())); r[k] = r.get(k, 0) + c * d
    return r
def const(x): return {(): F(x)} if x else {}
def lin(e):
    r = const(e[0])
    for i, a in enumerate(e[1:]):
        if a: r[((i, 1),)] = F(a)
    return r

@lru_cache(None)
def bern(n):
    if n == 0: return F(1)
    return -sum(comb(n + 1, k) * bern(k) for k in range(n)) / (n + 1)

def power_sum(p, K):
    """sum_{j=0}^{K-1} j^p as a polynomial, K a polynomial."""
    total, kp = {}, const(1)
    powers = [const(1)]
    for i in range(p + 1): powers.append(pmul(powers[-1], K))
    for k in range(p + 1):          # (1/(p+1)) sum_k C(p+1,k) B_k K^(p+1-k), with B_1 = -1/2
        total = padd(total, powers[p + 1 - k], F(comb(p + 1, k)) * bern(k) / (p + 1))
    return total

def block_cost(M, q, d, sym):
    cells = [(sym // 6 ** i) % 6 for i in range(M.k)]
    pos, st, n = (0 if d == 1 else M.k - 1), q, 0
    while 0 <= pos < M.k:
        tr = M.t[6 * st + cells[pos]]
        if tr is None: break
        cells[pos], mv, st = tr; pos += mv; n += 1
    return n

def macro_cost(M, c):
    st = c.side[c.d]; sym = st[-1][0] if st else 0
    n = block_cost(M, c.q, c.d, sym)
    r = M(c.q, c.d, sym)
    if r[0] == 'ok' and r[3] == c.q and r[2] == c.d: return pmul(const(n), lin(st[-1][1]))
    return const(n)

class Costs:
    def __init__(s, M, rules):
        s.M, s.rules, s.done = M, rules, []
        for i in range(len(rules)): s.done.append(s.rule_cost(i))
    def rule_cost(s, i):
        """cost polynomial of one application of rule i, in its variables, plus the variable <-> block map."""
        r = s.rules[i]; nv = 0; sides = [[], []]; where = []
        for x, name in ((0, 'L'), (1, 'R')):
            for sym, var, mn, dl in reversed(r[name]):
                e = V.K(mn)
                if var:
                    nv += 1; e = e[:nv] + (1,) + e[nv+1:]
                    where.append((nv - 1, x, sym, mn))
                sides[x].append((sym, e))
        c = V.Conf(r['q'], r['d'], sides, [bool(r['closed'][0]), bool(r['closed'][1])])
        pos = {}
        for x, name in ((0, 'L'), (1, 'R')):
            v = 0
        # variable index of top-first block j on side x
        nv = 0
        for x, name in ((0, 'L'), (1, 'R')):
            L = len(r[name])
            for t, (sym, var, mn, dl) in enumerate(reversed(r[name])):
                if var: pos[(x, L - 1 - t)] = (nv, mn); nv += 1
        return s.trace(c, r['ops']), pos
    def use_cost(s, i, c):
        """cost of applying rule i (maximal uniform count) to c, and apply it."""
        r = s.rules[i]; poly, pos = s.done[i]
        limits, spots = [], {}
        for x, name in ((0, 'L'), (1, 'R')):
            for j, (sym, var, mn, dl) in enumerate(r[name]):
                idx = len(c.side[x]) - 1 - j
                e = c.side[x][idx][1]
                if var: spots[pos[(x, j)][0]] = (e, mn, dl)
                if dl < 0:
                    over = V.shift(e, -mn); g = -dl
                    limits.append(tuple([over[0] // g + 1] + [v // g for v in over[1:]]))
        count = lin(tuple(min(col) for col in zip(*limits)))
        total = {}
        cache = {}
        for mono, coef in poly.items():
            # product over variables of (e - mn + j*dl)^power, expanded in powers of j
            byj = [const(coef)]
            for v, p in mono:
                e, mn, dl = spots[v]
                base = lin(V.shift(e, -mn))
                for _ in range(p):
                    new = [{} for _ in range(len(byj) + 1)]
                    for dj, pl in enumerate(byj):
                        new[dj] = padd(new[dj], pmul(pl, base))
                        if dl: new[dj + 1] = padd(new[dj + 1], pl, F(dl))
                    byj = new
            for dj, pl in enumerate(byj):
                if not pl: continue
                if dj not in cache: cache[dj] = power_sum(dj, count)
                total = padd(total, pmul(pl, cache[dj]))
        V.need(V.use(r, c) == 'ok', 'infinite rule in a halting trace')
        return total
    def trace(s, c, ops):
        total = {}
        for o in ops:
            if o < 0:
                for _ in range(-o):
                    total = padd(total, macro_cost(s.M, c)); V.need(V.macro(s.M, c) == 'ok')
            else: total = padd(total, s.use_cost(o, c))
        return total

def steps(cert):
    """base steps before the undefined cell is read."""
    M = V.Block(cert['code'], cert['k'])
    C = Costs(M, cert['rules'])
    c = V.start(cert)
    total = C.trace(c, cert['top'])
    total = padd(total, macro_cost(M, c))            # partial block up to the halting cell
    V.need(V.macro(M, c) == 'halt', 'does not halt')
    V.need(set(total) <= {()}, 'non-constant step count')
    n = total.get((), F(0)) + cert.get('pre', 0); V.need(n.denominator == 1, 'non-integer step count')
    return int(n)

if __name__ == '__main__':
    for line in open(sys.argv[1]):
        c = json.loads(line)
        if c['status'] == 'H': print(c['id'], steps(c), c['code'], sep='\t')

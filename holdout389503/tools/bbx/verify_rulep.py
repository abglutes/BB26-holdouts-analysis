#!/usr/bin/env python3
"""verify_rulep.py -- independent exact checker for rulep certificates (session 8).

Shares no code with rulep.cpp. Python integers only (no overflow), no heuristics: it only replays.
A certificate is (block size k, rules, top trace, optional closure).
 * rule: state q, facing d, per side a top-first list of blocks [symbol, is_var, min, delta] and a flag
   "closed" (nothing but blank tape below the listed blocks). Claim: for all x >= 0 (one variable per is_var block)
   the configuration with exponents min+x (fixed blocks: min) runs, in >= 1 steps, to exponents min+x+delta,
   whatever lies below an open side. Proof = replay of `ops` using single macro steps and EARLIER rules only.
 * top trace: from the blank tape; reaches an actual configuration C.
 * N: (runaway) next step runs forever; (infrule) a rule with no negative delta applies to C;
      (closure / cycle) the set S = {C with exponent e_i + g_i*x_v(i)} is closed: from a generic element, >= 1 steps
      lead to another element of S. C is in S (x = 0), so the machine never halts.
 * H: the next macro step from C reaches the undefined transition.
Usage: verify_rulep.py CERTS.jsonl[.gz] [--jobs N] [--out results.tsv]"""
import sys, json, gzip, argparse

class Bad(Exception): pass
def need(x, why='obligation failed'):
    if not x: raise Bad(why)

# ---------- linear forms: tuple (const, coeff1, coeff2, ...) padded to a fixed width ----------
W = 11
def K(v): return (v,) + (0,) * (W - 1)
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def scale(a, c): return tuple(x * c for x in a)
def shift(a, c): return (a[0] + c,) + a[1:]
def nonneg(a): return min(a) >= 0            # sufficient (and here necessary) for a(x) >= 0 on x >= 0
def positive(a): return a[0] >= 1 and min(a) >= 0

class Block:
    """k-cell block transition, computed by plain cell simulation."""
    def __init__(self, code, k):
        txt = code.replace('_', ''); need(len(txt) == 36, 'code')
        self.t = []
        for i in range(12):
            s = txt[3*i:3*i+3]
            if s == '---': self.t.append(None)
            else:
                need(s[0] in '012345' and s[1] in 'LR' and s[2] in 'AB', 'code')
                self.t.append((int(s[0]), 1 if s[1] == 'R' else -1, 'AB'.index(s[2])))
        need(1 <= k <= 12); self.k = k; self.memo = {}
    def __call__(self, q, d, s):
        key = (q, d, s)
        if key in self.memo: return self.memo[key]
        need(0 <= s < 6 ** self.k)
        cells = [(s // 6 ** i) % 6 for i in range(self.k)]
        pos, st, seen = (0 if d == 1 else self.k - 1), q, set()
        while 0 <= pos < self.k:
            snap = (pos, st, tuple(cells))
            if snap in seen: self.memo[key] = ('loop',); return ('loop',)
            seen.add(snap)
            tr = self.t[6 * st + cells[pos]]
            if tr is None: self.memo[key] = ('halt',); return ('halt',)
            cells[pos], mv, st = tr; pos += mv
        r = ('ok', sum(c * 6 ** i for i, c in enumerate(cells)), 1 if pos >= self.k else 0, st)
        self.memo[key] = r; return r

class Conf:
    """sides[0] = left, sides[1] = right; each a list with the block next to the head LAST."""
    def __init__(s, q, d, sides, closed): s.q, s.d, s.side, s.closed = q, d, sides, closed

def push(c, x, sym, e):
    st = c.side[x]
    if st and st[-1][0] == sym: st[-1] = (sym, add(st[-1][1], e))
    elif st or sym != 0 or not c.closed[x]: st.append((sym, e))

def macro(M, c):
    """one block step (with self-loop acceleration). Returns 'ok', 'halt' or 'forever'."""
    x = c.d; st = c.side[x]
    need(st or c.closed[x], 'read below an open side')
    sym = st[-1][0] if st else 0
    r = M(c.q, c.d, sym)
    if r[0] == 'halt': return 'halt'
    if r[0] == 'loop': return 'forever'
    _, w, nd, nq = r
    count = K(1)
    if nq == c.q and nd == c.d:
        if not st: return 'forever'
        count = st.pop()[1]                                  # whole run is swept
    else:
        if st:
            rest = shift(st[-1][1], -1)
            if any(rest):
                need(positive(rest), 'exponent not uniformly positive'); st[-1] = (sym, rest)
            else: st.pop()
        c.q, c.d = nq, nd
    push(c, 1 - nd, w, count)
    return 'ok'

def use(rule, c):
    """apply a proven rule as often as it uniformly can. Returns 'ok' or 'forever'."""
    need(c.q == rule['q'] and c.d == rule['d'], 'rule state')
    spots, limits = [], []
    for x, name in ((0, 'L'), (1, 'R')):
        pat, st = rule[name], c.side[x]
        need(len(st) >= len(pat), 'rule longer than tape')
        if rule['closed'][x]: need(c.closed[x] and len(st) == len(pat), 'rule needs blank below')
        for j, (sym, var, mn, dl) in enumerate(pat):
            idx = len(st) - 1 - j
            s, e = st[idx]
            need(s == sym, 'symbol mismatch')
            if var: need(nonneg(shift(e, -mn)), 'below rule minimum')
            else: need(e == K(mn), 'fixed exponent mismatch')
            if dl:
                need(var, 'delta on a fixed block')
                spots.append((x, idx, mn, dl))
                if dl < 0:
                    g = -dl; over = shift(e, -mn)
                    need(all(v % g == 0 for v in over[1:]), 'divisibility')
                    limits.append(tuple([over[0] // g + 1] + [v // g for v in over[1:]]))
    if not any(dl < 0 for name in 'LR' for (_, _, _, dl) in rule[name]): return 'forever'
    count = tuple(min(col) for col in zip(*limits))
    need(count in limits, 'no uniform repeat count'); need(positive(count), 'zero repeats')
    for x, idx, mn, dl in spots:
        s, e = c.side[x][idx]
        if dl < 0:      # legality of the LAST application: e + (count-1)*dl >= min
            need(nonneg(shift(add(e, scale(shift(count, -1), dl)), -mn)), 'rule over-applied')
        e2 = add(e, scale(count, dl)); need(positive(e2), 'non-positive exponent')
        c.side[x][idx] = (s, e2)
    return 'ok'

def run(M, c, ops, rules, limit):
    """replay a trace; limit = only rules with index < limit may be used. Returns (verdict, n_ops)."""
    done = 0
    for i, o in enumerate(ops):
        if o < 0:
            for _ in range(-o):
                need(macro(M, c) == 'ok', 'trace step halts or diverges'); done += 1
        else:
            need(0 <= o < limit, 'rule used before it is proven')
            if use(rules[o], c) == 'forever':
                need(i == len(ops) - 1, 'ops after an infinite rule'); return 'forever', done + 1
            done += 1
    return 'ok', done

def check_rule(M, rules, i):
    r = rules[i]; nv = 0; sides = [[], []]; goal = [[], []]
    for x, name in ((0, 'L'), (1, 'R')):
        for sym, var, mn, dl in reversed(r[name]):
            need(mn >= 1 and (var or dl == 0), 'bad block')
            e = K(mn)
            if var:
                nv += 1; need(nv < W, 'too many variables')
                e = e[:nv] + (1,) + e[nv+1:]
            sides[x].append((sym, e)); goal[x].append((sym, shift(e, dl)))
            need(positive(shift(e, dl)), 'goal exponent not positive')
    cl = [bool(r['closed'][0]), bool(r['closed'][1])]
    c = Conf(r['q'], r['d'], sides, [cl[0], cl[1]])
    verdict, n = run(M, c, r['ops'], rules, i)
    need(verdict == 'ok' and n >= 1, 'empty or divergent rule proof')
    need(c.q == r['q'] and c.d == r['d'] and c.side == goal, 'rule proof does not reach its target')

def start(cert):
    """blank tape, or (offset runs) the configuration after `pre` single steps, cut into blocks with a
    block boundary at the head."""
    pre, k = cert.get('pre', 0), cert['k']
    if not pre: return Conf(0, 1, [[], []], [True, True])
    need(0 < pre <= 100000, 'prefix length')
    T = Block(cert['code'], 1).t; tape = {}; p = q = 0; mv = 1
    for _ in range(pre):
        tr = T[6 * q + tape.get(p, 0)]; need(tr is not None, 'halt in prefix')
        tape[p], mv, q = tr; p += mv
    edge = p if mv == 1 else p + 1
    c = Conf(q, 1 if mv == 1 else 0, [[], []], [True, True])
    n = (max(map(abs, tape), default=0) + abs(edge)) // k + 2
    for x in (0, 1):
        for b in range(n - 1, -1, -1):
            a = edge + b * k if x else edge - (b + 1) * k
            v = sum(tape.get(a + j, 0) * 6 ** j for j in range(k))
            st = c.side[x]
            if not st and v == 0: continue
            if st and st[-1][0] == v: st[-1] = (v, shift(st[-1][1], 1))
            else: st.append((v, K(1)))
    return c

def verify(cert):
    M = Block(cert['code'], cert['k']); rules = cert['rules']
    for i in range(len(rules)): check_rule(M, rules, i)
    c = start(cert)
    verdict, _ = run(M, c, cert['top'], rules, len(rules))
    status, why = cert['status'], cert['reason']
    if verdict == 'forever': need(status == 'N'); return
    if status == 'H':
        need(macro(M, c) == 'halt', 'no halt'); return
    need(status == 'N')
    if why == 'runaway':
        need(macro(M, c) == 'forever', 'not a runaway'); return
    need(why in ('closure', 'cycle'), 'unknown reason')
    cl = cert['closure']
    flat = [(x, j) for x in (0, 1) for j in range(len(c.side[x]))]
    need(len(cl['var']) == len(flat) == len(cl['g']), 'closure size')
    need(len(cl['base']) == len(flat), 'closure size')
    base, var, member = {}, {}, []
    s = Conf(c.q, c.d, [list(c.side[0]), list(c.side[1])], [True, True])
    for p, bv, vv, g in zip(flat, cl['base'], cl['var'], cl['g']):
        sym, have = c.side[p[0]][p[1]]
        need(isinstance(bv, int) and bv >= 1, 'bad base'); base[p] = K(bv)
        if vv >= 0:
            need(0 <= vv < W - 1 and g >= 1, 'bad variable')
            off = have[0] - bv
            need(off >= 0 and off % g == 0, 'reached configuration is not in the set')
            member.append((vv, off // g))
            s.side[p[0]][p[1]] = (sym, K(bv)[:vv+1] + (g,) + K(bv)[vv+2:]); var[p] = (vv, g)
        else:
            need(have == K(bv), 'reached configuration is not in the set (fixed block)')
            s.side[p[0]][p[1]] = (sym, K(bv))
    if cl['tied']:
        need(len({m for _, m in member}) <= 1, 'reached configuration is not in the tied set')
    else:
        need(len({v for v, _ in member}) == len(member), 'variables must be distinct')
    verdict, n = run(M, s, cl['ops'], rules, len(rules))
    if verdict == 'forever': return
    need(n >= 1, 'empty closure proof')
    need(s.q == c.q and s.d == c.d and [len(s.side[0]), len(s.side[1])] == [len(c.side[0]), len(c.side[1])], 'shape changed')
    images = []
    for p in flat:
        sym, e = s.side[p[0]][p[1]]; bsym, b = c.side[p[0]][p[1]][0], base[p]
        need(sym == bsym, 'symbol changed')
        if p not in var: need(e == b, 'fixed block changed'); continue
        g = var[p][1]; diff = shift(e, -b[0])
        need(nonneg(diff) and all(v % g == 0 for v in diff), 'image leaves the set')
        images.append(tuple(v // g for v in diff))
    if cl['tied']:
        need(len({vv for vv, g in var.values()}) <= 1, 'tied')
        need(len(set(images)) <= 1, 'tied parameter maps differently')

def one(line):
    cert = json.loads(line)
    try: verify(cert); return cert['id'], cert['code'], 'OK', ''
    except Bad as e: return cert['id'], cert['code'], 'FAIL', str(e)
    except Exception as e: return cert['id'], cert['code'], 'FAIL', repr(e)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('certs', nargs='+'); ap.add_argument('--jobs', type=int, default=1); ap.add_argument('--out')
    a = ap.parse_args()
    lines = [l for f in a.certs for l in (gzip.open(f, 'rt') if f.endswith('.gz') else open(f)) if l.endswith('}\n')]
    if a.jobs > 1:
        import multiprocessing as mp
        with mp.Pool(a.jobs) as p: res = p.map(one, lines, chunksize=20)
    else: res = [one(l) for l in lines]
    bad = [r for r in res if r[2] != 'OK']
    if a.out:
        with open(a.out, 'w') as f:
            for r in res: f.write('\t'.join(map(str, r)) + '\n')
    print(f'checked {len(res)} certificates: {len(res)-len(bad)} OK, {len(bad)} FAIL')
    for r in bad[:10]: print('  FAIL', r[0], r[3])
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main())

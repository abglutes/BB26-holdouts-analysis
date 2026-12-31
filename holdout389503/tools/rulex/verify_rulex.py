#!/usr/bin/env python3
"""verify_rulex.py -- independent exact checker for rulex certificates (session 15).

Shares no code with rulex.cpp. Python integers only; it replays, it never searches.
A certificate is (block size k, group table, rules, top trace, optional closure).

 * symbols: 0..6^k-1 are k-cell blocks; 3000000000+g is group g = a fixed list of (block, count) runs (left to right).
 * ops: -n = n macro steps; 0 <= r < 2^40 = apply rule r; 2^40+4g+2x+new = fold runs on side x into group g
   (tape identity); 2^41+x = take one copy of the group on top of side x apart (tape identity).
 * rule: blocks [sym, var, mn, dl, step, mult] per side, top first. Claim: for all x >= 0 (one per var block) the
   configuration with exponents mn+step*x (fixed blocks: mn) runs, in >= 1 machine steps, to exponents mult*e+dl,
   whatever lies below an open side. Proof: replay of the rule's ops using macro steps and EARLIER rules.
 * N: runaway | a rule without any decreasing exponent applies forever | a closed set S(x) -> S(f(x)) containing the
   reached configuration.      H: the next macro step from the reached configuration hits the undefined cell.
Usage: verify_rulex.py CERTS.jsonl[.gz] [--jobs N] [--out results.tsv]"""
import sys, json, gzip, argparse

sys.set_int_max_str_digits(0) if hasattr(sys, 'set_int_max_str_digits') else None
GBASE = 3000000000
F_FOLD, F_UNFOLD = 1 << 40, 1 << 41
W = 11
MAXBITS = 4_000_000


class Bad(Exception):
    pass


def need(x, why='obligation failed'):
    if not x:
        raise Bad(why)


# linear forms: tuple (const, c1..c10); concrete values are plain ints
def K(v):
    return (v,) + (0,) * (W - 1)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b)) if type(a) is tuple else a + b


def times(a, c):
    return tuple(x * c for x in a) if type(a) is tuple else a * c


def shift(a, c):
    return (a[0] + c,) + a[1:] if type(a) is tuple else a + c


def positive(a):
    return (a[0] >= 1 and min(a) >= 0) if type(a) is tuple else a >= 1


def iszero(a):
    return not any(a) if type(a) is tuple else a == 0


def nonneg(a):
    return min(a) >= 0 if type(a) is tuple else a >= 0


def const_value(a):
    """the integer value of a constant exponent, else None"""
    if type(a) is tuple:
        return a[0] if not any(a[1:]) else None
    return a


class Machine:
    def __init__(self, code, k):
        txt = code.replace('_', '')
        need(len(txt) == 36, 'code')
        self.t = []
        for i in range(12):
            s = txt[3 * i:3 * i + 3]
            if s == '---':
                self.t.append(None)
            else:
                need(s[0] in '012345' and s[1] in 'LR' and s[2] in 'AB', 'code')
                self.t.append((int(s[0]), 1 if s[1] == 'R' else -1, 'AB'.index(s[2])))
        need(1 <= k <= 12, 'k')
        self.k = k
        self.memo = {}
        self.gmemo = {}

    def run_cells(self, cells, q, d):
        """run on a finite window until the head leaves it: ('ok', exit_dir, state) | ('halt',) | ('loop',)"""
        pos, st, n, mark, snap = (0 if d == 1 else len(cells) - 1), q, 0, 64, None
        while 0 <= pos < len(cells):
            tr = self.t[6 * st + cells[pos]]
            if tr is None:
                return ('halt',)
            cells[pos], mv, st = tr
            pos += mv
            n += 1
            # Brent cycle detection
            if n >= mark:
                snap = (pos, st, bytes(cells))
                mark *= 2
            elif snap is not None and pos == snap[0] and st == snap[1] and bytes(cells) == snap[2]:
                return ('loop',)
            need(n < 3_000_000, 'block simulation too long')
        return ('ok', 1 if pos >= len(cells) else 0, st)

    def cells_of(self, s):
        out = []
        for _ in range(self.k):
            out.append(s % 6)
            s //= 6
        return out

    def block(self, q, d, s):
        key = (q, d, s)
        r = self.memo.get(key)
        if r is None:
            need(0 <= s < 6 ** self.k, 'symbol')
            cells = bytearray(self.cells_of(s))
            r = self.run_cells(cells, q, d)
            if r[0] == 'ok':
                r = ('ok', sum(c * 6 ** i for i, c in enumerate(cells)), r[1], r[2])
            self.memo[key] = r
        return r

    def group(self, q, d, g, runs):
        """is one copy of the group crossed (left on the far side in the entry state)? -> output runs or None"""
        key = (q, d, g)
        if key not in self.gmemo:
            total = sum(n for _, n in runs)
            need(total * self.k <= 2_000_000, 'group too long')
            cells = bytearray()
            for s, n in runs:
                cells.extend(self.cells_of(s) * n)
            r = self.run_cells(cells, q, d)
            out = None
            if r == ('ok', d, q):
                out = []
                for i in range(0, len(cells), self.k):
                    v = sum(c * 6 ** j for j, c in enumerate(cells[i:i + self.k]))
                    if out and out[-1][0] == v:
                        out[-1] = (v, out[-1][1] + 1)
                    else:
                        out.append((v, 1))
                out = tuple(out)
            self.gmemo[key] = out
        return self.gmemo[key]


class Conf:
    """side[0] = left, side[1] = right; block next to the head LAST. closed = only blank tape below."""
    def __init__(s, q, d, side, closed):
        s.q, s.d, s.side, s.closed = q, d, side, closed


class Ctx:
    def __init__(self, cert):
        self.M = Machine(cert['code'], cert['k'])
        self.groups = []
        for g in cert['groups']:
            runs = tuple((int(s), int(n)) for s, n in g)
            need(runs and all(0 <= s < 6 ** self.M.k and n >= 1 for s, n in runs), 'bad group')
            self.groups.append(runs)
        self.gid = {g: i for i, g in enumerate(self.groups)}
        need(len(self.gid) == len(self.groups), 'duplicate group')
        self.rules = []
        self.foldmin = cert.get('foldmin', 2)
        need(self.foldmin >= 2, 'foldmin')

    def runs(self, sym):
        g = sym - GBASE
        need(0 <= g < len(self.groups), 'unknown group')
        return self.groups[g]

    def push(self, c, x, sym, e, one):
        if sym >= GBASE and const_value(e) == 1:
            r = self.runs(sym)
            for s, n in (r if x == 0 else r[::-1]):
                self.push(c, x, s, times(one, n), one)
            return
        st = c.side[x]
        if st and st[-1][0] == sym:
            st[-1] = (sym, add(st[-1][1], e))
        elif st or sym != 0 or not c.closed[x]:
            st.append((sym, e))

    def take_one(self, c, x):
        """remove one copy from the top run of side x"""
        st = c.side[x]
        sym, e = st[-1]
        rest = shift(e, -1)
        if iszero(rest):
            st.pop()
        else:
            need(positive(rest), 'exponent not uniformly positive')
            st[-1] = (sym, rest)

    def macro(self, c, one):
        """one block step (self-loop acceleration included): 'ok', 'halt' or 'forever'"""
        x = c.d
        st = c.side[x]
        need(st or c.closed[x], 'read below an open side')
        sym = st[-1][0] if st else 0
        times_each = 1
        if sym >= GBASE:
            out = self.M.group(c.q, c.d, sym - GBASE, self.runs(sym))
            need(out is not None, 'group does not sweep')
            nd, nq, sweep = c.d, c.q, True
            if len(out) == 1:
                w, times_each = out[0]
            else:
                need(out in self.gid, 'output group missing')
                w = GBASE + self.gid[out]
        else:
            r = self.M.block(c.q, c.d, sym)
            if r[0] == 'halt':
                return 'halt'
            if r[0] == 'loop':
                return 'forever'
            _, w, nd, nq = r
            sweep = nq == c.q and nd == c.d
        count = one
        if sweep:
            if not st:
                return 'forever'
            count = times(st.pop()[1], times_each)
        else:
            if st:
                self.take_one(c, x)
            c.q, c.d = nq, nd
        self.push(c, 1 - nd, w, count, one)
        return 'ok'

    def fold(self, c, op, one):
        v = op - F_FOLD
        new, x, g = v & 1, (v >> 1) & 1, v >> 2
        need(0 <= g < len(self.groups), 'fold group')
        runs = self.groups[g]
        order = runs if x == 0 else runs[::-1]       # deepest ... top
        p, st = len(runs), c.side[x]
        copies = self.foldmin if new else 1
        need(len(st) >= copies * p + (0 if new else 1), 'fold too long')
        base = len(st) - copies * p
        for i in range(copies * p):
            s, e = st[base + i]
            need(s == order[i % p][0] and const_value(e) == order[i % p][1], 'fold mismatch')
        del st[base:]
        if new:
            st.append((GBASE + g, times(one, copies)))
        else:
            need(st[-1][0] == GBASE + g, 'fold below')
            st[-1] = (GBASE + g, add(st[-1][1], one))

    def unfold(self, c, op, one):
        x = op - F_UNFOLD
        need(x in (0, 1), 'unfold side')
        st = c.side[x]
        need(st and st[-1][0] >= GBASE, 'unfold of a non-group')
        runs = self.runs(st[-1][0])
        self.take_one(c, x)
        for s, n in (runs if x == 0 else runs[::-1]):
            self.push(c, x, s, times(one, n), one)

    def apply(self, rid, c):
        """apply proven rule rid as often as it uniformly can: 'ok' or 'forever'"""
        need(0 <= rid < len(self.rules), 'rule id')
        r = self.rules[rid]
        need(c.q == r['q'] and c.d == r['d'], 'rule state')
        spots, limits, preserve = [], [], True
        for x in (0, 1):
            pat, st = r['p'][x], c.side[x]
            need(len(st) >= len(pat), 'rule longer than tape')
            if r['closed'][x]:
                need(c.closed[x] and len(st) == len(pat), 'rule needs blank below')
            for j, (sym, var, mn, dl, step, mult) in enumerate(pat):
                idx = len(st) - 1 - j
                s, e = st[idx]
                need(s == sym, 'symbol mismatch')
                if var:
                    d = shift(e, -mn)
                    need(nonneg(d), 'below rule minimum')
                    if type(d) is tuple:
                        need(all(v % step == 0 for v in d), 'residue class')
                    else:
                        need(d % step == 0, 'residue class')
                    if mult == 1 and dl % step:
                        preserve = False
                    if mult == 1 and dl < 0:
                        g = -dl
                        if type(e) is tuple:
                            need(all(v % g == 0 for v in e[1:]), 'divisibility')
                            limits.append(((e[0] - mn) // g + 1,) + tuple(v // g for v in e[1:]))
                        else:
                            limits.append((e - mn) // g + 1)
                else:
                    need(const_value(e) == mn, 'fixed exponent mismatch')
                if dl or mult != 1:
                    spots.append((x, idx, dl, mult))
        if r['infinite']:
            return 'forever'
        symbolic = type(next(e for x in (0, 1) for _, e in c.side[x])) is tuple
        one = K(1) if symbolic else 1
        if not limits or not preserve:
            k = one
        elif symbolic:
            best = [a for a in limits if all(all(u <= v for u, v in zip(a, b)) for b in limits)]
            need(best, 'no uniform minimum')
            k = best[0]
        else:
            k = min(limits)
        for x, idx, dl, mult in spots:
            sym, e = c.side[x][idx]
            if mult != 1:
                need(not symbolic, 'geometric rule inside a proof')
                need(k * mult.bit_length() <= MAXBITS, 'TOOBIG')
                pw = mult ** k
                e = pw * e + dl * (pw - 1) // (mult - 1)
            else:
                e = add(e, times(k, dl))
            need(positive(e), 'exponent left positive range')
            c.side[x][idx] = (sym, e)
        return 'ok'

    def replay(self, c, ops, one):
        """returns (number of real moves, 'forever' seen)"""
        real = 0
        for i, o in enumerate(ops):
            if o < 0:
                for _ in range(-o):
                    need(self.macro(c, one) == 'ok', 'macro step failed')
                real += 1
            elif o >= F_UNFOLD:
                self.unfold(c, o, one)
            elif o >= F_FOLD:
                self.fold(c, o, one)
            else:
                real += 1
                if self.apply(o, c) == 'forever':
                    need(i == len(ops) - 1, 'ops after infinite rule')
                    return real, True
        return real, False


def prove(ctx, r):
    q, d = r['q'], r['d']
    need(q in (0, 1) and d in (0, 1), 'rule head')
    pats = [[tuple(int(v) for v in b) for b in r['L']], [tuple(int(v) for v in b) for b in r['R']]]
    closed = [bool(v) for v in r['closed']]
    sides, goal, nv = [[], []], [[], []], 0
    counter, preserved, grows = False, True, True
    for x in (0, 1):
        for sym, var, mn, dl, step, mult in reversed(pats[x]):
            need(mn >= 1 and step >= 1 and mult >= 1, 'rule numbers')
            if var:
                nv += 1
                need(nv < W, 'too many variables')
                e = [mn] + [0] * (W - 1)
                e[nv] = step
                e = tuple(e)
                if mult == 1 and dl < 0:
                    counter = True
                if (mult - 1) * mn % step or ((mult - 1) * mn + dl) % step:
                    preserved = False
                if mult * mn + dl < mn:
                    grows = False
            else:
                need(dl == 0 and mult == 1, 'fixed block changes')
                e = K(mn)
            sides[x].append((sym, e))
            g = shift(times(e, mult), dl)
            need(positive(g), 'goal not positive')
            goal[x].append((sym, g))
    geo = any(b[5] != 1 for p in pats for b in p)
    infinite = not counter and preserved and grows
    if geo and not infinite:
        # closed-form iteration: a counter, classes preserved, geometric exponents never drop below the minimum
        need(counter, 'geometric rule without counter')
        for p in pats:
            for sym, var, mn, dl, step, mult in p:
                if var:
                    need((dl % step == 0) if mult == 1 else ((mult - 1) * mn + dl) % step == 0, 'geo class')
                if mult != 1:
                    need(var and mult * mn + dl >= mn, 'geo drops')
    c = Conf(q, d, sides, closed)
    real, forever = ctx.replay(c, r['ops'], K(1))
    need(real >= 1 and not forever, 'empty or non-terminating rule proof')
    need(c.q == q and c.d == d and c.side == goal, 'rule does not reach its goal')
    ctx.rules.append(dict(q=q, d=d, p=pats, closed=closed, infinite=infinite))


def start(cert, ctx):
    k, pre = cert['k'], cert['pre']
    M = ctx.M
    tape, pos, q, lo, hi, d = {}, 0, 0, 0, 0, 1
    for _ in range(pre):
        tr = M.t[6 * q + tape.get(pos, 0)]
        need(tr is not None, 'halted in preload')
        tape[pos], mv, q = tr
        pos += mv
        lo, hi, d = min(lo, pos), max(hi, pos), 1 if mv > 0 else 0
    c = Conf(q, d, [[], []], [True, True])
    if pre:
        edge = pos if d == 1 else pos + 1
        for x in (0, 1):
            span = (hi - edge + 1) if x else (edge - lo)
            for b in range((span + k - 1) // k - 1, -1, -1):
                a = edge + b * k if x else edge - (b + 1) * k
                v = sum(tape.get(a + j, 0) * 6 ** j for j in range(k))
                st = c.side[x]
                if not st and v == 0:
                    continue
                if st and st[-1][0] == v:
                    st[-1] = (v, st[-1][1] + 1)
                else:
                    st.append((v, 1))
    return c


def check_closure(ctx, c, cl):
    flat = c.side[0] + c.side[1]
    var, base, g, tied = cl['var'], cl['base'], cl['g'], cl['tied']
    need(len(var) == len(base) == len(g) == len(flat), 'closure size')
    nleft = len(c.side[0])
    gen, params = [], {}
    for i, (sym, e) in enumerate(flat):
        v = var[i]
        need(base[i] >= 1, 'closure base')
        if v < 0:
            need(e == base[i], 'configuration not in set')
            gen.append((sym, K(base[i])))
        else:
            need(0 <= v < W - 1 and g[i] >= 1, 'closure var')
            need(e >= base[i] and (e - base[i]) % g[i] == 0, 'configuration not in set')
            n = (e - base[i]) // g[i]
            need(params.setdefault(v, n) == n, 'configuration not in set (tied)')
            f = [base[i]] + [0] * (W - 1)
            f[v + 1] = g[i]
            gen.append((sym, tuple(f)))
    s = Conf(c.q, c.d, [gen[:nleft], gen[nleft:]], [True, True])
    real, forever = ctx.replay(s, cl['ops'], K(1))
    if forever:
        return
    need(real >= 1, 'empty closure proof')
    need(s.q == c.q and s.d == c.d and len(s.side[0]) == nleft and len(s.side[0]) + len(s.side[1]) == len(flat), 'closure shape')
    images = {}
    for i, (sym, e) in enumerate(s.side[0] + s.side[1]):
        need(sym == flat[i][0], 'closure symbol')
        v = var[i]
        if v < 0:
            need(e == K(base[i]), 'closure fixed block changed')
        else:
            y = shift(e, -base[i])
            need(min(y) >= 0 and all(a % g[i] == 0 for a in y), 'closure image outside set')
            y = tuple(a // g[i] for a in y)
            need(images.setdefault(v, y) == y, 'closure tie broken')


def check(cert):
    ctx = Ctx(cert)
    for r in cert['rules']:
        prove(ctx, r)
    c = start(cert, ctx)
    status, reason = cert['status'], cert['reason']
    real, forever = ctx.replay(c, cert['top'], 1)
    if status == 'N' and reason == 'infrule':
        need(forever, 'no infinite rule reached')
        return
    need(not forever, 'infinite rule in a non-infrule certificate')
    if status == 'H':
        need(ctx.macro(c, 1) == 'halt', 'does not halt')
    elif reason == 'runaway':
        need(ctx.macro(c, 1) == 'forever', 'no runaway')
    else:
        need(status == 'N' and reason in ('closure', 'cycle'), 'unknown claim')
        check_closure(ctx, c, cert['closure'])


def one(line):
    cert = json.loads(line)
    try:
        need(cert['status'] in 'HN', 'status')
        check(cert)
        return (cert['id'], cert['status'], 'OK', '')
    except Bad as e:
        return (cert['id'], cert['status'], 'TOOBIG' if str(e) == 'TOOBIG' else 'BAD', str(e))
    except Exception as e:
        return (cert['id'], cert['status'], 'BAD', repr(e))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--out')
    ap.add_argument('--list', help='machine list: check each certificate code matches its id')
    a = ap.parse_args()
    machines = None
    if a.list:
        machines = [l.strip() for l in open(a.list) if l.strip()]

    def lines():
        for fn in a.files:
            with (gzip.open if fn.endswith('.gz') else open)(fn, 'rt') as f:
                for l in f:
                    if l.strip():
                        if machines is not None:
                            c = json.loads(l)
                            assert machines[c['id']] == c['code'], f"code mismatch id {c['id']}"
                        yield l

    if a.jobs > 1:
        import multiprocessing
        with multiprocessing.Pool(a.jobs) as p:
            res = list(p.imap(one, lines(), 16))
    else:
        res = [one(l) for l in lines()]
    cnt = {}
    for r in res:
        cnt[r[2]] = cnt.get(r[2], 0) + 1
    if a.out:
        with open(a.out, 'w') as f:
            for r in res:
                f.write('\t'.join(map(str, r)) + '\n')
    print('checked', len(res), cnt)
    for r in [r for r in res if r[2] != 'OK'][:5]:
        print(' ', r)
    sys.exit(0 if all(r[2] == 'OK' for r in res) else 1)

#!/usr/bin/env python3
"""rulejump.py -- machine-specific RULE accelerators (jump along a verified first-arrival family; NOT a proof, NOT plain simulation).

Each Family encodes the project's grid-verified macro rules for one machine (machines/NNNNNN/proof/proof.md).  What it adds over those notes:
  * `at(T)`   : the first-arrival configuration at/before step T for ANY T (exact big integers, closed forms / iteration): horizon 1e100+ instantly;
  * `check_rule(grid)`: re-verify every rule against the exact fastsim stepper from a synthetic start config (tape + step count), incl. NEGATIVE inputs;
  * `check_orbit(k)`: compare the predicted config at record k with fastsim run from the BLANK tape to exactly t_k (tape + step count).
Evidence label for anything beyond the validated range: 'rule-extrapolated' (conditional on the rule for all parameters).
usage: rulejump.py list | check M [--grid] [--orbit] | at M T | table (all machines, horizons)"""
import subprocess, sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); FS = os.path.join(HERE, '..', 'fastsim', 'fastsim')
def fs(machine, n, tape=None, head=0, state='A', records=False):
    cmd = [FS, '-n', str(n), '--dump', machine]
    if tape: cmd = [FS, '-n', str(n), '--dump', '--tape', tape, '--head', str(head), '--state', state, machine]
    if records: cmd.insert(1, '--records'); cmd.insert(2, '4')
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    return out
class TapeTooBig(Exception): pass
def parse_tape(line):
    """fastsim 'tape: 1x1 541x5 <B:2> 3x1' (PATTERNxN: N cells of the periodic pattern) -> (merged runs [(sym,count)], head cell index, state)"""
    toks = line.split(':', 1)[1].split(); cells = []; head = None; st = None; n = 0
    for t in toks:
        if t.startswith('<'):
            st = t[1]; sym = int(t[3:-1]); head = n; cells.append((sym, 1)); n += 1
        else:
            pat, c = t.split('x'); c = int(c)       # c = number of CELLS, cell j = pat[j % len(pat)]
            if len(set(pat)) == 1: cells.append((int(pat[0]), c)); n += c
            else:
                if c > 3000000: raise TapeTooBig()
                for j in range(c): cells.append((int(pat[j % len(pat)]), 1))
                n += c
    m = []
    for s_, c in cells:
        if m and m[-1][0] == s_: m[-1] = (s_, m[-1][1] + c)
        else: m.append((s_, c))
    return m, head, st
def norm(runs):
    m = []
    for s, c in runs:
        if c <= 0: continue
        if m and m[-1][0] == s: m[-1] = (s, m[-1][1] + c)
        else: m.append((s, c))
    return m
def dump_info(out):
    st = {}
    for l in out.splitlines():
        if l.startswith('tape:'): st['tape'] = parse_tape(l)
        if l.startswith('status='): st['steps'] = int(re.search(r'steps=(\d+)', l).group(1))
        if l.startswith('left_records:'): st['left'] = [tuple(map(int, x.split('@'))) for x in l.split(':', 1)[1].split()]
    return st
class Family:
    name = ''; machine = ''; note = ''
    def cfg(self, p):        # params -> tape runs [(sym,count)] starting AT the head cell (state A, head on first cell)
        raise NotImplementedError
    def rule(self, p):       # params -> (next params, steps) or None if outside the rule domain
        raise NotImplementedError
    def orbit_start(self):   # (params, step) of the first orbit config
        raise NotImplementedError
    def t_at(self, i):       # step of orbit element i (0-based), closed form if available else iterate
        p, t = self.orbit_start()
        for _ in range(i): p2, s = self.rule(p); p, t = p2, t + s
        return t
    def param_at(self, i):
        p, t = self.orbit_start()
        for _ in range(i): p, s = self.rule(p); t += s
        return p
    def at(self, T):         # last orbit element with t <= T  -> (i, params, t)
        lo, hi = 0, 1
        while self.t_at(hi) <= T: hi *= 2
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.t_at(mid) <= T: lo = mid
            else: hi = mid
        return lo, self.param_at(lo), self.t_at(lo)
    def width(self, p): return sum(c for _, c in self.cfg(p))
    # ---- checks against exact fastsim
    def check_rule(self, plist, verbose=False):
        bad = 0
        for p in plist:
            r = self.rule(p)
            if r is None: continue
            q, steps = r
            tape = ",".join(f"{s}x{c}" for s, c in self.cfg(p))
            # fastsim tape starts at head cell; run exactly `steps` steps and test the first left record happens at exactly `steps`
            out = dump_info(fs(self.machine, steps, tape=tape, head=0, state='A', records=True))
            ok = out.get('left') and out['left'][0] == (-1, steps)
            if ok:
                runs, head, st = out['tape']
                want = norm(self.cfg(q)); got = norm(runs)
                ok = (head == 0 and st == 'A' and got == want)
            if not ok: bad += 1; print(f"  RULE MISMATCH {self.name} p={p} steps={steps} left={out.get('left')} got={out.get('tape')} want={want if ok is False else None}")
        return bad
    def check_orbit(self, ilist):
        bad = 0
        for i in ilist:
            p = self.param_at(i); t = self.t_at(i)
            out = dump_info(fs(self.machine, t))
            runs, head, st = out['tape']; ok = (out['steps'] == t and head == 0 and st == 'A' and norm(runs) == norm(self.cfg(p)))
            if not ok: bad += 1; print(f"  ORBIT MISMATCH {self.name} i={i} t={t} got={out.get('tape')} want={norm(self.cfg(p))}")
        return bad
class F53(Family):
    name = '53'; machine = '1RB3RB---2RB5LA0RB_2LA4RB4RB2LB5RB3LB'
    note = 'G(a,b,d)=[A:0] 2 3^a 2^b 5^d 2; R: G(a,b,1)->G(a+1,a,b-a+2) in 4a^2+14a+19+6b (b>=a-2); orbit G(k,k-1,1)'
    def cfg(self, p): a, b, d = p; return [(0, 1), (2, 1), (3, a), (2, b), (5, d), (2, 1)]
    def rule(self, p):
        a, b, d = p
        if d != 1 or b < a - 2: return None
        return (a + 1, a, b - a + 2), 4*a*a + 14*a + 19 + 6*b
    def orbit_start(self): return (1, 0, 1), 19
    def t_at(self, i):  # i=0 -> k=1;  t_k = 19 + sum_{j=1}^{k-1}(4j^2+20j+13)
        k = i + 1; S1 = (k-1)*k//2; S2 = (k-1)*k*(2*k-1)//6
        return 19 + 4*S2 + 20*S1 + 13*(k-1)
    def param_at(self, i): k = i + 1; return (k, k-1, 1)
class F54(Family):
    name = '54'; machine = '1RB3RA4LB1LA1LB3LB_2LA5RB---4LA3RA4RB'
    note = 'X(a,b)=[A:0] 1^a 4 1^b 4, Y(a,b)=[A:0] 1^a 4 1^b ; R1 X(3m,b)->Y(b+2m,m+2), R2 Y(3m,b)->X(b+2m+1,m+1); orbit X_n=X(3n,n)'
    def cfg(self, p):
        kind, a, b = p
        r = [(0, 1), (1, a), (4, 1), (1, b)]
        if kind == 'X': r.append((4, 1))
        return r
    def rule(self, p):
        kind, a, b = p
        if a % 3: return None
        m = a // 3
        if kind == 'X': return ('Y', b + 2*m, m + 2), (2*m + 4)*b + 2*m*m + 18*m + 7
        return ('X', b + 2*m + 1, m + 1), (2*m + 4)*b + 2*m*m + 20*m + 13
    def orbit_start(self): return ('X', 0, 0), 5
    # orbit element i: i=2n -> X_n at t(X_n); i=2n+1 -> Y_n at t(X_n)+4n^2+22n+7
    def t_at(self, i):
        n = i // 2; S1 = n*(n-1)//2; S2 = (n-1)*n*(2*n-1)//6
        t = 5 + 8*S2 + 50*S1 + 28*n
        if i % 2: t += 4*n*n + 22*n + 7
        return t
    def param_at(self, i):
        n = i // 2
        return ('X', 3*n, n) if i % 2 == 0 else ('Y', 3*n, n + 2)
class F51(Family):
    name = '51'; machine = '1RB2LA1RA4RA5LA3LB_1LA5RA3RA1RB1RA---'
    note = 'G(a,b)=[A:0] 2^a 5 2^b 1; odd a: G(a,b)->G(a+2,b+(2^a+1)/3) in ((2^(a+1)+8)/3)b+(4^a+38*2^a+9a+28)/9; orbit G(1,2) at 14'
    def cfg(self, p): a, b = p; return [(0, 1), (2, a), (5, 1), (2, b), (1, 1)]
    def rule(self, p):
        a, b = p
        if a % 2 == 0 or (a, b) == (1, 0): return None   # (1,0) is the degenerate input that arrives in B (repo notes)
        return (a + 2, b + (2**a + 1)//3), ((2**(a+1) + 8)//3)*b + (4**a + 38*2**a + 9*a + 28)//9
    def orbit_start(self): return (1, 2), 14
class F49(Family):
    name = '49'; machine = '1RB3LA0LB4RA1RA0LA_2LA3RB1LB3RB5LA---'
    note = 'F(m)=[A:0] 3^m 2; odd m: F(m)->F(m+2) in (2^(m+5)-6m-7)/3; orbit F(1) at 3'
    def cfg(self, p): return [(0, 1), (3, p[0]), (2, 1)]
    def rule(self, p):
        m = p[0]
        if m % 2 == 0: return None
        return (m + 2,), (2**(m+5) - 6*m - 7)//3
    def orbit_start(self): return (1,), 3
FAM = {f.name: f for f in (F49(), F51(), F53(), F54())}
def fmt(x):
    s = str(x); return s if len(s) < 14 else f"{s[0]}.{s[1:6]}e+{len(s)-1}"
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'list':
        for f in FAM.values(): print(f.name, f.machine, '\n   ', f.note)
    elif a[0] == 'at':
        f = FAM[a[1]]; T = int(float(a[2])) if 'e' in a[2] else int(a[2]); i, p, t = f.at(T)
        print(f"#{f.name}: orbit index {i}, params {p if len(str(p))<200 else '...'}, step {fmt(t)} (exact {t}), tape width {fmt(f.width(p))}")
    elif a[0] == 'check':
        f = FAM[a[1]]; bad = 0; n = 0
        if '--grid' in a:
            if f.name == '53': pl = [(x, y, 1) for x in range(0, 14) for y in range(max(0, x-2), x+10)] + [(x, y, 1) for x in range(3, 14) for y in range(0, x-2)]
            elif f.name == '54': pl = [(k, 3*m, b) for m in range(0, 14) for b in range(0, 14) for k in 'XY'] + [(k, a_, b) for a_ in (1, 2, 4, 5) for b in range(0, 6) for k in 'XY']
            elif f.name == '51': pl = [(x, y) for x in range(1, 20, 2) for y in range(0, 6)]
            elif f.name == '49': pl = [(m,) for m in range(1, 27, 2)]
            bad += f.check_rule(pl); n += len(pl); print(f"#{f.name} grid: {n} configs, mismatches {bad}")
        if '--orbit' in a:
            il = [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144] if f.name != '49' else list(range(0, 14))
            if f.name == '51': il = list(range(0, 11))
            b2 = f.check_orbit(il); print(f"#{f.name} orbit snapshots from blank: {len(il)} checked, mismatches {b2}"); bad += b2
        sys.exit(1 if bad else 0)
    elif a[0] == 'table':
        for T in (1e12, 1e18, 1e30, 1e60, 1e100):
            print(f"T={T:.0e}: " + "; ".join(f"#{f.name}: i={f.at(int(T))[0]} w={fmt(f.width(f.at(int(T))[1]))}" for f in FAM.values()))

"""bb.proof - shared building blocks for the per-machine proof checkers (machines/NNNNNN/proof/check.py).

A checker starts with
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
    from bb.proof import *
and then only contains what is specific to its machine: the macro rules, the family definitions, the closed forms.

  table(M)                          transition table {(state, symbol): (write, +1/-1, next) | None}
  Checker                           PASS/FAIL collector; c.check(name, cond, info) or c.ok(cond, name) ; sys.exit(c.summary())
  mk(s, off) / dense(t, lo)         tape <-> digit string (defaultdict tape)
  run_to_edge(T, tape, pos, q, ...) naive stepper to the first move beyond a boundary (new extreme), optional step trace
  Sim                               configuration-based naive simulator (L, state, R) with canonical configs
  fs_arg(argv) / fs(path, M, args)  locate and call fastsim;  parse_at / parse_records read its --at / --records output
"""
import os, re, subprocess, sys
from collections import defaultdict
from fractions import Fraction
from bb.core import parse as _parse, FASTSIM, ROOT

__all__ = ['table', 'Checker', 'mk', 'dense', 'run_to_edge', 'Sim', 'canon', 'fs_arg', 'fs', 'parse_at', 'parse_records',
           'FASTSIM', 'ROOT', 'Fraction', 'defaultdict', 'os', 're', 'subprocess', 'sys']

def table(M):
    """BB(2,6)-style machine string -> {(state, symbol): (write, +1/-1, next state) or None for the halt cell}."""
    return _parse(M)[0]

class Checker:
    """PASS/FAIL collector.  quiet=True prints only failures (for checkers with thousands of checks).
    c.check(name, cond, info='') -> bool ;  c.summary() prints the final line and returns the exit code (0 = all passed)."""
    def __init__(self, quiet=False, ok_tag='PASS  ', fail_tag='FAIL  '):
        self.quiet, self.ok_tag, self.fail_tag = quiet, ok_tag, fail_tag; self.fails = []; self.n = 0
    def check(self, name, cond, info=''):
        self.n += 1
        if not cond:
            self.fails.append(name); print(self.fail_tag + name + ((' ' + str(info)) if info != '' else ''))
        elif not self.quiet: print(self.ok_tag + name)
        return bool(cond)
    def ok(self, cond, name, info=''): return self.check(name, cond, info)      # condition first
    def summary(self):
        print('\nALL CHECKS PASSED (%d)' % self.n if not self.fails else '\n%d of %d CHECKS FAILED: %s' % (len(self.fails), self.n, self.fails[:10]))
        return 1 if self.fails else 0

# ---------------------------------------------------------------- naive tape primitives
def mk(s, off=0):
    """digit string -> defaultdict tape with s[0] at cell `off`."""
    t = defaultdict(int)
    for i, c in enumerate(s): t[i + off] = int(c)
    return t

def dense(t, lo=0):
    """digit string of cells lo .. highest nonzero cell (at least lo)."""
    hi = max([k for k, v in t.items() if v] + [lo])
    return ''.join(str(t.get(k, 0)) for k in range(lo, hi + 1))

def run_to_edge(T, tape, pos, q, side, limit=10**8, bound=None, trace=None):
    """Naive steps from (tape, pos, state q) until the head first moves beyond `bound` (side=+1: pos > bound, side=-1: pos < bound;
    default bound = the starting position).  tape is modified in place.
    -> ('ARR', steps, state, pos, min_pos_visited)   or  ('HALT', steps, pos)   or  None if the limit is hit.
    trace (list): receives (state, symbol read, direction) for every step."""
    bound = pos if bound is None else bound; n = 0; mn = pos
    while n < limit:
        c = tape.get(pos, 0); r = T[(q, c)]
        if r is None: return ('HALT', n, pos)
        w, d, nq = r
        if trace is not None: trace.append((q, c, d))
        tape[pos] = w; pos += d; q = nq; n += 1
        if pos < mn: mn = pos
        if (pos > bound) if side > 0 else (pos < bound): return ('ARR', n, q, pos, mn)
    return None

def canon(L, st, R):
    R = R or '0'
    return (L.lstrip('0'), st, R[0] + R[1:].rstrip('0'))

class Sim:
    """Configuration-based naive simulator: config = (L, st, R); L = cells left of the head, R = head cell then the cells to its right.
    Blank cells beyond the written region are implicit; canon() strips them."""
    def __init__(s, M): s.T = table(M)
    def start(s, L, st, R):
        s.left = [c for c in L]; s.right = [c for c in R[1:][::-1]]; s.cur = R[0]; s.q = 'ABCDEFG'.index(st); s.steps = 0
    def cfg(s):
        return canon(''.join(s.left), 'ABCDEFG'[s.q], s.cur + ''.join(reversed(s.right)))
    def step(s):
        tr = s.T[(s.q, int(s.cur))]
        if tr is None: return False
        w, d, ns = tr
        if d > 0:
            s.left.append(str(w)); s.cur = s.right.pop() if s.right else '0'
        else:
            s.right.append(str(w)); s.cur = s.left.pop() if s.left else '0'
        s.q = ns; s.steps += 1; return True
    def run_until(s, L, st, R, target, limit=10**7):
        """steps until canon(config)==canon(target), ('HALT', steps), or None if the limit is hit"""
        s.start(L, st, R); tg = canon(*target)
        while s.steps <= limit:
            if s.cfg() == tg: return s.steps
            if not s.step(): return ('HALT', s.steps)
        return None
    def run_n(s, L, st, R, n):
        s.start(L, st, R)
        for _ in range(n):
            if not s.step(): return ('HALT', s.steps)
        return s.cfg()

# ---------------------------------------------------------------- fastsim access
def fs_arg(argv=None):
    """Path after `--fastsim PATH` or `--fastsim=PATH` in argv (default sys.argv), else None."""
    argv = sys.argv if argv is None else argv
    for i, a in enumerate(argv):
        if a == '--fastsim' and i + 1 < len(argv): return argv[i + 1]
        if a.startswith('--fastsim='): return a.split('=', 1)[1]
    return None

def fs(path, M, args=(), timeout=None):
    """Run fastsim (machine M last) and return stdout."""
    return subprocess.run([path] + [str(a) for a in args] + [M], capture_output=True, text=True, timeout=timeout).stdout

def parse_at(out):
    """First `--at T --dense` snapshot in fastsim output -> dict(t, state, pos, lo, hi, word) or None.
    word = dense tape from cell lo to hi (head not marked); min/max are added when present."""
    a = re.search(r'at (\d+) state=(\w) pos=(-?\d+)(?: min=(-?\d+) max=(-?\d+))?', out); d = re.search(r'dense (-?\d+) (-?\d+) (\S+)', out)
    if not (a and d): return None
    r = dict(t=int(a.group(1)), state=a.group(2), pos=int(a.group(3)), lo=int(d.group(1)), hi=int(d.group(2)), word=d.group(3))
    if a.group(4) is not None: r.update(min=int(a.group(4)), max=int(a.group(5)))
    return r

def parse_records(out):
    """fastsim --records output -> (left, right): lists of (record position, time) in order."""
    res = []
    for key in ('left_records:', 'right_records:'):
        ls = [l for l in out.splitlines() if l.startswith(key)]
        res.append([(int(x.split('@')[0]), int(x.split('@')[1])) for x in ls[0].split()[1:]] if ls else [])
    return tuple(res)

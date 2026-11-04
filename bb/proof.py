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
  Arrival / arrive(...)             ONE abstract config -> first arrival beyond a boundary (state, position, dense tape, steps)
  grid(M, family, params, ...)      the same over a PARAMETER GRID: family(*p) builds the config; returns {p: Arrival}; compare tape + steps with a rule
  macro_run(...) / Skeleton         naive run that JUMPS over sub-runs matching a lemma; reports jumps, explicit skeleton and total steps
  skeleton_report(c, name, series)  explicit-skeleton size vs parameter: 'constant' / 'linear' / 'GROWS x r' (a growing skeleton = a missing sub-lemma)
  Checker.section / residues        per-section summary lines (quiet mode), vacuous-section detection, both-parity coverage
  fit_sequence (bb/fit.py)          exact-rational fits of a sequence (affine v'=a*v+c, 2nd order, power+offset)
"""
import os, re, subprocess, sys
from collections import defaultdict
from fractions import Fraction
from bb.core import parse as _parse, FASTSIM, ROOT
from bb.fit import fit_sequence, affine_fit, growth_ratios
from dataclasses import dataclass, field

__all__ = ['table', 'Checker', 'mk', 'dense', 'run_to_edge', 'Sim', 'canon', 'fs_arg', 'fs', 'parse_at', 'parse_records',
           'Arrival', 'arrive', 'grid', 'macro_run', 'Skeleton', 'skeleton_report', 'fit_sequence', 'affine_fit', 'growth_ratios',
           'FASTSIM', 'ROOT', 'Fraction', 'defaultdict', 'os', 're', 'subprocess', 'sys']

def table(M):
    """BB(2,6)-style machine string -> {(state, symbol): (write, +1/-1, next state) or None for the halt cell}."""
    return _parse(M)[0]

class Checker:
    """PASS/FAIL collector.  quiet=True prints only failures plus ONE summary line per section (so a vacuous section is visible).
    c.check(name, cond, info='') -> bool ;  c.ok(cond, name) ;  c.section('2 negative checks') starts a section (otherwise the leading number of the
    check name, e.g. '2 pass c=1 ...', is the section).  c.residues(name, values, mod=2) asserts that the tested values cover EVERY residue class
    (both parities...): a one-sided test is how a wrong negative check was written for #36.  c.summary() returns the exit code (0 = all passed).
    A section with zero checks is reported as VACUOUS and fails the run."""
    def __init__(self, quiet=False, ok_tag='PASS  ', fail_tag='FAIL  '):
        self.quiet, self.ok_tag, self.fail_tag = quiet, ok_tag, fail_tag; self.fails = []; self.n = 0; self.sec = None; self.secs = {}; self.explicit = False
    def section(self, name):
        self.sec = name; self.explicit = True; self.secs.setdefault(name, [0, 0])
        if not self.quiet: print('--- ' + name)
    def check(self, name, cond, info=''):
        self.n += 1; key = self.sec if self.explicit else (name.split(' ', 1)[0] if name[:1].isdigit() else '-')
        c = self.secs.setdefault(key, [0, 0]); c[0] += 1
        if not cond:
            c[1] += 1; self.fails.append(name); print(self.fail_tag + name + ((' ' + str(info)) if info != '' else ''))
        elif not self.quiet: print(self.ok_tag + name)
        return bool(cond)
    def ok(self, cond, name, info=''): return self.check(name, cond, info)      # condition first
    def residues(self, name, values, mod=2):
        """pass only if values hit every residue class mod `mod` (call it next to a loop over parameters, with the SAME values)"""
        got = sorted({int(v) % mod for v in values}); return self.check('%s: residues mod %d covered %s' % (name, mod, got), len(got) == mod, 'missing %s' % sorted(set(range(mod)) - set(got)))
    def summary(self):
        vac = [k for k, (n, f) in self.secs.items() if n == 0]
        for k in vac: self.fails.append('VACUOUS section ' + k); print(self.fail_tag + 'VACUOUS section %s: no checks ran' % k)
        if self.quiet or vac:
            for k, (n, f) in self.secs.items(): print('  section %-12s %5d checks, %d failed' % (k, n, f))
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

# ---------------------------------------------------------------- grids of abstract configurations
@dataclass
class Arrival:
    """first arrival beyond the boundary.  kind 'ARR' | 'HALT' | 'LIMIT'.  tape = dense string from cell `lo` (the arrival cell) to the highest nonzero cell."""
    kind: str; steps: int = 0; state: str = ''; pos: int = 0; tape: str = ''; lo: int = 0; first_beyond: int = None; min_pos: int = 0

def arrive(M, tape, off, pos, state, side=-1, bound=None, limit=10**7, margin=0):
    """naive run of ONE configuration: tape digit string with tape[0] at cell `off`, head at `pos` in `state` (letter); runs until the head first goes beyond
    `bound` (default: the start position) on `side` (-1 = left, +1 = right).  `margin` extra cells are included in .tape beyond the arrival cell."""
    T = table(M) if isinstance(M, str) else M; t = mk(tape, off); q = 'ABCDEFG'.index(state); bound = pos if bound is None else bound; n = 0; mn = pos
    while n < limit:
        r = T[(q, t.get(pos, 0))]
        if r is None: return Arrival('HALT', n, 'ABCDEFG'[q], pos, dense(t, min(pos, off)), min(pos, off), None, mn)
        t[pos] = r[0]; pos += r[1]; q = r[2]; n += 1; mn = min(mn, pos)
        if (pos > bound) if side > 0 else (pos < bound):
            lo = pos - margin if side < 0 else min(off, pos); return Arrival('ARR', n, 'ABCDEFG'[q], pos, dense(t, lo), lo, None, mn)
    return Arrival('LIMIT', n, 'ABCDEFG'[q], pos, '', 0, None, mn)

def grid(M, family, params, side=-1, bound=None, limit=10**7, margin=0):
    """Run a FAMILY of abstract configurations from a grid of parameters with the naive stepper (never from the orbit: degenerate and off-orbit values hide rules).
    family(*p) -> (tape_string, off, pos, state_letter);  params = iterable of tuples (or scalars).  -> {p: Arrival}.
    Typical use:   R = grid(M, lambda n, v: ('0' + '5'*n + Wd(v), 0, 0, 'A'), [(n, v) for n in (2, 4) for v in range(1, 64, 2)], side=-1, bound=-2)
    then compare R[p].steps and R[p].tape with the claimed rule.  Include degenerate values (0, 1, empty) and BOTH parities."""
    T = table(M) if isinstance(M, str) else M; out = {}
    for p in params:
        p = p if isinstance(p, tuple) else (p,); tp, off, pos, st = family(*p)
        out[p] = arrive(T, tp, off, pos, st, side, bound, limit, margin)
    return out

@dataclass
class Skeleton:
    kind: str; steps: int = 0; explicit: int = 0; jumps: list = field(default_factory=list); state: str = ''; pos: int = 0; tape: dict = None
    def summary(self): return '%s steps=%d explicit=%d jumps=%d' % (self.kind, self.steps, self.explicit, len(self.jumps))

def macro_run(M, tape, off, pos, state, lemma, side=-1, bound=None, limit=10**7):
    """Naive run that JUMPS over sub-runs matching a lemma.  Before every step, lemma(t, pos, q, T) is called (t = tape dict, q = state index); it returns None
    (no match) or (cost, updates, new_pos, new_q, label): the sub-run is replaced by writing `updates` {cell: symbol}, moving the head to new_pos in state new_q and adding `cost`
    steps.  Returns Skeleton: total steps (explicit + jumped), `explicit` = steps actually simulated, `jumps` = [(label, pos, q, cost)].
    If the explicit skeleton is constant in the parameter and the jumps are exactly the sub-calls, P(m) = sum(cost of jumps) + explicit is an INDUCTION, not a fit."""
    T = table(M) if isinstance(M, str) else M; t = mk(tape, off); q = 'ABCDEFG'.index(state); bound = pos if bound is None else bound; steps = explicit = 0; jumps = []
    while steps < limit:
        j = lemma(t, pos, q, T)
        if j:
            cost, upd, pos, q, label = j; jumps.append((label, pos, q, cost)); steps += cost
            for k, v in upd.items(): t[k] = v
        else:
            r = T[(q, t.get(pos, 0))]
            if r is None: return Skeleton('HALT', steps, explicit, jumps, 'ABCDEFG'[q], pos, t)
            t[pos] = r[0]; pos += r[1]; q = r[2]; steps += 1; explicit += 1
        if (pos > bound) if side > 0 else (pos < bound): return Skeleton('ARR', steps, explicit, jumps, 'ABCDEFG'[q], pos, t)
    return Skeleton('LIMIT', steps, explicit, jumps, 'ABCDEFG'[q], pos, t)

def skeleton_report(c, name, series):
    """series = [(parameter, explicit skeleton steps)] in increasing parameter order.  Prints the verdict and (when it grows) the growth ratio; if c (a Checker) is given,
    records a check that the skeleton is bounded.  Returns 'constant' | 'bounded' | 'linear' | 'GROWS'.
    GROWS (ratio r > 1, per step of the parameter) is the signal that a sub-lemma is missing (#37 phase 1 grew like 2^(n/2): the leftover was the first phase)."""
    xs = [x for _, x in series]; rs = growth_ratios(xs) if all(xs) else []
    if len(set(xs)) == 1: v = 'constant'
    elif max(xs) <= 2 * min(xs) + 2 and len(set(xs[len(xs)//2:])) <= 2: v = 'bounded'
    else:
        d = [xs[i+1] - xs[i] for i in range(len(xs) - 1)]
        v = 'linear' if len(set(d[1:])) == 1 else 'GROWS'
    msg = 'skeleton %s: %s (explicit steps %s%s)' % (name, v, xs[:8], '' if v == 'constant' else '; last ratio %.3f -> missing sub-lemma?' % rs[-1] if rs and v == 'GROWS' else '')
    print(msg)
    if c is not None: c.check('skeleton %s is constant/bounded in the parameter' % name, v in ('constant', 'bounded'), msg)
    return v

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

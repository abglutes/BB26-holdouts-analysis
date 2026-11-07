#!/usr/bin/env python3
"""check.py -- machine #43  1RB5RB4LA4LB3RB0RB_2LB2LA3RA1LA3LB---   (halt cell B5)
Checks every claim of proof.md.   Usage: python3 check.py [--quick] [--fastsim PATH]
Family  F(a,E) = [A:0] 2 (4 1)^a E : head in A on a blank cell, then the digit cell c1=2 ... (cells numbered from the head: 0 = head cell).
Counter configuration  K(phi, N, a, E): head in A on cell 0, tape  c0 c1 4 b1 4 b2 ... 4 ba E  with (c0,c1)=Q[phi], b_k in {1 (bit 0), 2 (bit 1)} (b1 = LSB), E in {2,3,4,44}.
  Q = (0,2) (1,1) (5,2) (0,1) (1,2) (5,1): even phi = INCREMENT move, odd phi = IDLE move (2 steps).
  0 ground truth: orbit is F(0,2) at t=3; the left records are the family arrivals
  1 sweep lemmas: engine (idle/increment/overflow) == naive stepper on a wide off-orbit grid, all phases, all N, E in {2,3,4,44,...}
  2 overflow table and the HALT cell: B5 is read only by overflow at phase 4 with E in {2,4,44}
  3 closed forms of a whole counter run (sums of 4j+6 and 2) vs engine run-through and vs naive
  4 phase invariant: along the orbit every overflow happens at phase 0 (a even: 2^a = 1 mod 3; a odd, E=3: first at phase 2, second at phase 0)
  5 orbit: F(2m,2) -> F(2m,44) -> F(2m+1,3) -> F(2m+2,2); record times vs closed form and vs fastsim
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB5RB4LA4LB3RB0RB_2LB2LA3RA1LA3LB---'; TB = table(M)
CK = Checker(quiet=True, ok_tag='ok   ', fail_tag='FAIL '); check = CK.check
QUICK = '--quick' in sys.argv; FS = fs_arg()
Q = [(0, 2), (1, 1), (5, 2), (0, 1), (1, 2), (5, 1)]

def tape_of(phi, bits, E):
    """bits: tuple of 0/1 (LSB first)"""
    return '%d%d' % Q[phi] + ''.join('4' + ('2' if b else '1') for b in bits) + E

def naive(s, limit=10**7):
    """head in A on cell 0 of tape s; run to the next time the head is on cell 0 in state A ('A0'), or first moves left of cell 0 ('ARR'), or halts"""
    t = mk(s, 0); pos = 0; q = 0; n = 0
    while n < limit:
        r = TB[(q, t.get(pos, 0))]
        if r is None: return ('HALT', n, 'AB'[q], t.get(pos, 0))
        t[pos] = r[0]; pos += r[1]; q = r[2]; n += 1
        if pos < 0: return ('ARR', n, 'AB'[q], dense(t, pos))
        if pos == 0 and q == 0: return ('A0', n, dense(t, 0))
    return None

def engine(phi, bits, E):
    """the lemmas of proof.md.  -> ('A0', steps, tape) | ('ARR', steps, state, tape) | ('HALT', steps, 'B', 5)"""
    a = len(bits)
    if phi % 2 == 1: return ('A0', 2, tape_of((phi + 1) % 6, bits, E))                       # idle move (R1)
    j = 0
    while j < a and bits[j] == 1: j += 1
    if j < a:                                                                               # increment with carry j (R2)
        nb = (0,) * j + (1,) + tuple(bits[j + 1:]); return ('A0', 4 * j + 6, tape_of((phi + 1) % 6, nb, E))
    st = {0: 'A', 2: 'B', 4: None}[phi]                                                     # overflow (R3): bits all 1
    if E == '3': return ('A0', 4 * a + 4, tape_of((phi + 1) % 6, (0,) * a, '4'))
    new = {'2': (a, '44', 4 * a + 5, 4 * a + 4), '4': (a + 1, '2', 4 * a + 7, 4 * a + 6), '44': (a + 1, '3', 4 * a + 7, 4 * a + 6)}.get(E)
    if new is None: return None
    a2, E2, cost, hcost = new
    if st is None: return ('HALT', hcost, 'B', 5)
    return ('ARR', cost, st, '02' + '41' * a2 + E2)

def bitsof(N, a): return tuple((N >> k) & 1 for k in range(a))

# ---- 0 ground truth
t = defaultdict(int); pos = q = 0; bad = 0; at3 = None
for i in range(1, 2_000_001):
    r = TB[(q, t[pos])]
    if r is None: bad += 1; break
    t[pos] = r[0]; pos += r[1]; q = r[2]
    if i == 3: at3 = (pos, q, dense(t, pos))
check('0 naive 2e6 steps: no halt', bad == 0)
check('0 at t=3 the orbit is F(0,2): A on a blank cell at -1, then 2 2', at3 == (-1, 0, '022'), at3)

# ---- 1 sweep lemmas
AMAX = 5 if QUICK else 6
rows = []
for a in range(0, AMAX + 1):
    for E in ('2', '3', '4', '44'):
        for phi in range(6):
            for N in range(2 ** a):
                bits = bitsof(N, a); s = tape_of(phi, bits, E); r = naive(s); e = engine(phi, bits, E)
                ok = r is not None and e is not None and r[0] == e[0] and r[1] == e[1] and r[2:] == e[2:] if e is not None else False
                if not check('1 phi=%d a=%d N=%d E=%s: engine == naive (%s)' % (phi, a, N, E, e and e[:2]), ok, (s, r, e)): break
                rows.append((phi, a, N, E))
CK.residues('1 phi (lemma instances)', [x[0] for x in rows], 6)
CK.residues('1 a (lemma instances)', [x[1] for x in rows], 2)
# carries: every carry length j (including overflow j=a) occurs
check('1 every carry length 0..a occurs for a=%d' % AMAX, {min([k for k in range(AMAX) if not (N >> k) & 1] + [AMAX]) for (phi, a, N, E) in rows if a == AMAX and phi == 0 and E == '3'} == set(range(AMAX + 1)))
# larger a, sparse N (carry paths of every length), random bits
import random; rnd = random.Random(43)
for a in (8, 9, 12, 15):
    for phi in (0, 2, 4):
        for E in ('2', '3', '4', '44'):
            for N in [0, 2 ** a - 1] + [2 ** k - 1 for k in range(1, a)] + [rnd.randrange(2 ** a) for _ in range(4)]:
                bits = bitsof(N, a); s = tape_of(phi, bits, E); r = naive(s); e = engine(phi, bits, E)
                check('1 big phi=%d a=%d N=%d E=%s: engine == naive' % (phi, a, N, E), r is not None and e is not None and r[0] == e[0] and r[1] == e[1] and r[2:] == e[2:], (r, e))

# ---- 2 overflow table / halt cell
check('2 B5 is written only by A1 (A1=5RB); the 5 sits on the digit cell c0 only (checked in the table)', [(s, a) for (s, a), r in TB.items() if r and r[0] == 5] == [(0, 1)])
H = {}
for a in (1, 2, 3, 4):
    for E in ('2', '3', '4', '44'):
        for phi in (0, 2, 4):
            r = naive(tape_of(phi, (1,) * a, E)); H[(a, E, phi)] = r
for (a, E, phi), r in H.items():
    if E == '3': check('2 overflow a=%d E=3 phi=%d continues (A0), E becomes 4, bits cleared' % (a, phi), r[0] == 'A0' and r[2] == tape_of((phi + 1) % 6, (0,) * a, '4'), r)
    elif phi == 4: check('2 overflow a=%d E=%s phi=4 reads B5 (HALT)' % (a, E), r[0] == 'HALT' and r[2] == 'B' and r[3] == 5, r)
    else: check('2 overflow a=%d E=%s phi=%d arrives at the left in state %s' % (a, E, phi, 'A' if phi == 0 else 'B'), r[0] == 'ARR' and r[2] == ('A' if phi == 0 else 'B'), r)
CK.residues('2 overflow phases tested', [p // 2 for (_, _, p) in H], 3)
# audit: the symbol 5 is read (by B) exactly in the HALT instances; trace every lemma instance of section 1
reads_ok = reads_halt = 0; reads_bad = []
for (phi, a, N, E) in rows:
    if a > 4: continue
    t_ = mk(tape_of(phi, bitsof(N, a), E), 0); pos = 0; st = 0; seen = set(); halted = False
    while True:
        x = t_.get(pos, 0); w = TB[(st, x)]
        seen.add((st, x))
        if w is None: halted = True; break
        t_[pos] = w[0]; pos += w[1]; st = w[2]
        if pos < 0 or (pos == 0 and st == 0): break
    e = engine(phi, bitsof(N, a), E)
    if (halted != (e[0] == 'HALT')) or ((1, 5) in seen) != halted: reads_bad.append((phi, a, N, E))
    reads_halt += halted; reads_ok += not halted
check('2 audit: B reads 5 exactly in the HALT instances (%d halting, %d non-halting instances traced)' % (reads_halt, reads_ok), not reads_bad and reads_halt > 0 and reads_ok > 0, reads_bad[:5])
check('2 every HALT instance is overflow at phase 4 (N=2^a-1, E in {2,4,44})', all(engine(phi, bitsof(N, a), E)[0] != 'HALT' or (phi == 4 and N == 2 ** a - 1 and E in ('2', '4', '44')) for (phi, a, N, E) in rows))

# ---- 3 closed forms
def inc_cost(a): return sum(2 ** (a - 1 - j) * (4 * j + 6) for j in range(a))            # all non-overflow increments of one run 0..2^a-1
def run_total(a, E):
    """steps of the run from N=0 at phase 0 until first arrival, closed form (E=2,44: one run; E=3: two runs, a odd)"""
    base = inc_cost(a) + 2 * (2 ** a - 1)
    if E == '2': return base + 4 * a + 5
    if E == '44': return base + 4 * a + 7
    if E == '3': return (base + 4 * a + 4 + 2) + (base + 4 * a + 7)
check('3 sum_j 2^(a-1-j)(4j+6) = 10*2^a - 4a - 10 (a=0..300)', all(inc_cost(a) == 10 * 2 ** a - 4 * a - 10 for a in range(0, 300)))
AR = 9 if QUICK else 13
def engine_run(a, E, phi0=0):
    """compose the engine increment by increment from N=0; returns the first arrival ('ARR', total, state, tape) or HALT"""
    phi, bits, tot, E_ = phi0, (0,) * a, 0, E
    while True:
        r = engine(phi, bits, E_); tot += r[1]
        if r[0] != 'A0': return (r[0], tot) + tuple(r[2:])
        tp = r[2]; phi = Q.index((int(tp[0]), int(tp[1]))); bits = tuple(1 if c == '2' else 0 for c in tp[3:3 + 2 * a:2]); E_ = tp[2 + 2 * a:]
for a in range(0, AR + 1):
    for E in ('2', '44') if a % 2 == 0 else ('3',):
        r = engine_run(a, E); exp = run_total(a, E)
        check('3 run a=%d E=%s: engine composition total %s == closed form %d, arrival %s' % (a, E, r[1], exp, r[2]), r[0] == 'ARR' and r[1] == exp and r[2] == 'A', r[:3])
for m in range(0, 200):
    check('3 closed forms m=%d: 12*4^m-7, 12*4^m-5, 48*4^m-11' % m, run_total(2 * m, '2') == 12 * 4 ** m - 7 and run_total(2 * m, '44') == 12 * 4 ** m - 5 and run_total(2 * m + 1, '3') == 48 * 4 ** m - 11)
# naive confirmation of the three orbit rules, small a
for a in range(0, 12 if QUICK else 15):
    for E in ('2', '44') if a % 2 == 0 else ('3',):
        r = None
        t_ = mk('0' + '2' + '41' * a + E, 0)
        r = arrive(M, '0' + '2' + '41' * a + E, 0, 0, 'A', side=-1, bound=0, limit=10 ** 8)
        want = {'2': (a, '44'), '44': (a + 1, '3'), '3': (a + 1, '2')}[E]
        check('3 naive F(%d,%s) -> F(%d,%s) in %d steps, state A' % (a, E, want[0], want[1], run_total(a, E)), r.kind == 'ARR' and r.steps == run_total(a, E) and r.state == 'A' and r.tape == '02' + '41' * want[0] + want[1], (r.kind, r.steps, r.state, r.tape[:20]))

# ---- 4 phase invariant (the whole proof obligation)
def idx_overflow(a):                      # phase index (0,1,2) of the overflow increment of a run started at index 0 with 2^a increments
    return (2 ** a - 1) % 3
check('4 a even: overflow index 0 (2^a = 1 mod 3), a=0..400', all(idx_overflow(a) == 0 for a in range(0, 401, 2)))
check('4 a odd: first overflow index 1 (E=3 passes at every phase), second run starts at index 2 and overflows at index (2+2^a-1)%3 = 0', all(idx_overflow(a) == 1 and (2 + 2 ** a - 1) % 3 == 0 for a in range(1, 401, 2)))
CK.residues('4 a (phase invariant)', list(range(0, 401)), 2)
for a in range(0, 14):                    # engine composition agrees: arrival phase from the composition
    for E in ('2', '44', '3'):
        r = engine_run(a, E)
        want = 'A' if ((E in ('2', '44') and a % 2 == 0) or (E == '3' and a % 2 == 1)) else ('B' if E != '3' or a % 2 == 0 else None)
        check('4 negative: off-orbit F(%d,%s) arrives in state %s (not A) or halts' % (a, E, r[2]) if want != 'A' else '4 on-orbit F(%d,%s) arrives in A' % (a, E),
              (r[2] == 'A') == (want == 'A') and r[0] == 'ARR', r[:3])
# the orbit invariant I: (a even, E in {2,44}) or (a odd, E=3) is preserved
inv = lambda a, E: (a % 2 == 0 and E in ('2', '44')) or (a % 2 == 1 and E == '3')
step_ = {'2': lambda a: (a, '44'), '44': lambda a: (a + 1, '3'), '3': lambda a: (a + 1, '2')}
check('4 I(a,E) preserved by F(a,2)->F(a,44)->F(a+1,3)->F(a+2,2), a up to 1000', all(inv(*step_[E](a)) for a in range(0, 1000) for E in ('2', '44', '3') if inv(a, E)))

# ---- 5 orbit and records
def t_rec(k):                             # time of the left record -k (k>=1): F arrivals
    t, a, E = 3, 0, '2'
    for _ in range(k - 1): t += run_total(a, E); a, E = step_[E](a)
    return t
check('5 t(-1..-8) = 3, 8, 15, 52, 93, 136, 317, 502', [t_rec(k) for k in range(1, 9)] == [3, 8, 15, 52, 93, 136, 317, 502], [t_rec(k) for k in range(1, 9)])
check('5 t(-(3m+1)) = 24*4^m - 23m - 21', all(t_rec(3 * m + 1) == 24 * 4 ** m - 23 * m - 21 for m in range(0, 60)))
if FS:
    out = fs(FS, M, ['-n', '3e10', '--records', '60'], 900); L, R = parse_records(out); Ld = dict((-p, t) for p, t in L)
    for k in range(1, 46):
        if k in Ld: check('5 left record -%d at t=%d == closed form' % (k, Ld[k]), Ld[k] == t_rec(k), (Ld.get(k), t_rec(k)))
    check('5 fastsim gave at least 40 left records', len(L) >= 40, len(L))
else:
    check('5 (fastsim record check skipped: pass --fastsim)', True)
sys.exit(CK.summary())

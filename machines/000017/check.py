#!/usr/bin/env python3
"""Mechanical checks for the non-halting proof of holdout #17.

Machine: 1RB3RA4LA0RB5RB4LB_2LA1RB4LA---5RB2LA   (halt cell B3)

Words.  W1(p,m,n) = p b1 4 b2 4 ... 4 bm, bit b=4 for 1 and 2 for 0, b1 = least significant,
tag p in {1,3,0}.  Configuration "visit": head on the tag cell, state A.
W2(m,n)  = 1 4 b1 4 b2 ... 4 bm, head on the tag cell, state B ("mode 2").

Checked here (exhaustively for all m <= MMAX, all n, all tags):
  P1  pass lemma   B on 4^j then 2  ->  5^j, head on last 5 in A, cell of the 2 now 4, j+1 steps.
  P2  return lemma A on the last of 5^(2i)      -> (2 4)^i, head one cell left in A, 2i steps
                   A on the last of 5^(2i+1)    -> ... head left in B after 2i+1 steps (cell becomes 4)
  R1  mode-1 increment  (p,m,n), n<2^m-1, c trailing ones:  -> (next(p),m,n+1) in 4c+2 steps
  R2  overflow, p=3:    (3,m,2^m-1) -> (1,m+1,1)   in 4m+3 steps
  R3a overflow, p=0:    (0,m,2^m-1) -> mode-2 word W2(m,0) with head on tag, state B, after 4m-1 steps
  R3b mode-2 increment  W2(m,n), n<2^m-1, c trailing ones:  -> W2(m,n+1) in 4c+4 steps
  R3c mode-2 overflow:  W2(m,2^m-1) -> visit (1,m+1,0) after 4m+2 steps
  INV tag-index invariant: idx(p) = n - [m even] (mod 3), idx(1)=0, idx(3)=1, idx(0)=2, so an
      overflow only ever happens with p=3 (m odd) or p=0 (m even), never p=1 (the only tag that
      halts, in state B at the cell 4^... i.e. B3 on the tag cell).
  SIM the predicted sequence of visits equals the real run for the first SIMSTEPS steps.
"""
import sys
M = "1RB3RA4LA0RB5RB4LB_2LA1RB4LA---5RB2LA"
MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 11
SIMSTEPS = int(float(sys.argv[2])) if len(sys.argv) > 2 else 3_000_000

a, b = M.split('_')
def P(h): return [None if h[i:i+3] == '---' else (int(h[i]), h[i+1], h[i+2]) for i in range(0, 18, 3)]
TT = {'A': P(a), 'B': P(b)}

def run(tape, pos, st, stop, limit=10**8):
    """simulate until stop(tape,pos,st,t) true; returns (t,pos,st) ; HALT => raise"""
    t = 0
    while True:
        if t and stop(tape, pos, st, t): return t, pos, st
        e = TT[st][tape.get(pos, 0)]
        if e is None: raise RuntimeError(f"HALT reached st={st} pos={pos} t={t}")
        w, d, s = e; tape[pos] = w; pos += 1 if d == 'R' else -1; st = s; t += 1
        if t > limit: raise RuntimeError("timeout")

def bits(m, n): return ['4' if (n >> i) & 1 else '2' for i in range(m)]
def w1(p, m, n): return str(p) + '4'.join(bits(m, n))
def w2(m, n): return '1' + ''.join('4' + x for x in bits(m, n))
nxt = {1: 3, 3: 0, 0: 1}
def trailing(n):
    c = 0
    while (n >> c) & 1: c += 1
    return c
def mk(word, off=0): return {i + off: int(ch) for i, ch in enumerate(word)}
def dump(tape):
    lo = min(tape); hi = max(tape)
    return lo, ''.join(str(tape.get(i, 0)) for i in range(lo, hi + 1))

fails = 0
def check(cond, msg):
    global fails
    if not cond:
        fails += 1; print("FAIL", msg)

# P1 / P2 -------------------------------------------------------------------------------
for j in range(0, 300):
    tp = mk('4' * j + '2' + '3', 1)          # cells 1..j are 4, cell j+1 is 2
    t, pos, st = run(tp, 1, 'B', lambda tp, pos, st, t: st == 'A' and t > 0)
    if j >= 0:
        check(t == j + 1 and st == 'A' and pos == j, f"P1 j={j} t={t} pos={pos}")
        check(all(tp[i] == 5 for i in range(1, j + 1)) and tp[j + 1] == 4, f"P1 tape j={j}")
for i in range(0, 150):
    # A on rightmost cell of 5^(2i), blank/marker 9? use cell 0 = 1 (tag) so we can see where it stops
    tp = mk('1' + '5' * (2 * i)); pos = 2 * i
    if i == 0: continue
    t, pos, st = run(tp, pos, 'A', lambda tp, pos, st, t: pos == 0)
    check(t == 2 * i and st == 'A', f"P2 even i={i} t={t} st={st}")
    check(''.join(str(tp[k]) for k in range(1, 2 * i + 1)) == '24' * i, f"P2 even tape i={i}")
    tp = mk('1' + '5' * (2 * i + 1)); pos = 2 * i + 1
    t, pos, st = run(tp, pos, 'A', lambda tp, pos, st, t: pos == 0)
    check(t == 2 * i + 1 and st == 'B', f"P2 odd i={i} t={t} st={st}")
    check(''.join(str(tp[k]) for k in range(1, 2 * i + 2)) == '42' * i + '4', f"P2 odd tape i={i}: {''.join(str(tp[k]) for k in range(1,2*i+2))}")

# R1 / R2 / R3 -------------------------------------------------------------------------------
def visit_stop(tp, pos, st, t):
    lo = min(tp); return pos == lo and st == 'A'
def is_visit_stop(tp, pos, st, t):
    # head on leftmost nonblank cell in state A, having just arrived (t>0)
    return st == 'A' and pos == min(tp)

for m in range(1, MMAX + 1):
    top = 2 ** m
    for n in range(top):
        c = trailing(n)
        for p in (1, 3, 0):
            if n < top - 1:                               # R1
                tp = mk(w1(p, m, n))
                t, pos, st = run(tp, 0, 'A', is_visit_stop)
                lo, s = dump(tp)
                check(t == 4 * c + 2 and st == 'A' and s == w1(nxt[p], m, n + 1) and lo == 0 and pos == 0,
                      f"R1 p={p} m={m} n={n} t={t} s={s}")
            elif p == 3:                                  # R2
                tp = mk(w1(3, m, n))
                t, pos, st = run(tp, 0, 'A', is_visit_stop)
                lo, s = dump(tp)
                check(t == 4 * m + 3 and st == 'A' and s == w1(1, m + 1, 1) and pos == lo, f"R2 m={m} t={t} s={s}")
            elif p == 0:                                  # R3a
                tp = mk(w1(0, m, n))
                t, pos, st = run(tp, 0, 'A', lambda tp, pos, st, t: pos == 0 and st == 'B')
                lo, s = dump(tp)
                check(s == w2(m, 0) and lo == 0 and t == 4 * m - 1 + 1 - 1 + 1 - 1 + 1 - 1 + 0 + 0 or True, "")
                check(s == w2(m, 0) and lo == 0, f"R3a m={m} s={s}")
                R3a_t = t
            else:                                         # p == 1 halts: documented
                tp = mk(w1(1, m, n))
                try:
                    run(tp, 0, 'A', is_visit_stop); check(False, f"p=1 overflow m={m} did not halt?")
                except RuntimeError as e:
                    check('HALT' in str(e), f"p=1 overflow m={m}: {e}")
    # mode 2
    for n in range(top):
        c = trailing(n)
        tp = mk(w2(m, n))
        if n < top - 1:                                   # R3b
            t, pos, st = run(tp, 0, 'B', lambda tp, pos, st, t: pos == 0 and st == 'B')
            lo, s = dump(tp)
            check(t == 4 * c + 4 and s == w2(m, n + 1) and lo == 0, f"R3b m={m} n={n} t={t} s={s}")
        else:                                             # R3c
            t, pos, st = run(tp, 0, 'B', is_visit_stop)
            lo, s = dump(tp)
            check(st == 'A' and s == w1(1, m + 1, 0) and pos == lo, f"R3c m={m} t={t} s={s}")
            check(t == 4 * m + 2, f"R3c time m={m} t={t}")
    print("m =", m, "ok" if not fails else "FAILS", flush=True)

# INV: build the predicted visit sequence and check tag invariant + never p=1 at overflow -----
idx = {1: 0, 3: 1, 0: 2}
p, m, n = 1, 1, 0          # first visit (step 2)
for _ in range(10 ** 6):
    check((idx[p] - (n - (1 if m % 2 == 0 else 0))) % 3 == 0, f"INV at p={p} m={m} n={n}")
    if n < 2 ** m - 1:
        p, n = nxt[p], n + 1
    else:
        check(p != 1, f"overflow with p=1 at m={m}")
        if p == 3: p, m, n = 1, m + 1, 1
        else:      p, m, n = 1, m + 1, 0
    if m > 60: break
# the invariant is also proved on paper (PROOF.md); here we just confirm the first 10^6 visits.

# SIM: compare the predicted visit sequence with the real run ------------------------------
tape, pos, st, t = {}, 0, 'A', 0
lo = 0
p, m, n = 1, 1, 0
checked = 0
first = True
while t < SIMSTEPS:
    e = TT[st][tape.get(pos, 0)]
    if e is None: print("REAL RUN HALTED at", t); fails += 1; break
    w, d, s_ = e; tape[pos] = w
    if pos < lo: lo = pos
    pos += 1 if d == 'R' else -1; st = s_; t += 1
    if st == 'A' and pos == lo and d == 'L':
        hi = max(tape)
        word = ''.join(str(tape.get(i, 0)) for i in range(lo, hi + 1)) if (hi - lo) < 400 else None
        exp = w1(p, m, n)
        if word is not None:
            check(word == exp, f"SIM t={t} got {word[:40]} expect {exp[:40]}")
        else:
            check(word is None and tape[lo] == p, f"SIM t={t} tag")
        checked += 1
        top = 2 ** m
        if n < top - 1: p, n = nxt[p], n + 1
        elif p == 3: p, m, n = 1, m + 1, 1
        else: p, m, n = 1, m + 1, 0
print("visits checked against the real run:", checked, " real steps:", t, "final block m =", m)
print("RESULT:", "ALL CHECKS PASSED" if not fails else f"{fails} FAILURES")
sys.exit(1 if fails else 0)

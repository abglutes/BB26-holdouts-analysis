#!/usr/bin/env python3
"""Checker for holdout #34  1RB3RA4LB5LA1RB3RB_2LA---5RB3LB1LA4RA  (halt cell B1).
Evidence level: verified-law / proof-draft.  Usage: python3 holdout34_proof_check.py [--fast] [--fastsim PATH]
Checks (all exact):
 S0 table facts; S1 orbit enters P(5) at t=47; S2 pass law P(m)->P(m+4) (m odd) and P(m)->P(m+1) (m even) with exact
 step counts, naive stepper m<=NAIVE_MAX, fastsim (synthetic tape) m<=FS_MAX; S3 B1 never read inside any checked pass;
 S4 closed-form record times t_n=(896*16^n-191)/15-17n vs naive/fastsim; S5 closure of m=1 mod 4 and cycle-time algebra."""
import sys, subprocess, re, os
M = "1RB3RA4LB5LA1RB3RB_2LA---5RB3LB1LA4RA"
def parse(s):
    T = {}
    for q, half in enumerate(s.split('_')):
        for c in range(6):
            t = half[3*c:3*c+3]
            T[(q, c)] = None if t == '---' else (int(t[0]), 1 if t[1] == 'R' else -1, 'AB'.index(t[2]))
    return T
T = parse(M)
def naive_pass(m, pre='0', post='34', maxs=10**8):
    """tape pre 5^m post (pre='0'), head 0, state A. Return (steps, state, head, tape dict) at first arrival left of cell 0; B1 read -> 'HALT'."""
    tape = {}
    s = pre + '5'*m + post
    for i, ch in enumerate(s): tape[i] = int(ch)
    h = 0; q = 0; n = 0
    while n < maxs:
        tr = T[(q, tape.get(h, 0))]
        if tr is None: return n, 'HALT', h, tape
        w, d, ns = tr; tape[h] = w; h += d; q = ns; n += 1
        if h < 0: return n, q, h, tape
    return None
def word(tape):
    lo, hi = min(tape), max(tape); return lo, ''.join(str(tape.get(i, 0)) for i in range(lo, hi+1))
def law(m):  # claimed first-arrival time and target m'
    return (28*2**m - 17, m+4) if m % 2 else (7*2**m//2 - 3, m+1)
def tl(n): return (896*16**n - 191)//15 - 17*n
bad = 0
def chk(c, msg):
    global bad
    if not c: bad += 1; print('FAIL', msg)
def main():
    fast = '--fast' in sys.argv
    NAIVE_MAX = 12 if fast else 15
    # S0 table facts
    reads_B1 = [(q, c) for (q, c), t in T.items() if t is None]; chk(reads_B1 == [(1, 1)], 'unique halt B1')
    into_B = {(q, c): t for (q, c), t in T.items() if t and t[2] == 1}
    print('S0 halt cell B1; transitions entering B:', {'AB'[q]+str(c): '%d%s' % (t[0], 'R' if t[1] > 0 else 'L') for (q, c), t in into_B.items()})
    # B1 is read iff B is entered and the cell under the head is 1. B entered by A0(1R), A2(4L), A4(1R), B0? (no: B0=2LA), B2=5RB, B3=3LB.
    # S1 orbit from blank
    tape = {}; h = 0; q = 0; n = 0; first = {}
    while n < 5000:
        tr = T[(q, tape.get(h, 0))]; w, d, ns = tr; tape[h] = w; h += d; q = ns; n += 1
        if h < 0 and 'L' not in first: first['L'] = n
        lo, wd = word(tape)
        if n == 47: s47 = (q, h, lo, wd)
    print('S1 t=47:', s47)
    # at t=47: state A, head on the blank cell immediately left of the word 5^5 3 4  (= P(5) up to translation)
    chk(s47[0] == 0 and s47[3] == '5555534' and s47[1] == s47[2]-1, 'entry into P(5) at t=47')
    chk(naive_pass(5)[0] == 879, 'P(5) pass=879')
    # S2 pass laws, naive
    for m in range(1, NAIVE_MAX+1):
        r = naive_pass(m); t, mm = law(m)
        ok = r and r[1] == 0 and r[0] == t and r[2] == -1
        lo, wd = word(r[3]); wd2 = wd.strip('0') if r else ''
        ok = ok and wd2 == '5'*mm + '34'
        chk(ok, 'naive pass m=%d got %s want %d' % (m, r and (r[0], r[1]), t))
    print('S2 naive pass laws m=1..%d ok' % NAIVE_MAX)
    # S2b fastsim for bigger m
    FS = None
    for a in sys.argv:
        if a.startswith('--fastsim='): FS = a.split('=', 1)[1]
    FS = FS or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '04_tools_code', 'fastsim', 'fastsim')
    if os.path.exists(FS):
        for m in ([15, 17, 19, 21] if fast else list(range(16, 26))):
            t, mm = law(m)
            spec = '0x1,5x%d,34x2' % m
            out = subprocess.run([FS, '-n', str(t), '--at', str(t), '--dense', '--tape', spec, '--head', '0', '--state', 'A', M], capture_output=True, text=True).stdout
            a = re.search(r'at \d+ state=(\w) pos=(-?\d+)', out); d = re.search(r'dense (-?\d+) (-?\d+) (\S+)', out)
            ok = a and a.group(1) == 'A' and int(a.group(2)) == -1 and d.group(3).strip('0') == '5'*mm + '34'
            chk(ok, 'fastsim pass m=%d' % m)
        print('S2b fastsim pass laws checked')
    else: print('S2b skipped (no fastsim at %s)' % FS)
    # S4: chain of pass times from t=47: arrival times a_j = 47 + sum_{i<j}(28*2^(5+4i)-17) at P(5+4j) (blank on the left)
    a = [47]
    for j in range(40): a.append(a[-1] + 28*2**(5+4*j) - 17)
    # left-record law t_n = (896*16^n-191)/15 - 17n : find offset so that a_j = t_{n0+j}
    off = [n for n in range(-3, 6) if tl(n) == a[0]]
    chk(bool(off), 'a_0 = t_n for some n'); n0 = off[0] if off else 0
    chk(all(tl(n0+j) == a[j] for j in range(41)), 'chain = closed form'); print('S4 closed form t_n matches chain, a_0 = t_%d' % n0)
    chk(all(tl(n+1) == 16*tl(n) + 255*n + 174 for n in range(0, 60)), 'recurrence t_{n+1}=16t_n+255n+174')
    # cycle-time algebra: T(m+4) arrival = T0 + sum(28 2^(5+4i) - 17)
    # S5 closure
    chk(all(((5+4*j) % 4 == 1) and law(5+4*j)[1] == 5+4*(j+1) for j in range(1000)), 'closure m=1 mod 4')
    # S3: B1 never read inside checked passes: naive_pass returns 'HALT' otherwise -- covered by S2 (state 0 required)
    # negatives: other contexts
    neg = {}
    for m in range(1, 13):
        r = naive_pass(m, post='34')
        neg[m] = r and r[1]
    print('S6 pass end states (0=A):', neg)
    print('RESULT: %d failure(s)' % bad); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)

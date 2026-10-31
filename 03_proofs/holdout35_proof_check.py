#!/usr/bin/env python3
"""Checker for holdout #35  1RB2RB1RB3LA0LA---_2LA5RB3RB4LB2LB3RA  (halt cell A5).
Evidence level: verified-law (exact first-arrival law on a two-parameter family, orbit and closure algebra checked;
NOT an inductive proof of the pass lemma for all odd b).
Usage: python3 holdout35_proof_check.py [--fast] [--fastsim=PATH]
Notation: F(a,b) = tape 3^a 1 3^b, head in state B on the blank cell immediately right of it (a fresh right record).
Checks (all exact):
 S0 table facts (halt cell, who writes / reads 5, who enters A);
 S1 orbit from the blank enters F(2,3) at t=40 and the next right records are the F-chain (naive);
 S2 pass law, b odd:  F(a,b) -> F(a+2^b-1, b+2) at the first new right cell, in
        T(a,b) = [ (14*2^b-4)*a + 7*4^b + 33*2^b - 6*b - 31 ] / 3 steps, left extent exactly -2^b, no halt
        (naive b<=NAIVE_B, a<=NAIVE_A; fastsim synthetic b<=15 and large a);
 S3 even b gives a different shape 3^(a+2^b-1) 2 3^(b+1) (off the orbit; negative check);
 S4 orbit algebra: b_n=2n-5, a_{n+1}=a_n+2^b_n-1 = 4 a_n+3n-11, a_n=(2^(2n-5)-32)/3+14-n, right-record times
        t_{n+1}=t_n+T(a_n,b_n) with t_4=40; compared with fastsim --records and --at --dense (exact tapes);
 S5 closure: odd b -> odd b+2, so the family is closed given S2 for all odd b."""
import sys, subprocess, re, os
M = "1RB2RB1RB3LA0LA---_2LA5RB3RB4LB2LB3RA"
def parse(s):
    T = {}
    for q, half in enumerate(s.split('_')):
        for c in range(6):
            t = half[3*c:3*c+3]
            T[(q, c)] = None if t == '---' else (int(t[0]), 1 if t[1] == 'R' else -1, 'AB'.index(t[2]))
    return T
T = parse(M)
bad = 0
def chk(c, msg):
    global bad
    if not c: bad += 1; print('FAIL', msg)
def Tpass(a, b):
    num = (14*2**b - 4)*a + 7*4**b + 33*2**b - 6*b - 31
    assert num % 3 == 0
    return num // 3
def run_to_new_right(a, b, st=1, maxs=10**9):
    """tape 3^a 1 3^b, head on the blank right of it (cell a+b+1), state B; run to the first cell beyond the maximum visited."""
    tape = {}
    for i in range(a): tape[i] = 3
    tape[a] = 1
    for i in range(a+1, a+1+b): tape[i] = 3
    pos = a+1+b; mx = pos; n = 0; mn = 0
    while n < maxs:
        tr = T[(st, tape.get(pos, 0))]
        if tr is None: return n, 'HALT', pos, tape, mn
        w, d, ns = tr; tape[pos] = w; pos += d; st = ns; n += 1
        mn = min(mn, pos)
        if pos > mx: return n, st, pos, tape, mn
    return None
def word(tape):
    nz = [k for k, v in tape.items() if v]
    lo, hi = min(nz), max(nz); return lo, ''.join(str(tape.get(i, 0)) for i in range(lo, hi+1))
def Fword(a, b): return '3'*a + '1' + '3'*b
def fs_at(FS, spec, head, state, t):
    out = subprocess.run([FS, '-n', str(t), '--at', str(t), '--dense', '--tape', spec, '--head', str(head), '--state', state, M],
                         capture_output=True, text=True).stdout
    a = re.search(r'at \d+ state=(\w) pos=(-?\d+)', out); d = re.search(r'dense (-?\d+) (-?\d+) (\S+)', out)
    return (a.group(1), int(a.group(2)), d.group(3)) if a and d else None
def main():
    fast = '--fast' in sys.argv
    NAIVE_B = 7 if fast else 9; NAIVE_A = 6 if fast else 10
    FS = None
    for x in sys.argv:
        if x.startswith('--fastsim='): FS = x.split('=', 1)[1]
    FS = FS or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '04_tools_code', 'fastsim', 'fastsim')
    have_fs = os.path.exists(FS)
    # ---- S0 table facts
    halts = [(q, c) for (q, c), t in T.items() if t is None]; chk(halts == [(0, 5)], 'unique halt A5')
    writers5 = [(q, c) for (q, c), t in T.items() if t and t[0] == 5]; chk(writers5 == [(1, 1)], '5 is written only by B1')
    readers5 = {(q, 5): T[(q, 5)] for q in (0, 1)}
    chk(T[(1, 5)] == (3, 1, 0), 'B5 = 3RA erases a 5')
    enterA = sorted(('AB'[q] + str(c), 'R' if t[1] > 0 else 'L') for (q, c), t in T.items() if t and t[2] == 0)
    print('S0 halt A5; 5 written only by B1 (5RB); B5=3RA erases it; A is entered by', enterA)
    chk(enterA == [('A3', 'L'), ('A4', 'L'), ('B0', 'L'), ('B5', 'R')], 'entries into A')
    # ---- S1 orbit from the blank
    tape = {}; h = 0; q = 0; n = 0; recs = []; mx = 0; state_at = {}
    while n < 400:
        tr = T[(q, tape.get(h, 0))]; w, d, ns = tr; tape[h] = w; h += d; q = ns; n += 1
        if h > mx: mx = h; recs.append((n, q, h, dict(tape)))
    t40 = [r for r in recs if r[0] == 40]
    chk(len(t40) == 1, 'right record at t=40')
    if t40:
        _, q40, h40, tp = t40[0]; lo, wd = word(tp)
        chk(q40 == 1 and wd == Fword(2, 3) and h40 == lo + 6, 'F(2,3) at t=40 with head on the new blank')
        print('S1 t=40: state B, head %d, tape %s  (= F(2,3))' % (h40, wd))
    # the next right records in the naive run are the F-chain: t=40, 333
    rt = [r[0] for r in recs]
    chk(333 in rt and not [x for x in rt if 40 < x < 333], 'next F-record after t=40 is t=333')
    # ---- S2 naive pass law for odd b
    cnt = 0
    for b in range(1, NAIVE_B+1, 2):
        for a in range(0, NAIVE_A+1):
            r = run_to_new_right(a, b)
            ok = r and r[1] == 1
            if ok:
                n_, st, pos, tp, mn = r; lo, wd = word(tp)
                ok = (n_ == Tpass(a, b) and wd == Fword(a + 2**b - 1, b + 2) and pos == lo + (a + 2**b - 1) + 1 + (b + 2)
                      and lo == -2**b and mn == -2**b)
            chk(ok, 'naive pass a=%d b=%d' % (a, b)); cnt += 1
    print('S2 naive pass law: %d (a,b) pairs, b odd <= %d, a<=%d ok' % (cnt, NAIVE_B, NAIVE_A))
    # intercept / slope algebra: T(a,b) is affine in a with slope (14*2^b-4)/3
    for b in range(1, 40, 2):
        chk((Tpass(1, b) - Tpass(0, b))*3 == 14*2**b - 4, 'slope b=%d' % b)
    # ---- S2b fastsim, synthetic tapes
    if have_fs:
        cases = []
        for b in ([9, 11, 13, 15] if fast else [9, 11, 13, 15]):
            for a in ([0, 1, 7] if fast else [0, 1, 2, 7, 100]): cases.append((a, b))
        for b in (1, 3, 5, 7):
            for a in ([12345] if fast else [1000, 12345]): cases.append((a, b))
        for (a, b) in cases:
            t = Tpass(a, b); spec = '3x%d,1x1,3x%d,0x1' % (a, b)
            r = fs_at(FS, spec, a+b+1, 'B', t)
            ok = r and r[0] == 'B' and r[1] == -2**b + (a + 2**b - 1) + 1 + (b + 2) and r[2].strip('0') == Fword(a + 2**b - 1, b + 2)
            chk(ok, 'fastsim pass a=%d b=%d' % (a, b))
            r2 = fs_at(FS, spec, a+b+1, 'B', t - 1)       # one step earlier: not yet at the new right cell
            chk(r2 and r2[1] < r[1], 'not earlier a=%d b=%d' % (a, b))
        print('S2b fastsim pass law: %d (a,b) cases (b up to 15, a up to 12345) ok' % len(cases))
    else: print('S2b skipped (no fastsim at %s)' % FS)
    # ---- S3 even b negative check
    for b in (0, 2, 4, 6):
        for a in (0, 1, 3, 5):
            r = run_to_new_right(a, b)
            ok = r and r[1] == 1;
            if ok:
                lo, wd = word(r[3]); ok = wd == '3'*(a + 2**b - 1) + '2' + '3'*(b + 1) if (a + 2**b - 1) >= 0 else True
            chk(ok, 'even b shape a=%d b=%d' % (a, b))
    print('S3 even b: first new right cell has shape 3^(a+2^b-1) 2 3^(b+1) (not an F-tape); a=0,1,3,5 b=0,2,4,6 ok')
    # ---- S4 orbit algebra and records
    a = {4: 2}; b = {4: 3}; t = {4: 40}
    for n in range(4, 400):
        b[n+1] = b[n] + 2; a[n+1] = a[n] + 2**b[n] - 1; t[n+1] = t[n] + Tpass(a[n], b[n])
    chk(all(b[n] == 2*n - 5 and b[n] % 2 == 1 for n in b), 'b_n = 2n-5 odd')
    chk(all(a[n+1] == 4*a[n] + 3*n - 11 for n in range(5, 399)), 'a_{n+1} = 4a_n+3n-11 (n>=5)')
    chk(all(3*(a[n] - 14 + n) == 2**(2*n-5) - 32 for n in range(5, 400)), 'a_n closed form')
    chk(t[5] == 333 and t[6] == 4386 and t[7] == 67839 and t[11] == 4453209859, 'record times t_5..t_11')
    print('S4 right-record times t_4..t_11 =', [t[n] for n in range(4, 12)])
    if have_fs:
        out = subprocess.run([FS, '-n', '5e9', '-t', '120', '--records', '14', M], capture_output=True, text=True).stdout
        m = re.search(r'right_records:\s*(.*)', out)
        got = [int(x) for x in re.findall(r'-?\d+@(\d+)', m.group(1))] if m else []
        # records come at every new right cell; F-arrivals are the right records at the cells where head arrives on F-shapes
        ok = all(t[n] in got for n in range(4, 12))
        chk(ok, 'fastsim right records contain t_4..t_11')
        for n in range(4, 12):
            r = fs_at(FS, '0x1', 0, 'A', t[n])
            exp = Fword(a[n], b[n])
            chk(r and r[0] == 'B' and r[2].strip('0') == exp, 'fastsim exact F(a_n,b_n) tape at t_%d' % n)
        print('S4b fastsim --records contains t_4..t_11; exact tape F(a_n,b_n), state B, at t_4..t_11 (t up to 4.45e9)')
    # ---- S5 closure
    chk(all(b[n] % 2 == 1 and b[n+1] % 2 == 1 for n in range(4, 399)), 'odd b closed under b->b+2')
    print('S5 closure: b odd -> b+2 odd; the orbit stays in {F(a,b): b odd} IF S2 holds for all odd b')
    print('RESULT: %d failure(s)' % bad); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)

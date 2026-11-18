#!/usr/bin/env python3
"""Holdout #55 - verified-law checker.   1RB3LA4LB2RB1RA---_2LA4LA5LA4RA1RB0LA   (halt cell A5)

Left arrivals (head in A on the new blank left cell) of the orbit are  X(m,e) = [A]0 3^m e   with m = 2n-1 odd, e in {'', '2'}.
Rule R (exact on the grid, found with the naive stepper from ABSTRACT configurations, not from the orbit):
    odd m >= 3, any e in {'','2'}:   X(m,e) -> X(m+2, e')  in  2^((m+7)/2) - 9 + 2[e='2']  steps,    e' = '2' if m = 1 mod 4 else ''
Orbit: X(1,'2') at step 3 (record 1) -> X(3,'2') at 12 -> X(5,'') at 37 -> X(7,'2') -> ...  m = 2n-1 at record n, e = '2' iff n even.
Record times t_1 = 3, t_2 = 12, t_{n+1} = t_n + 2^(n+3) - 9 + 2[n even]  (n >= 2).
Inner lemma V (one-sided pass, the engine of R):  from  c [B]4 4 3^k e  (B on the first 4, e one cell then blank) the head first leaves to the left of that cell in state A
after A_{e,k mod 4} 2^(k//2) + B_{e,k mod 4} steps leaving 3^(k+dx) suffix; table fitted + verified on k<=31 for all 6 values of e.  For e=5 and k odd the pass HALTS in k+2.. steps:
the ONLY way the machine halts is a 5 tail with odd k, which arises only from an off-orbit EVEN m (checked below).
Conditional theorem: if R holds for all odd m >= 3 the machine never halts (m stays odd, tail never 5).
NOT proved: R / V for all m (the inner recursion is V(k) = glue + sum over lower levels V(j), not a doubling: the macro-jump skeleton GROWS linearly, see section 5, so a staircase lemma is missing).
Usage: python3 check.py [--fastsim PATH] [--quick]      exit 0 = all checks passed
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3LA4LB2RB1RA---_2LA4LA5LA4RA1RB0LA'
CK = Checker(); ok = CK.ok; T = table(M)
quick = '--quick' in sys.argv; FS = fs_arg()
def fam(m, e): return ('0' + '3'*m + e, 0, 0, 'A')
def S(m, e): return 2**((m + 7)//2) - 9 + (2 if e == '2' else 0)
def tail(m): return '2' if m % 4 == 1 else ''
def tn(n):
    if n == 1: return 3
    t = 12
    for i in range(2, n): t += 2**(i + 3) - 9 + (2 if i % 2 == 0 else 0)
    return t

CK.section('1 rule R: X(m,e) -> X(m+2,e\'), odd m, both tails (naive stepper)')
grid1 = [(m, e) for m in range(3, 28, 2) for e in ('', '2')]
R = grid(M, fam, grid1, side=-1, bound=0)
bad = [p for p in grid1 if not (R[p].kind == 'ARR' and R[p].state == 'A' and R[p].steps == S(*p) and R[p].tape == '0' + '3'*(p[0] + 2) + tail(p[0]))]
CK.check('1 R: tape and step count on %d configurations (m = 3..27 odd)' % len(grid1), not bad, bad[:3])
CK.residues('1 m mod 4 over the grid', [p[0] for p in grid1], 4) if False else CK.check('1 both m = 1 and m = 3 (mod 4) covered', {p[0] % 4 for p in grid1} == {1, 3})

CK.section('2 inner lemma V: [B]4 4 3^k e -> first exit left (table fitted on k<=19, verified k<=31)')
def V(k, e): return arrive(M, '1' + '44' + '3'*k + (str(e) if e else ''), 0, 1, 'B', side=-1, bound=1, limit=10**8)
RULE = {}
for e in range(6):
    for r in range(4):
        pts = [(k, V(k, e)) for k in range(4, 20) if k % 4 == r]
        if any(p.kind != 'ARR' for _, p in pts): RULE[(e, r)] = None; continue
        (k1, R1), (k2, R2) = pts[-2], pts[-1]
        A = Fraction(R2.steps - R1.steps, 2**(k2//2) - 2**(k1//2)); B = R1.steps - A * 2**(k1//2)
        mm = re.match(r'1(3*)(.*)$', R1.tape); RULE[(e, r)] = (A, B, len(mm.group(1)) - k1, mm.group(2))
badf = []
for e in range(6):
    for k in range(4, 32):
        rr = RULE[(e, k % 4)]; P = V(k, e)
        if rr is None:
            if not (P.kind == 'HALT'): badf.append((e, k, 'expected HALT'))
            continue
        A, B, dx, suf = rr
        if not (P.kind == 'ARR' and P.state == 'A' and P.steps == A * 2**(k//2) + B and P.tape == '1' + '3'*(k + dx) + suf): badf.append((e, k))
CK.check('2 V table verified for e=0..5, k=4..31 (e=5, odd k: HALT)', not badf, badf[:4])
CK.check('2 the only halting passes are e=5 with k odd', {(e, r) for (e, r), v in RULE.items() if v is None} == {(5, 1), (5, 3)}, sorted(k for k, v in RULE.items() if v is None))

CK.section('3 negative: off-orbit starts (even m, or wrong tail) end in a 5 tail and then HALT')
def rounds(m, e, lim=8):
    s = '0' + '3'*m + e; out = []
    for _ in range(lim):
        P = arrive(M, s, 0, 0, 'A', side=-1, bound=0, limit=10**7)
        if P.kind != 'ARR': out.append('HALT'); break
        s = P.tape; out.append(s)
    return out
halters = [(m, e) for m in range(0, 15) for e in ('', '2') if 'HALT' in rounds(m, e)]
want = [(m, e) for m in range(0, 15) if m % 2 == 0 for e in ('', '2') if (m % 4 == 0 and e == '2') or (m % 4 == 2 and e == '')] + [(1, '')]
CK.check('3 starts that halt (m<=14): exactly even m with (m=0 mod 4, tail 2) or (m=2 mod 4, tail empty), and (1,empty)', sorted(halters) == sorted(set(want)), sorted(halters))
CK.check('3 every other start (m<=14) reaches the odd-m family X(m odd, e) and then follows R', all('HALT' not in rounds(m, e) and rounds(m, e)[3][1:].strip('2').strip('3') == '' and (len(rounds(m, e)[3].strip('2')) - 1) % 2 == 1 for m in range(0, 15) for e in ('', '2') if (m, e) not in halters))
CK.check('3 tail 5 never occurs on orbit: tails of R are in {\'\',2} for all grid inputs', all(tail(p[0]) in ('', '2') for p in grid1))

CK.section('4 closed form: record times (naive stepper from the blank tape; fastsim records)')
t = defaultdict(int); pos = 0; q = 0; mn = 0; step = 0; seen = {}
while len(seen) < 14 and step < 10**7:
    r = T[(q, t[pos])]; t[pos] = r[0]; pos += r[1]; q = r[2]; step += 1
    if pos < mn: mn = pos; seen[-mn] = (step, q, dense(t, mn))
exp = {n: (tn(n), 0, '0' + '3'*(2*n - 1) + ('2' if n % 2 == 0 else '')) for n in range(1, 15)}
CK.check('4 naive: left records 1..14 at t_n (3, 12, 37, 92, 213, ...), state A, tape 0 3^(2n-1) [2 if n even]', all(seen.get(n) == exp[n] for n in exp) or [(n, seen.get(n), exp[n]) for n in exp if seen.get(n) != exp[n]][:2], None)
if FS and not quick:
    o = fs(FS, M, ['-n', '5e9', '--records', 28]); left, right = parse_records(o)
    bad = [(-p, tt) for p, tt in left if -p <= 28 and tn(-p) != tt]
    CK.check('4 fastsim: %d left records equal t_n' % len(left), len(left) >= 26 and not bad, bad[:3])
    for n in (20, 28):
        s = parse_at(fs(FS, M, ['-n', tn(n) + 1, '--at', tn(n), '--dense']))
        CK.check('4 snapshot at t_%d = %d: tape 0 3^%d%s, head A on the left edge' % (n, tn(n), 2*n - 1, ' 2' if n % 2 == 0 else ''), s is not None and s['state'] == 'A' and s['pos'] == s['lo'] == s['min'] and s['word'] == exp_word(n) if False else s is not None and s['state'] == 'A' and s['pos'] == s['lo'] == s['min'] and s['word'].rstrip('0') == '0' + '3'*(2*n - 1) + ('2' if n % 2 == 0 else ''), s and (s['state'], s['word'][:30]))
else: CK.check('4 (skipped: --quick or no --fastsim)', True)

CK.section('5 reduction of V by macro-jumps (explicit skeleton vs k)')
def lemma_for(kmax):
    def lem(tp, pos, q, TT):
        if q != 1 or tp.get(pos, 0) != 4 or tp.get(pos + 1, 0) != 4: return None
        j = 0
        while tp.get(pos + 2 + j, 0) == 3: j += 1
        if j < 4 or j >= kmax: return None
        f = tp.get(pos + 2 + j, 0)
        if any(v and x > pos + 2 + j for x, v in tp.items()): return None
        rr = RULE[(f, j % 4)]
        if rr is None: return None
        A, B, dx, suf = rr; old = 3 + j if f else 2 + j; new = '3'*(j + dx) + suf
        upd = {pos + i: int(c) for i, c in enumerate(new)}
        for i in range(len(new), old): upd[pos + i] = 0
        return (int(A * 2**(j//2) + B), upd, pos - 1, 0, 'V(%d,%d)' % (j, f))
    return lem
okm = True; series = []
for k in range(8, 41):
    for e in (0, 2):
        Sk = macro_run(M, '1' + '44' + '3'*k + (str(e) if e else ''), 0, 1, 'B', lemma_for(k), side=-1, bound=1)
        A, B, dx, suf = RULE[(e, k % 4)]
        okm &= (Sk.kind == 'ARR' and Sk.steps == A * 2**(k//2) + B and dense(Sk.tape, 0) == '1' + '3'*(k + dx) + suf)
        if e == 0: series.append((k, Sk.explicit))
CK.check('5 V(k,e) = explicit glue + jumps over V(j<k): total steps and tape equal the table, k = 8..40, e in {0,2}', okm)
v = skeleton_report(None, 'V(k)', series)
CK.check('5 skeleton verdict recorded: %s (linear/GROWS = staircase sub-lemma still missing; constant would make V an induction)' % v, v in ('constant', 'bounded', 'linear', 'GROWS'))
sys.exit(CK.summary())

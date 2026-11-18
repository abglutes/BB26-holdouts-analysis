#!/usr/bin/env python3
"""Holdout #57 - verified-law checker.   1RB3RB0LB---0LA3RA_2LA0RA4LB2RB5RB1LB   (halt cell A3)

Right arrivals (head in B on a fresh blank cell at the right edge) from record 3 on are the family
        F(a,b,e) = (2550)^a 255 e (25)^b 0         e in {'', '5'}
Rules (exact, from a GRID of abstract configurations run with the naive stepper, not from the orbit):
    P  F(a,3m+1,'' ) -> F(a+4m+3, 3m+2, '5')   in 403 + 140a + 872m + 160am + 500m^2 steps
    Q  F(a,3m+2,'5') -> F(a+4m+5, 3m+4, '' )   in 967 + 220a + 1372m + 160am + 500m^2 steps
    (the old tape grows to the LEFT as well: the result is read from the leftmost written cell; the left excursion is inside the rule).
Orbit: record k (k >= 3) is F((k-2)^2, b_k, e_k) with e='' for odd k (b = (3k-7)/2 = 1 mod 3) and e='5' for even k (b = (3k-8)/2 = 2 mod 3); left edge -(4k^2-14k+12).
Record times t_R(k) = 20k^4 - 415/3 k^3 + 741/2 k^2 - 1292/3 k + (170 even k | 343/2 odd k)   (k >= 3; all 267 fastsim right records to 1e11).
HALTING CONTEXT (negative checks): F(a,b,'') with b = 2 mod 3 and F(a,b,'5') with b = 0 mod 3 HALT (A reads 3); the other two residues leave the family without halting.
The orbit keeps (e,b mod 3) in {('',1),('5',2)} for ever: that invariant IS the proof obligation.
NOT proved: P and Q for all (a,m) (grid only, a<=8, m<=6 plus the orbit), nothing about the left side (irregular sqrt records).
Conditional theorem: if P and Q hold for all a >= 0, m >= 0 then the machine never halts.
Usage: python3 check.py [--fastsim PATH] [--quick]      exit 0 = all checks passed
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from bb.proof import *
M = '1RB3RB0LB---0LA3RA_2LA0RA4LB2RB5RB1LB'
CK = Checker(); ok = CK.ok
quick = '--quick' in sys.argv; FS = fs_arg()
OFF = 900
def word(a, b, e): return '2550'*a + '255' + e + '25'*b + '0'
def run(a, b, e):
    s = '0'*OFF + word(a, b, e); p = len(s) - 1
    R = arrive(M, s, 0, p, 'B', side=1, bound=p, limit=10**8); return R, R.tape.lstrip('0')
def decomp(w):
    m = re.match(r'((?:2550)*)(255)(5?)((?:25)*)0?$', w); return (len(m.group(1))//4, m.group(3), len(m.group(4))//2) if m else None
def SP(a, m): return 403 + 140*a + 872*m + 160*a*m + 500*m*m
def SQ(a, m): return 967 + 220*a + 1372*m + 160*a*m + 500*m*m
def tR(k): return 20*k**4 - Fraction(415, 3)*k**3 + Fraction(741, 2)*k**2 - Fraction(1292, 3)*k + (170 if k % 2 == 0 else Fraction(343, 2))

CK.section('1 rule P: F(a,3m+1,"") -> F(a+4m+3,3m+2,"5")')
gP = [(a, m) for a in range(0, 9) for m in range(0, 7)]; bad = []
for a, m in gP:
    R, w = run(a, 3*m + 1, '')
    if not (R.kind == 'ARR' and R.state == 'B' and R.steps == SP(a, m) and decomp(w) == (a + 4*m + 3, '5', 3*m + 2)): bad.append((a, m, R.kind, R.steps, decomp(w)))
CK.check('1 P: steps and tape on %d configurations (a<=8, m<=6)' % len(gP), not bad, bad[:2])
CK.section('2 rule Q: F(a,3m+2,"5") -> F(a+4m+5,3m+4,"")')
bad = []
for a, m in gP:
    R, w = run(a, 3*m + 2, '5')
    if not (R.kind == 'ARR' and R.state == 'B' and R.steps == SQ(a, m) and decomp(w) == (a + 4*m + 5, '', 3*m + 4)): bad.append((a, m, R.kind, R.steps, decomp(w)))
CK.check('2 Q: steps and tape on %d configurations' % len(gP), not bad, bad[:2])
CK.section('3 negative: the other (tail, b mod 3) classes')
CK.residues('3 b mod 3 over the negative grid', [b for b in range(1, 13)], 3)
hal, leave = [], []
for a in (0, 1, 4):
    for b in range(1, 13):
        for e in ('', '5'):
            R, w = run(a, b, e)
            cls = 'HALT' if R.kind == 'HALT' else ('FAM' if R.kind == 'ARR' and decomp(w) else 'OUT')
            exp = {('', 1): 'FAM', ('', 2): 'HALT', ('', 0): 'OUT', ('5', 2): 'FAM', ('5', 0): 'HALT', ('5', 1): 'OUT'}[(e, b % 3)]
            if cls != exp: hal.append((a, b, e, cls, exp))
            if cls == 'HALT': leave.append((b % 3, e))
CK.check('3 (e,b mod 3): FAM for (,1) and (5,2); HALT for (,2) and (5,0); (,0) and (5,1) leave the family without halting (a in {0,1,4}, b<=12)', not hal, hal[:3])
CK.check('3 halting contexts seen are exactly ("",2) and ("5",0) mod 3', set(leave) == {(2, ''), (0, '5')}, sorted(set(leave)))
CK.section('4 closure: composition of P and Q along the orbit, exact integers')
okc = True; Dok = True
for k in range(3, 3000):
    a = (k - 2)**2
    if k % 2: b = (3*k - 7)//2; e = ''; ok1 = (b % 3 == 1); m = (b - 1)//3; a2 = a + 4*m + 3; b2 = 3*m + 2; e2 = '5'; dt = SP(a, m)
    else: b = (3*k - 8)//2; e = '5'; ok1 = (b % 3 == 2); m = (b - 2)//3; a2 = a + 4*m + 5; b2 = 3*m + 4; e2 = ''; dt = SQ(a, m)
    kk = k + 1; exp_b = (3*kk - 7)//2 if kk % 2 else (3*kk - 8)//2
    okc &= ok1 and a2 == (kk - 2)**2 and b2 == exp_b and e2 == ('' if kk % 2 else '5')
    Dok &= (tR(kk) - tR(k) == dt)
CK.check('4 the orbit stays in the P/Q classes and F_k -> F_(k+1) for 3 <= k < 3000', okc)
CK.check('4 rule step counts = differences of the quartic t_R(k), 3 <= k < 3000', Dok)
CK.section('5 orbit vs simulation')
T = table(M); t = defaultdict(int); pos = 0; q = 0; mx = 0; step = 0; seen = {}
while len(seen) < 12 and step < 10**8:
    r = T[(q, t[pos])]; t[pos] = r[0]; pos += r[1]; q = r[2]; step += 1
    if pos > mx: mx = pos; seen[mx] = (step, q, dense(t, min(k for k, v in t.items() if v)))
exp = {k: (int(tR(k)), 1, '2550'*(k - 2)**2 + '255' + ('' if k % 2 else '5') + '25'*(((3*k - 7)//2) if k % 2 else ((3*k - 8)//2)) + '0') for k in range(3, 13)}
bad = [k for k in exp if not (seen.get(k) and seen[k][0] == exp[k][0] and seen[k][1] == 1 and seen[k][2].lstrip('0') == exp[k][2].rstrip('0') + ('' if True else ''))]
CK.check('5 naive run from the blank tape: right records 3..12 at t_R(k), state B, tape F_k', not bad, bad[:2])
if FS and not quick:
    o = fs(FS, M, ['-n', '1e11', '--records', 300]); left, right = parse_records(o)
    bad = [(p, tt) for p, tt in right if p >= 3 and tR(p) != tt]
    CK.check('5 fastsim: %d right records (k=3..%d) equal the quartic t_R(k)' % (len(right), right[-1][0]), len(right) >= 260 and not bad, bad[:3])
    for k in (30, 120):
        s = parse_at(fs(FS, M, ['-n', int(tR(k)) + 1, '--at', int(tR(k)), '--dense']))
        w = exp_w = '2550'*(k - 2)**2 + '255' + ('' if k % 2 else '5') + '25'*(((3*k - 7)//2) if k % 2 else ((3*k - 8)//2))
        CK.check('5 snapshot at right record k=%d (step %d): state B, tape F_k' % (k, int(tR(k))), s is not None and s['state'] == 'B' and s['word'].rstrip('0') == exp_w, s and (s['state'], s['word'][:20]))
else: CK.check('5 (skipped: --quick or no --fastsim)', True)
sys.exit(CK.summary())

# Holdout #45 — `1RB2RA3RB4LB0RB---_2LA0LA1LA1LA5LB2RA`

Halt cell **A5** (A reads 5; 5 is written only by B4=5LB). Table: A0=1RB A1=2RA A2=3RB A3=4LB A4=0RB A5=---; B0=2LA B1=0LA B2=1LA B3=1LA B4=5LB B5=2RA. List line 45 = file line 48.
Status **UNDECIDED**, evidence validated-simulation. Session 2026-11-07.

## Observations
* fastsim == naive at 2e7. No halt to 1.13e11 steps (ladder 1e9, 1e10, 1e11; the 1e12 rung timed out at 1.13e11 in 280 s): width 300,710, left/right records 300,703/6, exponent 0.499. A5 unread. The right side is frozen (only 6 right records): the sqrt-vs-tower warning of #28 applies.
* Shape: `2^m (40)^k | wall` with the wall made of binary-looking words (`25`, `04`), single 5s and the fixed end `14 4 2`. The head bounces between the growing left edge and a wall near cell -33. Hot loop: A0,A1,A2,A3,A4,B0,B1,B2 (4.9-9.7e9 uses each at 4.9e10 steps); B3,B4,B5 only ~5e4-1e5 (wall transitions).
* Bounce table (naive 1.2e7 steps, 1558 bounces): left extreme of bounce j drops by exactly **2 per bounce** (-10,-12,...,-34, then -41,-43,... after a single -7 jump at bounce 12). The right turning positions form a **ruler**: depth sequence 2,0,1,0,3,0,1,0,2,0,1,0,4,0,1,0,2,... = odd bounces 2k-1: nu2(k+1)+1, even bounces 0; histogram 772:386:194:97:48:24:12:6:3:2:1 (a binary counter incremented once per two bounces, depth = carry length).
* Left records: pairs of adjacent cells with irregular gaps (58, 67-68, 93-94, 123-124, 175-176, 225-226, 291-292, 361-362, 459-460, ...); no quasi-polynomial law found; left record tails `4040404042`, `4250404042`, ... with 4/0 alternation, a 2, 5, 2 inserted at the wall end; decode found no common reading.
* symlife (2e9): symbol 5 written 20,016 times, max live 15, max lifetime 1.0e9 (1452 >1e6, 1 >1e9), histogram halves per octave.

## What a halt would need
A reads 5: the head must come onto a 5 written by B4, either moving left in state A (B0-B3 move L into A) or from the left via A1=2RA. In the wall the pattern `5` sits next to `0`/`4` words; the invariant to prove is that the wall counter never leaves a 5 under an A-entry.

## Not established
Wall increment/extension rule, bounce lemma, halting-context invariant. Next: dump the wall at each right turning point (first-arrival family) and fit the increment map for the `25`/`04` words; check whether the wall width grows (extension).

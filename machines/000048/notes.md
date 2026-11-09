# Holdout #48 — `1RB3LB1LA5LB0RB1LB_2LA2RB4LB4RB2RA---`

Halt cell **B5** (B reads 5). Table: A0=1RB A1=3LB A2=1LA A3=5LB A4=0RB A5=1LB; B0=2LA B1=2RB B2=4LB B3=4RB B4=2RA B5=---. List line 48 = file line 51.
Status **undecided, verified-law**. Session 2026-11-09. Checker `proof/check.py` (220 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 8.09e10 steps: width 70, left/right records 20/49, width exponent 0.05 (log counter).
* Left record tapes from -8 are `[A:0] 1^n 2 4 y 2`, n = 14, 18, 22, ... (one record per cell, +4 each), y alternating 3, 1. Record times 1596, 6695, 27132, 109031, 436668: ratio 16 per two records.
* Decode stage finds no single numeric reading (tail is a 4-cell word, run length linear): the structure came from the first-return map on a grid, not from decode.

## Result
First-return map from `X(n,y) = [A:0] 1^n 2 4 y 2` (blank right) to the next cell on the left, tabulated on a grid of (n, y) with the naive stepper (n <= 22, y in {1,3,5}):
* even n: -> X(n+4, y'), y' from (n mod 4, y): (0,1)->5, (0,3)->3, (2,1)->3, (2,3)->1; steps 40*2^(n/2) - 43 (y=1) or - 21 (y=3). Exceptions n=0 (y=1,3) and n=2 (y=1).
* odd n: -> X(n+1, y') for every y in {1,3,5}; steps 20*2^((n-1)/2) - 7.
* y=5 with n even HALTS in B reading 5 at step 3n+5 (head on cell n+3). This is the only halting input found: the invariant is "never y=5 at even n".
* Orbit: X(14,3) at t=1596, then n = 2 mod 4 with y alternating 3,1: closed under the rule, never y=5. Left records t(-(8+j)) reproduced for 16 records against fastsim.
* Macro-jump induction (rules for m<n as lemma, naive stepper for the rest) reproduces steps and tape of the naive run for 3 <= n <= 40. The explicit skeleton is NOT constant (+7 steps per extra sub-call) but the sub-call sequence is regular: n even `[5,7,..,n-1] then [3,5,..,n-1]`, n odd `[3,5,..,n-2]`.

## Not established
The loop lemma (the sub-call sequence for general n), hence the rule for all n and B5-never-read. Conditional theorem only. FAR/WFAR not run.

## Next
Prove the loop lemma: a second-level induction on the sweep (sub-call X(m) then 7 explicit steps) and the cost identity S(n) = 7*calls + sum of sub-costs; or find the certificate mechanically.

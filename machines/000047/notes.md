# Holdout #47 — `1RB3RA3RB4RB1LA---_2LA3RB5LA0LA3LA4LA`

Halt cell **A5** (A reads 5). Table: A0=1RB A1=3RA A2=3RB A3=4RB A4=1LA A5=---; B0=2LA B1=3RB B2=5LA B3=0LA B4=3LA B5=4LA. List line 47 = file line 50.
Status **undecided, verified-law**. Session 2026-11-09. Checker `proof/check.py` (113 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 4.77e10 steps: width 34, left/right records 13/20, width exponent 0.05 (log counter).
* Left record tapes are `[A:0] 1^n s` with s in {3,4,5}: (n,s) = (2,3),(4,3),(7,4),(9,5),(11,5),(14,3),(16,3),(19,4),(21,5),(23,5),(26,3): n increments 2,3,2,2,3 (period 5, +12), s cycles 3,3,4,5,5. Record times 15, 86, 659, 3214, 13447, 87172, ...
* Decode stage finds no single numeric reading (the tail is a single symbol, run lengths follow the period-5 pattern); the map came from the grid.

## Result
First-return map `Y(n,s) = [A:0] 1^n s` (blank right) to the next cell on the left, for s in 1..5, n <= 17, exact with no exceptions: 16 non-halting classes (n mod 4, s) with n' = n+2 or n+3, s', and S = A*2^n + B (A in {20,36,40}); table in `proof/check.py`. Halting classes (n mod 4, s) = (0,1),(0,2),(3,3),(2,4): the head halts in A reading 5.
Orbit: Y(2,3) at t=15, then the residue 5-cycle (2,3)->(0,3)->(3,4)->(1,5)->(3,5)->(2,3), n += 12 per cycle; it avoids the four halting classes. 12+ left records agree with fastsim.
Macro-jump induction (lemma = rules for m<n, matched on `1^m s`) found NO sub-call of that shape inside the runs (0 jumps): the inner structure is of a different form; so only the rules on the grid are established.

## Not established
The rules for all n and A5-never-read; FAR/WFAR not run. Conditional theorem: if the 20 rules hold, the machine never halts.

## Next
Tabulate the first-arrival configurations (right records / tape at each A-visit to the leftmost cell) of Y(n,s) to find the sub-call shape, then induct.

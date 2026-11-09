# #48 `1RB3LB1LA5LB0RB1LB_2LA2RB4LB4RB2RA---` — exact first-return law, conditional non-halting (verified-law)

Halt cell B5. Checker `check.py` (220 checks).

## Family and rule
`X(n,y)` = head in A on a blank cell, then `1^n 2 4 y 2`, blank beyond. The head returns to the cell to the left of its start (first time) as `X(n', y')`:
* n even, y in {1,3} (not n=0, not (2,1)): n' = n+4; y' = 5 (n=0 mod 4, y=1), 3 (0,3), 3 (2,1), 1 (2,3); steps `40*2^(n/2) - 43` (y=1), `40*2^(n/2) - 21` (y=3).
* n odd, any y in {1,3,5}: n' = n+1; y' = 3 (n=1,y=1), 5 (1,3), 1 (1,5), 5 (3,1), 1 (3,3), 3 (3,5); steps `20*2^((n-1)/2) - 7`.
* n even, y=5: halts in B on a 5 at step 3n+5.

## Orbit
The orbit is `X(14,3)` at t=1596 (tape read from fastsim). With n = 2 mod 4 and y in {1,3}: X(n,3) -> X(n+4,1) -> X(n+8,3). So the orbit stays in {n = 2 mod 4, y in {1,3}} and never reaches y=5 with n even. Left record -(8+j) is `X(14+4j, 3 or 1)` at `t_j = 1596 + sum S`; t_{j+2} = 16 t_j + O(1) (ratio 16.000 in fastsim).

## What is checked
Naive grid n <= 22; negatives (y=5 halts at 3n+5; low-end exceptions); macro-jump induction 3 <= n <= 40 (lemma = the rule for m < n, matched on blank-right `1^m 2 4 y 2`); sub-call sequences; closure of the orbit (10^4 applications); 16 left records vs fastsim.

## Not proved
Skeleton grows linearly with n (7 explicit steps per sub-call, number of sub-calls ~ n), so the induction is not closed: the loop lemma (sub-call sequence for every n) is verified n <= 40 only.
**Conditional theorem.** If the rule holds for all n = 2 mod 4 and y in {1,3}, B5 is never read.

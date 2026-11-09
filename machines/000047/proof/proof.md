# #47 `1RB3RA3RB4RB1LA---_2LA3RB5LA0LA3LA4LA` — exact first-return law, conditional non-halting (verified-law)

Halt cell A5. Checker `check.py` (113 checks).

## Rule
`Y(n,s)` = head in A on a blank cell, then `1^n s`, blank beyond (s in 1..5). First return one cell left is `Y(n+dn, s')` in `S = A*2^n + B` steps; (n mod 4, s) -> (dn, s', A, B):
(1,1)->(2,1,40,-7) (2,1)->(2,1,40,-9) (3,1)->(3,3,40,-5) (1,2)->(2,2,20,-9) (2,2)->(3,5,36,-3) (3,2)->(2,2,20,-7) (0,3)->(3,4,36,-3) (1,3)->(2,4,20,-5) (2,3)->(2,3,20,-9)
(0,4)->(2,4,20,-7) (1,4)->(3,2,36,-3) (3,4)->(2,5,20,-5) (0,5)->(2,5,20,-9) (1,5)->(2,5,20,-7) (2,5)->(2,2,20,-5) (3,5)->(3,3,36,-3). Halting (head in A reads 5): (0,1),(0,2),(3,3),(2,4).
Exact against the naive stepper for all s in 1..5 and n <= 17 (no exceptions, n=0 included).

## Orbit and conditional theorem
Y(2,3) at t=15 (left record -1). Residue cycle (2,3)->(0,3)->(3,4)->(1,5)->(3,5)->(2,3), n -> n+12 per cycle, s=3,3,4,5,5. None of the four halting classes occurs (they would be (n mod 4, s) = (0,1),(0,2),(3,3),(2,4)). **If the 20 rules hold for all n the machine never halts.** Left records t(-k) from the rules match fastsim for all records to 2e10 steps.

## Not proved
No induction: a lemma on `1^m s` sub-calls matched nothing inside the runs, so the sub-structure has another shape.

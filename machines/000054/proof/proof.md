# Holdout #54 — law and conditional non-halting argument (NOT a complete proof)

Machine `1RB3RA4LB1LA1LB3LB_2LA5RB---4LA3RA4RB` (A0=1RB A1=3RA A2=4LB A3=1LA A4=1LB A5=3LB; B0=2LA B1=5RB B2=--- B3=4LA B4=3RA B5=4RB). Halt cell B2.

## Notation
`X(a,b) = [A:0] 1^a 4 1^b 4` and `Y(a,b) = [A:0] 1^a 4 1^b`: head in A on a blank cell, blank to its left, then the word, then blank.

## Rules (found with the naive stepper on a grid, then checked)
* R1: `X(3m,b) -> Y(b+2m, m+2)` in `(2m+4)b + 2m^2 + 18m + 7` steps (m <= 24, b <= 40: tape and steps exact).
* R2: `Y(3m,b) -> X(b+2m+1, m+1)` in `(2m+4)b + 2m^2 + 20m + 13` steps (same grid).
* Negative: `a = 1, 2 mod 3` inputs (336 configurations) arrive in state B, i.e. leave the family; none halts. So the invariant on the orbit is `a = 0 mod 3`.

## Orbit
`X_n = X(3n,n) -> Y_n = Y(3n,n+2) -> X_{n+1}`: R1 with (m,b)=(n,n) gives `Y(3n,n+2)`; R2 with (m,b)=(n,n+2) gives `X(3n+3,n+1)`. Round time `T1(n,n)+T2(n,n+2) = 8n^2+50n+28` (exact integers, n < 3000). The blank tape reaches `X_0 = X(0,0)` at step 5 (record -1). Records: `k=2n+1` is `X_n`, `k=2n+2` is `Y_n`, with `t(X_n) = 5 + sum_{i<n}(8i^2+50i+28)`, `t(Y_n) = t(X_n) + 4n^2+22n+7`. Checked: naive records 1..24; fastsim records 1..1500; snapshots X_n,Y_n for n = 50, 200, 700 (t up to 9.3e8); no halt to 1e12 steps (width 28838, records 14418/14419).

## Conditional theorem
If R1 and R2 hold for all (m,b) with the orbit inputs, every pass ends in the next first arrival, so the machine never halts and B2 is never read.

## What is missing
R1, R2 are proved on the grid only. The pass is a multi-level sweep (traces of X(6,2) show nested right/left sweeps leaving 5s, 3s and 4s behind); the cost is linear in b and quadratic in m. The sweep lemmas and the induction on m are not derived. Not machine-checked.

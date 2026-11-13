# Holdout #53 — law and conditional non-halting argument (NOT a complete proof)

Machine `1RB3RB---2RB5LA0RB_2LA4RB4RB2LB5RB3LB` (A0=1RB A1=3RB A2=--- A3=2RB A4=5LA A5=0RB; B0=2LA B1=4RB B2=4RB B3=2LB B4=5RB B5=3LB). Halt cell A2.

## Notation
`G(a,b,d) = [A:0] 2 3^a 2^b 5^d 2`: head in state A on a blank cell, all cells further left blank, cells to the right as written, then blank. A *first arrival* is the first time the head reaches the cell left of the current left edge.

## Rule R (found with the naive stepper on a grid, then checked)
For `b >= a-2`:  `G(a,b,1) -> G(a+1, a, b-a+2)` in `4a^2 + 14a + 19 + 6b` steps. (Checked for 0<=a<=26, a-2<=b<=a+14 with `bb.proof.grid`: tape and step count exact.)
Negatives: for `b < a-2` the step count differs from the formula (the result is the `d' in {0,1}` parity pattern, a different family); `d >= 2` inputs arrive in other tapes.

## Orbit
`G(k,k-1,1)` satisfies `b=a-1 >= a-2` and `d' = b-a+2 = 1`, so R maps it to `G(k+1,k,1)` in `4k^2+20k+13` steps. The blank tape reaches `G(1,0,1)` at step 19 (record -1). Hence record -k is `G(k,k-1,1)` at `t_k = 19 + sum_{i=1}^{k-1}(4i^2+20i+13)`. Checked: naive stepper records 1..24; fastsim records 1..1200 and snapshots k=40,150,600,1100 (t up to 1.78e9); no halt to 1.018e11 steps (width 8484).

## Conditional theorem
If R holds for every `(a,b=a-1,d=1)`, `a >= 1`, the machine never halts: each pass ends in the next first arrival, so it is an infinite orbit and A2 is never read.

## What is missing
R is proved on the grid only. The pass is a nested sweep (seen in traces): B reads `3^a` turning each 3 into a 5 behind it (3 steps per cell, `4 [B3] 3^j` -> `5 4 [B3] 3^(j-1)`), crosses `2^b` writing 4s, turns at the 5 (B5=3LB) and sweeps back converting 4s to 5s and restoring 3s, then a third sweep; the cost 4a^2+14a+19+6b is quadratic in a. These sub-sweeps have not been stated and proved as lemmas, so the induction on a is open. Not machine-checked.

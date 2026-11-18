# Holdout #55 — non-halting reduction (verified-law)

Machine `1RB3LA4LB2RB1RA---_2LA4LA5LA4RA1RB0LA`, halt cell A5. Checker: `proof/check.py` (exit 0).

## Objects
X(m,e) = `[A:0] 3^m e` (head in A on a blank left cell, e in {'', 2} one cell, blank beyond). V(k,e,c) = `c [B]4 4 3^k e` (c = cell to the left of the head).

## Rule R (grid-verified, not proved for all m)
For odd m >= 3 and e in {'',2}: the first move beyond the left edge happens in state A after 2^((m+7)/2) - 9 + 2[e=2] steps with tape `[A:0] 3^(m+2) e'`, e' = 2 if m = 1 mod 4 else ''.
Orbit: X(1,2) at step 3, then m = 2n-1 at left record n (tail 2 iff n even); t_1 = 3, t_2 = 12, t_{n+1} = t_n + 2^(n+3) - 9 + 2[n even].

## Inner lemma V (table, verified k = 4..31, all 6 tails)
For k >= 4 the first exit left of the cell is in state A after A_{e,k mod 4} 2^(k//2) + B_{e,k mod 4} steps leaving `3^(k+dx) suffix`; for tail 5 and odd k the pass halts. X(m,e) = prelude (m 3s -> `1 [B]4 4 3^(m-1) 2`) followed by one V call (e.g. X(7): 57 + V(6,2) = 62 -> 119 steps).
Reduction check: replacing every sub-run `[B]44 3^j f` (4 <= j < k) by its table entry reproduces V(k) for k <= 40, but the explicit skeleton grows linearly: V(k) = glue + sum_{j<k, j = k mod 2} V(j) with constant glue per level. A staircase lemma (one sub-call per level) is the missing induction.

## Invariant / halting reduction
Halting is only possible through V(k,5) with k odd, i.e. a 5 tail with an odd block of 3s. R produces a 5 only from even m (m = 0 mod 4 with tail 2, m = 2 mod 4 with tail empty). On the orbit m stays odd and the tail in {'',2}. Negative checks in `check.py` section 3.

## Conditional theorem
If R holds for all odd m >= 3 then the orbit never leaves {(m odd, e in {'',2})}, A5 is never read, and the machine never halts.

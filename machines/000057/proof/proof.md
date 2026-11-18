# Holdout #57 — non-halting reduction (verified-law)

Machine `1RB3RB0LB---0LA3RA_2LA0RA4LB2RB5RB1LB`, halt cell A3. Checker `proof/check.py` (exit 0).

## Family and rules (grid-verified, not proved for all parameters)
F(a,b,e) = `(2550)^a 255 e (25)^b 0`, head B on the final blank, e in {'', 5}; "first arrival" = first move beyond the right end; the left tape grows inside the pass.
* P: F(a, 3m+1, '') -> F(a+4m+3, 3m+2, '5') in 403 + 140a + 872m + 160am + 500m^2 steps.
* Q: F(a, 3m+2, '5') -> F(a+4m+5, 3m+4, '') in 967 + 220a + 1372m + 160am + 500m^2 steps.
Orbit: right record k>=3 is F((k-2)^2, b_k, e_k): odd k: e='' b=(3k-7)/2 (=1 mod 3); even k: e='5' b=(3k-8)/2 (=2 mod 3). P and Q close this (exact integers, 3 <= k < 3000) and give t_R(k) = 20k^4 - 415/3 k^3 + 741/2 k^2 - 1292/3 k + (170 | 343/2), equal to all 267 fastsim right records.

## Invariant
(tail, b mod 3) in {('',1), ('5',2)} is preserved by P,Q. ('',2) and ('5',0) HALT (A reads 3 after a left sweep); ('',0), ('5',1) leave the family without halting. This residue condition is the proof obligation.

## Conditional theorem
If P and Q hold for all a >= 0, m >= 0, every right arrival is followed by the next one, so the head reaches new right cells for ever; A3 is never read.

## Missing
The sweep lemmas inside P and Q (the pass crosses `(2550)^a` leftwards and extends the tape by 4k^2-14k+12 cells); only a<=8, m<=6 plus the orbit are checked. Left records (irregular) are not used.

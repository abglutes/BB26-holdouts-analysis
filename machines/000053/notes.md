# Holdout #53 — `1RB3RB---2RB5LA0RB_2LA4RB4RB2LB5RB3LB`

Halt cell **A2** (A reads 2). Table: A0=1RB A1=3RB A2=--- A3=2RB A4=5LA A5=0RB; B0=2LA B1=4RB B2=4RB B3=2LB B4=5RB B5=3LB. List line 53 = file line 56.
Status **undecided**, evidence **verified-law**. Session 2026-11-12. Checker `proof/check.py` (12 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 1.018e11 steps (horizon ladder 1e10/1e11 budget, 1e12 timeout at 1.02e11): width 8484, left/right records 4240/4243, width exponent 0.334.
* Zoology: cubic-time bouncer, both sides cube root, exact quasi-polynomial (degree 3, period 1) record times over 1308/1311 records; 11 transitions used, top-2 share 0.50.
* Left record -k is `[A:0] 2 3^k 2^(k-1) 5 2` for k >= 1 (first at step 19), head in A on the new blank cell.

## Result (verified-law)
* First-arrival rule from the grid: `G(a,b,1) -> G(a+1,a,b-a+2)` in `4a^2+14a+19+6b` steps for `b >= a-2`, with `G(a,b,d) = [A:0] 2 3^a 2^b 5^d 2`. On the orbit `b=a-1`, `d=1`: `4k^2+20k+13` steps per record, `t_k = 19 + sum_{i<k}(4i^2+20i+13)`.
* Domain boundary is genuine: `b < a-2` and `d >= 2` do not follow R (negative checks).
* Checker: R exact on 456 grid configurations; orbit closed for k < 4000; naive left records 1..24, fastsim left records 1..1200, snapshots k = 40, 150, 600, 1100 equal the closed form.

## Not established
The pass lemma: R for all (a,b) (nested sweeps, three phases) hence the closed orbit. Conditional theorem: R for all k implies never halts. FAR/WFAR not run.

## Next
State and prove the inner sweep lemmas (B over `4 3^j`, over `4^j` and back) and the induction on a as in #29; then Rocq.

## 2026-11-15 maxrun check
fastsim 100 s run to 9.113e10 steps (no halt, width 8176): left records 4086; the closed form t_k = 19 + sum_{i<k}(4i^2+20i+13) gives t_4086 = 91,090,095,564 <= 91,128,237,142 < t_4087 = 91,156,958,881, so the record count at the horizon matches the law exactly. Horizon not extended (earlier 1.02e11).

# Holdout #49 — `1RB3LA0LB4RA1RA0LA_2LA3RB1LB3RB5LA---`

Halt cell **B5**. Table: A0=1RB A1=3LA A2=0LB A3=4RA A4=1RA A5=0LA; B0=2LA B1=3RB B2=1LB B3=3RB B4=5LA B5=---. List line 49 = file line 52.
Status **undecided**, evidence **verified-law**. Sessions 2026-11-10 (first analysis) and 2026-11-12 (rebuild). Checker `proof/check.py` (10 checks), `proof/proof.md`.
Rebuilt on 2026-11-12: the 2026-11-10 session could not push (token rejected) so its files never reached the repo; this folder was re-created from that session's summary and re-verified. The 2026-11-10 summary recorded *proven-nonhalting / proof-draft* from a paper proof of the base-2 counter rules; that proof text is not in the repo, so this record is conservative until it is re-derived.

## Result
* Bijective base-2 counter. F(m) = [A:0] 3^m 2. Odd m: F(m) -> F(m+2) in (2^(m+5)-6m-7)/3 steps (naive m<=15). Even m>=2: HALTS in B reading a 5 on cell m+1 after (2^(m+5)-3m+1)/3 steps (naive m<=16; first left arrival is `0 3^(m+1) 5`).
* Orbit: blank tape -> F(1) at step 3; m stays odd, so the halting even-m inputs are never met. Left record -n is F(2n-1) at t_n = (4^(n+2)-18n^2+15n-34)/9; right record n+1 at t_n+2n+3 (fastsim to t=7.6e9, naive to n=11).
* Triage 2026-11-12: no halt to 1.5e10 steps, width 34, exponent 0.05; the 2026-11-10 run reported 8.0e10.

## Not established
The rules for all m (the 2026-11-10 paper proof: start rule, increment rules `P x 1^k T_p -> P x' 4^k T_(p+1)` with costs 2k+3/3/4, end rules, phase (2^(m+1)-2) mod 3 = 2 iff m odd). Conditional theorem: rule for all odd m implies never halts.

## Next
Re-derive that proof as a checker of rules valid for all k, then promote to proof-draft; Rocq.

# Holdout #51 — `1RB2LA1RA4RA5LA3LB_1LA5RA3RA1RB1RA---`

Halt cell **B5**. Table: A0=1RB A1=2LA A2=1RA A3=4RA A4=5LA A5=3LB; B0=1LA B1=5RA B2=3RA B3=1RB B4=1RA B5=---. List line 51 = file line 54.
Status **undecided**, evidence **verified-law**. Sessions 2026-11-10 and 2026-11-12 (rebuild). Checker `proof/check.py` (10 checks), `proof/proof.md`. Rebuilt on 2026-11-12: the 2026-11-10 session could not push (token rejected) so its files never reached the repo; this folder was re-created from that session's summary and re-verified.

## Result
* G(a,b) = [A:0] 2^a 5 2^b 1. Odd a: G(a,b) -> G(a+2, b+(2^a+1)/3) in ((2^(a+1)+8)/3)b + (4^a+38*2^a+9a+28)/9 steps (naive a<=11; (1,0) is degenerate and arrives in B). Even a halts in B on a 5 at cell a+1 after ((2^(a+1)-2)/3)b + (4^a+28*2^a-29)/9 steps (naive a<=12 here, a=2..14 fitted).
* Orbit: G(1,2) at step 14 (left record -2), then G(2n-3,b_n) at record -n, b_{n+1} = b_n + (2^(2n-3)+1)/3. 13 left records by 1e12 (t_13 = 868,771,883,755), so the left edge stays at -13 for a long time; right edge ~ sqrt(t) (1.41e6 at 2e12). No halt to 2e12.

## Not established
The inner base-4 counter rules; the rule for all odd a. Conditional theorem: rule for all odd a implies never halts (the orbit stays odd; halting inputs have even a).

## 2026-11-15 maxrun check
fastsim 400 s run to 7.77e17 steps (was 2e12; no halt, B5 unread): width 8.815e8 (exponent 0.5), 17 left records (16 at 4.17e16). With t_13 = 8.69e11 and t_n ~ 16 t_{n-1}, t_17 ~ 5.7e16 and t_18 ~ 9e17, so 16 records at 4.2e16 and 17 at 7.8e17 are what the law predicts (rough, factor 16 not exact). Not a proof.

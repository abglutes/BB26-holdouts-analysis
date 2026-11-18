# Holdout #57 — `1RB3RB0LB---0LA3RA_2LA0RA4LB2RB5RB1LB`

Halt cell **A3** (A reads 3). Table: A0=1RB A1=3RB A2=0LB A3=--- A4=0LA A5=3RA; B0=2LA B1=0RA B2=4LB B3=2RB B4=5RB B5=1LB. List line 57 = file line 60.
Status **undecided**, evidence **verified-law**. Session 2026-11-17. Checker `proof/check.py` (11 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 1e11 (fastsim) and to 7.0e13 (HashLife leaf 3, exact, 54 s; memcap). Width 283,066 at 1e11 (exponent 0.499); left records 282,798, right records only 267.
* Right records are quasi-polynomial: t_R(k) = 20k^4 - 415/3 k^3 + 741/2 k^2 - 1292/3 k + (170 even k | 343/2 odd k), exact for k >= 3 on all 267 records.
* Tape at right record k (head B on the new blank cell): `(2550)^((k-2)^2) 255 e (25)^b`, e = '' (k odd, b=(3k-7)/2) or '5' (k even, b=(3k-8)/2); left edge -(4k^2-14k+12).
* Rules from a grid of abstract configs F(a,b,e): P F(a,3m+1,'') -> F(a+4m+3,3m+2,'5') in 403+140a+872m+160am+500m^2; Q F(a,3m+2,'5') -> F(a+4m+5,3m+4,'') in 967+220a+1372m+160am+500m^2 (integer fits, 63 configs each). They compose to the orbit and to the quartic.
* Negative: ('',b=2 mod 3) and ('5',b=0 mod 3) HALT (A reads 3); ('',0) and ('5',1) leave the family without halting. The orbit stays in ('',1),('5',2).
* Left side: 2000 left records, exponent 1/2, no quasi-polynomial (d<=4, p<=24); tail decode shows a growing `4102` word plus irregular 1/2/4 blocks. Not analysed.

## Not established
P, Q for all (a,m); the sweep mechanism; the left side. Conditional theorem: P,Q for all a,m >= 0 => never halts. FAR/WFAR not run.

## Next
Sweep lemmas for P, Q (left crossing of (2550)^a, 4k^2-cell left extension), induction on m; check the left records against the closure.

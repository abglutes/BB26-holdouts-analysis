# Holdout #54 — `1RB3RA4LB1LA1LB3LB_2LA5RB---4LA3RA4RB`

Halt cell **B2** (B reads 2). Table: A0=1RB A1=3RA A2=4LB A3=1LA A4=1LB A5=3LB; B0=2LA B1=5RB B2=--- B3=4LA B4=3RA B5=4RB. List line 54 = file line 57.
Status **undecided**, evidence **verified-law**. Session 2026-11-12. Checker `proof/check.py` (13 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 1e12 steps (ladder 1e10, 1e11, 1e12 all budget): width 28838, records 14418/14419, exponent 0.334.
* Zoology: cubic-time bouncer, exact quasi-polynomial (degree 3, period 2) records over 2000 records each side; 11 transitions used, top-2 share 0.99.
* Left records alternate `X(3n,n) = [A:0] 1^(3n) 4 1^n 4` (k=2n+1) and `Y(3n,n+2) = [A:0] 1^(3n) 4 1^(n+2)` (k=2n+2), first X(0,0) at step 5.

## Result (verified-law)
* R1 `X(3m,b) -> Y(b+2m,m+2)` in `(2m+4)b+2m^2+18m+7`; R2 `Y(3m,b) -> X(b+2m+1,m+1)` in `(2m+4)b+2m^2+20m+13`; exact on a 25 x 41 grid each. Round X_n -> X_{n+1}: `8n^2+50n+28`.
* a not 0 mod 3 inputs arrive in B (leave the family); orbit stays in a = 0 mod 3.
* Checker: composition closes for n < 3000; naive records 1..24, fastsim records 1..1500 and six snapshots (n up to 700) equal the closed form.

## Not established
The pass lemmas (R1, R2 for all m, b): multi-level sweeps not derived. Conditional theorem: R1, R2 for all (m,b) imply never halts. FAR/WFAR not run.

## Next
Derive the inner sweeps (A over `1^a` into 3s with B returns, then the 5-4-3 phases), prove R1/R2 by induction on m; then Rocq.

## 2026-11-15 maxrun check
fastsim 400 s run to 6.380e13 steps (was 1e12; no halt, B2 unread): width 115255, records 57627/57627 = 2n+1 with n=28813; closed form t(X_n) = 5 + sum_{i<n}(8i^2+50i+28): t(X_28813) = 63,804,726,796,669 <= 63,804,885,902,982 < t(X_28814) = 63,811,369,749,099. Law holds to the new horizon (x64). Not a proof.

# Holdout #50 — `1RB3LA4RA0LB2LA3RA_2LA2LA5RA4LB0LA---`

Halt cell **B5**. Table: A0=1RB A1=3LA A2=4RA A3=0LB A4=2LA A5=3RA; B0=2LA B1=2LA B2=5RA B3=4LB B4=0LA B5=---. List line 50 = file line 53.
Status **undecided**, evidence **verified-law**. Sessions 2026-11-10 and 2026-11-12 (rebuild). Checker `proof/check.py` (9 checks), `proof/proof.md`. Rebuilt on 2026-11-12: the 2026-11-10 session could not push (token rejected) so its files never reached the repo; this folder was re-created from that session's summary and re-verified.

## Observations
* Cubic-time bouncer: width ~ t^(1/3), t_n ~ 2n^3 (2026-11-10: width 51311, left/right records 17113/34197 at 1e13). No halt to 2e11 steps in this session.
* Left record times: third differences are 12 except a transient (indices 0..5) and triples (2^k+16, 16, -(2^k+8)) at index 2^(k-1)+k-4 (k>=4), exact over 3000 records.
* Left-record tape family (2026-11-10): `[A:0] 2 0 2^2 0 2^4 ... 0 2^(2^(j-1)) 0 2^p 3 2^q` (doubling hierarchy).
* Halting reduction: 5 is written only by B2 = 5RA. Contexts checked in 6e6 naive steps: B2 right neighbour in {0,2,4} (never 3), B3 never sees a 5 on its left.

## Not established
Inner mechanism, the right-record law (pairs (t,t+1), no quasi-polynomial law), any macro rule; nothing proved.

# Holdout #38 — `1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA`

Halt cell **B1**. Table: A0=1RB A1=3RA A2=4LB A3=4LA A4=0RB A5=3LA; B0=2LA B1=--- B2=3LB B3=5RB B4=3RB B5=2LA. List line 38 = file line 41.
Status **proven-nonhalting (proof-draft)**, evidence proof-draft. Session 2026-11-05. Checker `proof/check.py` (24,294 checks); proof `proof/proof.md`.

## Observations
* fastsim == naive at 2e7; no halt to 1e12 steps (width 20,799, exponent 0.333, records L/R 10,398/10,400). B1 unread. Symbol 1 (written by A0=1RB) has max live 1, max lifetime 5,238 at 2e9 steps (bounded by the orbit).
* zoo: cuberoot/cuberoot, exact quasi-polynomial record times (degree 3, period 6; 1498 left terms).
* Left arrival k: head A on blank, tape `4^a 3^i 2 3^j`, `a+i+j=2k`. Six phase maps (k=6n+p): (4n+2,0,8n-2) -> (4n+1,0,8n+1) -> (4n+2,2,8n) -> (4n+3,3,8n) -> (4n+4,3,8n+1) -> (4n+5,2,8n+3) -> G(n+1). Steps `96n^2+b_p n+c_p` (b=64,96,128,160,192,224; c=11,13,33,65,103,141); sum `576n^2+864n+366`. Entry from blank: L(5,2,3) at step 223.
* Mechanism: after an entry sweep the tape is `X(s,m,r,t)=3^s 4^m 3^r 2 3^t`; a round maps it to `X(s+1,m-1,r-2,t+2)` in `4m+4r-1` steps (7 explicit steps + 8 jumps over sweeps for all m>=4,r>=6). Low r (0,1) go through preludes P0, P1; r=0,m=1 is R10; m=0 exits to a new left arrival.
* Domain facts found on the grid: i=0 entry is unconditional (a>=2); Q-type final lemmas need t>=2m-4 (r=0) and t>=2m-6 (r=1); P0/P1 need m>=3; at the m=1/r=0 boundary the period-5-in-m halting residues seen for X(3,m,0,4) (m=5 halts) are *not* on the orbit (the orbit has t~2m).

## Not established
Skeleton checks for entry/exit/R10/P1; formalisation (Rocq/Lean); independent review; FAR ladder not run. See proof.md section 5.

## Update (session 7)
Decided non-halting in the 389503 holdout list by sweep P1_sip (id 61958): shape-invariant certificate with 115 cut states, exact-checked by `holdout389503/tools/bbx/verify_sip.py` (see `holdout389503/reports/report_session7_sip.md`). Not a formal proof (no Rocq/Lean).

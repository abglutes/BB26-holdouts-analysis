# Holdout #38 — proof draft that `1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA` never halts

Status: **proof-draft** (paper proof by lemma composition; every lemma regression-checked by `check.py`, 24,294 checks; not Rocq-verified, not independently reviewed).
Table: A0=1RB A1=3RA A2=4LB A3=4LA A4=0RB A5=3LA; B0=2LA B1=HALT B2=3LB B3=5RB B4=3RB B5=2LA. The machine halts iff state B reads 1.

## 1. Notation
`L(a,i,j)`: head in A on a fresh blank cell left of the tape `4^a 3^i 2 3^j` (a *left arrival*). `X(s,m,r,t)`: tape `3^s 4^m 3^r 2 3^t`, head in A on the first 4.
Self-loop sweeps (single table entries, hold for every length by induction on the length): B4=3RB, B3=5RB (B moving right turns 4->3, 3->5), A5=3LA, A3=4LA (A moving left turns 5->3, 3->4).

## 2. Lemmas (all with exact step counts; `check.py` sections 2, 3, 3b)
- **Round (r>=2, m>=1):** `X(s,m,r,t) -> X(s+1,m-1,r-2,t+2)` in `4m+4r-1` steps, independent of s,t. Proof: A4=0RB; B over 4^(m-1), 3^r; B2=3LB; B5=2LA; A over 5^(r-1), 3^(m-1); A0=1RB; the same again once more with (m-1, r-1); A1=3RA. Macro-jump skeleton: replacing every sweep of length >=2 by a jump leaves **7 explicit steps and 8 jumps for all m>=4, r>=6** (constant), so the step formula is a sum of the sweep lengths, not a fit.
- **Entry i=0 (a>=2):** `L(a,0,j) -> X(1,a-1,j+2,0)` in `2a+2j+7`. **Entry i>=1:** `L(a,i,j) -> X(1,a,i-1,j+1)` in `2a+2i+3`.
- **Exit (r>=1):** `X(s,0,r,t) -> L(s+1,r-1,t)` in `s+1`. **R10:** `X(s,1,0,t) -> L(s,0,t+1)` in `s+3`.
- **Prelude P0 (m>=3):** `X(s,m,0,t) -> X(s+1,m-2,t+1,1)` in `4t+4m+7`. **Prelude P1 (m>=3):** `X(s,m,1,t) -> X(s+1,m-2,t+3,0)` in `2t+4m+9`. (P0 skeleton: 7 explicit steps, constant jumps.)
The lemma *engine* (check section 3c) composes these and agrees with the naive stepper on 2,672 configurations off the orbit; where no lemma applies it refuses (negative direction).

## 3. The six phase maps (composition, exact algebra)
Let n>=1 (phase 5 also n=0). Write R(m,r) for m consecutive rounds, which need r-2q>=2 for q<m (checked below).
| k | arrival | route | next |
|---|---|---|---|
| 6n | `L(4n+2,0,8n-2)` | entry0, X(1,4n+1,8n,0), 4n rounds (r 8n..2), X(4n+1,1,0,8n), R10 | `L(4n+1,0,8n+1)` |
| 6n+1 | `L(4n+1,0,8n+1)` | entry0, X(1,4n,8n+3,0), 4n rounds, X(4n+1,0,3,8n), exit | `L(4n+2,2,8n)` |
| 6n+2 | `L(4n+2,2,8n)` | entry, X(1,4n+2,1,8n+1), P1, X(2,4n,8n+4,0), 4n rounds, X(4n+2,0,4,8n), exit | `L(4n+3,3,8n)` |
| 6n+3 | `L(4n+3,3,8n)` | entry, X(1,4n+3,2,8n+1), 1 round, X(2,4n+2,0,8n+3), P0, X(3,4n,8n+4,1), 4n rounds, exit (r=4) | `L(4n+4,3,8n+1)` |
| 6n+4 | `L(4n+4,3,8n+1)` | entry, X(1,4n+4,2,8n+2), 1 round, X(2,4n+3,0,8n+4), P0, X(3,4n+1,8n+5,1), 4n+1 rounds, exit (r=3) | `L(4n+5,2,8n+3)` |
| 6n+5 | `L(4n+5,2,8n+3)` | entry, X(1,4n+5,1,8n+4), P1, X(2,4n+3,8n+7,0), 4n+3 rounds (last r=3), X(4n+5,0,1,8n+6), exit | `L(4n+6,0,8n+6)` |
Step counts: each phase is a sum of round counts `4m+4r-1` over an arithmetic progression plus a constant number of lemma steps, hence a polynomial of degree 2 in n: `T_p(n)=96n^2+b_p n+c_p`, (b,c)=(64,11),(96,13),(128,33),(160,65),(192,103),(224,141) for p=0..5; the six sum to `576n^2+864n+366`. `check.py` compares the engine with these polynomials for n<=300 (degree 2, so an identity) and the naive stepper for n<=24.

## 4. Entry and never halts
From the blank tape the machine reaches `L(5,2,3)` (= phase 5, n=0) at step 223 (naive). Phase 5 -> phase 0 composes with n+1 (`PH[0](n+1)=(a+1,0,j+3)` of `PH[5](n)`), so the orbit never leaves the six-phase cycle. Every step of the orbit lies inside a lemma run; none of the lemmas executes B1 (the lemma runs are exact executions of finite table paths, and the halting cell B1 is not among the transitions used: the 1 written by A0=1RB is erased by A1=3RA before any B reads it). Hence the machine never halts.
Left record times: `t(6n+p)=364+sum_{m=1}^{n-1}(576m^2+864m+366)+sum_{q<p}T_q(n)` = 1,495 left records matched against fastsim to t=3.0e9; times of order n^3, width ~ t^(1/3), `a+i+j=2k`.

## 5. Gaps (honest)
- Lemma statements are grid-checked on (s,m,r,t) ranges and the sweep lemmas by induction; the skeleton check covers the round and P0, **not yet entry, exit, R10, P1** (they are short, constant sub-runs, but this is not machine-checked).
- The phase compositions (the table above) are verified by the engine for n<=300 and are an algebraic identity of degree <=2; the round-domain conditions (r-2q>=2) were read off by hand, linear inequalities.
- "B1 is never read" is argued from the lemma structure, not formalised. No Rocq/Lean formalisation, no independent review.

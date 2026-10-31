# Holdout #28 — proof draft: `1RB3RA1LA4LA5RB1RB_2LA2RB3LB2RB5RA---` never halts

Status: **proven-nonhalting, evidence = proof-draft** (paper proof from 6 sweep lemmas + a closed macro system; every rule is also
exhaustively checked by `holdout28_proof_check.py`; not Rocq/Lean-verified, not independently reviewed).

Table: A0=1RB A1=3RA A2=1LA A3=4LA A4=5RB A5=1RB · B0=2LA B1=2RB B2=3LB B3=2RB B4=5RA **B5=halt**.
The only halting transition is (B, 5). So the machine halts iff B ever reads a 5.

## 1. Notation
Right-edge configuration (head in state B on the fresh blank just right of the written tape):

    X(P,p,q,r) = P 5^p 1 5^q 2^r  [B:0],   P in {1,3}, p,q >= 0, r odd >= 1
    Z(P,m)     = P 5^m 3         [A:0],   P in {1,3}, m >= 1

A *rule* runs from such a configuration until the head first steps onto the cell right of the blank it started on.

## 2. Sweep lemmas (all read straight off the table; a sweep over a maximal run is one step per cell)
* S-A2: A on a run 2^k moving left rewrites it 1^k (A2=1LA).   * S-B1: B on 1^k moving right rewrites it 2^k (B1=2RB).
* S-B2: B on 2^k moving left rewrites it 3^k (B2=3LB).         * S-B3: B on 3^k moving right rewrites it 2^k (B3=2RB).
* S-A1: A on 1^k moving right rewrites it 3^k (A1=3RA).        * S-A3: A on 3^k moving left rewrites it 4^k (A3=4LA).
* S-45: on a run 4^k moving right, A4=5RB and B4=5RA both write 5 and move right, so the run becomes 5^k and the state flips k times.
Symbols read in any sweep are only 0,1,2,3,4 and the 5s that are *turned* by A5=1RB (the turn cell): **B never reads a 5**.

## 3. The five rules (exact; steps in brackets)
**R1** (q>=1) `X(P,p,q,r) -> X(P,p,q-1,r+2)` [4r+5; r need not be odd].
B0 writes 2 and goes left; A sweeps 2^r -> 1^r (S-A2) and hits the 5 (q>=1): A5=1RB writes 1, turns right into B on 1^r;
S-B1 makes 2^r, then the first-written 2 is hit by B2=3LB, S-B2 turns the r 2s to 3 down to the cell written by A5,
B1 turns there (the 1 becomes 2) and S-B3 sweeps right over 3^{r+1} making 2s: total 2^{r+2}, ends on the blank. Steps 1+r+1+r+(1+r)+1+(r+1).

**R2** (q=0, p>=1, r odd) `X(P,p,0,r) -> X(P,p-1,r+1,1)` [4r+7].
B0 writes 2, A sweeps 2^r -> 1^r (S-A2) to the middle 1; S-A1 carries A right over the middle 1 and 1^r (3^{r+1}), A2=1LA turns at the last 2 (writes 1),
S-A3 carries A left over 3^{r+1} -> 4^{r+1}; the 5 left of the middle (p>=1) is turned by A5=1RB into the new middle 1; S-45 over the r+1 (even) 4s
ends in state B (parity: r odd) on the last 1, B1=2RB makes it 2 and B sits on the blank. Result P 5^{p-1} 1 5^{r+1} 2.

**ALPHA** (P=1, p=q=0) `X(1,0,0,r) -> Z(3,r+1)` [4r+7]; **BETA** (P=3, p=q=0) `X(3,0,0,r) -> Z(1,r+2)` [4r+9].
As R2 up to the leftward 3^{r+1} sweep, which now reaches the prefix P. P=1: A1=3RA turns right (write 3), S-45 over 4^{r+1} (even) and A1 at the last 1 ends in A on the blank:
`3 5^{r+1} 3 [A:0]`. P=3: A3=4LA continues to the blank, A0=1RB writes 1 (new left cell; the only left movement), B4 starts S-45 over r+2 (odd) cells, ends in A on the last 1,
A1=3RA: `1 5^{r+2} 3 [A:0]`.

**GAMMA** `Z(P,m) -> X(P,m-1,2,1)` [10]: A0=1RB, B0=2LA, A1=3RA, A2=1LA, A3=4LA, A3=4LA, A5=1RB (turns the last 5 into the new middle 1), B4=5RA, A4=5RB, B1=2RB.

All five are exact for every parameter value in their domain by the lemmas; the checker confirms outcome, state, **exact step count**, and the turning-point
run-lengths (affine in r) on the full grids listed in §7.

## 4. Closure and totality
Every X(P,p,q,r) with r odd has exactly one rule (q>=1: R1; q=0,p>=1: R2; q=p=0: ALPHA if P=1, BETA if P=3), and its image is again X with r odd
(R1: r+2; R2: r'=1) or Z(P',m) with P' in {1,3}, m>=1, whose GAMMA image is X(.,.,2,1). So the set of X(P,p,q,r), r odd, P in {1,3} is closed under the macro step. 
Each macro step is finite and never reads B5. Entry: naive simulation, step 44 = `1 1 2^5 [B:0]` = X(1,0,0,5) (checked). Hence the machine runs forever: **never halts**.

## 5. Level structure (exact orbit)
Write E(P,p,r) = X(P,p,0,r). One *round*: R2 then r+1 R1s: `E(P,p,r) -> X(P,p-1,r+1,1) -> E(P,p-1,2r+3)`, cost 4r^2+17r+16, and r+3 doubles.
So `E(P,p,r) -> E(P,0,2^p (r+3)-3)` in sum_{i<p}(4 r_i^2+17 r_i+16) steps, r_i = 2^i(r+3)-3. From E(P,0,s):
ALPHA (P=1): Z(3,s+1) -> X(3,s,2,1) -> (2 R1s, 26 steps) E(3,s,5) -> E(3,0,2^{s+3}-3);
BETA (P=3): Z(1,s+2) -> X(1,s+1,2,1) -> E(1,s+1,5) -> E(1,0,2^{s+4}-3).
With s_0=5 (P=1), s_1=253 (P=3), s_{n+1}=2^{s_n+3}-3 (P_n=1) or 2^{s_n+4}-3 (P_n=3): a **tower** (s_2=2^257-3, s_3=2^{2^257+1}-3, ...). All s_n are odd.
Level boundary times: W_0=44, W_{n+1}=W_n+36+c_n+S(p_n), S(p)=256(4^p-1)/3-56(2^p-1)+p, (c_n,p_n)=(4s+7,s) for P=1 and (4s+9,s+1) for P=3. W_1=85672 (checked).
Left edge: only BETA writes one new cell on the left; left extreme -1 (step 5), -2 at W_1+3*253+5 = 86436 (fastsim left record), then -(k+1) after the k-th BETA (every second level).
Right extreme ~ r throughout a round, width ~ sqrt(t) (exponent 0.499 to 1e13; each level is a 2^p-doubling counter, so the asymptotics are tower-type per level, sqrt inside a level).

## 6. What this does *not* show
Non-halting only. Not shown: Rocq formalisation, independent review, symbolic induction replacing the grid (the sweep lemmas are one-line table facts, so the grid is
a regression check of the paper argument, not the argument itself), a closed form for every right-record time beyond the level structure.

## 7. Checker (`holdout28_proof_check.py`, run `python3 holdout28_proof_check.py --fastsim ./fastsim`, ~3 s)
0 entry at 44; 1 grid: R1 2,160, R2 300, ALPHA 30, BETA 30 (P in {1,3}, p<=5, q<=6, r odd <=59), GAMMA 158 — exact naive tape/state/steps, B5 never read;
1b left edge on 698 configs; 2 turning-point run-lengths affine in r (r<=201); 3 negatives (even r with q=0 breaks R2/ALPHA/BETA; prefixes 0,2,4 give different tapes);
4 closure on 2,038 configs; 5 level algebra (grid) and the s_n recursion through level 1; 5b closed forms; 6 macro orbit = naive tape at 1,877 macro boundaries to 3.0e6 steps;
7 fastsim `--at --dense` equals the macro tape (and head, state) at 12 boundaries between 1e8 and 3.4e10 steps. Result: ALL CHECKS PASSED.

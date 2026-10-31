# Holdout #33: `1RB2RA3LB4LB---2LB_2LA5RB1RA1LB1LA1LA` never halts (proof-draft)

Halt cell **A4** (list line 33). Status: non-halting, evidence **proof-draft** (paper argument + exact script checks `holdout33_proof_check.py`; not Rocq-verified, not independently reviewed). Honest gap: see section 7.

Table: A0=1RB A1=2RA A2=3LB A3=4LB A4=HALT A5=2LB; B0=2LA B1=5RB B2=1RA B3=1LB B4=1LA B5=1LA.

## 1. Halting reduction
The machine halts iff A reads a 4. A 4 is written only by A3 (head on a 3, writes 4, moves left, state B). The head is then on the cell c-1 left of the new 4 (cell c) in state B. If B reads a 2 there, B2 = 1RA moves right in state A onto the 4: **halt**. If B reads a 1, B1 = 5RB steps onto the 4 in state B and B4 = 1LA erases it, so A never sees it. Hence: *A4 is read iff some A3 event has a 2 on its left.* Checker section 2b verifies, for every A3 event inside the runs of all rules on a grid of inputs (about 4,900 events), that the left neighbour is a 1; this also explains the usage identity A3 reads = B4 reads (section 0). In DL the only A3 (step 3) has the 1 written by B2 at step 2 on its left, for any neighbours (covered by the DL identity check).

## 2. Notation
Head in state A on a blank cell 0, tape to its right, nothing to its left. `arrive(s)` = run until the first move onto a cell <0. Then the head is in state A (checked) on a fresh blank. Families (strings from cell 0 on after arrival, `(12)^k` = `12` repeated):
* P(n) = 1^n
* E(a,k) = 12 1^6 (12)^5 1^a (12)^k 2
* D(a,k) = 1^15 (12)^2 1^a (12)^k 2
* F(X) = 111 (12)^8 1^X
* G(X) = 12 1^12 (12)^3 1^X

## 3. Sweep lemmas (one-iteration identities, checked exhaustively by `sec1`)
* **RA**: A on 1 writes 2, moves right, stays A. Hence A on `1^x` becomes `2^x`, head right of the run in A (induction on x).
* **RB**: B on 1 writes 5, moves right, stays B (`1^x -> 5^x`).
* **ALT5**: moving left, A on 5 -> 2LB, then B on 5 -> 1LA: over `5^{2j}` it writes (2 then 1) per two cells.
* **DL**: A on the last cell of `2 2 2` (cells c-2..c): 11 steps, reads only c-2..c, leaves `1 1 1`, head on c-3 in state A (checked for all neighbour values). So A over `2^{3j}` going left costs 11j steps and gives `1^{3j}`.

## 4. Macro rules (exact; each is a composition of the sweep lemmas over fixed finite words)
| rule | domain | result | steps |
|---|---|---|---|
| R1 | E(a,k), a,k>=0 | D(a,k) | 151 |
| R2 | D(a,k), a=0 mod 3, k>=2 | E(a+6,k-2) | 137+28a/3 |
| R3 | D(a,0), a=0 mod 3 | F(a+6) | 111+14a |
| R4 | D(a,1), a=0 mod 3 | F(a+4) | 91+28a/3 |
| R5 | F(X), X>=0 | G(X) | 141 |
| R6 | G(X), X>=0 | P(X+21) | 235 |
| R7 | P(n), n odd >=17 | E(0,(n-17)/2) | 2n+55 |

Derivation of R2 (a=3i, k>=2), phases of `1^15 (12)^2 1^a (12)^k 2`: 19 steps to Q1; RB over the 15 ones and RA over `1^a`... : Q1->Q2 costs 10+a; DL over i+1 triples then an RA sweep of a+5 steps -> Q3 (`1 5^17 2^{a+6} (12)^{k-2} 2`); DL over i+2 triples plus ALT5 over `5^17` (17 steps) -> Q4 (`(12)^9 1^{a+6} (12)^{k-2} 2`, B at 0); 29 steps -> Q5; 24 steps -> E(a+6,k-2). Total 137+2a+22i = 137+28a/3. Loop counts are affine in i (and k), the skeleton is independent of i>=2 and of k>=2: checked by `sec3` for all i<=30 (k in 0,1,2,3,6) and k<=29 (a in 6,9,15,30) on the compressed event trace (46 items for k=0,2,3,6; 35 for k=1).

## 5. The cycle map
Starting at P(n), n odd >=17, k0=(n-17)/2: R7, R1, then (R2, R1) repeated j times while k>=2, i.e. E(0,k0) -> E(6j,k0-2j) in 288j+28j(j-1) steps, ending in D(6j,0) (k0 even) or D(6j,1) (k0 odd), then R3/R4, R5, R6.
* n=1 mod 4 (k0 even, j=k0/2=(n-17)/4): X = 6j+6, n' = X+21 = (3n+3)/2.
* n=3 mod 4 (k0 odd, j=(n-19)/4): X = 6j+4, n' = (3n-7)/2.
In both cases n' is odd and >=17 (n>=17: 27, 25...; n=19 gives 25), so the family is closed (checked for all odd n in [17,20001]). Cycle time for n=7+10m is 175m^2+390m-9 (m even) or 175m^2+530m+22 (m odd).

## 6. Entry and conclusion
Direct simulation: the orbit reaches P(27) (state A, fresh blank at -7) at t=715 (naive and fastsim). From P(27) the orbit is P(27)->P(37)->P(57)->P(87)->..., arrivals at t=715, 2186, 5373, 12420, 26731, ... Every rule is a complete run from its entry to the first arrival on a fresh left cell, and none reads A4. By induction on the cycle index the orbit never halts. (Time is not a rule parameter: each rule consumes finitely many steps.)

## 7. What is and is not established
Checked mechanically: lemma identities (finite), all rules on grids (R1: a<=45,k<=30; R2: a<=45, k<=30; R3/R4 a<=90; R5/R6 X<100; R7 n<300), loop-skeleton stability and affine counts for D, closure and time algebra, macro orbit = naive run for 9 cycles, fastsim exact tape at 22 predicted cycle times (to 4.64e10 steps, n up to 182,067).
**Gap**: the rules for all a,k are inferred from skeleton stability on a finite grid plus the sweep lemmas, not derived by a symbolic induction (a symbolic run-length executor was started and abandoned unfinished). This is the same status as the #24/#26/#28/#29 drafts (sweep induction argued, grid-checked). Not covered: Rocq formalisation, independent review, FAR ladder.

# Holdout #31: structure only, no proof

Machine `1RB3RA3LA4LA5LA1RA_2LB1LA---3LA5RB0LA`, halt cell B2. Status undecided, evidence verified-law. Checker: `holdout31_proof_check.py [fastsim]` (0 failures).

## Table lemmas (read off the table)
- A: 0->1RB, 1->3RA, 2->3LA, 3->4LA, 4->5LA, 5->1RA. B: 0->2LB, 1->1LA, 2->halt, 3->3LA, 4->5RB, 5->0LA.
- L1. A on 1,3,4,5 cycles the symbol 1->3->4->5->1 with moves R,L,L,R.
- L2. The only transition writing 2 is B0; B2 is the only halt; B is entered moving right only by A0 and B4.
- L3 (reduction). B2 occurs iff B enters a cell holding 2 moving right. B0 writes the 2 and moves left, so the 2 sits at the cell just right of the head; A reading 2 gives 3LA and removes it.

## Computed (checker)
naive == fast at 2e6, 2e7; no halt in 1e9; left records n=1..33 equal the stored list and the last ratio is within 0.02 of rho^2 (rho^3=rho^2+1); left tape 0(455)^k..., (n-2)//3<=k<=n//3, no 2; right records come in (m, m+1 at +1) pairs with a fresh blank under the head and no 2 on the tape.

## Open
A proof needs a tape family closed under the return map (none found: the skeleton obeys s(n+1)=s(n)+s(n-2)+O(10) only approximately) and a proof that B never enters a 2 moving right.

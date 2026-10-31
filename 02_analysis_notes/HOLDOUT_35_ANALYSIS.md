# Holdout #35 — `1RB2RB1RB3LA0LA---_2LA5RB3RB4LB2LB3RA`

Halt cell: **A5** (state A reading 5). Table: A0=1RB A1=2RB A2=1RB A3=3LA A4=0LA A5=---; B0=2LA B1=5RB B2=3RB B3=4LB B4=2LB B5=3RA.
Source: line 35 of the holdout list (file line 38 of `2x6_holdouts_excerpt_1-5000_and_77045.txt`).
Status: **UNDECIDED**. Evidence: **verified-law** (exact two-parameter pass law with closed-form step count, exact orbit and exact right-record times; no inductive proof of the pass law).
Pipeline v3.2 with fastsim (not rebuilt). Checker: `03_proofs/holdout35_proof_check.py` (0 failures, ~50 s full, ~35 s `--fast`). Proof note: `03_proofs/holdout35_PROOF.md`.

## Stage 1 – validate and triage
* fastsim equals `--naive` on #35 (steps, tape, usage). No halt to 5.8e10 steps; A5 never read.
* Width: **sqrt on the left** (exponent 0.499, one left record per left step), **logarithmic on the right** (right records at time ratio ~16). So it is a *bounce-counter* shape (BC), not a two-sided sqrt bouncer.

## Stage 3/6 – the exact law (verified-law)
Notation: `F(a,b)` = tape `3^a 1 3^b`, head in state B on the blank just right of it, i.e. a fresh right record.
* **Pass law, b odd:** from `F(a,b)` the head returns to a new right record at `F(a+2^b-1, b+2)` after exactly
  `T(a,b) = [ (14·2^b − 4)·a + 7·4^b + 33·2^b − 6b − 31 ] / 3` steps. The left edge ends exactly 2^b cells further left (one new left record per cell). Slope in a is `(14·2^b−4)/3`.
  Checked: naive b=1,3,5,7,9 with a=0..10 (exact steps, tape, head); fastsim on synthetic tapes b up to 15 (a=0,1,2,7,100) and b=1..7 with a up to 12345.
* **Even b** gives a different tape `3^(a+2^b−1) 2 3^(b+1)` (the 1 becomes 2): off the orbit, a negative check.
* **Orbit:** from the blank tape the head arrives at `F(2,3)` at **t=40**. Then b_n = 2n−5 (odd forever), a_5 = 9, a_{n+1} = a_n + 2^{b_n} − 1 = 4a_n + 3n − 11, i.e. **a_n = (2^(2n−5) − 32)/3 + 14 − n**. Right-record times t_{n+1} = t_n + T(a_n,b_n): **40, 333, 4386, 67 839, 1 083 908, 17 372 081, 278 220 806, 4 453 209 859** (n=4..11). fastsim `--records` lists exactly these, and `--at t_n --dense` gives state B with tape `3^{a_n} 1 3^{b_n}` at each.
* Closed under b → b+2, so **if the pass law holds for every odd b** the orbit stays in the family forever.

## Structure inside a pass (observed, not proved)
* Exactly 2^b left records per pass, in cycles of three bounce types: `[B:0] 4^k w`, `[A:0] 2 4^k w`, `[A:0] 3^(k+2) 0 w'` (w a counter word over {2,3,4} with a trailing 2; for b=5,7 e.g. at the 3rd left record `0 3^8 0 2 3 3 3 2`).
* The right zigzag over the long 3-run costs 6 steps per cell. The right turning-point depths follow a ruler-like sequence (b=5: 112121312131214121312141213121, length 2^(b+1)−2).
* So the pass is a hierarchical binary counter (like #34 and #28) with a second counter level in the word w. No sub-pass recursion Q(j) → Q(j+1) was extracted, hence the pass lemma for all b is **unproved**.

## Halting reduction (from the table)
A5 is read only if A is entered onto a cell holding 5. A is entered by A3 (L), A4 (L), B0 (L) and B5 (R). 5s are written only by B1 (`5RB`) and erased only by B5 (`3RA`, which moves A to the right of the erased 5). In every pass checked (naive b≤9, fastsim b≤15) no A5 read occurs; none in 5.8e10 steps of the real run.

## Not established
* The pass lemma for all odd b (inner counter); hence closure and the A5-never-read invariant.
* No FAR ladder / frontier tools run.

## Next steps
1. Decode the counter word w (b=7: left-record words at k=3,6,…,126, T=39613) and find a sub-pass lemma Q(j) with an exact recursion in j; prove F(a,b) → F(a+2^b−1,b+2) by induction on b.
2. Prove no 5 is ever under an A entering head (invariant on the 3-run / w word).
3. Rocq formalisation and independent review.

# Holdout #34 — proof note (status: verified-law, partial; NOT a proof of non-halting)

Machine `1RB3RA4LB5LA1RB3RB_2LA---5RB3LB1LA4RA`, halt cell B1.

## Theorem (conditional, checked)
Let P(m) = [A on blank] 5^m 3 4. **Pass law L:** for odd m, P(m) reaches state A on the new blank one cell left of the old blank, with tape 5^(m+4) 3 4 = P(m+4), after exactly 28·2^m − 17 steps and without reading B1.
**If L holds for all odd m** then: the orbit enters P(5) at t=47 (direct simulation); the family {P(m): m = 1 mod 4} is closed (m -> m+4); arrival times are t_n = (896·16^n − 191)/15 − 17n (algebra: t_{n+1} = t_n + 28·2^(5+4n) − 17; exact identity checked for n<=40 and the recurrence t_{n+1}=16t_n+255n+174 for n<60); B1 is never read, so the machine never halts.

## What is proved / checked
1. Table facts: B1 is the only halt; B is entered by A0, A2, A4, A5 (S0 of the checker).
2. L for m = 1..15 by naive stepping (exact step counts and tapes), and for m = 16..25 by fastsim on synthetic tapes; the even case P(m)->P(m+1) in 3.5·2^m − 3 steps likewise (m<=15 naive).
3. Real orbit: fastsim --at --dense gives exactly P(5+4n) at t_n for n=1,3,5,6,7 (t up to 16,034,544,440).
4. Closure algebra m -> m+4 (mod-4 residue 1) and the time formulas (checker S4/S5).

## What is missing
A symbolic induction for L. The pass is a hierarchical binary counter: T(m+1) = 2T(m) + 17 for T(m)=28·2^m − 17; the left word over {1,3,4} and the right shapes 4555534 / 1551334 / 45551334 / 15555534 recur but their exact abstract family and per-level sweep lemmas were not derived. The evidence level is therefore **verified-law**, not proof-draft. Proving L needs (i) a sub-pass lemma Q(j) (doubling), (ii) an invariant showing B never meets a 1 at the moments it is entered.

Reproduce: `python3 03_proofs/holdout34_proof_check.py [--fast] --fastsim=PATH` (full mode ~5 s, 0 failures).

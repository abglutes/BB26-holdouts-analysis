# Holdout #35 — proof note (status: verified-law, partial; NOT a proof of non-halting)

Machine `1RB2RB1RB3LA0LA---_2LA5RB3RB4LB2LB3RA`, halt cell A5.

## Theorem (conditional, checked)
Let F(a,b) = [tape 3^a 1 3^b, head in B on the blank right of it]. **Pass law L:** for odd b, F(a,b) reaches the first new right cell in state B with tape F(a+2^b−1, b+2) after exactly T(a,b) = [(14·2^b−4)a + 7·4^b + 33·2^b − 6b − 31]/3 steps, with left extent −2^b, never reading A5.
**If L holds for all odd b ≥ 1 and all a ≥ 0 reachable** then: the orbit enters F(2,3) at t=40 (direct simulation); with b_n=2n−5, a_{n+1}=a_n+2^{b_n}−1 the family {F(a,b): b odd} is closed (b → b+2); right records are at t_{n+1}=t_n+T(a_n,b_n) (t_5=333, t_6=4386, …); A5 is never read, so the machine never halts.

## What is checked (script `holdout35_proof_check.py`, 0 failures)
1. Table facts: A5 only halt; 5 written only by B1, erased only by B5; A entered by A3, A4, B0 (moving left) and B5 (moving right).
2. L for b=1,3,5,7,9, a=0..10 naive (exact steps, tape, head, left extent); fastsim synthetic b≤15 and a up to 12345; one step earlier the head is not yet at the new cell.
3. Even b: different shape 3^(a+2^b−1) 2 3^(b+1) (off the orbit).
4. Orbit: F(2,3) at t=40; a_n closed form, a_{n+1}=4a_n+3n−11; times t_4..t_11 equal fastsim right records and exact tapes (to 4.45e9 steps).
5. Closure algebra (odd b → odd b+2) to n=400.

## What is missing
A symbolic induction for L. The pass is a hierarchical counter with 2^b left records per pass, a three-bounce cycle and ruler-like right turning depths, plus a second-level counter word w over {2,3,4}; its sub-pass family was not extracted. Evidence level: **verified-law**, not proof-draft. A proof needs (i) a sub-pass lemma on w (recursion in the counter depth), (ii) an invariant that A never meets a 5 on entry.

Reproduce: `python3 03_proofs/holdout35_proof_check.py [--fast] --fastsim=PATH`.

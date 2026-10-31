# Holdout #29 — proof draft that `1RB3RA4LA1LA5LB0LA_2LA1RB---2LA1LB5LA` never halts

Status: **proof-draft** (paper proof, every rule regression-checked by `holdout29_proof_check.py`; not Rocq-verified, not independently reviewed).

Transitions: A0=1RB A1=3RA A2=4LA A3=1LA A4=5LB A5=0LA; B0=2LA B1=1RB B2=HALT B3=2LA B4=1LB B5=5LA. The machine halts iff state B reads a 2.

## 0. Entry
From the blank tape, after 5 steps the head is at −1 (a new left cell) in state A and the tape to its right is `1 4` = C(1,0). Checked by direct simulation.

## 1. Notation
C(a,b) = head in A on a fresh blank cell, tape to the right `1^a 4 5^b` (left arrival). P(j,m,E) = tape `1^j 3 1^m E`, head just right of the lone 3, state A, E an end word over {0,2,4,5} with trailing 0s trimmed.

## 2. Sweep lemmas (read off the table)
- **S1.** A in state A reading 1 writes 3 and moves right (A1=3RA): A sweeping right over 1^m turns it into 3^m.
- **S3.** A reading 3 writes 1 and moves left (A3=1LA): sweeping left over 3^k turns it into 1^k.
Both hold for any run length by induction on the length.

## 3. End-word transients (finite local computations)
After S1 over 1^m the head meets E:
- `5^c`: `A5>0L` — then S3 back (m+1 more 3s turned to 1s): P(j−1, m+1, 0 5^{c−1}), T = 2m+3.
- `0 5^c`: `A0>1R B5>5L A1>3R A5>0L`: P(j−1, m+2, 0 5^{c−1}) (0 5 → '' trimmed), T = 2m+7.
- `''`: `A0>1R B0>2L A1>3R A2>4L`: P(j−1, m+2, 4), T = 2m+7.
- `4 5^c`: `A4>5L B3>2L`: P(j−1, m, 2 5^{c+1}), T = 2m+3.
- `2 5^c`: `A2>4L`: P(j−1, m+1, 4 5^c), T = 2m+3.
Round time does not depend on j. B reads 5, 0 or 3 here, never 2.

## 4. Setup and final rules
- **Setup.** C(a,b) → P(a+1, 0, 5^b) in a+6 steps (E = '2' when b=0).
- **Final (j=0).** P(0,m,2 5^c) → C(m+1,c) in 2m+2 steps. P(0,m,4 5^c) → `1^m 2 5^{c+1}`, then the next sweep halts after exactly m+1 steps (B reads the 2).

## 5. Superround and invariant
Iterating the five round rules a+1 times from E=5^b (b≥1) gives, for a>b, a−b odd: **C(a,b) → C((a+3b+3)/2, (a−b+1)/2)**, with a'−b' = 2b+1 odd and a'>b'. So D = {a>b, a−b odd} is closed. The final end word is 2 5^c exactly when a−b is odd; when a−b is even it is 4 5^c (garbage, halts). C(1,0) → C(2,1) is the b=0 case (E='2'). The orbit from C(1,0) never leaves D, so the final rule is always the non-halting one.

## 6. Times
Alternating superrounds: C(3n−1,n) → C(3n+1,n) in 12n²+18n+7; C(3n+1,n) → C(3n+2,n+1) in 12n²+30n+19; these equal (2n+2)³−(2n+1)³ and (2n+3)³−(2n+2)³, so the k-th left arrival is at t_k = (k+1)³ − 3, position −k. Width ~ t^{1/3}.

## 7. Never halts
B is entered only through A0=1RB (onto 5 or 0), A4=5LB (onto a 3) and the transients of §3; in every instance B reads 5, 0 or 3. No rule on D reads B2.

## 8. Checks (holdout29_proof_check.py)
Setup 1,066 grid points; round rules 8,060; final rules 480 (garbage halts after m+1); superround 1,066 grid points; family n<200; domain closure; left-record formula k<3000; macro orbit = naive tape at 157 left arrivals to 4.0e6 steps; fastsim snapshots at k=10…9999 (t≈1e12); 4,000 left and 4,000 right records match. Run: `python3 holdout29_proof_check.py --fastsim PATH`.

## 9. Gaps
Sweep lemmas S1/S3 and the transients are argued by hand and grid-checked, not machine-proved; no Rocq formalisation; no independent review.

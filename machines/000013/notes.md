# Machine #13 — `1RB3RB5RA1LA2LA4RA_2LA5LB4RB---3RA4RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Right edge grows ~sqrt(t) (223,647 cells at 5e10 steps), left edge almost frozen (-6, last left record at step 1,328). Right-record gaps after record 42 follow an exact generator: gap[42+8k+r] = A_r + 16(k-1) + 2*v2(k)*[r=1] for k>=1 (A = 19,27,23,27,27,33,31,35; first block 1,3,7,11,11,17,15,19), where v2 is the 2-adic valuation. Hence record times are quadratic plus a popcount term: T(42+8K) = T(42) + 84 + 222(K-1) + 64(K-1)(K-2) + 2((K-1) - popcount(K-1)). Verified on all 223,604 gaps and 27,950 block boundaries to 5e10 steps (the generator was fitted on the first ~20,000). A4 and B2 account for ~99.99% of steps; halt cell B3 never read. FAR ladder fails.

### Proven claims

### Computed claims
- Right-record gap generator (tools/check_law.py) matches all 223,604 gaps after record 42 up to 5e10 steps, exact integers; block-boundary closed form with popcount matches 27,950 boundaries.
- Left records only at steps 7, 10, 11, 1324, 1327, 1328 (left edge -6); none in the next 5e10 steps.
- Transition usage at 1e9 steps: A4 and B2 ~5e8 each; A0 8, B1 6, B4 2, B5 2 times (rare transitions mark segment events).
- FAR ladder (suffix+window DFAs, k<=6, samples 3e3/3e4/3e5): every abstraction reaches B3.

### Open claims
- Nothing proven; why the generator holds (counter mechanism) is not derived.
- Rule for next left record unknown.
- Generator verified only after record 42; earlier segments (lengths 2, 6, 34) are different.

### Next steps
- Explain the 2-adic term: a binary counter of block index sits in the tape; prove the block rule (gap += 16 per block, +2*v2(k) at one position) by induction.
- Understand the left side: left records at 7,10,11,1324,1327,1328 (segment lengths 2, 6, 34, then >223,000 gaps): find the rule giving the next left record (no left record up to 5e10 steps).
- Prove B never reads 3; formalise in Rocq; try FAR with parity/counting states once the counter layout is known.

### Horizon log
- 2026-10-28 · 2.14e+17 steps · Run to 2.14e17 steps (4 million times the old horizon; 1e13 took 0.7 s), no halt, B3 unread, still exactly 6 left records (left edge -6 since step 1,328) and width 4.6e8 (exponent 0.500). Rare transitions have not fired since the start: A0=8, B1=6, B4=2, B5=2 are the same at 1e15, 1e17 and 2e17. Tower fingerprint cannot be excluded by simulation (a #28-style second level could sit at astronomical size) but the machine is in a steady regime.
<!-- /BB:OBSERVATIONS -->

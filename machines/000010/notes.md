# Machine #10 — `1RB0RB5LA4RA3LA2LA_1LB2LA3RB2RA---4RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Left edge frozen at -1; the right edge grows one cell per record pair. Records come in pairs (U_k, U_k+3) with the exact law U_k = 10*4^k - 8k^2 - 6k - 10 (k=1..16, to 4.3e10 steps; 5 values fitted, 11 out-of-sample checks). Tape at the pair-k records is 1 4 3^k (2) 0..; the head returns to the left end in state A exactly 4^k - 1 times before the k-th pair (k=1..9): a base-4 counter whose digits cycle through {3,5,2} patterns, with a left cell alternating 1/0. Halt cell B4 never read (5e10 steps); B0 used 40 times and B1 27 times only. FAR ladder fails.

### Proven claims

### Computed claims
- U_k = 10*4^k - 8k^2 - 6k - 10 and V_k = U_k + 3 for all 16 record pairs up to 4.3e10 steps (tools/check_law.py, exact integers).
- Number of left-end visits (head on the leftmost cell, state A) at step U_k is exactly 4^k - 1 for k=1..9.
- Left-end visit words (1 d_1 .. d_m, d_i in {3,5,2}) at the first 2015 visits follow a regular digit-counter pattern.
- B4 never read in 5e10 steps; A is entered ~2e9 times per 1e9 steps; B0/B1 almost unused.
- Counter model (original-repo tool `counters` 10): block starts S_k = 10*4^k - 4k^2 - 6k - 3 exact for 8 blocks; U_k = S_k - 4k^2 - 7 exactly; event gap = 2p + t(t+1) (t = run of reset digits); growth gaps G(k+1) = G(k) + 8k + 14.
- Pumping grammar (original-repo tool `grammar` 10): 24 pump families + 4 singletons (units 3->3 +2, 33->33 +4, 22->33 with quadratic cost) learned from 30,031 events replay 34,815 of 3,000,063 events exactly, then stop at a two-parameter carry zone not seen in training; 3,289 rule instances x 13 random tails and 11 growth events re-run on the machine: 0 failures.
- bb frontier (auto): right family 1 4 3^(n-1) 0 with T(n)=5T(n-2)-4T(n-4)-70+24n (characteristic roots +-1, +-2: base 4 per two records), exact on 11-12 terms. Exponential, not the 'quadratic-in-index' recurrence in ChatGPT's repository.

### Open claims
- No inductive proof of the counter rule or of the closed form.
- No proof that B never reads 4.
- FAR ladder (suffix+window DFAs, k<=6, samples 3e3/3e4/3e5): all abstractions reach B4.

### Next steps
- Extend the grammar learner to two-parameter pumping (runs of 2s and 3s), then replay out-of-sample; then prove the pump lemmas.
- Prove the counter macro-rule: describe left-end configurations 1 d_1..d_m (digits over {3,5,2}) and the increment map with its exact cost (cost depends on trailing digits, not just the carry depth), then derive U_k by summing costs.
- Prove by induction that B never reads 4 (needs the invariant on digit patterns), then formalise in Rocq (same skeleton as 77045).

### Horizon log
- 2026-10-28 · 93000000000.0 steps · Run to 9.3e10, B4 unread. Halt symbol 4 bounded: 250M writes, max lifetime 708, max 26 live.
<!-- /BB:OBSERVATIONS -->

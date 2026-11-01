# Machine #15 — `1RB3LB1RA4LA---0LB_2LA5RB0RA5LA2RA1RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Both edges grow ~sqrt(t) (left -22,364, right +29,813, width 52,177 at 1e9 steps); halt cell A4 never read in 1e9 steps. Right records: for 10,000 consecutive pairs the gaps follow exactly (9,1,Y_k,1) with every odd-position gap equal to 1; Y_k = 36k + R_k where R_k is bounded (about -23..165) and partly periodic (R_{k+32}=R_k for 54% of k, R_{k+64}=R_k for 60%), with no global period found in k=11..2816. Left records: a 1 at every even position and X_k at odd positions forming a sawtooth with resets to 33/41/49/65 and envelope slope about 24-25 per record. No exact law, so no simulator acceleration and no proof. FAR ladders (suffix+window, k<=6 and k<=9, 234 abstractions) all fail: every closure reaches A4.

### Proven claims

### Computed claims
- No halt in 1e8 steps (halting check) nor 1e9 steps (analysis); A4 never read.
- FAR ladders: k<=6 samples 3e3/3e4/3e5 (72 abstractions) and k<=9 samples 3e4/3e5 (162 abstractions): every closure reaches A4.
- Right gaps: (9,1,Y_k,1) holds for 10,000 pairs; Y_k=36k+R_k, R_k in about [-23,165]; no global periodicity in 11..2816.
- Symbol tracker: symbol 4 has the single writer A3, lifetime exactly 1 (overwritten two transitions later), at most 1 live cell, 13.9M writes in 5e8 steps. In the real run A3 always has 0 on its left and 2 on its right (6e6 steps).
- k-window closure (docs/SAFETY_CLOSURE_15_18.md): the predicate 'A3 has 0 on its left' is not inductive for any k<=8 (leaks grow with k; the grow-mode closure reaches A4).

### Open claims
- Nothing proven; no exact law for R_k or the left sawtooth resets.
- Whether R_k is driven by a counter or a Collatz-like map is unknown.

### Next steps
- Explain R_k: look for a hidden counter (2-adic or two-frequency) driving the 32/64 near-periodicity; trace one sweep symbolically.
- Derive the left sawtooth reset rule (33/41/49/65) from the right-hand R_k state.
- Only after a macro-rule exists: FAR with counting states, or a Rocq proof.
- Do not retry k-window closures (docs/SAFETY_CLOSURE_15_18.md): prove the block lemmas / count relations instead.

### Horizon log
- 2026-10-28 · 171000000000.0 steps · Run to 1.71e11 (170x), A4 unread. Tracked symbol 4: 55.6M writes in 2e9 steps, every one lives exactly 2 steps, max live 1: local.
<!-- /BB:OBSERVATIONS -->

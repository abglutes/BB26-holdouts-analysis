# Machine #11 — `1RB0RA3RB4LB5RB0LA_2LA3RB1LA4RB2LA---`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Left edge frozen at -1; the n-th right record is at cell n (cells 1..41 to 6e10 steps) and its time obeys the exact law T(n) = 9*3^(n/2) - 7n - 9 (n even), T(n) = 49*3^((n-3)/2) - 7n - 9 (n odd, n>=3): equivalently T(n+2) = 3T(n) + 14n + 4 (auto-detected recurrence). 6 values fitted, 33 out-of-sample checks (n=3..41, last T = 56,950,811,587). Tape at records is 0 0 3^(n-1) 0. The head returns to the left end exactly 3^m + 1 times before each record pair (m=0..8): a base-3 counter written as `1 1 4 d ... 1 2` with digits over {0,1,2}. Halt cell B5 never read (6e10 steps; B0..B4 heavily used). FAR ladder fails.

### Proven claims

### Computed claims
- T(n) closed form (tools/check_law.py) matches all right records n=3..41 exactly, to 5.7e10 steps; record cell = n.
- Left-end visit counts at record steps are 0,1,4,4,10,10,28,28,82,82,244,244,730,730,2188,2188,6562,6562 = 3^m + 1 (first 18 records).
- B5 (halt cell) never read in 6e10 steps.
- FAR ladder (suffix+window DFAs, k<=6, samples 3e3/3e4/3e5): every abstraction reaches B5.
- Counter model (original-repo tool `counters` 11): event gap = 4p + 2 (p = deepest changed cell); growth gaps G(k+1) = 3G(k) - 16k - 20; block starts S_k = 9*3^k - 8k - 12 exact for 11 blocks; T(2j) = S_j - 6j + 3 exactly.
- Pumping grammar (original-repo tool `grammar` 11): 4 pump families + 1 singleton (unit 11 -> 10, +8 per pump) and growth recurrence G(k+1)=3G(k)-16k-36, learned from 8,870 events (3e5 steps), reproduces all 797,162 events to 3e7 steps with exact step times; 689 rule instances x 13 random tails and 11 growth events re-run on the machine: 0 failures.
- bb frontier (auto): right family 00 3^(n-1) 0, T(n)=3T(n-2)-24+14n exact on 29 terms (agrees with ChatGPT).

### Open claims
- No inductive proof of the counter rule, closed form, or that B never reads 5.
- n=1,2 are outside the closed form (small-case transients).
- FAR ladder (suffix+window DFAs, k<=6, samples 3000,30000,300000): 72 abstractions, every closure reaches the halt cell.

### Next steps
- Prove the pump lemma (unit 11 -> 10) by induction on k and the closure/completeness of the grammar; see docs/COUNTERS.md and analysis/grammar.json.
- Describe the left-end configurations 1 1 4 w 1 2 (w over {0,1,2} with interleaved marks) and prove the increment macro-rule with exact cost by induction; derive T(n) by summing.
- Prove B never reads 5; formalise in Rocq with the 77045 skeleton (also a base-3 counter).

### Horizon log
- 2026-10-28 · 224000000000.0 steps · Run to 2.24e11 (4x), B5 unread. Halt symbol 5 bounded (92M writes, max lifetime 122).
<!-- /BB:OBSERVATIONS -->

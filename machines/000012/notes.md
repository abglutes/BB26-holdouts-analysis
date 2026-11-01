# Machine #12 — `1RB3RA1LB1RB5RB---_2LA2RB4LA2RB3LA4RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Left edge frozen at -1; the n-th right record is at cell n and its time obeys the exact law T(n) = 29*2^(n/2) - 11n - 28 (n even), T(n) = 44*2^((n-1)/2) - 11n - 28 (n odd), n>=3 (T(n+2) = 2T(n) + 11n + 6). Fitted on 6 values; it then matched all 53 later records n=3..61 (last T = 47,244,639,557, to 6e10 steps). Record gaps alternate with x -> 2x + 11 in each parity class. Tape at records is 3 1 2^(n-2) 0. The head returns to the left end (state A) exactly 3*2^m + 1 times at the records (m=2..9 checked): a binary counter with digit pairs 13/14 and a left cell alternating 3/1. Halt cell A5 never read; A4 and B5 are used equally often (2^24 - 1 each by 1e9 steps), counting carries. FAR ladder fails.

### Proven claims

### Computed claims
- T(n) closed form (tools/check_law.py) matches all right records n=3..61 exactly, to 4.7e10 steps; record n is at cell n.
- Left-end visit counts at records: 0,2,7,7,13,13,25,25,49,49,97,97,...,6145 (= 3*2^m + 1 for m>=2).
- A4 and B5 are used equally often (992,419,499 vs 992,419,498 at 6e10 steps), A5 never.
- FAR ladder (suffix+window DFAs, k<=6, samples 3e3/3e4/3e5): every abstraction reaches A5.
- Counter model (original-repo tool `counters` 12, tools/model_check.py): left-end words are a mixed-radix counter (binary digits {4,3}, ternary top {2,4,3}); exact event cost 16+4c / 12+4m / 28*2^m+4m+4; block starts S(m) = 58*2^m - 43 - 20m; record n=2m+2 at S(m) - 2m - 7. Verified on 196,605 events (counter semantics, zero violations).
- Pumping grammar (original-repo tool `grammar` 12): 2 pump families + 1 singleton (unit 13 -> 14, +4 steps per pump) and a growth recurrence G(k+1)=2G(k)-4k-4, learned from 9,281 events (3e5 steps), reproduces all 786,432 events to 3e7 steps with exact step times; 351 rule instances x 13 random tails and 11 growth events re-run on the machine: 0 failures.
- bb frontier (auto): right family 3 1 2^(n-1) 0, T(n)=2T(n-2)-16+11n exact on 45 terms (agrees with ChatGPT).

### Open claims
- No inductive proof of the counter rule, closed form, or that A never reads 5.
- n=1,2 are outside the closed form (small-case transients).

### Next steps
- Prove the pump lemma (unit 13 -> 14) by induction on k and the closure/completeness of the grammar on the event-word language; see docs/COUNTERS.md and analysis/grammar.json.
- State the increment rule on left-end words (3 4 1 3 ... / 1 3 1 3 ... digits 3/4) with exact cost and prove it by induction; derive T(n) by summing.
- Prove A never reads 5 (A5 is paired with B5 carries); formalise in Rocq with the 77045 skeleton.

### Horizon log
- 2026-10-28 · 160000000000.0 steps · Run to 1.60e11 (2.7x), A5 unread. Halt symbol 5 bounded (16.8M writes, max lifetime 96).
<!-- /BB:OBSERVATIONS -->

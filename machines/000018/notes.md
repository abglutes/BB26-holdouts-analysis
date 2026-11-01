# Machine #18 — `1RB0RB3LB5RA1LB---_2LA3RB3LA4LB0RB2RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Width 28,672 at 1e9 steps (left -12,287, right +16,385, both ~sqrt t). Tape alphabet seen: 0,2,3,4 (5 only as a transient marker). At left record 2^k the whole word is 3^(2^(k+1)) 2 4^(2^k), and later words split it recursively (e.g. 3^8 2 4^4 -> 3^2 2 4 | 3^5 2 4^4); left record gaps are 17 at even index and, at odd index, 45 plus a term growing about x4 per level of the ruler function of (index+1) with a second correction when the index is not a power of two; the right edge records at every cell with big gaps at indices 18,34,66,130,... Only one cell 5 ever exists (checked 3e6 steps): A3=5RA writes it and the next two steps (A2/A4 moving left in B, then B5=2RA) erase it, provided the cell right of an A3 head is 2 or 4. Halting would need A reading 3 with right neighbour 0,1,3 or 5. No proof. FAR ladders (k<=9, 234 abstractions) fail.

### Proven claims

### Computed claims
- No halt in 1e8 steps (halting check) nor 1e9 steps; A5 never read.
- FAR: k<=6 (72) and k<=9 (162 abstractions) all HALT-REACHABLE.
- Only one 5 on the tape at any time in 3e6 steps; always erased 2 steps after being written.
- Left record gaps: 17 at even index; odd index 45 + level-dependent term (verified on 2,048 events).
- Symbol tracker: symbol 5 has the single writer A3, lifetime exactly 1, at most 1 live cell; symbol 4 has the single writer B3. In the real run A3 sees right neighbour 2 and 4 equally often (38,645 each in 6e6 steps) and left neighbour 0 or 2.
- bb frontier (auto): left family 0 3^(2n) 2 4^n (no exact time law found).
- k-window closure (docs/SAFETY_CLOSURE_15_18.md): the invariant 'A3 has 2 or 4 on its right' is not inductive for k<=10; leaks are stable in the seed length and grow with k (language not k-local).

### Open claims
- No proof; the marker lemma is observed, not proved.
- No closed form for the odd-index left gaps or the right-record structure.

### Next steps
- Prove the marker lemma: whenever A reads 3, the cell to its right is 2 or 4 (needs an invariant on the self-similar word).
- Derive the recursive split rule of X_a = 3^(2^a) 2 4^(2^(a-1)) and the two-parameter gap function.
- Then a Rocq proof of the nested induction.
- Do not retry k-window closures (docs/SAFETY_CLOSURE_15_18.md): prove the block lemmas / count relations instead.

### Horizon log
- 2026-10-28 · 168000000000.0 steps · Run to 1.68e11 (170x), A5 unread. Tracked symbol 5: 7.2M writes, every one lives exactly 2 steps, max live 1: local.
<!-- /BB:OBSERVATIONS -->

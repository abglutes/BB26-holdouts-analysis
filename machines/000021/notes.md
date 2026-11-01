# Machine #21 — `1RB3LB---0RA0RB2LB_2LA1RA4LB3RB5RB4LA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
No halt in 2e10 steps (left edge -38, right edge 58); FAR fails (k<=6, 72 abstractions all reach A2). At right records the whole tape lies in {0,1,3,5} (words of 10, 35, 00 pairs followed by a 5-run, 1 0 3 5 ... 5^m 0, m = n-2 or so); at left records it lies in {0,2,3,4} as 0 (32)^k followed by an irregular 2/4 tail of length about 3k. The head converts between these two representations. Time skeleton: for right records 11..57 the gap to the next record is exactly c*2^floor(n/2) + d_n, with c = 18 (odd n) or 24 (even n) and a bounded residue |d_n| <= 31 (always odd, not growing); this makes t(n+2) about 2t(n). Left records come in pairs (B then A, 1 step apart) with alternating time ratios about 2.5 and 3.4, left position about 2/3 of the right. The irregular words (e.g. a run of 17 fours at k=11) are not explained, and the next-record time depends on the word to depth >= 40 cells, so a bounded-prefix return map as in #19 does not exist here. Modified tapes do reach the halt cell A2, so a proof needs a reachability invariant on the word. No proof, no law proved.

### Proven claims

### Computed claims
- No halt in 2e10 steps (C simulator); records in data/rrec_2e10.txt and data/lrec_2e10.txt.
- FAR ladder k<=6: 72 abstractions, all reach A2.
- Right-record gaps for records 11..57 equal c*2^floor(n/2)+d_n with c in {18,24}, |d_n|<=31.
- Right-record tapes contain only symbols 0,1,3,5; left-record tapes only 0,2,3,4 (checked to 3e9 steps for left, 4e7 for right tape dumps).
- Return-from-snapshot checks (tools/right_return.py): next-record time depends on at least the last 40 cells of the word; blanking further cells can lead to the halt cell A2.

### Open claims
- No encoding of the words found; irregular tails unexplained.
- Residue d_n unexplained and unproved bounded.
- No proof of non-halting; halting not excluded beyond 2e10 steps.

### Next steps
- Find the encoding of the long words (try reading {10,35,00} pairs and the 2/4 runs as digits of a number; test x -> 3x/2 style maps for a Collatz-like component).
- Explain the residue d_n (odd, bounded by 31): check whether it depends on a bounded window of the word.
- If the word is a counter in some base, extract the pass lemmas as in #17; otherwise classify as a cryptid candidate.

### Horizon log
- 2026-10-28 · 449000000000.0 steps · Run to 4.49e11 steps (22x), A2 unread. Halt symbol 2 is a counter-like digit (333M writes in 2e9 steps, lifetimes up to 4e8, 32 live at once): non-local. Unexplained residue d_n still open.
<!-- /BB:OBSERVATIONS -->

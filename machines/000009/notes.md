# Machine #9 — `1RB2RA3RB0LA0RA---_2LA4LA1LB0LB5RA1RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Both edges grow ~sqrt(t) (left -21,490, right 31,650 at 1e9 steps). Left records follow a period-6 gap motif [9,7,1,3,X,Y] where X alternates between the constant 73 and a growing value and Y grows irregularly (57,101 / 175,251 / 73,241 / 417,475 ...). Right records follow a period-4 motif [1,3,X,Y] with baseline gaps 8k and sporadic excess terms of ~80-135k whose positions are irregular. The tape holds a long irregular word over {0,2,3,5} (history-like) then a 1-rich region. No exact law found. Halt cell A5 never read in 1e9 steps. FAR ladder (132 abstractions) fails.

### Proven claims

### Computed claims
- No halt; A5 never read in 1e8 steps (halting check) and 1e9 steps (analysis).
- Left record gaps: exact period-6 skeleton [9,7,1,3,X,Y] over the first 20000 records.
- Right record gaps: period-4 skeleton [1,3,X,Y]; X,Y/(k+1) is 8 in ~70% of blocks, otherwise ~9-13 or ~79-135 (irregular).
- FAR ladder (suffix+window DFAs, k<=6, samples 3e3/3e4/2e5): 132 abstractions tried, all reach A5.

### Open claims
- Nothing proven; no exact law for X, Y.
- Irregular excess terms unexplained.

### Next steps
- Derive the sweep rule: why baseline gaps are 8k and what generates the sporadic 80-135k excess (likely a counter or return map on the irregular {0,2,3,5} word).
- Check whether the excess positions form a hierarchical (ruler-like) sequence as in #6/#8.
- Push FAR with larger kmax or counting (mod-m) states only after a macro-rule suggests the right invariant.

### Horizon log
- 2026-10-28 · 253000000000.0 steps · Run to 2.53e11 steps (100x the old horizon), no halt, A5 unread. Halt symbol 5 is long-lived and abundant: 2.68M writes in 2e9 steps, lifetimes up to 6.5e6 steps, up to 210 live 5s at once, so there is no local safety structure.
<!-- /BB:OBSERVATIONS -->

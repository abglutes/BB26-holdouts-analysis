# Machine #8 — `1RB3RB---5LB5LA4RA_2LA4RA0LB4LA3RA0RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Right edge grows ~sqrt(t) (47,430 at 3e9; 259,803 at 9e10), left edge only logarithmically (-24 at 9e10, 23 left records). Left records come in groups: a base time B_n (second of an adjacent pair) followed by records at ~4B_n, 9B_n, 16B_n (times ~B*k^2), then the next group; bases 140, 18969, 2672902, 383901107, 55266746976 have ratios 135.5, 140.9, 143.64, 143.96 (-> 144). Right-record gaps, grouped in triples (x,y,z), equal 8n + a 13-triple periodic deviation motif [(1,7,19),(1,7,19),(1,7,25),(1,7,19),(1,7,19),(1,7,17),(11,5,9),(7,19,9),(7,19,9),(7,27,9),(7,19,9),(7,19,9),(7,17,39)] with hierarchical glitches and phase slips (first glitch at triple 38), so no single quasi-polynomial fits. Halt cell A2 never read in 9e10 steps.

### Proven claims

### Computed claims
- No halt; A2 never read in 9e10 steps (C simulator).
- Right-record gaps in triples = 8n + deviation; the 13-triple motif repeats exactly for 925 of the 6653 triples checked at 3e9 steps (n>=13), then glitches begin.
- Left records: 23 events to 6.6e10; group bases ratio -> 144; in-group times ~ B*(1,4,9,16) approx (not exact).
- Python accelerated simulator not used.

### Open claims
- Nothing proven.
- No exact law for B_n or for the glitch hierarchy.
- k-gram FAR (kL,kR<=8): halting reachable in all 49 closures.

### Next steps
- Model the glitch hierarchy of the right-gap deviations (phase slips) and relate them to the left counter.
- Find the exact recurrence of the bases B_n (characteristic root 144; 2-term fits with a constant do not hold).
- Collapsed/macro simulator to push the left counter further; Rocq after rules are exact.

### Horizon log
- 2026-10-28 · 85000000000.0 steps · Run to 8.5e10. Halt symbol 2 is strictly local: all 250M writes in 2e9 steps live exactly 2 steps (max live 1). The unexplained part (glitch hierarchy of right gaps) is not the halt mechanism.
<!-- /BB:OBSERVATIONS -->

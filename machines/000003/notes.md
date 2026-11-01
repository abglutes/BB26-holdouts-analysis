# Machine #3 — `1RB2LA0RB1RA5LA3LA_1LA4LA3RA---5LB1LA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
At the n-th left record the head is on a fresh blank in state A and the whole tape is 0 2^(4n-5) 4. The n-th left record is at step T(n) = (16^n - 1140n + 2304)/20 exactly (n=2..10). The left end is a prefix 1 followed by 2-cell digit pairs (d,f), d in {3,1}, f in {0,1}: each pair is a 4-state digit and the head returns to each level only 4 times per cycle, so 2 cells multiply time by 4. B reads only 0,1,2,4,5; B3 (halt) never reached.

### Proven claims

### Computed claims
- Shape (0 2^(4n-5) 4, state A, right edge 3n-4) and exact T(n) verified for every n=2..10 (last: n=10 at 54,975,580,934 steps).
- Recurrence T(n+1) = 16 T(n) + 855n - 1785 (n>=2).
- Within cycle n=5 the head returns to the leftmost pair 4 times (steps 3165, 15396, 27680, 39970, 52256) and, one level down, 4 times in the first phase (6182, 9250, 12324, 15394).
- Transition use over 3e6 steps: A4 and A5 used 5 times each; B reads only 0,1,2,4,5.
- bb frontier (auto): left extremes 0 (2)^(4n-5) 4 with T(n)=16T(n-1)-2640+855n, exact on only 7 terms; same x16 / slope-855 structure as the verified law T_left(n)=(16^n-1140n+2304)/20. ChatGPT's constant form T(n+4)=16T(n)+855 is not reproduced.

### Open claims
- Not shown that the n -> n+1 step holds for all n.
- Not shown that B can never read a 3 (3s are present throughout the tape).
- FAR-style closed set with k-gram window automata (left k=2..7, right k=2..5) FAILS: halting is reachable in all 24 combinations, so the invariant is not a local-window property.

### Next steps
- State the level-by-level macro rule for the 4-state digit pairs and prove it by induction on the number of pairs.
- Show by the same induction that B never reads a 3.
- Formalise in Rocq with the skeleton of machine 77045.
- Alternative: FAR DFA with phase/parity states on the left side.

### Horizon log
- 2026-10-28 · 34000000000.0 steps · This session only reached 3.4e10 (counter engine shares CPU); law still verified to n=10 only. T(11) = 879,609,301,709 not tested. Halt symbol 3 is a long-lived digit (111M writes in 1e9 steps, lifetimes up to 4e8). A4 and A5 used 8 times each.
<!-- /BB:OBSERVATIONS -->

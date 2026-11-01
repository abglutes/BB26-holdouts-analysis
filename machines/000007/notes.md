# Machine #7 — `1RB3LA---1LA1RA1LA_2LA0RA3LB4RB5LA3RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Tape = a left translated block (144)^a, a 0, a long periodic block (113)^b, and a short irregular word over {1,3} at the right end. Both edges grow ~sqrt(t) (left -24544, right 36597 at 3e9 steps). Left-record gaps rise by ~12 per record with small bounded irregularity (g[i+2]-g[i] in {14,16,24,26}). Right-record gaps come as (1, X_k) with X_k ~ 13.36(k+1) or ~26.7(k+1): the choice follows an irregular 1/2 sequence (not Sturmian; runs of 1s have even lengths), and X_k is NOT a clean linear function of k on either branch (residual +-290 at k~5000). No exact law found. Halt cell A2 never read in 3e9 steps.

### Proven claims

### Computed claims
- No halt; A2 never read in 3e9 steps; transition A5, B0, B2, B4, B5 used rarely (<2e4 times).
- Right records come in pairs (gap 1) followed by X_k; X_k/(k+1) in {~13.36, ~26.7} for all k>~1000.
- Doubling sequence has 34% density of 2s, runs of 1s all even length (2..24), runs of 2s 1..10; windows not balanced (not Sturmian).
- Left record gaps: bounded second differences of gap sequence.

### Open claims
- Nothing proven; no exact law for X_k.
- The irregular right tail may encode a Collatz-like map; unproven.
- k-gram FAR (kL,kR<=8): halting reachable in all 49 combinations.

### Next steps
- Trace one right-gap cycle symbolically: relate the irregular {1,3} tail word to the 1/2 branch sequence (likely a carry/return-map like #1).
- Check whether the branch sequence is a deterministic function of the tail word (derive the return map), then try a bouncer/translated-cycler decider on the left block.
- Run longer (C simulator) to test persistence of 13.36/26.7 constants.

### Horizon log
- 2026-10-28 · 228000000000.0 steps · Run to 2.28e11 steps (75x), A2 unread; rare transitions still firing at sqrt rate (A5 1.1e5, B5 5.3e4). Halt symbol 2 is local: every one of 14,940 writes lives exactly 4 steps (max live 1), which is a real structural reduction.
<!-- /BB:OBSERVATIONS -->

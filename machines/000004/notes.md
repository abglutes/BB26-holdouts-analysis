# Machine #4 — `1RB5RA5LB2LB---0RB_2LB3LA0RB4RA1LB3RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Tape = left counter region (~(4/3)|lo| cells) followed by a long block of 0s that the head crosses once per cycle; the frontier advances 1 cell per cycle. Left-edge advances come in clusters of three. Exact quasi-polynomial laws (period 9) hold for the right extent K(n) (quadratic, leading 7/9) and step T(n) (quartic, leading 49/81) of the n-th left record, verified for n=4..3247 (6.7e13 real steps).

### Proven claims

### Computed claims
- Collapsed simulator (60 zeros kept; 2 steps per removed zero per cycle; +rem at left records) matches the full run exactly at all 8 checkpoints to k=64,000 (4.1e9 steps): steps, left edge, left-region length, hash.
- Block sizes 30, 60, 150 agree exactly at k=512,000.
- Closed forms K(n), T(n) verified at all 3,244 left records n=4..3247 (up to 6.7e13 real steps) with exact rational arithmetic.
- A4 (halt cell) never read.

### Open claims
- No symbolic proof that the quasi-polynomial laws continue.
- No proof that A never reads a 4 (4s occur in the counter region).

### Next steps
- Derive the counter rule behind the period-9 laws and prove the invariant inductively (Rocq).
- The laws suggest a deterministic quasi-linear sweep, likely decidable.

### Horizon log
- 2026-10-28 · 20900000000000.0 steps · fastsim alone reached 2.09e13 steps in 200 s (the project reached 6.7e13 with its collapsed simulator), width 4.57M, 2,425 left records, A4 unread. Halt symbol 4 is a long-lived counter digit (up to 136 live).
<!-- /BB:OBSERVATIONS -->

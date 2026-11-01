# Machine #2 — `1RB2LA4RB0LB0RB4RB_2LA5RB3RA0RA3LB---`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Tape at every right record is P . (31)^a . M . (30)^b . 3434310 with P a fixed 50-cell prefix and b = k/2 - 90 exactly. The left region is a counter incremented once per cycle; each doubling of the cycle count consumes 3 pairs of (31) as fuel (2a+|M| = 130). The fuel drained to 0 at k ~ 4.6e6 (~1.6e13 real steps); afterwards the prefix P is consumed more slowly. A collapsed simulator (validated exactly) ran to ~1e16 real steps with no halt.

### Proven claims

### Computed claims
- Collapsed simulator (keeps 40 pairs of the (30) block, charges 6 steps/pair/cycle) reproduces all 13 full-run checkpoints exactly (steps, a, |M|) to 3.87e9 real steps.
- Block sizes 40, 60, 90 agree exactly through k=2.3e7 (~4e14 steps); block size 25 FAILS (too short).
- Collapsed run reached k=1.18e8 (~1.05e16 real steps): no halt, no new left records, B5 never read.
- Fuel (31)^a drained to 0 at k~4.6e6; prefix P starts being modified at k~1e7.

### Open claims
- No symbolic proof of the counter-increment rule; extrapolation beyond the checked range is an assumption.
- Behaviour when the 50-cell prefix is exhausted is unknown; the left edge could move.
- Why B5 (needs a 5 read in state B) never occurs is not proved.

### Next steps
- Extract the counter-increment rule from the left region and simulate it directly (jump whole carries).
- Reach the prefix-exhaustion event (est. k ~ 1e9-1e13) and see what happens when P runs dry.
- Then prove the invariant inductively (Rocq).

### Horizon log
- 2026-10-28 · 200000000000.0 steps · fastsim reaches only 2.0e11 steps (k=516k, 6 left records): same as the project's notes, no halt. Halt symbol 5 (B5) is strictly local: all 25,916 writes in 2e9 steps live exactly 2 steps, max live 1. Prefix-exhaustion event (k~1e9-1e13) still not reached; a collapsed simulator is needed and was not rebuilt this session.
<!-- /BB:OBSERVATIONS -->

# Machine #77045 — `1RB5RB2LA4RA5RA1LA_2LB3RA2LB------4LA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
A permanent 2 acts as a reflecting wall; the tape between wall and left edge is a counter (top bit in {1,5}, even-position digits in {3,4,5}, odd positions 5). Each macro-step increments the counter by 1 and the total step counts give T(m+2) = 3T(m) + 14(m+1). A Rocq formalisation of the invariant and macro-steps is written but NOT compiled (no Rocq in the authoring sandbox); every lemma statement was checked on 929 instances with a Python port.

### Proven claims

### Computed claims
- Simulated to ~7e9 steps without halting; B3/B4 never read.
- T(m+2) = 3T(m)+14(m+1) verified for m<=36 (6.97e9 steps).
- Python port of the Rocq definitions passes 929 instance checks of every lemma statement (macro-steps, parity, shape lemmas).
- Brute-force check over all counter configurations n=2..11 (1,452 configs) of the macro-step rules.
- Counter model (original-repo tool `counters` 77045): block starts per parity class 18*3^k - 12k - 9 and 30*3^k - 12k - 19 (exact for 10 blocks each); same-length event gap = 2p + {0,4}.
- Pumping grammar (original-repo tool `grammar` 77045): 11 pump families (units 55 -> 53, 55 -> 35, 5 -> 5, +4 each) learned from 40,181 events (3e5 steps) reproduce all 4,094,337 events to 3e7 steps with exact step times; 1,378 rule instances x 13 random tails re-run on the machine: 0 failures.

### Open claims
- Rocq file is not machine-checked: expect small tactic/syntax errors on first compile.
- No independent verification of the pen-and-paper argument yet.

### Next steps
- Port the learned grammar (analysis/grammar.json) into the Rocq draft as the macro-step statements and compare with proofs/BB26_holdout_nonhalt.v.
- Compile proofs/BB26_holdout_nonhalt.v with Rocq and fix tactic errors.
- Have the lemma statements independently reviewed (an earlier reviewer thought there were holes).

### Horizon log
- 2026-10-28 · 65000000000.0 steps · Run to 6.5e10, B3/B4 unread; halt symbols long-lived counter digits but the macro-step rules were brute-forced in the project.
<!-- /BB:OBSERVATIONS -->

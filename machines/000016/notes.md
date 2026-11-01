# Machine #16 — `1RB0RA0LB4LA4LB4LA_2LA---3LA2RB5RB4RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Tape stays tiny: -27..26 after 6e10 steps (width ~ 2*log_2.414(t)). At every right record the tape is exactly 1 5^a 2^b 0 with the head in state B at the right end. Right-record times satisfy T(n+2)=2T(n+1)+T(n)+d(n) with d(n+2)-d(n)=-12 (verified over records 3..26, i.e. 22 records, the last five predicted before being simulated; records 22-26 come from a 6e10-step C run). Left records interleave 21-100s of steps after right ones and follow the same root 1+sqrt2 with a sign-alternating part. The only halt cell is B1, a state-B read of a 1; the unique 1 sits at the left edge and is created and erased by sweeps, but I have no invariant showing B never meets it. Run-length acceleration gives no compression (macro steps ~ steps). FAR ladders (suffix+window, k<=6: 72, k<=9: 188 abstractions) all fail: every closure reaches B1.

### Proven claims

### Computed claims
- No halt in 1e8 steps (halting check) nor 6e10 steps (C simulator); B1 never read.
- Right records 1..26: tape is 1 5^a 2^b 0 at each; T(n+2)-2T(n+1)-T(n)=d(n) with d(n+2)-d(n)=-12 for n>=2 (22 consecutive checks).
- FAR: k<=6 samples 3e3/3e4/3e5 (72) and k<=9 samples 3e4/3e5 (188): all HALT-REACHABLE.
- Run-length accelerated simulation does not compress this machine.

### Open claims
- No proof. The recurrence is empirical (26 records), not derived from the transition rules.
- No macro-rule for the sweep, so no invariant excluding the B1 read.

### Next steps
- Find the sweep macro-rule: the tape at left->right turnarounds is a short word over {0..5}; derive the return map on (a,b) of 1 5^a 2^b 0 and prove it closes.
- Prove the invariant that a state-B read of 1 never happens (candidate: the 1 is only ever exposed with A to its right).
- Then port to Rocq.

### Horizon log
- 2026-10-28 · 286000000000.0 steps · Run to 2.86e11 steps (5x). Pell recurrence T(n+2)=2T(n+1)+T(n)+d(n) now holds for 24 consecutive checks (records 1..28) with d(n+2)-d(n) = -12 exactly (two more records predicted before simulation). B1 never read. The halt symbol 1 is persistent (47 writes in 1e9 steps, lifetimes doubling up to 3.3e8), so safety still needs an invariant.
<!-- /BB:OBSERVATIONS -->

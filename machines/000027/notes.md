# Holdout #27 — analysis report (2026-10-17)

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Width grows like t^0.5 (exponent 0.500 over 2^10..2^36); at 1e11 steps min -155,092, max +219,175 (width 374,268; steps ~ 0.72 width^2). Every step-cell is a record on one side at very regular positions (right records come in pairs at cells 2k,2k+1; left records one per cell) but record times have irregular gaps (left times 5,20,45,62,99,154,219,244,295,500,... diffs 15,25,17,37,55,65,25,51,205,127,...; right times 1,10,11,32,33,82,83,132,133,194,195,344,...). Right-record tapes contain only 0..3, a 3^n prefix then periodic zones such as (333232323)^n, (233332323)^n, (30)^n with irregular lengths; the head is in A on the new blank. Usage after 1e11 steps: B5 = 0 (halt cell never read); B2 = A5 = 3,515,430,982 exactly (each 5 is written by B2 and consumed by A5, so none is on the tape at that moment). Halting analysis from the table: a 5 is written only by B2 (B reads 2, writes 5, moves left, stays B). B then reads the left neighbour: a 1 (175,977 of 176,365 cases in 5e6 steps) gives B1 = 3RA, which steps back onto the 5 in state A, and A5 = 2RA consumes it; a 0 (388 cases) gives B0 = 2LB, so that 5 is left on the tape. B reads a 5 (halt) only if a left-moving B reaches a 5 left behind, or an A that moves right (A0, A1, A4) lands on one. No law, macro-rule, or invariant found. Analysed with fastsim; no FAR/frontier tools (bb toolchain unavailable).

### Proven claims

### Computed claims
- fastsim vs naive engine: identical steps, tape extent, usage counts and record counts at 2e8 steps; fastsim alone to 1.0e11 steps (88 s): no halt, B5 never read.
- Width exponent 0.500 (checkpoints 2^10..2^36); extremes -155,092 / +219,175 at 1e11 steps; not a translated cycler (blank-sweep detector silent).
- Usage at 1e11 steps: A0 1.973e10, A1 1.758e9, A2 3.5155e9, A3 1.797e10, A4 3.5153e9, A5 3.5154e9, B0 3.5156e9, B1 2.148e10, B2 3.5154e9, B3 3.5154e9, B4 1.797e10, B5 0; B2 = A5 exactly.
- Table facts: 5 is written only by B2 and is consumed only by A5 (A reading a 5 after B1 steps onto it); halting needs B to read a 5. In 5e6 steps the cell left of a fresh 5 is read by B as 1 in 175,977 cases and as 0 in 388 cases (the 0 case leaves the 5 on the tape; the final B2 = A5 count equality shows all were later consumed at that step count).

### Open claims
- Nothing proven; no record-time law, no macro-rules, no FAR certificate (not run).
- The irregular word and zone repeat counts are unexplained; a counter or chaotic map cannot be excluded.
- No proof that a 5 left on the tape (B2 followed by B reading 0) is never reached by a left-moving B or by an A moving right.

### Next steps
- Turning-point trace (as for #24/#26) over several consecutive right records to find the update map of the zone hierarchy (unit, repeat count) between records.
- Fit the left/right record time sequences (diffs come in irregular groups of four) and test for a hidden counter or ruler-like structure.
- Prove the 5-lifecycle lemma: every 5 left behind after B2 + B0 is first met by A5 (via B1), never by B or by A0/A1/A4 (needs an invariant on the tape around the head).
- Run the FAR ladder and original-repo tool `frontier` 27 when the bb toolchain is available.

### Horizon log
- 2026-10-28 · 168000000000.0 steps · Run to 1.68e11. Key new fact: tracked symbol 5 over 3e9 steps: 106,161,456 writes, all erased, max 2 live, MAX LIFETIME 22 STEPS (106,151,783 live 2-3 steps, 9,672 live 8-15, 1 live 16-22). So the 'stranded 5' case (B2 then B0) always resolves within 22 steps: bounded, finite-state-looking. Dense tapes at 29 sampled times to 1e10 held no 5 except one transient.
<!-- /BB:OBSERVATIONS -->

Machine `1RB0RB1LA4LA0RB2RA_2LB3RA5LB4LA0LB---` (line 27 of the list), halt cell B5. Result: **undecided, validated-simulation**; no proof, no law found. Difficulty 6.8 (range 6.0-7.6), P(resolve) ~0.25, same class as #25.

## Pipeline run (PIPELINE.md v3.1)
- **Stage 1.** fastsim built from the project `fastsim.c` (re-typed copy, 873 lines; not diffed against the project copy, but its output equals the naive engine exactly, see below). `--naive` and the accelerated engine agree on steps, position, extremes, usage and record counts at 2e8 steps (min -6877, max 9875). fastsim then ran to 1.0e11 steps (88 s): no halt, B5 never read, blank-sweep (translated cycler) detector silent. Width exponent 0.500.
- **Stage 2 (FAR), 4 (frontier/writers), 5 (fmap), 7 (`bb lemma`):** not run, the `bb` toolchain is not available. Extra worksheets for #27 are empty.
- **Stage 3.** Extremes at 1e11 steps: -155,092 / +219,175 (width 374,268, steps ~ 0.72 width^2). Records occur at every cell on each side: right records come in pairs at cells (2k, 2k+1) (times 1, 10, 11, 32, 33, 82, 83, 132, 133, 194, 195, 344, ...), left records one per cell (times 5, 20, 45, 62, 99, 154, 219, 244, 295, 500, 627, ...), gaps irregular (left: 15, 25, 17, 37, 55, 65, 25, 51, 205, 127, 33, 53, 125, 105, 41, 157, 313, ...). No law fitted.
- **Stage 3/6 tapes.** Right-record tapes use only symbols 0-3: a 3^n prefix followed by hierarchical periodic zones with irregular lengths ((333232323)^n, (233332323)^n, (333233130)^n, (30)^n, ...), head in A on the fresh blank; the last zone's repeat count grows by about one per two records. No macro-rule table could be extracted: the zone hierarchy changes between records in a way that was not reduced to a finite rule set.

## Facts from the transition table and usage
- 5 is written only by B2 (`5LB`) and consumed only by A5 (`2RA`). B reads the cell left of a fresh 5 as 1 (175,977 of 176,365 cases in 5e6 steps; B1 = `3RA` steps back onto the 5, A5 consumes it) or as 0 (388 cases; B0 = `2LB` continues left, the 5 stays on the tape).
- Halting needs B to read a 5: either a left-moving B reaches a 5 left behind, or an A moving right (A0, A1, A4) lands on one. Not shown impossible.
- Usage at 1e11 steps: A0 19,726,945,388; A1 1,757,818,793; A2 3,515,507,107; A3 17,968,916,182; A4 3,515,287,933; A5 3,515,430,982; B0 3,515,551,288; B1 21,484,610,414; B2 3,515,430,982; B3 3,515,441,700; B4 17,969,059,231; B5 0. B2 = A5 exactly at this step count.

## What is not done
- No record-time law, macro-rules or closed cycle (unlike #24/#26); no hidden counter identified; no FAR certificate.
- Next: turning-point trace across consecutive right records (`tp.py`-style), fit the update map of the zone hierarchy, prove the 5-lifecycle lemma.

## Files

## Zoology update (v3.3, 2026-10-25)
- **#27**: fine family **B2** (Two-sided bouncer with periodic zones); coarse label Bouncer. Measured at 3e9 steps: width exp 0.5 (L sqrt, R sqrt); records L poly / R poly; 11 transitions used, top-2 share 0.41; halt cell read: no (budget 3e+09 steps). Records: left: no quasi-polynomial (d<=4,p<=24); right: no quasi-polynomial (d<=4,p<=24).
  - No quasi-polynomial law (2,000 records per side), sqrt width on both sides, same fingerprint as #25. The halt-writer/reader facts (only B2 writes 5, only A5 consumes it) remain the smallest checkable reduction.
  - Proof direction (family): Macro-rule table with periodic-zone parameters; the obstacle is the irregular word: first fit its update map (turning-point trace across consecutive records).
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

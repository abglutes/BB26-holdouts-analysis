# Holdout #27 — analysis report (2026-10-17)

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
New: `HOLDOUT_27_ANALYSIS.md`, `bb26_catalogue/meta/000027.json`. Updated: `bb26_catalogue/data/machines.json` and the generated `CATALOGUE.md`, `bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx`; `FILES.md`, `00_README_INDEX.md`, `PIPELINE.md`.

## Zoology update (v3.3, 2026-10-25)
- **#27**: fine family **B2** (Two-sided bouncer with periodic zones); coarse label Bouncer. Measured at 3e9 steps: width exp 0.5 (L sqrt, R sqrt); records L poly / R poly; 11 transitions used, top-2 share 0.41; halt cell read: no (budget 3e+09 steps). Records: left: no quasi-polynomial (d<=4,p<=24); right: no quasi-polynomial (d<=4,p<=24).
  - No quasi-polynomial law (2,000 records per side), sqrt width on both sides, same fingerprint as #25. The halt-writer/reader facts (only B2 writes 5, only A5 consumes it) remain the smallest checkable reduction.
  - Proof direction (family): Macro-rule table with periodic-zone parameters; the obstacle is the irregular word: first fit its update map (turning-point trace across consecutive records).
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

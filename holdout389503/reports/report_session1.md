# BB(2,6) holdouts (389503 list) — session 1 report

## Compute used
S0 direct (1e6 steps + cycler detection, whole list): 0.79 core-h. S1 deep macro k=3 (partial, 5,431 shuffled machines): 0.60 core-h. Tuning/validation: ~1.5 core-h. **Total ≈ 3 core-h of the 120 core-h budget** (not 60 wall-hours; this session could not hold background jobs that long — they were stopped once during a pause. Everything is checkpointed and restartable).

## Results
* S0 (all 389,503, direct, 1e6 steps, tcyc+bcyc): 0 halts, 0 cyclers/translated cyclers.
* Samples: direct 2e7 steps (1,500), macro k=1..8 @3e5 iterations (3,000 each), hashlife @1 s (300), inductive engine k=2 @0.5 s (653): 0 decisions each.
* Deep macro (3e7 iterations, ~0.4–0.75 s/machine) is the first config with yield: ~0.35 % halts (19 in 5,431 for k=3; k=5 found a different one on the 200-sample, so a k-portfolio adds more).
* **21 halts found, all re-verified with an independent block size/offset (identical step counts and undefined cell).** See decided_halts_verified.tsv. Halt step counts 2.5e9 … 4.8e12; many cluster near 2^42 ≈ 4.398e12.
* No non-halting proofs yet on the real list.
* **Multi-undefined halt noted (NOT enumerated): id 14977 `1RB3LA5LB------2RB_2LA2LB4LA1RB5LA2RA`, halts after 4398044415309 steps at A4 (machine has 2 undefined transitions: A3, A4).**

## Engines (see README) validated against 6000 random machines (1670 halts exact) and BB(2,4) champion 3,932,963.
Observations: plain macro/hashlife/direct have ~0 yield on this list; hashlife is useless on these (counter-like, no node reuse); inductive rules fire (e.g. holdout 31027 has a proven pure counter rule (11,35)/(21) firing >10^4 times) but the machines are Collatz-like binary-counter nests whose shapes do not recur, so no level-2 closure yet.

## Next steps (resume)
1. `python3 sweep.py run --name S1_macro3 --engine macro --args "--k=3 --ms=2e7 --tms=400" --input ids:runs/shuf_all.ids` resumes S1 (≈21 h wall for full list, ~0.35 % → ~1,300 halts expected). Then k=5/k=6 offsets on undecided.
2. Best efficiency measured: ~30 decisions/core-hour for deep macro.
3. Extend ind with exponential (geometric) rule closure for tetration-class halters; add per-machine k selection.

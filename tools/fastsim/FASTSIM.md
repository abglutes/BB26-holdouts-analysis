# FASTSIM — exact accelerated simulator for BB(2,6) holdouts

Files: `fastsim.c` (engine, build: `gcc -O3 -march=native -o fastsim fastsim.c -lm`), `bbfast.py` (front end: run / triage / validate / fuzz), `tests_machines.txt` (34 catalogue machines used for validation).
Machine format is the project's (`1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA`, `---` = halt). Lines of the holdout list are 1-based.

## Exactness (the "validated-simulation" requirement)
"Accelerated" means exact: step count (u128), head position, state, dense tape, per-transition usage and the left/right record (position, step) lists are identical to a one-cell-at-a-time run. Nothing is extrapolated. `--naive` is the built-in reference engine; `bbfast.py validate|fuzz` compare fast vs naive on those fields at 777, 5000, 123456 and N steps.
Validation done: 34 catalogue machines at 5e7 steps (block engine) and 2e7 (flat/auto), 6 at 3e8; ~6,000 random machines (2-4 states, 2-6 symbols, halting cells, random initial tapes with partial periods) for every engine and block size, incl. forced frequent engine switches. Zero mismatches.
Simulation is never a proof: `halt` is an exact step count; `budget`/`timeout` prove nothing; `nonhalt_translated_cycler` (head runs through blank tape in a repeating state cycle, never turning) is a proof of that behaviour only.

## Engines (auto-selected, `--engine auto|block|flat`)
- **block**: tape = two stacks of periodic blocks (pattern, count, phase). Crossing a block costs O(1) after <= S+1 explicit periods (period-entry states are eventually periodic). Wins on bouncers/translated sweeps.
- **flat**: flat byte tape, aligned blocks of B = 2/4/8 cells; a block's stay (contents, state, entry side) is simulated once, cached, replayed with exact steps/usage. Records stay exact (block must lie inside the visited range; the exit move is recorded at its exact step). Wins on counters. B is autotuned on throw-away clones.
- Controller: probes the block engine; if it skips < 6 steps per operation it switches to flat (and re-probes every 2^30 steps).
- **Phase and autotune (v4).** Flat blocks are aligned to `x mod B == phase`; the cache is phase-independent, so only speed changes. `--phase P` forces it; by default the controller autotunes (B in 8/4/2) x (phase 0..B-1) at step 2^27 (successive halving on clones, score = minimum rate over several windows), keeps the choice unless a re-tune (at 4x or 16x the step count; total tuning <= ~12% of elapsed + 0.3 s) finds >15% better, and `--autotune 0|1` restores fixed defaults / the old 3-size tune. `--hb N` sets the cache to 2^N entries (default 18; 20/22 measured no better).

## Usage
    ./fastsim -n 1e12 -t 60 MACHINE                 # budget, wall limit
    ./fastsim -f LIST -l 24-5000 -n 1e10 -t 20 --json   # batch (what `bbfast.py triage` wraps)
    ./fastsim -n 1e9 --dump --usage --records 20 --checkpoints MACHINE
    ./fastsim --no-detect --naive ...               # reference / validation
    --tape "PATxN,..." --head H --state X           # start from a given tape
    python3 bbfast.py triage LIST 24-5000 -n 1e10 -t 20 --out triage.jsonl   # prints HALT lines to stderr
Output fields: status, steps, state, pos, min/max/width, record counts, width_exponent (fit of log width vs log t over the last half of doubling checkpoints, same idea as the project's growth-class fit), engine counters.

## Benchmarks (34 catalogue machines, 5 s cap each, 1e10 budget)
| class | machines | naive | fastsim |
|---|---|---|---|
| bouncer-like | 8 | ~0.16 Gsteps/s | 8 - 290 Gsteps/s effective (1e10 steps in 0.03 - 1.3 s) |
| counter-like | 26 | ~0.16 Gsteps/s | 0.25 - 0.8 Gsteps/s (≈2-5x naive; block-only engine was 0.05) |
Counter-like machines remain the bottleneck: expect ~1e10 steps in 15-40 s, not 1e12.

## v4 benchmarks (2026-11-14, 2 cores, 34 test machines, equal 8 s wall, `-n 1e30`)
| | original fastsim | v4 | note |
|---|---|---|---|
| geometric-mean steps reached | 1.00 | **1.54x** | all 34 |
| counter-like (26) | 1.00 | **1.78x** | 11 machines >= 1.2x, 2 below 0.9x (noise/tuning cost); best #26 of the test file 25.2x, #10 7.6x, #33 8.8x, #16 5.5x, #3 4.6x |
| bouncer-like (8) | 1.00 | 0.96x | block engine unchanged |
Forced flat grid (4e8 steps, all 14 (B,phase)): phase gives a further 1.55x geometric mean over the best phase-0 size, max 20x (#26); B=8 beats the old K=6 default B=4 on most machines. Single timing runs on a shared 2-core box: expect a few % noise. Machine 3 shows the main hazard (bursty regimes make a clone window overstate a config, 12.7 G/s measured vs 0.3-0.5 G/s real); hysteresis plus re-tuning bound the damage to about 10%.
Exactness checks for v4: 14 (B,phase) x 34 machines at 3e6 vs `--naive`; 1,200 fuzz cases (forced phases/sizes, `--hb 8..12` to force evictions, forced engine switches); 6 machines at 8e8 through the autotuned path: 0 mismatches.

## smartsim.py / `bb stage smart`
Classifies (block-engine skip per operation: >= 6 bouncer-like), runs fastsim auto for the time given, and fits LEADS: sweep-start steps and sweep lengths from `--records` are fitted with an exact Berlekamp-Massey recurrence on the first 2/3 and must predict the last 1/3 exactly (order <= 1/4 of the data, <= 120 sweeps). A lead is evidence for which closed form to look for, never a verdict. `--race` (successive halving over block/flat arms in short slices) is opt-in because it measured worse than plain auto (log10 reach 0.1-0.7 behind on the first 8 machines, `FASTSIM.md` v4 benchmarks).

## Limitations
- Counters get a constant-factor speedup, not an asymptotic one. A Hashlife-style or rule-induction layer would be the next step (not done; neither is a block size above 8, because the cache key is a single u64 word).
- Flat engine limited to tape width <= 2^26 cells (falls back to block engine). Pattern period <= 64, <= 8 states, <= 16 symbols.
- Wall-clock timeout (`-t`) is checked between chunks, so steps at timeout vary.

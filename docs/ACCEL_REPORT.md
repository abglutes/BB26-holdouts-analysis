# Accelerator toolkit report (2026-11-16)

Tools: `tools/accel/` (explainers: `tools/accel/ACCEL.md`). Scope: machines #1-#54 minus the 11 proven ones (#14, 17, 24, 26, 28, 29, 33, 38, 42, 43, 52) = 43 undecided machines.
Nothing here decides any machine. No halt and no `nonhalt_*` status occurred in any run.

## 1. What was built
| tool | idea | status |
|---|---|---|
| `hl` | exact 1-D HashLife (hash-consed tape tree, memoised "run until head leaves node") | validated |
| `cas` | exact Cascade (fixed head windows, memoised; asymmetric windows, multi-level windows with adaptive promotion, Brent cycle test) | validated vs naive on a few machines only (see 3) |
| `msim` | non-inductive macro simulator (block k, offset, RLE, chain steps, translated-cycler detection, auto k/off) | validated |
| `rulejump.py` | machine-specific rule accelerators #49, #51, #53, #54 (any step to 1e100, exact integers) | rules re-verified vs fastsim; beyond range = `rule-extrapolated` |
| `accel.py bench.py bench_report.py crosscheck.py maxrun_accel.py make_report.py` | front end, equal-wall benchmark, independent exactness check, horizon runs | |
Not done (stated plainly): (a) Ligocki's Quick_Sim / `quick_sim.cpp` source could not be read in this session (wiki page only); `msim` implements its non-inductive core as described (fixed-block macro machine, tape compression, chain/shift steps) and **none** of its inductive rule prover (L1/L3 rules) or exponent arithmetic; "enumerate" was not implemented. (b) Machine-specific accelerators exist for 4 machines (rule-jump) plus per-machine tuned engine/parameters for all 43 (table below); no new hand-built accelerator for the other machines. (c) Cascade `--levels` promotion and window shapes were only lightly tuned.

## 2. Exactness evidence
* `hl --check`, `cas` (CAS_CHECK), `msim --check`: tape+state+position against the naive stepper (spot checks).
* `crosscheck.py`: tool run to its exact step count T, then `fastsim --dense` to exactly T steps; tape, state and head position compared. **287 checks OK, 0 mismatches, 57 skipped** (fastsim too slow for the T reached, or hl leaf cap) over all 43 machines, tools hl3, hl5, msim (auto), msim k=4, budgets 1e7 and 3e8 (T up to ~1e10).
* `rulejump.py check M --grid --orbit`: #49 13 configs + 14 snapshots, #51 60 + 11, #53 231 + 12, #54 440 + 12: 0 mismatches. These grids exceed the repo's earlier ranges for #49 (m<=25 vs 15) and #54 (m,b<=13 incl. Y inputs). #51 (1,0) is the known degenerate input, excluded.
* Bugs found and fixed on the way: hl timeout/memory stops reported a bogus head position (now only on clean stops); hl leaf cap is a cap, not a loop proof (status `leafcap`); fastsim's `PATxN` display means N *cells*, not repetitions (my parser was wrong, `--dense` is the reliable comparator).
* Cascade was validated against naive on #1 and #49 only; use `CAS_CHECK=1` before trusting new parameters.

## 3. Equal-time benchmark (6 s per tool per machine, steps reached; log10)
HashLife leaf 3/5 (hl3/hl5), Cascade k=6 and levels 3,6,9 (cas6/cas9x), macro sim with auto (k,off) (msim; tuning ~5 s not counted), fastsim baseline. Caveat: one run each, two jobs sharing 2 cores, so small differences are noise.

| # | class | log10 fastsim | log10 hl3 | log10 hl5 | log10 cas6 | log10 cas9x | log10 msim | best | best/fastsim | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Collatz-like piecewise-affine return map (ch | 11.5 | 10.3 | 10.3 | 9.3 | 8.8 | 12.3 | msim | 7.02 |  |
| 2 | Bouncer plus slow logarithmic counter (hiera | 9.7 | 11.9 | 11.7 | 9.5 | 9.2 | 16.0 | msim | 1.99e+06 |  |
| 3 | Exponential-time hierarchical counter (4-sta | 9.6 | 9.5 | 9.6 | 11.0 | 10.7 | 9.8 | cas6 | 24.1 |  |
| 4 | Bouncer with a square-root-sized counter (st | 11.6 | 12.0 | 12.0 | 9.3 | 9.1 | 12.8 | msim | 13.7 |  |
| 5 | Exponential-time counter with Fibonacci-type | 9.8 | 11.6 | 7.9 | 10.2 | 9.7 | 9.6 | hl3 | 65.7 |  |
| 6 | Bouncer driven by a hierarchical (base-4-lik | 9.9 | 11.9 | 11.9 | 9.8 | 9.3 | 9.6 | hl5 | 122 |  |
| 7 | Two-sided bouncer with a chaotic right-end t | 9.8 | 9.3 | 9.3 | 9.6 | 9.4 | 9.6 | fastsim | 1 |  |
| 8 | Nested counter | 9.8 | 11.8 | 11.5 | 9.5 | 9.2 | 9.9 | hl3 | 87.1 |  |
| 9 | Two-sided bouncer with a chaotic history wor | 9.9 | 10.8 | 10.7 | 9.4 | 9.0 | 9.9 | hl3 | 8.4 |  |
| 10 | Frozen-left base-4 counter, exponential time | 9.6 | 14.6 | 7.9 | 10.3 | 9.3 | 9.9 | hl3 | 1.04e+05 |  |
| 11 | Frozen-left base-3 counter, exponential time | 10.0 | 13.2 | 8.2 | 10.4 | 10.3 | 10.0 | hl3 | 1.45e+03 |  |
| 12 | Frozen-left binary counter, exponential time | 9.9 | 16.1 | 12.5 | 9.9 | 9.8 | 9.8 | hl3 | 1.65e+06 |  |
| 13 | Quadratic bouncer with a 2-adic (ruler-funct | 14.9 | 11.9 | 11.8 | 9.3 | 9.1 | 16.4 | msim | 35.2 |  |
| 15 | Two-sided bouncer | 9.9 | 12.1 | 12.0 | 9.7 | 9.5 | 9.5 | hl3 | 170 |  |
| 16 | Log-width nested counter (Pell-type) | 9.5 | 10.2 | 7.7 | 11.0 | 9.4 | 9.9 | cas6 | 31.1 |  |
| 18 | Nested self-similar bouncer | 9.8 | 11.8 | 11.9 | 9.8 | 9.3 | 9.5 | hl5 | 113 |  |
| 19 | Nested counter | 9.7 | 15.6 | 15.5 | 10.3 | 9.5 | 9.4 | hl3 | 8.71e+05 |  |
| 20 | Hierarchical (self-similar) counter | 9.3 | 13.8 | 14.1 | 12.0 | 10.7 | 9.7 | hl5 | 6.55e+04 |  |
| 21 | Two-sided sweeper with exponential time skel | 10.1 | 10.6 | 8.7 | 9.9 | 9.2 | 9.8 | hl3 | 3.24 |  |
| 22 | Cubic-time two-sided bouncer | 11.5 | 10.5 | 10.3 | 9.3 | 8.8 | 12.4 | msim | 7.71 |  |
| 23 | Frozen-left nested ternary counter, exponent | 10.5 | 12.9 | 14.4 | 11.5 | 10.1 | 10.2 | hl5 | 6.85e+03 |  |
| 25 | Sqrt-width two-sided bouncer | 9.8 | 11.6 | 11.6 | 9.7 | 9.3 | 9.6 | hl5 | 53.3 |  |
| 27 | Sqrt-width two-sided bouncer | 9.8 | 11.5 | 11.3 | 9.7 | 9.3 | 9.5 | hl3 | 46.6 |  |
| 30 | Log-width nested Fibonacci-type counter; exa | 9.8 | 9.9 | 8.1 | 9.9 | 9.6 | 9.7 | cas6 | 1.24 |  |
| 31 | Rotor-router counter | 9.8 | 12.0 | 12.0 | 9.6 | 9.1 | 9.6 | hl5 | 150 |  |
| 32 | Log-width nested ternary counter; right-edge | 9.3 | 9.0 | 11.5 | 10.8 | 10.0 | 9.5 | hl5 | 168 |  |
| 34 | Log-width hierarchical counter | 9.6 | 9.0 | 10.2 | 11.5 | 10.7 | 9.4 | cas6 | 81.3 |  |
| 35 | Bounce-counter | 9.9 | 11.7 | 11.5 | 9.9 | 9.4 | 9.6 | hl3 | 76.2 |  |
| 36 | Log-width counter | 9.6 | 10.1 | 7.9 | 10.1 | 9.2 | 9.6 | cas6 | 3.27 |  |
| 37 | Frozen-right self-similar counter | 9.4 | 16.5 | 12.9 | 10.1 | 9.5 | 9.8 | hl3 | 1.25e+07 |  |
| 39 | Irregular sqrt bouncer | 9.7 | 8.6 | 8.6 | 9.4 | 9.0 | 9.5 | fastsim | 1 |  |
| 40 | Counter/bouncer hybrid | 14.2 | 12.1 | 11.8 | 9.3 | 9.1 | 15.9 | msim | 58.5 |  |
| 41 | Two-sided sqrt | 10.6 | 11.9 | 11.8 | 9.4 | 8.9 | 11.6 | hl3 | 20.4 |  |
| 44 | Bounce-counter | 9.9 | 12.2 | 11.8 | 9.6 | 9.5 | 9.6 | hl3 | 205 |  |
| 45 | Bounce-counter | 9.6 | 11.6 | 11.6 | 9.7 | 9.2 | 12.3 | msim | 502 |  |
| 46 | Sqrt-width left bouncer, frozen right side,  | 9.7 | 11.3 | 11.3 | 10.0 | 9.7 | 9.5 | hl5 | 37.6 |  |
| 47 | Counter | 9.2 | 12.4 | 13.1 | 11.1 | 10.4 | 10.3 | hl3 | 1.47e+03 |  |
| 48 | Counter | 9.5 | 10.3 | 8.3 | 10.0 | 9.6 | 9.6 | hl3 | 6.38 |  |
| 49 | Counter | 9.3 | 14.1 | 13.7 | 11.8 | 10.1 | 9.9 | hl3 | 6.97e+04 |  |
| 50 | Cubic-time bouncer, doubling hierarchy; left | 11.1 | 10.0 | 10.0 | 9.3 | 8.8 | 12.1 | msim | 10.3 |  |
| 51 | Bounce-counter | 14.6 | 12.0 | 11.7 | 9.3 | 8.8 | 16.3 | msim | 48.1 |  |
| 53 | Cubic-time bouncer, closed cycle G(k,k-1,1)  | 9.8 | 10.5 | 10.4 | 9.6 | 9.1 | 9.6 | hl3 | 5.05 |  |
| 54 | Cubic-time bouncer, closed cycle X(3n,n) ->  | 11.3 | 10.4 | 10.7 | 9.4 | 8.8 | 12.4 | msim | 13.5 |  |

Wins: {'msim': 10, 'cas6': 5, 'hl3': 18, 'hl5': 8, 'fastsim': 2}
  msim: n=10 median x35.2 (best x1.99e+06) vs fastsim
  cas6: n=5 median x24.1 (best x81.3) vs fastsim
  hl3: n=18 median x170 (best x1.25e+07) vs fastsim
  hl5: n=8 median x150 (best x6.55e+04) vs fastsim
  fastsim: n=2 median x1 (best x1) vs fastsim


## 4. Heuristics (what wins where; from the table, class strings of the repo)
* **Frozen-side / hierarchical / self-similar counters** (#5, 10, 11, 12, 19, 20, 23, 37, 47, 49, 6, 8, 31): HashLife, x1e2 .. x1e7 over fastsim; leaf 3 for binary/ternary counters, leaf 5 when the inner structure has period near 32 (#20, 23, 31) but leaf 5 can sit in one long leaf run (`leafcap`) or exhaust RAM (`memcap`, #16). Signal: memo hit rate high, root level stays small (6-8) while steps explode.
* **Bouncers / sweepers with long uniform runs (cubic/quadratic time)**: macro sim with chain steps (#1, 2, 4, 13, 22, 40, 45, 50, 51, 54): x7 .. x1e6. Best k is 4-6 with offsets 1,2,5, i.e. offset matters (always use `--auto`). Signal: chain_jumps >> macro iterations. HashLife is 10-100x slower here.
* **Log-width counters with short inner period** (#3, 16, 30, 34, 36): Cascade k=6, x1.2 .. x80; signal: `avg_steps_per_app` >= 25 (plateau ~1e9-1e11 steps/s). If it is < 10, use hl/msim.
* **Irregular sqrt bouncers** (#7, 39) and #21, #53: nothing beats fastsim by more than x1-5; these are the genuinely resistant ones.
* Rule of thumb when nothing is known: `accel.py probe N` (2 s race, ~15 s) then continue with the winner; HashLife is the best default for counters, `msim --auto` for anything that looks like a bouncer.
* Improvements suggested by the data: (1) HashLife with a node-count-aware memo (current memo is a plain open-addressing table, ~64 B/entry; RAM is the limit at ~1.2e7 nodes); (2) an msim that falls back to HashLife leaf blocks; (3) Cascade windows of 2^k size feeding a HashLife root (hybrid); (4) per-machine autotune of hl leaf and cas window shape (only 2-3 settings tried).

## 5. Longest exact horizon per machine (25 s, best tool; compare repo horizon)
Rows where the new horizon is lower than the repo's are machines where the repo's earlier runs were longer (400 s fastsim), not regressions. 29 machines got a higher recorded horizon (`horizon_log` entries dated 2026-11-16).

| # | tool | steps reached (25 s) | repo horizon (fastsim) | status | extra |
|---|---|---|---|---|---|
| 1 | msim | 5.718e+12 | 9.12e+13 | timeout | k=4 off=2 chain_jumps=603358588 |
| 2 | msim | 1.187e+16 | 1.19e+16 | timeout | k=4 off=1 chain_jumps=157311554 |
| 3 | cas6 | 1.526e+11 | 1.53e+11 | timeout | avg_steps_per_app=283.709 |
| 4 | msim | 1.380e+13 | 6.71e+13 | timeout | k=6 off=5 chain_jumps=9006068 |
| 5 | hl3 | 2.023e+12 | 2.02e+12 | timeout | level=8 nodes=1748852 root_width=256 |
| 6 | hl5 | 8.771e+12 | 8.77e+12 | timeout | level=21 nodes=9171636 root_width=2097152 |
| 7 | fastsim | 1.193e+10 | 2.28e+11 | timeout |  |
| 8 | hl3 | 1.599e+12 | 1.60e+12 | timeout | level=21 nodes=17825847 root_width=2097152 |
| 9 | hl3 | 1.398e+11 | 2.53e+11 | timeout | level=21 nodes=1680627 root_width=2097152 |
| 10 | hl3 | 1.145e+15 | 1.15e+15 | timeout | level=6 nodes=1981160 root_width=64 |
| 11 | hl3 | 5.095e+13 | 5.09e+13 | timeout | level=6 nodes=2797845 root_width=64 |
| 12 | hl3 | 4.452e+16 | 4.45e+16 | timeout | level=7 nodes=14603194 root_width=128 |
| 13 | msim | 2.499e+17 | 1.50e+18 | timeout | k=6 off=2 chain_jumps=999901075 |
| 15 | hl3 | 1.158e+13 | 1.16e+13 | timeout | level=23 nodes=17611022 root_width=8388608 |
| 16 | cas6 | 3.302e+11 | 3.30e+11 | timeout | avg_steps_per_app=354.114 |
| 18 | hl5 | 4.732e+12 | 4.73e+12 | timeout | level=22 nodes=2091072 root_width=4194304 |
| 19 | hl3 | 1.016e+17 | 1.02e+17 | timeout | level=7 nodes=9360196 root_width=128 |
| 20 | hl5 | 1.337e+15 | 1.34e+15 | timeout | level=6 nodes=6122236 root_width=64 |
| 21 | hl3 | 1.014e+11 | 4.49e+11 | timeout | level=8 nodes=16700309 root_width=256 |
| 22 | msim | 1.530e+13 | 9.37e+13 | timeout | k=6 off=2 chain_jumps=1164569550 |
| 23 | hl5 | 7.560e+14 | 7.56e+14 | timeout | level=7 nodes=9598486 root_width=128 |
| 25 | hl5 | 1.647e+12 | 1.65e+12 | timeout | level=21 nodes=6979822 root_width=2097152 |
| 27 | hl3 | 1.894e+12 | 1.89e+12 | timeout | level=21 nodes=17747901 root_width=2097152 |
| 30 | cas6 | 2.913e+10 | 1.48e+11 | timeout | avg_steps_per_app=26.904 |
| 31 | hl5 | 1.178e+13 | 1.18e+13 | timeout | level=22 nodes=1291718 root_width=4194304 |
| 32 | hl5 | 3.621e+12 | 3.62e+12 | timeout | level=6 nodes=5195737 root_width=64 |
| 34 | cas6 | 4.591e+11 | 4.59e+11 | timeout | avg_steps_per_app=445.819 |
| 35 | hl3 | 4.011e+12 | 4.01e+12 | timeout | level=21 nodes=16946059 root_width=2097152 |
| 36 | cas6 | 4.539e+10 | 1.47e+11 | timeout | avg_steps_per_app=44.125 |
| 37 | hl3 | 1.020e+17 | 1.02e+17 | timeout | level=7 nodes=17748892 root_width=128 |
| 39 | fastsim | 1.961e+10 | 1.00e+11 | timeout |  |
| 40 | msim | 9.959e+16 | 3.11e+17 | timeout | k=6 off=2 chain_jumps=631662372 |
| 41 | hl3 | 7.349e+12 | 7.35e+12 | timeout | level=22 nodes=10402106 root_width=4194304 |
| 44 | hl3 | 9.492e+12 | 9.49e+12 | timeout | level=22 nodes=17749004 root_width=4194304 |
| 45 | msim | 2.154e+12 | 2.15e+12 | timeout | k=6 off=5 chain_jumps=1313339 |
| 46 | hl5 | 1.955e+12 | 1.95e+12 | timeout | level=21 nodes=10360192 root_width=2097152 |
| 47 | hl5 | 3.631e+14 | 3.63e+14 | timeout | level=6 nodes=1246197 root_width=64 |
| 48 | hl3 | 2.304e+12 | 2.30e+12 | timeout | level=7 nodes=14537371 root_width=128 |
| 49 | hl3 | 1.251e+14 | 1.25e+14 | timeout | level=7 nodes=9044947 root_width=128 |
| 50 | msim | 8.009e+12 | 3.66e+13 | timeout | k=6 off=5 chain_jumps=1007243718 |
| 51 | msim | 2.600e+17 | 7.77e+17 | timeout | k=6 off=2 chain_jumps=1019910329 |
| 53 | hl3 | 1.160e+11 | 1.16e+11 | timeout | level=14 nodes=17736770 root_width=16384 |
| 54 | msim | 1.695e+13 | 6.38e+13 | timeout | k=6 off=5 chain_jumps=686301917 |


## 6. Rule-jump horizons (conditional on the verified rules; NOT simulation)
```
T=1e+12: #49: i=18 w=39; #51: i=11 w=932099; #53: i=9082 w=18169; #54: i=14417 w=28836
T=1e+18: #49: i=28 w=59; #51: i=16 w=954437220; #53: i=908557 w=1817119; #54: i=1442244 w=2884491
T=1e+30: #49: i=48 w=99; #51: i=25 w=2.50199e+14; #53: i=9085602961 w=18171205927; #54: i=14422495697 w=28844991396
T=1e+60: #49: i=98 w=199; #51: i=50 w=2.81700e+29; #53: i=90856029641606981408 w=1.81712e+20; #54: i=144224957030740835793 w=2.88449e+20
T=1e+100: #49: i=164 w=331; #51: i=84 w=8.31432e+49; #53: i=1957433820584431808088753664644349 w=3.91486e+33; #54: i=3107232505953858883348989159152598 w=6.21446e+33
```
`i` = first-arrival index (left record), `w` = tape width at that configuration. E.g. #53 and #54 at 1e100 steps have width ~4e33 / 6e33; #49 and #51 have only a few hundred / 84 records. Reproduce: `python3 tools/accel/rulejump.py at 53 1e100`.

## 7. Other findings
* Record horizons by exact simulation beyond 1e15: #12 4.5e16 (HashLife, root width only 128 cells), #19 1.0e17, #37 1.0e17, #10 1.2e15, #20 1.3e15, #47 3.6e14, #49 1.25e14. No halt. These are all frozen-side counters, consistent with their repo classification; the tiny root level shows their tape never needs more than a few hundred cells at these step counts (log width).
* #2 reached 1.2e16 and #13 2.5e17 with the macro sim in 25 s; #13 and #51 repo horizons (1.5e18, 7.8e17) come from 400 s runs and were not exceeded.
* Next: proof use. HashLife's memo table for the frozen-side counters is a ready source of first-arrival rules (node results) for #10/#12/#19/#37; the rule-jump layer could be extended to those once their rules are fixed in notes.

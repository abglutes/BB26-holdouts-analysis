# tools/accel -- accelerator toolkit (HashLife, Cascade, macro sim, rule-jump, portfolio)

All tools are exact (no extrapolation) except `rulejump.py`, which is explicitly rule-based and labelled `rule-extrapolated`.
Machine format = project format (`1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA`, `---` halt). C tools: `gcc -O3 -march=native -o X X.c` (or `python3 accel.py build`).
Existing general engine: `tools/fastsim/fastsim` (block + flat engine). Use `accel.py probe N` to race everything on one machine.

| tool | what it is | wins on | exactness check |
|---|---|---|---|
| `hl` | **1-D HashLife**: tape = hash-consed binary tree of 2^k-cell nodes; `res(node, edge, state)` = run until the head leaves the node, memoised; root doubles when the head leaves it. | machines whose tape has repeated sub-structure at many scales: frozen-side counters, hierarchical/self-similar counters, sqrt bouncers (hl3 x1e2 .. x1e7 over fastsim) | `hl --check` (naive), `crosscheck.py` (fastsim `--dense`, tape+state+pos) |
| `cas` | **Cascade**: fixed window `[head-kl, head+kr]`, memo `(window,state)->(window,exit,steps)`; multi-level windows with adaptive promotion; window cycle (Brent) = rigorous non-halt | log-width counters with a short inner period (#3, 16, 30, 34, 36): avg steps/application >> 10 | `CAS_CHECK=1 cas ...` (naive) |
| `msim` | **non-inductive macro simulator**: block size k, alignment offset, run-length tape, chain (shift) steps, translated-cycler detection, auto (k, off) tuning | bouncers/translated sweeps with long uniform runs (#1, 2, 4, 13, 22, 40, 45, 50, 51, 54: 7x .. 1e6x) | `msim --check` (naive), `crosscheck.py` |
| `rulejump.py` | **machine-specific rule accelerators** for #49, #51, #53, #54: jump along the grid-verified first-arrival rules to any step (1e100) with exact integers; re-verifies rules and orbit snapshots against fastsim | the 4 machines with explicit rule families | `rulejump.py check M --grid --orbit` |
| `accel.py` | front end: build, probe (2 s race of all tools), run, validate | everything | `accel.py validate` |
| `bench.py`, `bench_report.py`, `crosscheck.py`, `maxrun_accel.py` | equal-wall-time benchmark, report, independent exactness check, longest-horizon runner | | |

## HashLife (`hl`)
`./hl -n STEPS -t SECS [--leaf L (<=6, default 3)] [--maxnodes N] [--maxlevel K] [--check] [--rle] [--dump] [--json] MACHINE`
* Node of level k = 2^k cells; leaf level <= L is simulated directly (cells decoded to a byte array), higher levels combine the two children (the head can bounce between them; every child call is memoised).
* Result memo key = (node, entry side, state) -> (new node, exit state, exit side, steps as u128). Halting returns exit side 2.
* Root = pair (X,Y); when the head leaves the pair the pair is wrapped with a blank node of the same level (root width doubles).
* GC: when `--maxnodes` is exceeded the live tree is copied into fresh tables and the memo is cleared. Time limit is checked inside the recursion (a single root exit can take long).
* Granularity: it only stops at root exits, so the reported step count can exceed `-n` by a large factor (the exact count is reported; use it for cross-checks).
* Parameters worth varying: `--leaf` (3 or 5 best; 5 can sit inside a long leaf simulation: status `leafcap` means the 3e9-step leaf cap was hit, NOT a proven loop), `--maxnodes` (RAM).
## Cascade (`cas`)
`./cas --k K | --kl a --kr b | --levels 3,6,9 [--promote H] [--cap N] [--maxent N] -n STEPS -t SECS MACHINE`
* Window w cells packed in a 64-bit key (w*ceil(log2 nSym)+stateBits <= 64, so k<=9 for 6 symbols).
* `--levels`: several window sizes; the biggest is tried first, misses are computed at the smallest, an entry hit `--promote` times also seeds the bigger windows at that spot (adaptive expansion of the windows, the idea in the forum post).
* A window run that does not leave within `--cap` steps is tested with Brent; a cycle => `nonhalt_window_cycle` (rigorous, the head is trapped in a finite deterministic window).
* Heuristic: `avg_steps_per_app` (printed) predicts the speedup; ~25 steps/application ~ 1e9 steps/s.
## Macro simulator (`msim`)
`./msim [--k K --off O | --auto KMAX] [--no-chain] -n STEPS -t SECS [--check] [--rle] MACHINE`
* Block of k cells (`--off` = which cell of block 0 holds the origin); tape = two stacks of (block, count) runs; macro transition per (state, block, entry side) memoised.
* Chain step: a run of n identical blocks crossed in an unchanged state = one operation (n * steps/block). Chain over the infinite blank => `nonhalt_translated_cycler` (rigorous).
* No rule induction: everything is finite simulation, so results are exact simulation, not proofs (except the two rigorous statuses).
* `--auto` probes every (k <= KMAX, off < k) for 0.25 s and keeps the best; costs ~5 s.
## Rule-jump (`rulejump.py`)
`python3 rulejump.py list | table | at M T | check M --grid --orbit`. Families: #49 `F(m)`, #51 `G(a,b)`, #53 `G(a,b,d)`, #54 `X/Y(a,b)`. Rules come from `machines/NNNNNN/proof/proof.md`; the tool turns them into a simulator that answers "tape at the last first-arrival <= T" for any T. Everything beyond the validated range is conditional on the rule holding for all parameters (the repo's open lemma) and is labelled `rule-extrapolated`.
## Reading results
`status`: budget/timeout prove nothing. `halt` must be confirmed with `fastsim --naive`. `nonhalt_translated_cycler` / `nonhalt_window_cycle` are proofs of that behaviour only. See `docs/ACCEL_REPORT.md` for benchmark data and the choice heuristics.

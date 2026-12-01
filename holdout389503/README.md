# Full-list work on the 389,503 BB(2,6) holdout list

Self-contained section: everything here concerns the 389,503-machine list of 2-state, 6-symbol holdouts
(undefined transition `---` = halt; step counts = transitions executed before the undefined cell, add 1 for the
"halt transition counted" convention). It is independent of the per-machine folders elsewhere in this repo.

**STATUS: sweeps in progress (G2, F2b, S3b still running). This README is regenerated at the end.**

## Layout
| path | contents |
|---|---|
| `STATUS.json` | machine-readable totals (decided, remaining, by sweep) |
| `sweeps/TABLE.md` | one row per sweep: parameters, coverage, results, CPU |
| `sweeps/<name>/` | `summary.json`, `decided.tsv` (machines decided by that sweep, with machine string, steps, undefined cell), `ids_covered.txt.gz` (machines the sweep actually ran on) |
| `lists/holdout_389503.txt.gz` | original list (line n = machine id n-1, 0-based) |
| `lists/current_holdout_list.txt.gz`, `current_holdout_ids.txt.gz` | machines still undecided (strings / ids) |
| `lists/decided_cumulative.tsv` | every decided machine, first decider, verification note |
| `lists/decided_by_sweep/<sweep>.tsv` | decided machines attributed to the sweep that first decided them |
| `lists/multi_undefined_halts_NOT_enumerated.tsv` | halts of machines with 2 or more undefined transitions; noted, not enumerated |
| `verification/` | configs and results of the independent re-runs of the decided machines |
| `tools/bbx/` | the accelerator suite (C++ direct, macro, hash-life engines; python inductive engine; restartable `sweep.py`) |
| `tools/run_scripts/` | queue/poll scripts, comparison scripts, and `build_section.py` which regenerates this section |
| `reports/` | the session reports |

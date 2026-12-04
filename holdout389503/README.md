# Full-list work on the 389,503 BB(2,6) holdout list

Self-contained section: everything here concerns the 389,503-machine list of 2-state, 6-symbol holdouts
(undefined transition `---` = halt). Step counts = transitions executed before the undefined cell
(add 1 for the "halt transition counted" convention). It is independent of the per-machine folders elsewhere in this repo.

## Current status
| | |
|---|---|
| holdout list | 389,503 machines |
| decided | **5,939** (5,934 halting, 5 proved non-halting) = 1.52% |
| **remaining holdouts** | **383,564** (`lists/current_holdout_list.txt.gz`) |
| halts of machines with 2+ undefined transitions | 61, collated in `lists/multi_undefined_halts_NOT_enumerated.tsv` (noted, not enumerated) |

**In progress (session 4):** full-list hash-life sweep `H1_hl2_1300` over all 383,564 undecided machines
(tests and parameter choice: `reports/report_H1_hashlife.md`; fresh-clone setup/resume: `tools/bbx/setup.sh`).

## Full-list coverage
Every machine undecided at the time was covered by at least one long-cap macro sweep:
- **F1** (k=3, 0.4 s) and **F5** (k=6, 0.6 s): whole list.
- **F2** (k=4, 0.3 s) 351,436 machines + **F2b** (same parameters) the other 35,566 undecided machines.
- **G1** (k=6 off=0, 2.5 s) the 100,567 undecided machines with tape extent >= 1000 after 1e6 steps, + **G2** (k=6 off=0, 1 s) the other 285,059.
  Together G1+G2 cover all 385,626 machines undecided before them.
- S0 is a prefilter (decides nothing; records tape extent). S1, S2, S3(+S3b), S4, S5 are targeted/early band sweeps (not full sweeps; S1 was stopped early; S3 was completed as S3b).
Full per-sweep table: `sweeps/TABLE.md`.

## Result by sweep (machines decided)
| sweep | decided | | sweep | decided |
|---|---|---|---|---|
| F1 | 184 | | G1 | 1,627 (1,626 H + 1 N) |
| F2 / F2b | 669 / 0 | | G2 | 435 H |
| F5 | 994 | | earlier band sweeps S1-S5 + tuning | 2,030 |
(Each machine is attributed to the first sweep that decided it; later sweeps re-find some of the same machines.)

## Findings
- Yield falls sharply with tape extent: G1 (extent >= 1000, 2.5 s) decided 1.62% at 69 core-h; G2 (extent < 1000, 1 s) decided 0.15% at 79 core-h. F2b and S3b (extent-agnostic leftovers at 0.3 s) decided nothing.
- Most remaining machines time out in the macro engine: they need either far longer runs or symbolic/inductive proofs. Cheap per-machine caps are exhausted; further halts need deeper time (halting times up to 1e15 steps) rather than more breadth.
- All new halts were re-run with an independent configuration (different grid offset): 2,059 of 2,062 G1/G2 decisions agree directly; the 3 exceptions (non-halt step count differs by 2 for id 382555; ids 356111 and 25603 needed offsets 4 and 3 to finish) agree on status, steps and cell.

## Layout
| path | contents |
|---|---|
| `STATUS.json` | machine-readable totals |
| `sweeps/TABLE.md` | one row per sweep: parameters, coverage, results, CPU |
| `sweeps/<name>/` | `summary.json`, `decided.tsv` (decided by that sweep: id, status, steps, undefined cell, nu, machine), `ids_covered.txt.gz` |
| `lists/holdout_389503.txt.gz` | original list (line n = machine id n-1, 0-based) |
| `lists/current_holdout_list.txt.gz`, `current_holdout_ids.txt.gz` | the 383,564 still-undecided machines (strings / ids) |
| `lists/decided_cumulative.tsv` | all 5,939 decided machines, first decider, verification note |
| `lists/decided_by_sweep/<sweep>.tsv` | decided machines attributed to the first sweep that decided them |
| `lists/multi_undefined_halts_NOT_enumerated.tsv` | halts of machines with >= 2 undefined transitions |
| `verification/` | configs and results of independent re-runs |
| `tools/bbx/` | accelerator suite: C++ direct, macro, hash-life engines; python inductive engine; restartable `sweep.py` (see its README) |
| `tools/run_scripts/` | queue/poll scripts used for the sweeps, comparison scripts, `build_section.py` (regenerates `sweeps/`, `lists/`, `STATUS.json`, `verification/` from raw results) |
| `reports/` | session reports (earlier sessions, G1 sweep) |

Regenerate: `python3 tools/run_scripts/build_section.py RUNS_DIR LIST_FILE .` (needs the raw `sweeps/*/p*.tsv`, not stored here).
Restart/extend a sweep: `python3 tools/bbx/sweep.py run --name NAME --engine macro --args "--k=6 --off=0 --ms=2e10 --tms=1000" --input ids:FILE`.

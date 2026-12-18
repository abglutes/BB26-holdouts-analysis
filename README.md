# BB(2,6) holdouts: the 389,503-machine list

Work on a list of 389,503 two-state, six-symbol Turing machine holdouts (an undefined transition `---` is the halt). Goal: decide as many as possible, either by proving a machine halts (exact step count and undefined cell) or by proving it never halts (a certificate re-checked by an independent program).

**Everything lives in [`holdout389503/`](holdout389503/README.md).** Start there.

## Where things stand
| | |
|---|---|
| holdout list | 389,503 machines |
| decided | **104,713** (7,809 halting, 96,904 proved non-halting) |
| remaining | **284,790** (`holdout389503/lists/current_holdout_list.txt.gz`) |
| floor | every remaining machine has been simulated directly and exactly for >= 2,200,000,512 steps |

Machine-readable totals: `holdout389503/STATUS.json`.

## Layout
| path | contents |
|---|---|
| `holdout389503/README.md` | status, sweep history, findings, file map |
| `holdout389503/STATUS.json` | totals by sweep |
| `holdout389503/lists/` | original list, current holdout list/ids, cumulative decided list, per-sweep decided lists, multi-undefined halts |
| `holdout389503/sweeps/` | one folder per sweep (`summary.json`, `decided.tsv`, covered ids, certificates) and `TABLE.md` |
| `holdout389503/verification/` | configs and results of independent re-runs and certificate checks |
| `holdout389503/reports/` | one report per session/sweep |
| `holdout389503/tools/` | engines (`bbx`: direct, macro, hash-life, learned FAR, shape-invariant and rule provers, checkers), sweep drivers and run scripts, user-supplied reference deciders |
| `holdout389503/tests/` | tuning and soundness pilots (not counted as sweeps) |

## Start or resume a sweep
```
bash holdout389503/tools/bbx/setup.sh /home/claude   # builds engines, list, ledger, runs/undecided.ids
```
Run scripts for the latest sweeps: `holdout389503/tools/run_scripts/run_R2.sh` (resumable) and `watchdog_R2.sh`. Details in `holdout389503/tools/bbx/README.md`.

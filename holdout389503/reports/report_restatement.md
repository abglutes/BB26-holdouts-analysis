# Pipeline restatement (2026-12-26)

**Goal:** every sweep in the pipeline has been run over all machines still open when it is reached, and each machine is credited to the first sweep that reaches it.

## Result
| | before | after |
|---|---|---|
| decided | 105,886 | **106,041** |
| halting | 8,044 | **8,199** (+155) |
| proved non-halting | 97,842 | 97,842 |
| remaining | 283,617 | **283,462** |
| halts with 2+ undefined transitions | 83 | 84 |

## Pipeline order
| sweep | setting | input | H | N | left |
|---|---|---|---|---|---|
| S0 | direct, 1e6 steps | 389,503 | 0 | 0 | 389,503 |
| F1 | macro k=3, 2e7 iterations | 389,503 | 1,336 | 1 | 388,166 |
| F2 | macro k=4, 3e7 iterations | 388,166 | 1,536 | 3 | 386,627 |
| F5 | macro k=6, 5e7 iterations | 386,627 | 1,310 | 0 | 385,317 |
| G | macro k=6, 2.2e8 iterations | 385,317 | 2,765 | 2 | 382,550 |
| H1 | hash-life, 1.3 s | 382,550 | 909 | 3 | 381,638 |
| D5 | direct, 2.2e9 steps | 381,638 | 300 | 1,460 | 379,878 |
| L1 | learned FAR | 379,878 | 0 | 81,409 | 298,469 |
| P1 | shape invariants | 298,469 | 0 | 514 | 297,955 |
| R1 | rule prover | 297,955 | 21 | 11,362 | 286,572 |
| R2 | rule prover, wider | 286,572 | 22 | 1,027 | 285,523 |
| L2 | FAR, wide window | 285,523 | 0 | 1,060 | 284,463 |
| L3 | FAR, long history | 284,463 | 0 | 63 | 284,400 |
| C1 | certificate variation | 284,400 | 0 | 938 | 283,462 |

S1-S5 are folded into F1, F2 and F5, and G1, G2 and G3 into G. The order is that of the pipeline, not of the work.

## What was run
- **Block-macro stages only needed work.** S, F and G had run piecemeal, partly under CPU timers. Each stage is now a single iteration cap with no timer (`--off=0`).
  - The F5 cap (5e7) was chosen to cover the original F5 and S5 halts (maximum 4.73e7 iterations).
  - The G cap (2.2e8) covers every G1 and G2 halt.
- **Set P** (34,838 already decided machines) and **set Q** (283,617 holdouts) were run through k=3, k=4, k=6, stopping at the first decision. Holdouts already run by G3 at k=6 were not repeated there.
- **Tape limit:** 622 machine/stage runs stopped on the engine's 1e6-run tape limit before the iteration cap. All were re-run with a 1e8 limit and reached the cap; none decided.
- **Proven non-halters that were not run:** the block engine can output N only through an in-block loop or a blank runaway. Where the block table has neither a looping entry nor a blank-forward same-state entry, no cap can give N. That covers 72,367 (k=3), 71,171 (k=4) and 71,048 (k=6) of the machines entering those stages. All other machines entering a stage were run.
- **H1, D5 and later:** no re-run needed. Every machine in each one's restated input was in the set it actually ran on (asserted). Their folders keep the run as it happened (`ids_covered`, `as_run` in `summary.json`, `decided_as_run.tsv`).

## What changed
- **155 new halts** (153 at G, 2 at F2), from 2.3e9 to 7.4e15 steps before the undefined cell, median 8.6e11. All are beyond D5's 2.2e9-step floor, as they must be.
- **Credit moved earlier:**

| from | to | halts | non-halts |
|---|---|---|---|
| D5 | G | 487 | 1 |
| H1 | G | 136 | 0 |

  Nothing moved from L1 or any later sweep. Every earlier block-macro decision is reached by F1-G with the same step count and undefined cell.

## Verification
- Every new halt was reproduced in a second configuration (other grid offset or block size). One, id 371370, needed a manual run (k=4 off=2).
- 14 older halts whose only recorded second run used the setting now credited were re-run at another offset (`verification/restate_reverify.tsv`).
- `tools/audit/check_restate.py` checks the ledger against the raw rows independently of the fold-in script.
- **Unchanged from before:** 17 H1 halts are single-run; 18 R1 and 19 R2 halts rest on certificate replay and the step counter; nothing is formally verified.

## Limits
- "Run over all machines" is about coverage. H1 is still a CPU-timed sweep (1.3 s), so how far each machine got depends on the host. So do the time budgets inside P1, R1 and R2.
- F1-G use grid offset 0 only.
- Per-stage core-hours quoted for F1-G are those of the original runs; the re-run cost about 80 core-hours more (estimated from block wall times).

## Reproducing
```
python3 -I tools/audit/restate_run.py WORKDIR $PWD        # fixed-cap runs (needs tools/bbx built)
python3 -I tools/audit/runcap_rerun.py WORKDIR $PWD       # tape-limit re-runs
python3 -I tools/run_scripts/build_restate.py .. WORKDIR  # fold in
python3 -I tools/audit/check_restate.py ..                # check
```
The raw rows are in `restate/`, so the last two steps work without re-running.

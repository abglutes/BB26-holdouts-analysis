# Full-list work on the 389,503 BB(2,6) holdout list

Self-contained section: everything here concerns the 389,503-machine list of 2-state, 6-symbol holdouts
(undefined transition `---` = halt). Step counts = transitions executed before the undefined cell
(add 1 for the "halt transition counted" convention). Runtimes too large to write out are given as `~10^^h`, decimal tetration with the
linear extension to real `h` ([definition](https://www.sligocki.com/2022/06/25/ext-up-notation.html)).

## Current status
| | |
|---|---|
| holdout list | 389,503 machines |
| decided | **108,749** (8,948 halting, 99,801 proved non-halting) = 27.92% |
| **remaining holdouts** | **280,754** (`lists/current_holdout_list.txt.gz`) |
| **uniform floor** | every remaining holdout has been run **directly and exactly for >= 2,200,000,512 steps** (sweep D5) |
| halts of machines with 2+ undefined transitions | 93, collated in `lists/multi_undefined_halts_NOT_enumerated.tsv` (noted, not enumerated) |

## Sweep history
Restated in pipeline order (2026-12-26). H = proved halting, N = proved non-halting; each machine counts for the first sweep in this order that reaches it. "Input" is the number of machines still open when the sweep is reached, and every sweep has been run over all of them. This is not strictly the order of work: F1, F2, F5 and G were completed last. Parameters are in `sweeps/TABLE.md`.

| session | sweep | method | input | H | N | core-h | left after | report |
|---|---|---|---|---|---|---|---|---|
| 1-2 | S0 | direct, 1e6 steps (records tape extent) | 389,503 | 0 | 0 | 0.8 | 389,503 | [1](reports/report_session1.md) |
| 1-3, redone | F1 | macro k=3, 2e7 iterations | 389,503 | 1,336 | 1 | 30.0 | 388,166 | [restatement](reports/report_restatement.md) |
| 1-3, redone | F2 | macro k=4, 3e7 iterations | 388,166 | 1,536 | 3 | 38.1 | 386,627 | [restatement](reports/report_restatement.md) |
| 1-3, redone | F5 | macro k=6, 5e7 iterations | 386,627 | 1,310 | 0 | 66.4 | 385,317 | [restatement](reports/report_restatement.md) |
| 3b, redone | G | macro k=6, 2.2e8 iterations | 385,317 | 2,765 | 2 | 216.7 | 382,550 | [restatement](reports/report_restatement.md) |
| 4 | H1 | hash-life, 1.3 s | 382,550 | 909 | 3 | 139 | 381,638 | [4](reports/report_H1_hashlife.md) |
| 5 | D5 | direct, 2.2e9 steps, cycler proofs | 381,638 | 300 | 1,460 | 236 | 379,878 | [5](reports/report_session5_direct2.md) |
| 6 | L1 | learned-DFA FAR | 379,878 | 0 | 81,409 | 14 | 298,469 | [6](reports/report_session6_lfar.md) |
| 7 | P1 | shape-invariant prover | 298,469 | 0 | 514 | 32 | 297,955 | [7](reports/report_session7_sip.md) |
| 8 | R1 | inductive rule prover | 297,955 | 21 | 11,362 | 5 | 286,572 | [8](reports/report_session8_rulep.md) |
| 9 | R2 | rule prover, wider budget | 286,572 | 22 | 1,027 | 37 | 285,523 | [9](reports/report_session9_rulep2.md) |
| 10 | L2 | learned FAR, wide window | 285,523 | 0 | 1,060 | 9 | 284,463 | [10](reports/report_session10_lfar_wide.md) |
| 11 | L3 | learned FAR, long history | 284,463 | 0 | 63 | 5 | 284,400 | [11](reports/report_session11_lfar_bigh.md) |
| 12 | (pilots only) | two-sided FAR | 41,000 sampled | 0 | 0 | ~15 | | [12](reports/report_session12_tfar.md) |
| 13 | C1 | certificate-variation FAR | 284,400 | 0 | 938 | 119 | 283,462 | [13](reports/report_session13_cfar.md) |
| 14 | M1 | block macro k=8 with translated-cycler detection, 3.5e8 moves | 283,462 | 725 | 852 | ~208 | **281,885** | [14](reports/report_session14_fmc_tcyc.md) |
| 15 | X1 | rule prover with group blocks and exact/formula exponents | 281,885 | 24 | 1,107 | 12 | **280,754** | [15](reports/report_session15_rulex.md) |

Core-hours for F1-G are those of the original runs they replace; the fixed-cap re-run behind the restatement took about 80 more. Original block-macro reports: [1-2](reports/report_pass1-2_F_S_sweeps.md), [3](reports/report_session3.md), [G1](reports/report_G1_sweep.md), [G2](reports/report_G2_F2b_S3b_final.md), [audit and G3](reports/report_audit_macro_coverage.md).

## Findings

### What has worked
- **A new kind of decider beats more time on an old one.** L1 decided 21.4% of its input with regular-language certificates (DFAs of 5-201 states, median 18) at 133 ms per machine. No other sweep came close.
- **Inductive rules were the second big source.** R1 decided 3.8% of its input at about 2,300 decisions per core-hour, including halts up to 4.4e37 steps.
- **A learner is limited by what it samples.** Widening the sampled tape from at most 36 to 48-64 cells (L2) found 1,060 more that the L1 settings had missed.
- **Known certificates transfer between machines** (C1): 0.33% of leftovers accept a DFA learned for another machine, reused directly or combined with a tracker of the last or maximum symbol.
- **Plain simulation still finds things, slowly.** Hash-life (H1) and direct simulation (D5) reached 909 and 300 halts that the block-macro stages do not.
- **Fixed iteration caps beat timers.** Re-run at its full cap, G also reaches 487 of the halts first found by D5 and 136 first found by H1, plus 155 that no sweep had found.

- **Cycle detection inside the block machine is a new proof source** (M1): 852 translated cyclers and similar that every earlier decider had left, plus 725 halts up to 2.2e16 from the longer k=8 run.

- **Folding repeated runs into one symbol reopens the rule prover** (X1): 1,131 decisions (24 halts) on a list that two earlier rule-prover sweeps had finished with, at about 97 per core-hour. Without the folding, the same setting reaches 39 of them.

### Simulation
- Macro block size matters little at a fixed time budget; iteration budget is the main lever. A 4.4x larger cap at k=6 (F5 to G) more than doubled the k=6 halts.
- Tape extent after 1e6 steps predicts halting: extent >= 1000 is far more likely to halt than extent below it (in the original runs, G1 1.62% against G2 0.15%). Low extent is not barren with more time: G3 halted another 0.125% of G2's leftovers.
- Halting times are heavy-tailed. G's halts have a median of 1.1e12 steps and reach 8.0e15, and hash-life found halts up to 1e37 and four beyond 2^128. The rule prover with formula exponents (X1) reaches halts up to `10^^6.76253` (id 52467).

### Diminishing or zero returns
- Repeating a method on its own leftovers falls off quickly: R2 (0.37%) after R1, L3 (0.022%) after L2.
- Two-sided FAR decided nothing in 41,000 sampled leftovers. The learned DFAs lack transitions never seen in the run, and no safe way to fill them in was found.
- In certificate variation, most mutation families (edits, merges, symbol permutations, parity and counter products) added nothing over plain reuse.
- Pilot on true leftovers only. Pilots on already-decided machines overstate yield by orders of magnitude.

### Open avenues
- A second round of certificate transfer (pilot estimate about 28 more machines), ordered by machine similarity, or with richer trackers.
- Growing-shape lemmas in the rule prover. Larger exponents are now supported (X1). A closed-set prover with case splits was sound in tests but added nothing in pilots.
- Many leftovers look Collatz-like, where fixed-shape induction is unlikely to help.

## Block-macro coverage (complete since 2026-12-26)
See `reports/report_restatement.md`.
- F1, F2, F5 and G are now one fixed setting each (iteration cap, no timer), and every machine open at each stage was run to that cap.
- The only machines not run are proven non-halters for which the setting can never output a proof (checked statically from the block table).
- The earlier piecemeal runs (S1-S5, F, G1-G3) are kept in `sweeps/history/`.
- Only grid offset 0 is part of the pipeline.
- M1 (session 14) ran k=8, offset 0, 3.5e8 moves over all machines then open.

## Verification
- **Non-halting proofs:** FAR, shape-invariant and rule-prover certificates are each re-checked by a separately written Python checker with no search. D5 cyclers are replayed by an independent C++ checker. Runaway proofs from the macro and hash-life sweeps are few (see the reports).
- **X1 certificates** are re-checked by `tools/rulex/verify_rulex.py`. Its halts rest on that replay alone; runtimes are in `sweeps/X1_rulex/halting_runtimes.tsv`, from `10^^2.19` to `10^^6.76253`; 16 of the 24 are too large to write out (final tape exponents in `halting_tapes.tsv`).
- **Halts:** most are reproduced with a second configuration or engine (status, step count and undefined cell). Exceptions:
  - 17 H1 halts are single-run.
  - 18 of R1's 21 halts and 19 of R2's 22 rest on certificate replay and the step counter only.
- **Not formally verified:** nothing has been checked in Rocq or Lean, and provers and checkers share an author.

## Process rule: publish completed sweeps
Once a sweep has completed **and** every decision has been verified (certificates re-checked by the independent checker, halts re-run by a second engine, ids/coverage and list consistency asserted), fold it in (`build_<NAME>.py`), write the report, update STATUS, TABLE and both READMEs (this one: add a history row and fold the lessons into Findings, no per-session paragraphs; the root one: the totals) and push to `main` on GitHub (`git -c push.negotiate=true push origin main`). Do not leave a finished, verified sweep only on a branch or in the session. Incomplete or unverified sweeps are not pushed as results.

## Layout
| path | contents |
|---|---|
| `STATUS.json` | machine-readable totals |
| `lists/holdout_389503.txt.gz` | original list (line n = machine id n-1, 0-based) |
| `lists/current_holdout_list.txt.gz`, `current_holdout_ids.txt.gz` | the undecided machines (strings / ids) |
| `lists/decided_cumulative.tsv` | all decided machines, first decider, verification note |
| `lists/decided_by_sweep/<sweep>.tsv` | decided machines by first deciding sweep |
| `lists/multi_undefined_halts_NOT_enumerated.tsv` | halts of machines with 2+ undefined transitions |
| `sweeps/TABLE.md` | one row per sweep: parameters, coverage, results, CPU |
| `sweeps/<name>/` | `summary.json`, `decided.tsv`, `ids_covered.txt.gz`, and certificates where the method produces them; for H1 and D5, `decided_as_run.tsv` and `ids_covered` record the run as it happened |
| `sweeps/history/` | the block-macro runs as they happened (S1-S5, F1, F2, F2b, F5, G1-G3) |
| `restate/` | raw per-machine rows of the fixed-cap re-run |
| `verification/` | configs and results of re-runs and certificate checks |
| `reports/` | session and sweep reports |
| `tools/bbx/` | engines (direct, macro, hash-life), deciders (`lfar`, `cfar`, `tfar`, `sip.py`, `rulep`, `rulep2`), checkers, `sweep.py` (see its README) |
| `tools/rulex/` | the X1 prover, its exact number type, checker, step counters (`steps_rulex.py` exact, `steps_tetr.py` tetration) and driver |
| `tools/run_scripts/` | run scripts, watchdogs and the `build_*.py` fold-in scripts |
| `tools/attached/` | user-supplied inductive deciders and a SymPy stand-in to run them |
| `tests/` | tuning and soundness pilots (not counted as sweeps) |

## Running
```
bash tools/bbx/setup.sh /home/claude   # from this folder: builds engines, list, ledger, runs/undecided.ids
```
- Latest sweep driver: `tools/rulex/drive_X1.sh` (frozen setting of `X1_rulex`, resumable; paths are those of the session host).
- Build the prover: `g++ -O3 -march=native -std=c++17 -w -o rulex rulex.cpp /usr/lib/x86_64-linux-gnu/libgmp.so.10`.
- General driver: `python3 tools/bbx/sweep.py run --name NAME --engine macro --args "--k=6 --off=0 --ms=2e10 --tms=1000" --input ids:FILE`

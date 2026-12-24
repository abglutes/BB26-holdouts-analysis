# Full-list work on the 389,503 BB(2,6) holdout list

Self-contained section: everything here concerns the 389,503-machine list of 2-state, 6-symbol holdouts
(undefined transition `---` = halt). Step counts = transitions executed before the undefined cell
(add 1 for the "halt transition counted" convention).

## Current status
| | |
|---|---|
| holdout list | 389,503 machines |
| decided | **105,886** (8,044 halting, 97,842 proved non-halting) = 27.18% |
| **remaining holdouts** | **283,617** (`lists/current_holdout_list.txt.gz`) |
| **uniform floor** | every remaining holdout has been run **directly and exactly for >= 2,200,000,512 steps** (sweep D5) |
| halts of machines with 2+ undefined transitions | 83, collated in `lists/multi_undefined_halts_NOT_enumerated.tsv` (noted, not enumerated) |

## Sweep history
In order. H = proved halting, N = proved non-halting; each machine counts for the first sweep that decided it. "Input" is the number of machines the sweep ran on. Parameters are in `sweeps/TABLE.md`.

| session | sweep | method | input | H | N | core-h | left after | report |
|---|---|---|---|---|---|---|---|---|
| 1-2 | S0 | direct, 1e6 steps (records tape extent) | 389,503 | 0 | 0 | 0.8 | | [1](reports/report_session1.md), [2](reports/report_pass1-2_F_S_sweeps.md) |
| 1-2 | S1-S5 + tuning | macro, early and band sweeps | parts of the list | 2,027 | 3 | 9.0 + tuning | 387,473 | as above |
| 3 | F1, F2, F5 | macro, k = 3, 4, 6 | whole list (F2: 351,436) | 1,846 | 1 | 122 | 385,626 | [3](reports/report_session3.md) |
| 3b | G1 | macro k=6, 2.5 s | 100,567 (extent >= 1000) | 1,626 | 1 | 69 | | [G1](reports/report_G1_sweep.md) |
| 3b | G2, F2b, S3b | macro | the rest of the list | 435 | 0 | 83 | 383,564 | [G2](reports/report_G2_F2b_S3b_final.md) |
| 4 | H1 | hash-life, 1.3 s | 383,564 | 1,045 | 3 | 139 | 382,516 | [4](reports/report_H1_hashlife.md) |
| 5 | D5 | direct, 2.2e9 steps, cycler proofs | 382,516 | 787 | 1,461 | 236 | 380,268 | [5](reports/report_session5_direct2.md) |
| 6 | L1 | learned-DFA FAR | 380,268 | 0 | 81,409 | 14 | 298,859 | [6](reports/report_session6_lfar.md) |
| 7 | P1 | shape-invariant prover | 298,859 | 0 | 514 | 32 | 298,345 | [7](reports/report_session7_sip.md) |
| 8 | R1 | inductive rule prover | 298,345 | 21 | 11,362 | 5 | 286,962 | [8](reports/report_session8_rulep.md) |
| 9 | R2 | rule prover, wider budget | 286,962 | 22 | 1,027 | 37 | 285,913 | [9](reports/report_session9_rulep2.md) |
| 10 | L2 | learned FAR, wide window | 285,913 | 0 | 1,060 | 9 | 284,853 | [10](reports/report_session10_lfar_wide.md) |
| 11 | L3 | learned FAR, long history | 284,853 | 0 | 63 | 5 | 284,790 | [11](reports/report_session11_lfar_bigh.md) |
| 12 | (pilots only) | two-sided FAR | 41,000 sampled | 0 | 0 | ~15 | 284,790 | [12](reports/report_session12_tfar.md) |
| 13 | C1 | certificate-variation FAR | 284,790 | 0 | 938 | 119 | **283,852** | [13](reports/report_session13_cfar.md) |
| audit | G3 (38 of 38 chunks) | macro k=6, 2.2e8 iterations | 187,505 | 235 | 0 | 68.3 | 283,617 | [audit](reports/report_audit_macro_coverage.md) |

## Findings

### What has worked
- **A new kind of decider beats more time on an old one.** L1 decided 21.4% of its input with regular-language certificates (DFAs of 5-201 states, median 18) at 133 ms per machine. No other sweep came close.
- **Inductive rules were the second big source.** R1 decided 3.8% of its input at about 2,300 decisions per core-hour, including halts up to 4.4e37 steps.
- **A learner is limited by what it samples.** Widening the sampled tape from at most 36 to 48-64 cells (L2) found 1,060 more that the L1 settings had missed.
- **Known certificates transfer between machines** (C1): 0.33% of leftovers accept a DFA learned for another machine, reused directly or combined with a tracker of the last or maximum symbol.
- **Plain simulation still finds things, slowly.** Hash-life (H1) and direct simulation (D5) reached halts and cyclers that earlier macro sweeps had not.

### Simulation
- Macro block size matters little at a fixed time budget; iteration budget is the main lever, and yield flattens after about 2 s per machine.
- Tape extent after 1e6 steps predicts halting: extent >= 1000 is far more likely to halt than extent below it (G1 1.62% against G2 0.15%). Low extent is not barren with more time: G3 halted another 0.125% of G2's leftovers.
- Halting times are heavy-tailed. The F sweeps' halts have a median of 2.0e12 steps, and hash-life found halts up to 1e37 and four beyond 2^128.

### Diminishing or zero returns
- Repeating a method on its own leftovers falls off quickly: R2 (0.37%) after R1, L3 (0.022%) after L2.
- Two-sided FAR decided nothing in 41,000 sampled leftovers. The learned DFAs lack transitions never seen in the run, and no safe way to fill them in was found.
- In certificate variation, most mutation families (edits, merges, symbol permutations, parity and counter products) added nothing over plain reuse.
- Pilot on true leftovers only. Pilots on already-decided machines overstate yield by orders of magnitude.

### Open avenues
- A second round of certificate transfer (pilot estimate about 28 more machines), ordered by machine similarity, or with richer trackers.
- Larger exponents and growing-shape lemmas in the rule prover.
- Many leftovers look Collatz-like, where fixed-shape induction is unlikely to help.

## Block-macro coverage (audited 2026-12-22)
See `reports/report_audit_macro_coverage.md`.
- The S, F and G sweeps ran piecemeal, but no leftover was skipped at k=3, k=4 or k=6 up to 600 ms (per the recorded id lists).
- The original long k=6 run was **not** one setting: 96,347 leftovers had 2.5 s (G1), 187,505 only 1 s (G2).
- All 5,939 block-macro decisions were re-run and reproduce.
- **G3 closed that gap** (2026-12-23/24): all 187,505 G2-only leftovers run for 2.2e8 iterations, 235 new halts.
- Caveat: the 96,347 G1 leftovers still rest on G1's 2.5 s timer, whose iteration reach was not recorded.

## Verification
- **Non-halting proofs:** FAR, shape-invariant and rule-prover certificates are each re-checked by a separately written Python checker with no search. D5 cyclers are replayed by an independent C++ checker. Runaway proofs from the macro and hash-life sweeps are few (see the reports).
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
| `sweeps/<name>/` | `summary.json`, `decided.tsv`, `ids_covered.txt.gz`, and certificates where the method produces them |
| `verification/` | configs and results of re-runs and certificate checks |
| `reports/` | session and sweep reports |
| `tools/bbx/` | engines (direct, macro, hash-life), deciders (`lfar`, `cfar`, `tfar`, `sip.py`, `rulep`, `rulep2`), checkers, `sweep.py` (see its README) |
| `tools/run_scripts/` | run scripts, watchdogs and the `build_*.py` fold-in scripts |
| `tools/attached/` | user-supplied inductive deciders and a SymPy stand-in to run them |
| `tests/` | tuning and soundness pilots (not counted as sweeps) |

## Running
```
bash tools/bbx/setup.sh /home/claude   # from this folder: builds engines, list, ledger, runs/undecided.ids
```
- Latest sweep driver: `tools/bbx/run_C1.sh` (resumable; its header lists the inputs it needs).
- General driver: `python3 tools/bbx/sweep.py run --name NAME --engine macro --args "--k=6 --off=0 --ms=2e10 --tms=1000" --input ids:FILE`

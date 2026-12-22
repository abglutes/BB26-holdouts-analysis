# Full-list work on the 389,503 BB(2,6) holdout list

Self-contained section: everything here concerns the 389,503-machine list of 2-state, 6-symbol holdouts
(undefined transition `---` = halt). Step counts = transitions executed before the undefined cell
(add 1 for the "halt transition counted" convention).

## Current status
| | |
|---|---|
| holdout list | 389,503 machines |
| decided | **105,651** (7,809 halting, 97,842 proved non-halting) = 27.12% |
| **remaining holdouts** | **283,852** (`lists/current_holdout_list.txt.gz`) |
| **uniform floor** | every remaining holdout has been run **directly and exactly for >= 2,200,000,512 steps** (session 5, sweep D5) |
| halts of machines with 2+ undefined transitions | 82, collated in `lists/multi_undefined_halts_NOT_enumerated.tsv` (noted, not enumerated) |

**Session 13:** full-list sweep `C1_cfar`, a new certificate-variation FAR decider (`tools/bbx/cfar.cpp`: every known L1/L2/L3 FAR certificate, 55,480 distinct DFAs, is reused and varied against every remaining machine; the families that matter are plain transfer and products with a last-symbol / max-symbol tracker) over the 284,790 machines left after L3: **938 more proved non-halting (0.329%)**, all re-checked by `verify_lfar.py` (938/938 OK), 118.5 core-h, ~16 decisions per wall hour. Remaining: **283,852**. Pilots, single frozen setting, soundness (0 false proofs on 1,000 known halters), lessons and next steps in `reports/report_session13_cfar.md`.

**Session 12:** generalised (two-sided) FAR pilots, **no sweep run, no machine decided** (still 284,790 remaining). New decider `tools/bbx/tfar.cpp` (DFAs on both sides of the head; learned pairs, completion search, fixed windows, counterexample-guided context refinement; checker `verify_tfar.py`, 831/831 certificates OK) was piloted on 41,000 random leftovers: **0 decisions in every family; best setting 0/32,000 (95% upper bound 0.0094%, < 1.8 decisions/core-h, below the 5/hour floor)**. Diagnostic: learned DFAs are not too coarse, they need transitions never observed in the run, and no safe completion exists. See `reports/report_session12_tfar.md` (pilots, lessons, further avenues).

**Session 11:** full-list sweep `L3_lfar_bigh`, learned FAR re-run with a much longer history length (single level W=48, h=18, 1e6 steps, nmax 300; same `lfar.cpp`) over the 284,853 machines left after L2: **63 more proved non-halting (0.022%)** in 5.3 core-h (~2.7 h wall, 11.9 decisions/core-h); all certificates re-checked by `verify_lfar.py`. Pilots on 4,000-12,000 random leftovers showed every other knob (period, W 96/128, caps, short samples) decides 0. See `reports/report_session11_lfar_bigh.md`.

**Session 10:** full-list sweep `L2_lfar_wide`, the learned-FAR decider re-run with a wider sampling window (W=48/64, 1e6 steps, 5 levels; same `lfar.cpp`) over the 285,913 machines left after R2: **1,060 more proved non-halting (0.37%)** in 9.2 core-h (~4.7 h wall, 115 decisions/core-h); all certificates re-checked by `verify_lfar.py`. See `reports/report_session10_lfar_wide.md` (pilots, lessons, next steps).

**Session 9:** full-list sweep `R2_rulep2`, an iterated pass of the same rule-prover family (faster engine `tools/bbx/rulep2.cpp`, all 12 block sizes, ~5-7x budgets) over the 286,962 machines left after R1: **1,049 decided (1,027 non-halting, 22 halting, 3.7e12 to 1.7e38 steps)** in 37.2 core-h (18.8 h wall); all certificates re-checked by `verify_rulep.py`. Returns are ~80x lower per core-hour than R1. See `reports/report_session9_rulep2.md` (findings and next steps).

**Session 8:** full-list sweep `R1_rulep` (new C++ recursive inductive rule prover `tools/bbx/rulep.cpp`, a generalisation of the user-supplied `tools/attached/inductive_all.py`; checker `verify_rulep.py`) over the 298,345 machines left after P1: **11,383 decided (11,362 non-halting, 21 halting up to 4.4e37 steps)** in 2.5 h on 2 cores. See `reports/report_session8_rulep.md`, which also lists avenues for future sweeps.

**Session 7:** full-list shape-invariant-prover sweep `P1_sip` (new decider `tools/bbx/sip.py`, exact checker `verify_sip.py`) over the 298,859 machines left after L1: **514 proved non-halting**, including reference machine id 61958 (a cubic bouncer that L1 could not decide). See `reports/report_session7_sip.md`.

**Session 6:** full-list learned-FAR sweep `L1_lfar` (new non-halting decider `tools/bbx/lfar.cpp`: DFA learned from the machine's own run, then verified exactly) over all 380,268 machines: **81,409 proved non-halting**; every certificate re-checked by `verify_lfar.py`.
See `reports/report_session6_lfar.md`.

**Session 5:** purely direct sweep `D5_direct_2p2e9` (new multi-lane simulator `d2`, ~9.6e8 steps/s/thread, cap 2.2e9 steps, no macro/hashlife) over all 382,516 machines left after H1 decided 2,248 more:
787 halts (all verified by the old direct engine) and 1,461 translated/plain cyclers (all replayed by an independent C++ checker; preperiod + minimal period in `sweeps/D5_direct_2p2e9/cyclers_preperiod.tsv`).
See `reports/report_session5_direct2.md`.

**Session 4:** full-list hash-life sweep `H1_hl2_1300` over all 383,564 undecided machines decided 1,048 more (see `reports/report_H1_hashlife.md`;
fresh-clone setup/resume: `tools/bbx/setup.sh`).

## Full-list coverage
Every machine undecided at the time was covered by at least one long-cap macro sweep:
- **F1** (k=3, 0.4 s) and **F5** (k=6, 0.6 s): whole list.
- **F2** (k=4, 0.3 s) 351,436 machines + **F2b** (same parameters) the other 35,566 undecided machines.
- **G1** (k=6 off=0, 2.5 s) the 100,567 undecided machines with tape extent >= 1000 after 1e6 steps, + **G2** (k=6 off=0, 1 s) the other 285,059.
  Together G1+G2 cover all 385,626 machines undecided before them.
- **H1** (hash-life, base 2, 1.3 s, session 4): all 383,564 undecided machines after G1/G2; 1,048 decided.
- **D5** (direct, `d2`, 2.2e9 steps, session 5): all 382,516 machines undecided after H1; 2,248 decided; 380,268 simulated to the cap.
- **P1** (shape-invariant prover, session 7): all 298,859 machines undecided after L1; 514 decided.
- S0 is a prefilter (decides nothing; records tape extent). S1, S2, S3(+S3b), S4, S5 are targeted/early band sweeps (not full sweeps; S1 was stopped early; S3 was completed as S3b).
- **L1** (learned FAR, session 6): all 380,268 machines undecided after D5; 81,409 decided.
- **R1** (recursive rule prover, session 8): all 298,345 machines undecided after P1; 11,383 decided.
- **R2** (iterated rule prover, session 9): all 286,962 machines undecided after R1; 1,049 decided.
- **L2** (wide-window learned FAR, session 10): all 285,913 machines undecided after R2; 1,060 decided.
- **L3** (long-history learned FAR, session 11): all 284,853 machines undecided after L2; 63 decided.
- **C1** (certificate-variation FAR, session 13): all 284,790 machines undecided after L3; 938 decided.
Full per-sweep table: `sweeps/TABLE.md`.

## Result by sweep (machines decided)
| sweep | decided | | sweep | decided |
|---|---|---|---|---|
| F1 | 184 | | G1 | 1,627 (1,626 H + 1 N) |
| F2 / F2b | 669 / 0 | | G2 | 435 H |
| F5 | 994 | | earlier band sweeps S1-S5 + tuning | 2,030 |
| H1 (hash-life) | 1,048 (1,045 H + 3 N) | D5 (direct) | 2,248 (787 H + 1,461 N) |
| L1 (learned FAR) | 81,409 (N) | P1 (SIP) | 514 (N) |
| R1 (rule prover) | 11,383 (21 H + 11,362 N) | R2 (iterated rule prover) | 1,049 (22 H + 1,027 N) |
| L2 (wide-window learned FAR) | 1,060 (N) | L3 (long-history learned FAR) | 63 (N) |
| C1 (certificate-variation FAR) | 938 (N) | | |

(Each machine is attributed to the first sweep that decided it; later sweeps re-find some of the same machines.)

## Findings
- Session 6 (learned FAR): 21.4% of the leftover list has a regular-language non-halting proof with a DFA of 5-201 states (median 18), 133 ms/machine, 14 core-h: far the highest yield of any sweep here. These DFAs are beyond exhaustive enumeration but easy to read off the machine's own run. The 0.59% and lower yields below refer to the pre-L1 leftover list.
- Session 5 (direct): 0.59% of the leftover list is decided by exact direct simulation to 2.2e9 steps (9.5 decisions per core-hour, 236 core-h): 787 halts at 3.1e8 to 2.195e9 steps and 1,461 translated cyclers (all but one right/left-translating; preperiods up to 2.08e9 steps). These were all out of reach of the 1.3 s hash-life and the 1-2.5 s macro sweeps.
- Session 4 (hash-life): 0.27% of the leftover list halts within 1.3 s of hash-life, all beyond earlier macro reach; halt sizes up to 1e37 and four beyond 2^128 steps. 17 of the 1,048 are single-run (see report). Yield per core-hour is flat, further passes at similar cost will find less.
- Yield falls sharply with tape extent: G1 (extent >= 1000, 2.5 s) decided 1.62% at 69 core-h; G2 (extent < 1000, 1 s) decided 0.15% at 79 core-h. F2b and S3b (extent-agnostic leftovers at 0.3 s) decided nothing.
- Most remaining machines time out in the macro engine: they need either far longer runs or symbolic/inductive proofs. Cheap per-machine caps are exhausted; further halts need deeper time (halting times up to 1e15 steps) rather than more breadth.
- All new halts were re-run with an independent configuration (different grid offset): 2,059 of 2,062 G1/G2 decisions agree directly; the 3 exceptions (non-halt step count differs by 2 for id 382555; ids 356111 and 25603 needed offsets 4 and 3 to finish) agree on status, steps and cell.

## Process rule: publish completed sweeps
Once a sweep has completed **and** every decision has been verified (certificates re-checked by the independent checker, halts re-run by a second engine, ids/coverage and list consistency asserted), fold it in (`build_<NAME>.py`), write the report, update STATUS/TABLE/README and push to `main` on GitHub (`git -c push.negotiate=true push origin main`). Do not leave a finished, verified sweep only on a branch or in the session. Incomplete or unverified sweeps are not pushed as results.

## Layout
| path | contents |
|---|---|
| `STATUS.json` | machine-readable totals |
| `sweeps/TABLE.md` | one row per sweep: parameters, coverage, results, CPU |
| `sweeps/<name>/` | `summary.json`, `decided.tsv` (decided by that sweep: id, status, steps, undefined cell, nu, machine), `ids_covered.txt.gz` |
| `lists/holdout_389503.txt.gz` | original list (line n = machine id n-1, 0-based) |
| `lists/current_holdout_list.txt.gz`, `current_holdout_ids.txt.gz` | the 284,790 still-undecided machines (strings / ids) |
| `lists/decided_cumulative.tsv` | all 104,713 decided machines, first decider, verification note |
| `lists/decided_by_sweep/<sweep>.tsv` | decided machines attributed to the first sweep that decided them |
| `lists/multi_undefined_halts_NOT_enumerated.tsv` | halts of machines with >= 2 undefined transitions |
| `verification/` | configs and results of independent re-runs |
| `tools/bbx/` | accelerator suite: C++ direct, macro, hash-life engines; python inductive engine; restartable `sweep.py` (see its README) |
| `tools/run_scripts/` | queue/poll scripts used for the sweeps, comparison scripts, `build_section.py` (regenerates `sweeps/`, `lists/`, `STATUS.json`, `verification/` from raw results) |
| `reports/` | session reports (earlier sessions, G1 sweep, `report_H1_hashlife.md` with the hash-life tests and the H1 sweep) |
| `tools/attached/` | user-supplied inductive deciders, a SymPy stand-in to run them, and notes on what to reuse |
| `tests/R2_tuning/` | rulep2 speed/yield pilots, bighalt follow-up notes (not counted as sweeps) |
| `tests/R1_tuning/` | rulep pilots, soundness, step-count and mutation tests (not counted as sweeps) |
| `tests/P1_tuning/` | SIP tuning, soundness runs on known halters and random machines (not counted as sweeps) |
| `tests/L1_tuning/` | tuning sample, soundness run on known halters, replay test (not counted as sweeps) |
| `tests/H1_tuning/` | raw data and scripts of the hash-life parameter tests (not counted as sweeps) |

Regenerate: `python3 tools/run_scripts/build_section.py RUNS_DIR LIST_FILE .` (needs the raw `sweeps/*/p*.tsv`, not stored here).
Restart/extend a sweep: `python3 tools/bbx/sweep.py run --name NAME --engine macro --args "--k=6 --off=0 --ms=2e10 --tms=1000" --input ids:FILE`.

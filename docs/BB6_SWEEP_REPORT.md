# BB(6) holdout sweep, 2026-11-22/23: all simulators, all parameters, all 608 machines

**Result in one paragraph.** 608 BB(6) (6-state, 2-symbol) holdouts were run with every simulator of the project (fastsim block/flat engines, HashLife, Cascade, macro-sim) over a 99-configuration parameter grid, 25,784 exact runs, 15.6 CPU-hours (2 cores, ~12 h wall). **No machine halted, and no rigorous non-halting status (translated cycler, window cycle) occurred.** Nothing was proved. The furthest exact reach is **1.47e19 steps** (line 99, db 25821, macro-sim k=12 off=2), and 65 machines exceed 1e16 (24 exceed 1e18). Every machine reached at least 1e10 steps; 117 machines are in 1e10-1e11 (hardest for all tools).

## What was done
1. **Tool port and validation (all passed, 0 mismatches).** fastsim vs `--naive` on all 608 holdouts + 60 random 6x2 machines x 9 engine/parameter configs (2e6 steps; status, steps, state, pos, min, max, width, every usage count, records, dense tape). HashLife (leaf 3/5/6), Cascade (k 4/12/28, multi-level, asymmetric windows), macro-sim (k 1/3/6/10, chain on/off) vs the naive stepper on 192 machines at 3e5 steps and 21 holdouts at 3e7. Large-step cross-check: macro-sim (10 machines, T=1e10) and HashLife (6 machines, T=1.1e10-3.4e10) final tape+state+head identical to fastsim at the tool's exact T.
2. **New: fastsim checkpoint/resume** (`--ckpt FILE --save-every S`, atomic tmp+rename). Verified exactly: 10 holdouts to 1e9 steps with forced kills every 0.03 s (hundreds of restarts) give identical tape, usage, records to the uninterrupted run.
3. **Restartable sweep driver** (`bb6/tools/sweep.py`): append-only fsync'd ledger, deterministic job ids, torn-line tolerant, file lock. It was stopped/restarted logic-wise safe throughout; the whole campaign is in `bb6/work/ledger.jsonl`.
4. **Phases.** T0: fastsim auto, 4 s, usage+records+growth fit, all 608. S1: 24 configs x 608 machines at 1 s each (14,592 jobs): fastsim block/flat 8/4/2; HashLife leaf 3-6; Cascade k 4/8/12/16/24 and three multi-level sets; macro-sim k 1,2,3,4,6,8,10,12 (mid offset). S2: 9,931 jobs, 2 s each, neighbourhood of the winning setting of every tool family that was within 4x of the best tool on that machine (all offsets of the best macro-sim k and k+-1, chain off, HashLife leaf 2-6 and node-table sizes, Cascade k 10-30, asymmetric windows, multi-level/promotion variants, fastsim pd/thr/raccel/auto). DEEP tier 1: each machine's best configuration for +20 s (608 machines); tier 2: top 24 machines +150 s. Families clearly failing on a machine (>4x behind) were not refined, as requested.
5. Full list of every configuration, job counts, per-config medians: generated tables below and `bb6/results/tool_summary.csv`; per-machine furthest reach and class: `bb6/results/machines.csv` (608 rows).

## Findings
* **No halts / no proofs.** Both undefined cells of the two double-halt machines (lines 416, 559) stayed unread like all others.
* **Growth classes (T0):** 446 sqrt-like (t^1/2 width, bouncer-type), 95 log-width counters, 53 cubic-like (t^1/3), 8 in 0.58-0.9, 4 sub-cubic, 2 near-linear. The two near-linear and eight 0.58-0.9 machines are the unusual ones worth a manual look.
* **Which simulator wins (equal 1 s wall, S1):** HashLife 349 machines, macro-sim 150, Cascade 84, fastsim 25. By class: macro-sim dominates cubic-like (33/53), Cascade dominates log-width counters (52 vs HashLife 43), HashLife dominates sqrt-like (285/446), macro-sim next (116). fastsim alone is rarely best on 6x2 (median 1.8% of the winner).
* **Parameters:** macro-sim best block size is k=12 for most machines (137), then k=10, 13, 6; Cascade prefers the widest window (k=30: 47, k=28: 38; 30 is the 64-bit key limit); HashLife leaf 6/4/5 about equally, leaf choice moves reach by little; fastsim flat8 beat flat4/2 and block. **Several optima sit on the edge of what the tools allow** (macro-sim k<=14 was explored only as k+1 of k=12; Cascade k=30 is the limit; flat block 8 is the maximum), so larger-block macro-sim variants are the obvious next lever.
* **Furthest reach** table below. The top 40 are all sqrt-like machines run by macro-sim; the sqrt-like class has widths 6e4-2e7 at 1e13-1e19 steps, consistent with quadratic bouncers.

## Limits (stated plainly)
* Compute used is ~15.6 CPU-h, i.e. about 90 s per machine on average; per-machine "many hours" was not possible in one session. DEEP was 20 s per machine (+150 s on the top 24). Reach, not proof, is the output; exact simulation proves nothing about the future.
* 21 HashLife runs (S2/DEEP) were OOM-killed and 4 hit the node cap (`memcap`); all 21 failed DEEP lines were re-run with the best non-HashLife config. These are tool resource failures, not machine results.
* The checkpoint mechanism is validated, but the 20 s DEEP jobs rarely needed it; hl/cas/msim have no state files and restart from step 0.
* Not run: `rulejump.py` (machine-specific rules for four 2x6 machines; not applicable), the LIFE phase (symlife symbol lifetimes; implemented in the driver, not run), FAR/decider ladder of the 2x6 pipeline (not 6x2-ported).
* Step convention: steps executed before the halting read.

## Resume / extend
`cd bb6/tools; build as in bb6/README.md; python3 sweep.py run --phase DEEP --deep-secs 600` continues every machine (fastsim jobs from their checkpoints) for another 600 s; `python3 deepfix.py tier2 N SECS` re-runs the N furthest machines longer; `python3 report6.py --md ...` regenerates tables.

---
# Generated tables
# BB(6) holdout sweep: report (generated 2026-11-23 02:16:53 from `bb6/work/ledger.jsonl`)

* ledger rows (finished jobs): **25784**; wall CPU time summed over jobs: **15.6 h** (2 workers); machines: 608
* phases: DEEP=653, S1=14592, S2=9931, T0=608
* job statuses: timeout=25759, err=21, memcap=4
* **flags (halts / rigorous non-halt statuses / errors): 21**

## Flags

| flag | line | db id | machine | tool/cfg | steps | status | halt read |
|---|---|---|---|---|---|---|---|
| ERROR | 18 | 4905 | `1RB1RE_1LC1RE_---1LD_1LE0LB_0RF0LD_1RD1RA` | hl/hl5-big | None | err | None |
| ERROR | 45 | 12189 | `1RB1RF_1LC0LA_---0LD_1LE1RB_0RA0LB_1RE0RE` | hl/hl6 | None | err | None |
| ERROR | 46 | 12600 | `1RB0LF_1RC1RB_1LD0RA_1LA0LE_0LC1LC_1LE---` | hl/hl3-big | None | err | None |
| ERROR | 69 | 19219 | `1RB1LD_1RC1RE_1LA0RA_1RC0LB_0LA1RF_---1RD` | hl/hl3 | None | err | None |
| ERROR | 86 | 23160 | `1RB1RA_1RC0RE_0RD1LE_0LE---_1LF0LC_0RA1LC` | hl/hl5-big | None | err | None |
| ERROR | 101 | 25899 | `1RB1RF_1LC1LF_---1LD_1LE0RA_1RE1LB_1RD0LD` | hl/hl4 | None | err | None |
| ERROR | 141 | 36703 | `1RB0LE_0RC---_1RD0LA_1RE0RA_1LC0LF_0RC1LC` | hl/hl4-big | None | err | None |
| ERROR | 150 | 39511 | `1RB1LF_1RC1LD_1LB1LE_1LE0LD_0LA0RE_1RD---` | hl/hl6 | None | err | None |
| ERROR | 224 | 60575 | `1RB0RA_1RC1RD_1LD1LB_0RF1LE_1LE0LC_---1RA` | hl/hl6 | None | err | None |
| ERROR | 307 | 83189 | `1RB0LF_1LC1RC_0RA0LD_0LE1RE_0RF0LC_1RC---` | hl/hl3-big | None | err | None |
| ERROR | 325 | 91443 | `1RB1LD_1RC1RE_0LA1LB_0LD1LC_1RF0RA_---0RC` | hl/hl5 | None | err | None |
| ERROR | 344 | 96840 | `1RB1LC_1LC0RD_0LE1LA_---1RA_1RF0LA_0RF0RB` | hl/hl5 | None | err | None |
| ERROR | 349 | 97509 | `1RB0RA_0RC0LB_1LD1RF_1LE1RA_1RD1RB_1LA---` | hl/hl6 | None | err | None |
| ERROR | 405 | 114265 | `1RB0RA_0LC0RF_0LB1RD_1LE---_1RA0LF_1LE0RC` | hl/hl5 | None | err | None |
| ERROR | 448 | 127983 | `1RB1RD_1LC0RE_1LD1LC_1RA0LB_0RD0RF_0LC---` | hl/hl4-big | None | err | None |
| ERROR | 508 | 145825 | `1RB0LE_1LB1RC_0RF0RD_1RE0LA_1LA1RE_---0RB` | hl/hl2 | None | err | None |
| ERROR | 510 | 147121 | `1RB1LC_1LA---_1LD0LA_1RE0LE_0RF1RE_1LB1RD` | hl/hl5 | None | err | None |
| ERROR | 543 | 157488 | `1RB1LD_1RC1RF_1LA1RD_1RE0LB_---0RA_0LA1RC` | hl/hl3 | None | err | None |
| ERROR | 579 | 170561 | `1RB1LD_1LC0RC_0RF1RA_0LE1LA_1RC0LA_---0RB` | hl/hl2 | None | err | None |
| ERROR | 598 | 178401 | `1RB1RD_1LC0RE_1LD1LC_1RA0LB_0RD0RF_0RD---` | hl/hl3-big | None | err | None |
| ERROR | 602 | 180268 | `1RB1LF_1RC0RA_0RD1RA_1RE1LA_0LA---_1RF0LD` | hl/hl4-big | None | err | None |

## Reach

Machines with at least one exact run: 608 / 608. Furthest exact step count per machine = max over every tool and every parameter set (no extrapolation; `-` = not yet run).

### 40 furthest

| line | db id | machine | furthest steps | tool/cfg | phase | class (T0 growth) | width | exp |
|---|---|---|---|---|---|---|---|---|
| 99 | 25821 | `1RB0RB_1RC1RA_0LD1LC_0RA1LE_1LF0LC_---1LA` | 1.475e+19 | msim/ms-k12-o2 | DEEP | sqrt-like (~1/2) | 93518 | 0.494 |
| 479 | 136111 | `1RB0LE_0RC0RA_1LD0LC_1LA0LB_1RA1LF_---0LC` | 1.243e+19 | msim/ms-k6-o1 | DEEP | sqrt-like (~1/2) | 73031 | 0.4802 |
| 22 | 6741 | `1RB1LD_1RC0LE_1LA1RE_0LF1LA_1RB0RB_---0LB` | 1.050e+19 | msim/ms-k6-o3 | DEEP | sqrt-like (~1/2) | 91287 | 0.4489 |
| 187 | 50378 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1LA1LC_---1LA` | 9.660e+18 | msim/ms-k12-o7 | DEEP | sqrt-like (~1/2) | 104170 | 0.5455 |
| 283 | 74982 | `1RB0RD_1LC0RA_1LF1LD_0RE0LC_---1LB_1RB1RC` | 8.793e+18 | msim/ms-k10-o3 | DEEP | sqrt-like (~1/2) | 59471 | 0.4859 |
| 413 | 117020 | `1RB1LD_1RC0RC_1LD1RB_1LF0LE_0LA1LE_---1LB` | 8.770e+18 | msim/ms-k12-o1 | DEEP | sqrt-like (~1/2) | 87371 | 0.4957 |
| 516 | 148224 | `1RB1RD_1LC0LC_1RD1LB_1RF0RE_0RA1RE_---1RB` | 8.387e+18 | msim/ms-k12-o7 | DEEP | sqrt-like (~1/2) | 100406 | 0.5432 |
| 542 | 157319 | `1RB0RB_1LC1RA_0LE1LD_0RE1LF_---1LA_1LD0LC` | 8.050e+18 | msim/ms-k12-o11 | DEEP | sqrt-like (~1/2) | 9497062 | 0.4981 |
| 269 | 70977 | `1RB0LE_1RC0RF_0RD0RB_1RE0RC_1LA0LA_1RA---` | 7.931e+18 | msim/ms-k12-o8 | DEEP | sqrt-like (~1/2) | 18635443 | 0.5008 |
| 320 | 89542 | `1RB1LE_0LC0LB_1RD1LC_1RD1RA_1RF0LA_---1RE` | 7.735e+18 | msim/ms-k8-o3 | DEEP | sqrt-like (~1/2) | 22149883 | 0.4792 |
| 104 | 26463 | `1RB0LD_1LC0RD_1LA0LC_1RE0LB_1RB1RF_0LD---` | 7.200e+18 | msim/ms-k6-o3 | DEEP | sqrt-like (~1/2) | 103285 | 0.5416 |
| 56 | 15252 | `1RB0LF_1LC0LD_1RD1LB_---1RE_0RA1RE_1LA0LE` | 6.938e+18 | msim/ms-k12-o0 | DEEP | sqrt-like (~1/2) | 104303 | 0.5091 |
| 591 | 174634 | `1RB1RC_1LC1LE_1RA1RD_0RF0RE_1LA0LB_---1RA` | 6.530e+18 | msim/ms-k12-o4 | DEEP | sqrt-like (~1/2) | 12145622 | 0.5006 |
| 476 | 134470 | `1RB0RF_1LC---_1LF1LD_1RE0LD_0RC0RE_1LC1RA` | 6.517e+18 | msim/ms-k12-o6 | DEEP | sqrt-like (~1/2) | 13950996 | 0.5003 |
| 331 | 92948 | `1RB0RE_1RC---_0RD0RC_1LE1LF_1LD1RA_1RC0LF` | 6.398e+18 | msim/ms-k12-o3 | DEEP | sqrt-like (~1/2) | 14254119 | 0.5005 |
| 419 | 119593 | `1RB0RF_1LC---_1RD0LC_0RE0RD_1LF1LC_1LE1RA` | 6.151e+18 | msim/ms-k12-o6 | DEEP | sqrt-like (~1/2) | 10887172 | 0.5006 |
| 412 | 116538 | `1RB1RE_1LC1LD_---1LA_1LB1LE_0RF0RA_1LD1RF` | 6.049e+18 | msim/ms-k8-o6 | DEEP | sqrt-like (~1/2) | 14259979 | 0.4988 |
| 421 | 121010 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LC---` | 5.968e+18 | msim/ms-k10-o0 | DEEP | sqrt-like (~1/2) | 12042258 | 0.5005 |
| 75 | 21328 | `1RB---_1LC0RB_0LD0LC_1RE1RB_1RD1LF_1LA0LE` | 5.805e+18 | msim/ms-k12-o9 | DEEP | sqrt-like (~1/2) | 11239437 | 0.4999 |
| 280 | 73071 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1RA1LC_---1LA` | 5.490e+18 | msim/ms-k6-o3 | DEEP | sqrt-like (~1/2) | 102069 | 0.5431 |
| 536 | 155226 | `1RB0LD_1RC1RA_1LD0RB_1LE1LA_1RF0RC_---1RE` | 5.026e+18 | msim/ms-k6-o1 | DEEP | sqrt-like (~1/2) | 9542464 | 0.5078 |
| 303 | 82614 | `1RB---_0RC0RB_1LD1LE_1LC1RF_1RB0LE_1RA0RD` | 4.492e+18 | msim/ms-k8-o4 | DEEP | sqrt-like (~1/2) | 14344232 | 0.5003 |
| 237 | 65944 | `1RB1LC_1LA0RD_0LB1LF_1RE1LC_1LC0RB_0LA---` | 4.299e+18 | msim/ms-k12-o8 | DEEP | sqrt-like (~1/2) | 80206 | 0.5013 |
| 535 | 154944 | `1RB0RA_1LC1RA_0LD1LD_0LE0LC_1LA0LF_---1LC` | 1.792e+18 | msim/ms-k10-o6 | DEEP | sqrt-like (~1/2) | 13434172 | 0.5004 |
| 552 | 160156 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LA---` | 8.661e+16 | msim/ms-k10-o2 | DEEP | sqrt-like (~1/2) | 13377542 | 0.4989 |
| 330 | 92633 | `1RB0LF_1RC0RA_1LD0RB_0LE0LC_0LA0LC_0LB---` | 8.605e+16 | msim/ms-k6-o1 | DEEP | sqrt-like (~1/2) | 15423096 | 0.4953 |
| 293 | 77294 | `1RB0RB_0LC1RA_1RD1LC_1LA1LE_1LF0LD_---0LA` | 8.093e+16 | msim/ms-k12-o4 | DEEP | sqrt-like (~1/2) | 3993354 | 0.494 |
| 595 | 175628 | `1RB1RE_1LC1LB_1LE0LD_1LE1LC_0RF1RA_---1RA` | 7.322e+16 | msim/ms-k12-o2 | DEEP | sqrt-like (~1/2) | 8171827 | 0.499 |
| 556 | 162473 | `1RB0LC_1LA1RE_1LD1RE_1RE0LA_0RA1RF_0RB---` | 7.266e+16 | msim/ms-k12-o9 | DEEP | sqrt-like (~1/2) | 85001 | 0.4964 |
| 497 | 141950 | `1RB0LD_1RC1RF_1LA0RA_0LA0LE_1LD1LA_0RB---` | 6.794e+16 | msim/ms-k12-o7 | DEEP | sqrt-like (~1/2) | 6069249 | 0.4996 |
| 530 | 152969 | `1RB0RE_1LC1RD_1LA0LC_0RA1RF_1RD0LB_1RA---` | 6.505e+16 | msim/ms-k12-o6 | DEEP | sqrt-like (~1/2) | 76117 | 0.4739 |
| 180 | 48788 | `1RB0LB_1LC0RE_1LA1LD_0LC---_0RB0RF_1RE1RB` | 6.380e+16 | msim/ms-k10-o9 | DEEP | sqrt-like (~1/2) | 6991735 | 0.4995 |
| 36 | 9785 | `1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA` | 6.272e+16 | msim/ms-k13-o6 | DEEP | sqrt-like (~1/2) | 8308259 | 0.4993 |
| 442 | 126128 | `1RB1LC_1LC0RF_0LF1LD_0LE---_1RF1LC_1LE0RA` | 6.240e+16 | msim/ms-k12-o4 | DEEP | sqrt-like (~1/2) | 81375 | 0.4961 |
| 234 | 65352 | `1RB1RF_1RC0LD_1LB1RA_1RE1LE_0RC0LB_0RB---` | 5.958e+16 | msim/ms-k12-o5 | DEEP | sqrt-like (~1/2) | 6687788 | 0.4977 |
| 353 | 98520 | `1RB0RE_1LC0RA_0LD0LB_1RE0LB_1RF---_0RB0RC` | 5.908e+16 | msim/ms-k10-o3 | DEEP | sqrt-like (~1/2) | 6448343 | 0.5024 |
| 317 | 87254 | `1RB1RE_1LC0RA_1RD0LB_1LB1RC_1LF0RD_---0LE` | 5.679e+16 | msim/ms-k12-o1 | DEEP | sqrt-like (~1/2) | 4460665 | 0.4987 |
| 7 | 2090 | `1RB1LE_0RC1RC_0RD0RB_1RE0RF_1LA0LE_---1RB` | 5.335e+16 | msim/ms-k4-o1 | DEEP | sqrt-like (~1/2) | 10204512 | 0.4978 |
| 290 | 76238 | `1RB1LC_1LA0RD_1LB1LF_1LE1RE_0LA0RB_0LB---` | 5.123e+16 | msim/ms-k6-o2 | DEEP | sqrt-like (~1/2) | 5487791 | 0.4999 |
| 565 | 165234 | `1RB0LF_1LC1RA_0RE0RD_---1LE_1LF1RC_1LC1LA` | 5.044e+16 | msim/ms-k10-o2 | DEEP | sqrt-like (~1/2) | 5093867 | 0.5066 |

### 25 least far (the hardest for every tool)

| line | db id | machine | furthest steps | tool/cfg | class |
|---|---|---|---|---|---|
| 420 | 120990 | `1RB0RC_1LC0RB_1RE1LD_0LB0LF_---0RA_1LB1LD` | 1.362e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 108 | 27795 | `1RB1RF_1LC0RE_1LE1LD_1RE0LC_1RA1RA_1RD---` | 1.365e+10 | hl/hl3-small | log-width (counter) |
| 2 | 696 | `1RB1LB_1LC0RD_0LE1LA_0RF1RA_1LE0LA_---0RB` | 1.512e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 499 | 143478 | `1RB0RF_1RC1RE_0LD---_1LE1LD_1RF0RF_0RA0LB` | 1.522e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 422 | 121862 | `1RB0RE_1RC0RC_1LD---_0LB1LE_1RF0LD_1RA1RF` | 1.532e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 441 | 126123 | `1RB0RB_1LC---_0LA1LD_1RE0LC_1RF1RE_1RA0RD` | 1.533e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 10 | 2968 | `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC` | 1.540e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 538 | 155803 | `1RB1RA_1RC0RF_1RD0RD_1LE---_0LC1LF_1RA0LE` | 1.554e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 185 | 50114 | `1RB---_0RC1RD_1LA0LA_1LE0RB_1LF1LE_1LC0LD` | 1.554e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 119 | 31128 | `1RB0LC_0LA1RD_1LA0RE_1RE0RF_1LF---_1LB1RF` | 1.554e+10 | cas/cas-8x16 | sqrt-like (~1/2) |
| 490 | 139893 | `1RB0LF_1RC1RB_1RD0RA_1RE0RE_1LF---_0LD1LA` | 1.572e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 546 | 157718 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE1LC` | 1.577e+10 | msim/ms-k12-o11 | sqrt-like (~1/2) |
| 225 | 60779 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_1LA---` | 1.626e+10 | hl/hl4 | log-width (counter) |
| 355 | 98995 | `1RB0RE_1RC1RE_1LD1LC_0RB0LC_1RF0RB_---1RA` | 1.631e+10 | msim/ms-k8-o5 | sqrt-like (~1/2) |
| 589 | 174142 | `1RB0LC_1LC0RF_1LD1RC_1LA0RE_1LB1RD_---0RD` | 1.664e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 210 | 56722 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB1RE` | 1.693e+10 | msim/ms-k12-o2 | sqrt-like (~1/2) |
| 372 | 103931 | `1RB0RF_1LC1RD_1LA1LC_1RA1RE_1RB0RB_---0LC` | 1.696e+10 | fastsim/fs-flat8 | sqrt-like (~1/2) |
| 583 | 172963 | `1RB1RD_1LC0LC_0RD0LB_1RF0LE_0RD---_0RA1RC` | 1.706e+10 | cas/cas-k30 | sqrt-like (~1/2) |
| 24 | 7846 | `1RB0LA_1RC---_0LD1RD_0RA0RE_0RF1RC_1LF0LA` | 1.717e+10 | cas/cas-k20 | power 0.58-0.9 |
| 564 | 164904 | `1RB0LA_1RC---_0LD1RD_0RB0RE_0RF0LD_1LF0LA` | 1.759e+10 | cas/cas-k20 | linear-like (>=0.9) |
| 605 | 180739 | `1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD` | 1.771e+10 | cas/cas-k16 | power 0.58-0.9 |
| 203 | 54866 | `1RB1RA_1RC0RE_1RD1LB_0LE0RF_1RA0LD_1LD---` | 1.813e+10 | cas/cas-k20 | sqrt-like (~1/2) |
| 90 | 24506 | `1RB---_0RC0LA_1LD0RB_1LE1LD_1LF0LC_1LB1RE` | 1.813e+10 | cas/cas-k20 | sqrt-like (~1/2) |
| 292 | 76942 | `1RB1LE_0LC0RF_1RD0LB_1RE1RD_1RA0RC_1LB---` | 1.815e+10 | cas/cas-k16 | sqrt-like (~1/2) |
| 162 | 42815 | `1RB1RF_0RC0LE_1RD0RF_1LB---_1LB1LE_1RA0LC` | 1.836e+10 | msim/ms-k12-o2 | sqrt-like (~1/2) |

### Distribution of furthest reach

| log10(steps) | machines |
|---|---|
| 10-11 | 117 |
| 11-12 | 94 |
| 12-13 | 123 |
| 13-14 | 173 |
| 14-15 | 22 |
| 15-16 | 14 |
| 16-17 | 41 |
| 18-19 | 21 |
| 19-20 | 3 |

### Growth classes (T0 fastsim width exponent)

| class | machines |
|---|---|
| sqrt-like (~1/2) | 446 |
| log-width (counter) | 95 |
| cubic-like (~1/3) | 53 |
| power 0.58-0.9 | 8 |
| sub-cubic (0.12-0.28) | 4 |
| linear-like (>=0.9) | 2 |

### Which tool reached furthest (all phases)

| tool | machines where it is the furthest |
|---|---|
| hl | 345 |
| msim | 150 |
| cas | 96 |
| fastsim | 17 |

## Equal-wall comparison of the four simulators (S1, 1 s per configuration, best parameters of each tool; 608 machines with all four)

| tool | machines won | median fraction of the winner | machines within 10x of the winner | within 1000x |
|---|---|---|---|---|
| fastsim | 25 | 0.0182 | 172 | 573 |
| hl | 349 | 1 | 463 | 592 |
| cas | 84 | 0.0134 | 211 | 510 |
| msim | 150 | 0.104 | 304 | 605 |

Winner by growth class:

| class | fastsim | hl | cas | msim |
|---|---|---|---|---|
| cubic-like (~1/3) | 0 | 17 | 3 | 33 |
| linear-like (>=0.9) | 0 | 0 | 2 | 0 |
| log-width (counter) | 0 | 43 | 52 | 0 |
| power 0.58-0.9 | 2 | 3 | 2 | 1 |
| sqrt-like (~1/2) | 22 | 285 | 23 | 116 |
| sub-cubic (0.12-0.28) | 1 | 1 | 2 | 0 |

## Parameter sensitivity: which setting is the best of its tool (S1+S2), counted over machines where the tool is within 4x of the best tool

**fs**: fs-flat8: 97

**hl**: hl6: 95, hl4: 81, hl5: 78, hl2: 61, hl3: 60, hl5-big: 5, hl3-big: 5, hl4-small: 3, hl4-big: 3, hl5-small: 2, hl6-big: 2, hl3-small: 1, hl6-small: 1

**cas**: cas-k30: 47, cas-k28: 38, cas-k20: 24, cas-k24: 24, cas-k16: 16, cas-16x8: 8, cas-8x16: 1, cas-k12: 1

**ms**: ms-k12: 137, ms-k10: 37, ms-k13: 23, ms-k6: 17, ms-k8: 12, ms-k11: 9, ms-k4: 2


## Parameters swept (every configuration actually run)

`frac` = median over machines of (steps reached by this config) / (furthest reach on that machine in any phase); `best` = machines where this config tied the furthest reach of all phases; times are the per-job wall limit.

| phase | tool | config | jobs | machines | wall limit s | median log10 steps | median frac of furthest | best on | errors | status counts |
|---|---|---|---|---|---|---|---|---|---|---|
| DEEP | cas | cas-8x16 | 1 | 1 | 20.0 | 10.19 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | cas | cas-k12 | 1 | 1 | 20.0 | 10.33 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | cas | cas-k16 | 10 | 10 | 20.0 | 10.31 | 1 | 10 | 0 | {'timeout': 10} |
| DEEP | cas | cas-k20 | 18 | 18 | 20.0 | 10.46 | 1 | 18 | 0 | {'timeout': 18} |
| DEEP | cas | cas-k24 | 21 | 21 | 20.0 | 10.69 | 1 | 12 | 0 | {'timeout': 21} |
| DEEP | cas | cas-k28 | 24 | 24 | 20.0 | 10.80 | 1 | 24 | 0 | {'timeout': 24} |
| DEEP | cas | cas-k30 | 30 | 30 | 20.0 | 11.22 | 1 | 30 | 0 | {'timeout': 30} |
| DEEP | cas | cas-lv6-12-24-p4 | 1 | 1 | 20.0 | 10.36 | 0.494 | 0 | 0 | {'timeout': 1} |
| DEEP | fastsim | fs-flat8 | 19 | 19 | 20.0 | 10.22 | 1 | 17 | 0 | {'timeout': 19} |
| DEEP | hl | hl2 | 54 | 54 | 20.0 | 13.14 | 1 | 52 | 2 | {'timeout': 52, 'err': 2} |
| DEEP | hl | hl3 | 52 | 52 | 20.0 | 12.93 | 1 | 50 | 2 | {'timeout': 50, 'err': 2} |
| DEEP | hl | hl3-big | 4 | 4 | 20.0 | 11.17 | 1 | 1 | 3 | {'err': 3, 'timeout': 1} |
| DEEP | hl | hl3-small | 1 | 1 | 20.0 | 10.14 | 1 | 1 | 0 | {'memcap': 1} |
| DEEP | hl | hl4 | 71 | 71 | 20.0 | 12.90 | 1 | 70 | 1 | {'timeout': 70, 'err': 1} |
| DEEP | hl | hl4-big | 3 | 3 | 20.0 | - | - | - | 3 | {'err': 3} |
| DEEP | hl | hl4-small | 2 | 2 | 20.0 | 11.38 | 1 | 2 | 0 | {'timeout': 1, 'memcap': 1} |
| DEEP | hl | hl5 | 71 | 71 | 20.0 | 12.66 | 1 | 67 | 4 | {'timeout': 67, 'err': 4} |
| DEEP | hl | hl5-big | 3 | 3 | 20.0 | 12.60 | 1 | 1 | 2 | {'err': 2, 'timeout': 1} |
| DEEP | hl | hl5-small | 1 | 1 | 20.0 | 12.80 | 1 | 1 | 0 | {'memcap': 1} |
| DEEP | hl | hl6 | 82 | 82 | 20.0 | 13.15 | 1 | 78 | 4 | {'timeout': 78, 'err': 4} |
| DEEP | hl | hl6-big | 2 | 2 | 20.0 | 13.47 | 1 | 2 | 0 | {'timeout': 2} |
| DEEP | hl | hl6-small | 1 | 1 | 20.0 | 12.55 | 1 | 1 | 0 | {'memcap': 1} |
| DEEP | msim | ms-k10-o0 | 4 | 3 | 20.0 | 15.33 | 1 | 3 | 0 | {'timeout': 4} |
| DEEP | msim | ms-k10-o1 | 3 | 3 | 20.0 | 16.11 | 1 | 3 | 0 | {'timeout': 3} |
| DEEP | msim | ms-k10-o2 | 3 | 3 | 20.0 | 16.70 | 1 | 3 | 0 | {'timeout': 3} |
| DEEP | msim | ms-k10-o3 | 7 | 6 | 20.0 | 15.71 | 1 | 6 | 0 | {'timeout': 7} |
| DEEP | msim | ms-k10-o4 | 2 | 2 | 20.0 | 14.74 | 1 | 2 | 0 | {'timeout': 2} |
| DEEP | msim | ms-k10-o5 | 2 | 2 | 20.0 | 11.71 | 0.567 | 1 | 0 | {'timeout': 2} |
| DEEP | msim | ms-k10-o6 | 4 | 3 | 20.0 | 16.47 | 1 | 3 | 0 | {'timeout': 4} |
| DEEP | msim | ms-k10-o7 | 1 | 1 | 20.0 | 16.68 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k10-o8 | 1 | 1 | 20.0 | 13.28 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k10-o9 | 4 | 4 | 20.0 | 14.62 | 1 | 4 | 0 | {'timeout': 4} |
| DEEP | msim | ms-k11-o6 | 1 | 1 | 20.0 | 14.27 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k12-o0 | 9 | 8 | 20.0 | 14.52 | 1 | 8 | 0 | {'timeout': 9} |
| DEEP | msim | ms-k12-o1 | 7 | 6 | 20.0 | 15.84 | 1 | 6 | 0 | {'timeout': 7} |
| DEEP | msim | ms-k12-o10 | 9 | 9 | 20.0 | 13.40 | 1 | 9 | 0 | {'timeout': 9} |
| DEEP | msim | ms-k12-o11 | 11 | 10 | 20.0 | 14.03 | 1 | 10 | 0 | {'timeout': 11} |
| DEEP | msim | ms-k12-o2 | 10 | 9 | 20.0 | 13.30 | 1 | 9 | 0 | {'timeout': 10} |
| DEEP | msim | ms-k12-o3 | 5 | 4 | 20.0 | 16.68 | 1 | 4 | 0 | {'timeout': 5} |
| DEEP | msim | ms-k12-o4 | 8 | 7 | 20.0 | 15.10 | 1 | 7 | 0 | {'timeout': 8} |
| DEEP | msim | ms-k12-o5 | 6 | 6 | 20.0 | 13.89 | 1 | 6 | 0 | {'timeout': 6} |
| DEEP | msim | ms-k12-o6 | 16 | 14 | 20.0 | 15.99 | 0.769 | 8 | 0 | {'timeout': 16} |
| DEEP | msim | ms-k12-o7 | 8 | 6 | 20.0 | 17.02 | 1 | 6 | 0 | {'timeout': 8} |
| DEEP | msim | ms-k12-o8 | 9 | 7 | 20.0 | 16.67 | 1 | 7 | 0 | {'timeout': 9} |
| DEEP | msim | ms-k12-o9 | 8 | 7 | 20.0 | 13.83 | 1 | 7 | 0 | {'timeout': 8} |
| DEEP | msim | ms-k13-o6 | 4 | 4 | 20.0 | 14.65 | 1 | 4 | 0 | {'timeout': 4} |
| DEEP | msim | ms-k4-o1 | 2 | 2 | 20.0 | 15.72 | 1 | 2 | 0 | {'timeout': 2} |
| DEEP | msim | ms-k6-o0 | 1 | 1 | 20.0 | 16.38 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k6-o1 | 8 | 6 | 20.0 | 16.98 | 1 | 6 | 0 | {'timeout': 8} |
| DEEP | msim | ms-k6-o2 | 3 | 3 | 20.0 | 16.21 | 1 | 3 | 0 | {'timeout': 3} |
| DEEP | msim | ms-k6-o3 | 7 | 4 | 20.0 | 17.31 | 1 | 4 | 0 | {'timeout': 7} |
| DEEP | msim | ms-k6-o5 | 3 | 3 | 20.0 | 16.32 | 1 | 3 | 0 | {'timeout': 3} |
| DEEP | msim | ms-k8-o0 | 1 | 1 | 20.0 | 16.42 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k8-o1 | 1 | 1 | 20.0 | 14.04 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k8-o2 | 3 | 3 | 20.0 | 14.46 | 1 | 3 | 0 | {'timeout': 3} |
| DEEP | msim | ms-k8-o3 | 2 | 1 | 20.0 | 18.05 | 0.511 | 1 | 0 | {'timeout': 2} |
| DEEP | msim | ms-k8-o4 | 4 | 3 | 20.0 | 16.13 | 1 | 3 | 0 | {'timeout': 4} |
| DEEP | msim | ms-k8-o5 | 1 | 1 | 20.0 | 10.21 | 1 | 1 | 0 | {'timeout': 1} |
| DEEP | msim | ms-k8-o6 | 3 | 2 | 20.0 | 17.13 | 1 | 2 | 0 | {'timeout': 3} |
| S1 | cas | cas-k12 | 608 | 608 | 1.0 | 8.71 | 8.5e-05 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-k16 | 608 | 608 | 1.0 | 8.81 | 0.000108 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-k24 | 608 | 608 | 1.0 | 8.91 | 0.000144 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-k4 | 608 | 608 | 1.0 | 8.55 | 5.92e-05 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-k8 | 608 | 608 | 1.0 | 8.60 | 6.72e-05 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-lv3-6-9-p4 | 608 | 608 | 1.0 | 8.29 | 3.18e-05 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-lv4-8-16-p4 | 608 | 608 | 1.0 | 8.37 | 3.87e-05 | 0 | 0 | {'timeout': 608} |
| S1 | cas | cas-lv6-12-24-p4 | 608 | 608 | 1.0 | 8.39 | 4.22e-05 | 0 | 0 | {'timeout': 608} |
| S1 | fastsim | fs-block | 608 | 608 | 1.0 | 7.80 | 3.18e-05 | 0 | 0 | {'timeout': 608} |
| S1 | fastsim | fs-flat2 | 608 | 608 | 1.0 | 8.46 | 3.66e-05 | 0 | 0 | {'timeout': 608} |
| S1 | fastsim | fs-flat4 | 608 | 608 | 1.0 | 8.73 | 6.77e-05 | 0 | 0 | {'timeout': 608} |
| S1 | fastsim | fs-flat8 | 608 | 608 | 1.0 | 9.03 | 0.000143 | 0 | 0 | {'timeout': 608} |
| S1 | hl | hl3 | 608 | 608 | 1.0 | 10.52 | 0.00627 | 0 | 0 | {'timeout': 608} |
| S1 | hl | hl4 | 608 | 608 | 1.0 | 10.55 | 0.00633 | 1 | 0 | {'timeout': 608} |
| S1 | hl | hl5 | 608 | 608 | 1.0 | 10.55 | 0.00642 | 0 | 0 | {'timeout': 608} |
| S1 | hl | hl6 | 608 | 608 | 1.0 | 10.52 | 0.00549 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k1-o0 | 608 | 608 | 1.0 | 7.83 | 1.1e-05 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k10-o5 | 608 | 608 | 1.0 | 8.87 | 0.000486 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k12-o6 | 608 | 608 | 1.0 | 9.04 | 0.00145 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k2-o0 | 608 | 608 | 1.0 | 8.18 | 9.93e-05 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k3-o1 | 608 | 608 | 1.0 | 8.34 | 4.34e-05 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k4-o2 | 608 | 608 | 1.0 | 8.50 | 0.000305 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k6-o3 | 608 | 608 | 1.0 | 8.67 | 0.000435 | 0 | 0 | {'timeout': 608} |
| S1 | msim | ms-k8-o4 | 608 | 608 | 1.0 | 8.80 | 0.000646 | 0 | 0 | {'timeout': 608} |
| S2 | cas | cas-12x2 | 171 | 171 | 2.0 | 8.89 | 0.0122 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-16x8 | 171 | 171 | 2.0 | 9.24 | 0.0273 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-20x4 | 171 | 171 | 2.0 | 9.01 | 0.0162 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-2x12 | 171 | 171 | 2.0 | 8.90 | 0.013 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-4x20 | 171 | 171 | 2.0 | 8.99 | 0.016 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-8x16 | 171 | 171 | 2.0 | 9.18 | 0.0243 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-k10 | 171 | 171 | 2.0 | 9.17 | 0.0228 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-k12 | 8 | 8 | 2.0 | 9.11 | 0.0676 | 0 | 0 | {'timeout': 8} |
| S2 | cas | cas-k16 | 42 | 42 | 2.0 | 9.28 | 0.0923 | 0 | 0 | {'timeout': 42} |
| S2 | cas | cas-k20 | 171 | 171 | 2.0 | 9.43 | 0.0452 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-k24 | 117 | 117 | 2.0 | 9.65 | 0.0452 | 0 | 0 | {'timeout': 117} |
| S2 | cas | cas-k28 | 171 | 171 | 2.0 | 9.46 | 0.0495 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-k30 | 171 | 171 | 2.0 | 9.36 | 0.0462 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-k4 | 2 | 2 | 2.0 | 8.72 | 0.0342 | 0 | 0 | {'timeout': 2} |
| S2 | cas | cas-k8 | 2 | 2 | 2.0 | 8.91 | 0.0378 | 0 | 0 | {'timeout': 2} |
| S2 | cas | cas-lv3-8-16-p4 | 171 | 171 | 2.0 | 8.52 | 0.00554 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-lv4-8-16-p16 | 171 | 171 | 2.0 | 8.72 | 0.00838 | 0 | 0 | {'timeout': 171} |
| S2 | cas | cas-lv8-16-30-p4 | 171 | 171 | 2.0 | 8.85 | 0.0106 | 0 | 0 | {'timeout': 171} |
| S2 | fastsim | fs-auto | 125 | 125 | 2.0 | 9.11 | 0.0331 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-auto-raccel2 | 125 | 125 | 2.0 | 9.11 | 0.0342 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-auto-raccel20 | 125 | 125 | 2.0 | 9.11 | 0.0342 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-block | 2 | 2 | 2.0 | 10.70 | 0.00732 | 0 | 0 | {'timeout': 2} |
| S2 | fastsim | fs-block-pd2-thr1 | 125 | 125 | 2.0 | 8.03 | 0.00334 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-block-pd2-thr4 | 125 | 125 | 2.0 | 8.04 | 0.0032 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-block-pd4-thr1 | 125 | 125 | 2.0 | 8.03 | 0.00325 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-block-pd4-thr4 | 125 | 125 | 2.0 | 8.05 | 0.00344 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-block-pd8-thr1 | 125 | 125 | 2.0 | 8.03 | 0.00313 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-block-pd8-thr4 | 125 | 125 | 2.0 | 8.04 | 0.0034 | 0 | 0 | {'timeout': 125} |
| S2 | fastsim | fs-flat8 | 123 | 123 | 2.0 | 9.26 | 0.0503 | 0 | 0 | {'timeout': 123} |
| S2 | hl | hl2 | 408 | 408 | 2.0 | 11.21 | 0.0315 | 3 | 0 | {'timeout': 408} |
| S2 | hl | hl3 | 408 | 408 | 2.0 | 11.21 | 0.0313 | 3 | 0 | {'timeout': 408} |
| S2 | hl | hl3-big | 87 | 87 | 2.0 | 11.05 | 0.0313 | 4 | 0 | {'timeout': 87} |
| S2 | hl | hl3-small | 87 | 87 | 2.0 | 10.95 | 0.0274 | 0 | 0 | {'timeout': 87} |
| S2 | hl | hl4 | 408 | 408 | 2.0 | 11.22 | 0.0323 | 4 | 0 | {'timeout': 408} |
| S2 | hl | hl4-big | 102 | 102 | 2.0 | 11.08 | 0.0381 | 4 | 0 | {'timeout': 102} |
| S2 | hl | hl4-small | 102 | 102 | 2.0 | 11.09 | 0.0325 | 3 | 0 | {'timeout': 102} |
| S2 | hl | hl5 | 408 | 408 | 2.0 | 11.23 | 0.0321 | 4 | 0 | {'timeout': 408} |
| S2 | hl | hl5-big | 92 | 92 | 2.0 | 11.18 | 0.0322 | 3 | 0 | {'timeout': 92} |
| S2 | hl | hl5-small | 92 | 92 | 2.0 | 11.14 | 0.0291 | 1 | 0 | {'timeout': 92} |
| S2 | hl | hl6 | 408 | 408 | 2.0 | 11.20 | 0.031 | 5 | 0 | {'timeout': 408} |
| S2 | hl | hl6-big | 127 | 127 | 2.0 | 11.52 | 0.0349 | 2 | 0 | {'timeout': 127} |
| S2 | hl | hl6-small | 127 | 127 | 2.0 | 11.47 | 0.0315 | 2 | 0 | {'timeout': 127} |
| S2 | msim | ms-k10-o0 | 51 | 51 | 2.0 | 9.31 | 0.0149 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o1 | 51 | 51 | 2.0 | 11.52 | 0.0216 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o2 | 51 | 51 | 2.0 | 9.33 | 0.0183 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o3 | 51 | 51 | 2.0 | 11.55 | 0.0207 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o4 | 51 | 51 | 2.0 | 9.28 | 0.017 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o5 | 51 | 51 | 2.0 | 11.50 | 0.0229 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o6 | 51 | 51 | 2.0 | 9.31 | 0.0185 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o7 | 51 | 51 | 2.0 | 11.53 | 0.0243 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o8 | 51 | 51 | 2.0 | 9.32 | 0.0169 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k10-o9 | 51 | 51 | 2.0 | 11.55 | 0.0259 | 0 | 0 | {'timeout': 51} |
| S2 | msim | ms-k11-o6 | 231 | 231 | 2.0 | 9.15 | 0.00935 | 0 | 0 | {'timeout': 231} |
| S2 | msim | ms-k12-o0 | 180 | 180 | 2.0 | 9.53 | 0.0243 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o1 | 180 | 180 | 2.0 | 9.36 | 0.0232 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o10 | 180 | 180 | 2.0 | 9.59 | 0.0247 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o11 | 180 | 180 | 2.0 | 9.34 | 0.0241 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o2 | 180 | 180 | 2.0 | 9.47 | 0.0248 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o3 | 180 | 180 | 2.0 | 9.37 | 0.0248 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o4 | 180 | 180 | 2.0 | 9.57 | 0.0256 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o5 | 180 | 180 | 2.0 | 9.36 | 0.0238 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o6 | 180 | 180 | 2.0 | 9.55 | 0.0271 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o7 | 180 | 180 | 2.0 | 9.37 | 0.0247 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o8 | 180 | 180 | 2.0 | 9.49 | 0.0263 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k12-o9 | 180 | 180 | 2.0 | 9.38 | 0.0246 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k13-o6 | 180 | 180 | 2.0 | 9.21 | 0.0111 | 0 | 0 | {'timeout': 180} |
| S2 | msim | ms-k3-o2 | 2 | 2 | 2.0 | 8.62 | 4.59e-07 | 0 | 0 | {'timeout': 2} |
| S2 | msim | ms-k4-o0 | 2 | 2 | 2.0 | 13.76 | 0.0112 | 0 | 0 | {'timeout': 2} |
| S2 | msim | ms-k4-o1 | 2 | 2 | 2.0 | 13.83 | 0.0128 | 0 | 0 | {'timeout': 2} |
| S2 | msim | ms-k4-o2 | 2 | 2 | 2.0 | 13.70 | 0.00986 | 0 | 0 | {'timeout': 2} |
| S2 | msim | ms-k4-o2-nc | 2 | 2 | 2.0 | 8.73 | 4.84e-07 | 0 | 0 | {'timeout': 2} |
| S2 | msim | ms-k4-o3 | 2 | 2 | 2.0 | 13.77 | 0.0111 | 0 | 0 | {'timeout': 2} |
| S2 | msim | ms-k5-o2 | 19 | 19 | 2.0 | 8.82 | 1.68e-08 | 0 | 0 | {'timeout': 19} |
| S2 | msim | ms-k6-o0 | 17 | 17 | 2.0 | 14.52 | 0.00982 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k6-o1 | 17 | 17 | 2.0 | 14.58 | 0.011 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k6-o2 | 17 | 17 | 2.0 | 14.50 | 0.00827 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k6-o3 | 17 | 17 | 2.0 | 14.66 | 0.00991 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k6-o3-nc | 17 | 17 | 2.0 | 8.94 | 3.07e-08 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k6-o4 | 17 | 17 | 2.0 | 14.52 | 0.00932 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k6-o5 | 17 | 17 | 2.0 | 14.58 | 0.0109 | 0 | 0 | {'timeout': 17} |
| S2 | msim | ms-k7-o4 | 29 | 29 | 2.0 | 8.98 | 4.66e-08 | 0 | 0 | {'timeout': 29} |
| S2 | msim | ms-k8-o0 | 12 | 12 | 2.0 | 13.69 | 0.0121 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o1 | 12 | 12 | 2.0 | 13.76 | 0.0126 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o2 | 12 | 12 | 2.0 | 13.70 | 0.0127 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o3 | 12 | 12 | 2.0 | 13.73 | 0.0124 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o4 | 12 | 12 | 2.0 | 13.77 | 0.0136 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o4-nc | 12 | 12 | 2.0 | 9.06 | 4.8e-07 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o5 | 12 | 12 | 2.0 | 13.63 | 0.0125 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o6 | 12 | 12 | 2.0 | 13.80 | 0.0137 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k8-o7 | 12 | 12 | 2.0 | 13.61 | 0.0112 | 0 | 0 | {'timeout': 12} |
| S2 | msim | ms-k9-o4 | 63 | 63 | 2.0 | 9.06 | 0.00236 | 0 | 0 | {'timeout': 63} |
| T0 | fastsim | fs-auto | 608 | 608 | 4.0 | 9.57 | 0.000972 | 0 | 0 | {'timeout': 608} |

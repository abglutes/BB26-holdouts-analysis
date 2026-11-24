# BB(6) holdouts, sweep 2: inductive prover, re-blocking, bigger HashLife / Cascade

Date: 2026-11-23 to 2026-11-25. Branch `bb6-sweep-2026-11-22`. Input: `bb6/BB6_holdouts_608.txt` (608 machines, 2 cores, 7 GB).
Sweep 1 (previous report `docs/BB6_SWEEP_REPORT.md`): 25,784 jobs, best reach 1.47e19, no halts or proofs.

## Headline
* **No machine halted and no non-halting proof was obtained** for any of the 608 holdouts (statuses `halt`, `nonhalt_*` never appeared in the 23,800 + 700 jobs of sweep 2). Everything below is reach (simulation), not proof, unless stated.
* **23 machines now reach the 1e38-step cap** (the 128-bit step counter limit) in under a second, via exact "epoch jumps" proved by the new symbolic prover (lines 36, 75, 179, 180, 234, 251, 290, 303, 320, 331, 353, 398, 412, 418, 419, 421, 476, 497, 530, 536, 552, 591, 595). They were 1e12-1e19 before. These are all rule-chains of finite-range affine rules (sqrt-width bouncers: exponent 0.50 in fastsim); each rule is proved only up to its mmax, then the machine is re-detected, so this is reach not non-halting. Exactness was checked against fastsim at T = 1e12 (21 machines; the other two, lines 398 and 530, are beyond fastsim's reach in its time limit) and T = 3e10 (12 machines): tape, state and head identical.
* The new tools improved the 1.5 s result over the best 1 s old-tool result on 410/608 machines; over everything (sweep 1 DEEP up to 600 s vs sweep 2 150 s), sweep 2's best exceeds sweep 1's best by >1.5x on 523 machines, is below by >1.5x on 30, median gain 10^0.82 (6.6x). 45 machines keep their sweep-1 best.

## New tools (all in `bb6/tools/`)
| tool | what | verification |
|---|---|---|
| `ind.c` | exact macro-block simulator (per-K memo tables, chain steps, translated-cycler detection) + **inductive rule prover** (`--prove sel|aggr`) + **variable re-blocking** (`--reblock`) | vs fastsim at the tool's exact T (tape, state, head): 40+40 random machines (sel/aggr, rule jumps and halts), 30 + 12 holdouts at 3e7-4e8 with forced re-blocks, 33 holdouts at 3e10-1e12 with jumps: 0 mismatches. Halts compared with fastsim; every `nonhalt_inductive` claim on random machines checked against fastsim to 1e12 (never halts). |
| `hl2.c` | HashLife, leaf up to 2^9 cells, leaf-step cap 5e7, deadline checks inside leaves | `--check` vs naive, 46+19 machines x leaf 7/8/9: 0 mismatches |
| `cas2.c` | Cascade with 128-bit keys (window up to 125 bits, k up to ~60), deadline checks in cycle test / direct stepping | window-level check vs naive, same machines, k 20/40/60 and multilevel: 0 mismatches |
| `ctr` / `sweeper` | **not separate engines**: "tight tape counter" = hl2 profiles (leaf 7-9, node cap 2.4e7 / 4.5e7 / 9e7); "continually sweeping expanding tape" = `ind-sw` (re-blocking + aggressive prover on frontier arrivals) | as the underlying tools |
| `sweep2.py`, `report2.py`, `fix2.py`, `fix3.py`, `indcheck.py`, `indlines.py` | restartable sweep driver (ledger `work/ledger2.jsonl`, same restart semantics as sweep 1), report builder, OOM fix-ups, exactness harnesses | |

### How the prover works (ind.c)
At every *arrival* (head about to enter the blank beyond the frontier) the tape shape (block sequence, run boundaries, state, side) and run counts are stored. If the same shape recurs with counts c, c+D, c+2D... over 5 occurrences at lag Q (selective: Q in {1,2,3,4,6,8,12}; aggressive: up to 64), and the step counter and left end fit degree-2 polynomials, a candidate rule S(m) -> S(m+1) is handed to a **symbolic executor**: the same macro machine run on affine counts (a + b m [+ c t]), recording every count-dependent decision as a linear constraint (chain over a symbolic run needs n>=1; peeling a block needs n>=2; halting, stuck blocks, blank chains = failure). If the executor returns to the same shape with counts c+(m+1)D after Q occurrences, the rule holds for all m in [0, mmax] (mmax from the constraints). mmax infinite => `nonhalt_inductive` (never obtained on a holdout). Finite mmax => an exact O(1) epoch jump (sum of the fitted step polynomial), landing at an arrival so the tape is exact. Aggressive mode adds one inner level (second variable t, inner iteration count from the constraints, needs divisibility).
Re-blocking exactly re-tiles the live tape with another K (head alignment fixes the offset) and picks the fastest of K in {2..12} by short probes on copies, at geometrically spaced times.
Bugs found and fixed while building (all re-verified): re-blocking dropped leading blank blocks (false halts at the first test); heap overflow when a rule candidate had more runs than the symbolic stack (R>MAXSR); deadline checks missing in cas2 and hl2 leaf loops (hard timeouts).

## Prover statistics (all ind jobs, sweep 2)
Arrivals 5.4e8, candidate rules 641,638, proved for a finite range 239,504, rule jumps applied 223,472, in 2,477 ind jobs. Most failures are "impossible constraint" (375,701: the constraint set is unsatisfiable for some m, the peeled count underflows) and "bad domain" (10,471). **0 candidates with infinite domain on the holdouts.** Exponential and 2-adic counters are outside affine rules, and the holdouts survived bbchallenge's deciders, so this was the expected outcome.

## Sweep 2 design and budget
* N1: 26 new configs x 608 machines x 1.5 s (14,592 jobs). N2: neighbours (k+-, offsets, leaf+-, window sizes, level promotion) of the best config of each family within 4x of the machine's best: 9,222 jobs x 3 s. D150: each machine's best config (equal-wall scores from sweep 1 S1/S2 and sweep 2 N1/N2) run for 150 s; fastsim jobs use `--ckpt`. All 193 configs and job counts: `bb6/results2/configs.md`.
* Summed job wall time of sweep 2: about 14 h (N1+N2) + 25 h (D150) on 2 cores.
* 110 D150 jobs (hl / hl2 best) were OOM-killed at 150 s (rc -9) with 2 workers; they were re-run with `--maxnodes 1.2e7` and a 3.4 GB address-space limit (82 completed, some ending `memcap` early), and 28 that still failed were re-run on the best non-hl tool (`fix2.py`, `fix3.py`). Those 28 machines (lines 29, 45, 47, 69, 87, 91, 93, 101, 149, 150, 155, 158, 160, 166, 173, 181, 184, 224, 328, 343, 344, 349, 391, 475, 512, 534, 543, 579) therefore did not get 150 s of the HashLife that was best for them, so their D150 reach is a lower bound.
* The "best tool per machine" was chosen from 1-3 s screens, so some machines may have a better tool at 150 s than the one chosen.

## Not done / honest limits
* ctr and sweeper are profiles, not new engines. No second-level (meta-rule) prover: the 23 jump-reach machines are the natural target (prove that the sequence of finite-range rules repeats with shifted parameters).
* Rule jumps are capped by i64 counts (3e18) and the 128-bit step counter, so 1e38 is a cap, not a measured limit.
* hl memory: the memo table is not bounded by `--maxnodes`.


# Detailed results (generated by report2.py)

Ledger 2: 24560 jobs; ledger 1: 25784 jobs. Phases: D150=746, N1=14592, N2=9222

Wall-clock job time summed (CPU-hours): 33.0

## Proofs / halts

No halt and no non-halt proof on any of the 608 holdouts (statuses halt / nonhalt_* never appeared in sweep 2).

## N1 screen (1.5 s per job, every new config on every machine)

| config | machines | median log10 steps | best-of-new wins |
|---|---|---|---|
| hl2-7 | 608 | 10.64 | 142 |
| hl2-8-big | 608 | 10.54 | 65 |
| hl2-8 | 608 | 10.51 | 60 |
| hl2-9 | 608 | 10.27 | 57 |
| ind-sel-k12 | 608 | 9.08 | 141 |
| ind-sw-k8 | 608 | 8.88 | 12 |
| ind-sel-k10 | 608 | 8.88 | 25 |
| ind-sw-k6 | 608 | 8.86 | 7 |
| ind-agg-k9 | 608 | 8.81 | 6 |
| ind-sel-k8 | 608 | 8.81 | 12 |
| ind-agg-k6 | 608 | 8.72 | 35 |
| cas2-k32 | 608 | 8.71 | 33 |
| ind-agg-k7 | 608 | 8.70 | 0 |
| ind-sel-k7 | 608 | 8.70 | 0 |
| ind-sel-k6 | 608 | 8.70 | 6 |
| cas2-k40 | 608 | 8.69 | 15 |
| cas2-k48 | 608 | 8.67 | 30 |
| ind-rb-k8 | 608 | 8.67 | 7 |
| cas2-k56 | 608 | 8.65 | 13 |
| ind-agg-k5 | 608 | 8.56 | 0 |
| ind-sel-k4 | 608 | 8.52 | 6 |
| ind-rb-k4 | 608 | 8.38 | 1 |
| cas2-lv8-28-58-p4 | 608 | 7.93 | 0 |
| cas2-lv5-20-45-p4 | 608 | 7.89 | 0 |

Machines where the best new-tool 1.5 s result exceeds the best old-tool 1 s S1 result: 410 of 608.

## ind prover statistics (all ind jobs)

- total arrivals: 1136516360
- total candidates: 729715
- total tried: 729715
- total proved: 263571
- total jumps: 246743

Why candidate proofs failed (symbolic executor outcome -> count): 0=3, stack overflow=929, impossible constraint=438975, step cap=4060, counts differ at return=2, inner rule unproved=33, inner bound not divisible=9101, inner bounds incomparable=2481, bad domain=10560

ind jobs with at least one rule jump: 2577

## 150 s runs (D150)

608 machines done. Tool used: ind=132, msim=73, hl=146, hl2=137, cas=84, cas2=23, fastsim=13.

Furthest 15 (150 s runs):

| line | db id | cfg | steps | status |
|---|---|---|---|---|
| 476 | 134470 | ind-sel-k6 | 1.000e+38 | budget |
| 421 | 121010 | ind-sel-k6 | 1.000e+38 | budget |
| 418 | 119197 | ind-sel-k6 | 1.000e+38 | budget |
| 234 | 65352 | ind-sel-k6 | 1.000e+38 | budget |
| 320 | 89542 | ind-sel-k6 | 1.000e+38 | budget |
| 180 | 48788 | ind-sel-k6 | 1.000e+38 | budget |
| 36 | 9785 | ind-sel-k4 | 1.000e+38 | budget |
| 497 | 141950 | ind-sel-k4 | 1.000e+38 | budget |
| 595 | 175628 | ind-sel-k6 | 1.000e+38 | budget |
| 290 | 76238 | ind-sel-k6 | 1.000e+38 | budget |
| 591 | 174634 | ind-sel-k6 | 1.000e+38 | budget |
| 179 | 48709 | ind-sel-k6 | 1.000e+38 | budget |
| 419 | 119593 | ind-sel-k6 | 1.000e+38 | budget |
| 536 | 155226 | ind-sel-k6 | 1.000e+38 | budget |
| 353 | 98520 | ind-sel-k10 | 1.000e+38 | budget |
150 s result by config family (machines): hl2=160, cas=84, ind-sel=74, ms=73, ind-agg=47, hl5=38, hl4=34, hl3=31, cas2=23, hl6=20, fs=13, ind-sw=11

Machines that reached the 1e38 step cap (u128 limit) via rule jumps: 23: lines 36, 75, 179, 180, 234, 251, 290, 303, 320, 331, 353, 398, 412, 418, 419, 421, 476, 497, 530, 536, 552, 591, 595

Machines with no 150 s result at all: 0


Median ratio D150 steps / old 1 s S1 best: 404

Distribution of 150 s reach (floor log10): 1e9:2, 1e10:28, 1e11:152, 1e12:68, 1e13:141, 1e14:86, 1e15:23, 1e16:13, 1e17:17, 1e18:34, 1e19:10, 1e20:5, 1e21:3, 1e23:1, 1e27:1, 1e33:1, 1e38:23

## Furthest reach over both sweeps (top 20 machines)

| line | db id | tool/cfg | phase | steps |
|---|---|---|---|---|
| 476 | 134470 | ind-sel-k6 | N1 | 1.000e+38 |
| 421 | 121010 | ind-sel-k8-o7 | N2 | 1.000e+38 |
| 418 | 119197 | ind-sel-k6 | N1 | 1.000e+38 |
| 234 | 65352 | ind-sel-k6 | N1 | 1.000e+38 |
| 320 | 89542 | ind-sw-k8 | N1 | 1.000e+38 |
| 180 | 48788 | ind-sel-k8 | N1 | 1.000e+38 |
| 36 | 9785 | ind-sel-k4 | N1 | 1.000e+38 |
| 497 | 141950 | ind-sel-k8 | N1 | 1.000e+38 |
| 595 | 175628 | ind-sw-k8 | N1 | 1.000e+38 |
| 290 | 76238 | ind-agg-k9 | N1 | 1.000e+38 |
| 591 | 174634 | ind-sel-k8 | N1 | 1.000e+38 |
| 179 | 48709 | ind-sel-k8-o7 | N2 | 1.000e+38 |
| 419 | 119593 | ind-sel-k8 | N1 | 1.000e+38 |
| 536 | 155226 | ind-sel-k10 | N1 | 1.000e+38 |
| 353 | 98520 | ind-sel-k10 | N1 | 1.000e+38 |
| 75 | 21328 | ind-sw-k6 | N1 | 1.000e+38 |
| 303 | 82614 | ind-sel-k8 | N1 | 1.000e+38 |
| 331 | 92948 | ind-sel-k12 | N1 | 1.000e+38 |
| 398 | 112769 | ind-sw-k6 | N1 | 1.000e+38 |
| 530 | 152969 | ind-sw-k8 | N1 | 1.000e+38 |

Furthest reach overall: 1.000e+38 (line 476).

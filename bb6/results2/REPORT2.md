# BB(6) holdouts: sweep 2 (inductive prover, re-blocking, hl2, cas2)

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

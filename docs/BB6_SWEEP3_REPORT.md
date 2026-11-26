# BB(6) holdout sweep 3 report

Tools: **ind3** (uncapped bignum macro/inductive prover), **pw** (periodic-word transducer accelerator, new type), **ctl** (closed tape language prover, narrow class), **brd** (backward-reasoning prover, narrow class), plus fastsim / hl2 / cas2 for reference.
Jobs: 52427 over 608 machines; 84 configs. Phases: G1 (all configs, short), G2 (6 s re-run of each machine's top 4), L (long run, 300 s on each machine's best tool; 608/608 machines done).
Halts found: 0. Non-halting proofs: 0.

## Headline findings

- **No halts and no non-halting proofs on any of the 608 machines**, across 52,427 jobs (84 configs; G1 screen 49,375 jobs, G2 2,432 jobs, 300 s deep run on every machine, plus 12 hl2 re-runs after OOM kills).
- **Uncapped ind3 removes the old 1e38 ceiling**: 23 machines exceed 1e38; 20 exceed 10^1000, the furthest reaching about 10^123,782 steps (line 303, dbid 82614). These are the Collatz-like x3/2 geometric-counter machines: reach grows exponentially in epochs, but no non-halting proof follows without a parity argument.
- **Narrow-class provers ctl (closed tape language, 11 configs/machine) and brd (backward window closure, w=2..7) prove nothing on the holdouts**, consistent with them being the hard core; both were checked sound (ctl on 600 random machines, brd on 500: 0 unsound claims).
- **pw (new periodic-word accelerator)** is exact against fastsim but does not beat hl2 on the irregular bouncers (median reach 1e7.7 vs hl2 1e11.3 at screening budgets).
- On the ~450 irregular sqrt-bouncers hl2 remains the best tool (319 machine wins), ind3 wins 138 (the counter/epoch machines), cas2 81, fastsim 70.
- Deep-run (300 s) median reach across machines: log10 13.5.
- 12 hl2 deep jobs were OOM-killed (rc -9) and re-run with --maxnodes 5e6 (phase L2); all completed with status memcap (reach about 1e12.6 to 1e13.3).

## Status counts

- timeout: 42284
- unknown_halt_reachable: 5472
- unknown_start_in_closure: 3648
- budget: 598
- memcap: 319
- leafcap: 94
- err: 12

## Reach by tool (log10 steps, over machines where the tool ran)

| tool | machines | median | max |
|---|---|---|---|
| ind3 | 608 | 9.57 | 123782.44 |
| pw | 608 | 7.68 | 12.79 |
| fastsim | 608 | 9.71 | 13.22 |
| hl2 | 608 | 11.92 | 14.71 |
| cas2 | 608 | 8.7 | 13.78 |

Best-tool wins (by reach): {'hl2': 319, 'fs': 70, 'ind3': 138, 'cas2': 81}
Machines reaching >= 1e38: 23; >= 1e19: 38; median best reach log10 = 13.46

## Configs run per machine

| config | jobs |
|---|---|
| brd-w2 | 608 |
| brd-w3 | 608 |
| brd-w4 | 608 |
| brd-w5 | 608 |
| brd-w6 | 608 |
| brd-w7 | 608 |
| cas2-k32 | 774 |
| cas2-k48 | 735 |
| cas2-k60 | 689 |
| ctl-10-2 | 608 |
| ctl-11-11 | 608 |
| ctl-11-6 | 608 |
| ctl-2-10 | 608 |
| ctl-3-3 | 608 |
| ctl-5-5 | 608 |
| ctl-6-11 | 608 |
| ctl-7-7 | 608 |
| ctl-9-9 | 608 |
| fs-auto | 1045 |
| hl2-7 | 1085 |
| hl2-7-s | 4 |
| hl2-8 | 1015 |
| hl2-8-s | 4 |
| hl2-9 | 961 |
| hl2-9-s | 4 |
| ind3-agg-k10 | 624 |
| ind3-agg-k11 | 613 |
| ind3-agg-k12 | 721 |
| ind3-agg-k14 | 711 |
| ind3-agg-k2 | 635 |
| ind3-agg-k3 | 613 |
| ind3-agg-k4 | 612 |
| ind3-agg-k4-q8-r3000-s400 | 609 |
| ind3-agg-k5 | 608 |
| ind3-agg-k6 | 615 |
| ind3-agg-k6-q8-r3000-s400 | 617 |
| ind3-agg-k7 | 609 |
| ind3-agg-k8 | 617 |
| ind3-agg-k8-q8-r3000-s400 | 618 |
| ind3-agg-k9 | 610 |
| ind3-nochain-k6 | 608 |
| ind3-nochain-k8 | 608 |
| ind3-sel-k10-o0 | 624 |
| ind3-sel-k10-o5 | 624 |
| ind3-sel-k10-o9 | 616 |
| ind3-sel-k11-o0 | 613 |
| ind3-sel-k11-o10 | 609 |
| ind3-sel-k11-o5 | 616 |
| ind3-sel-k12-o0 | 705 |
| ind3-sel-k12-o11 | 713 |
| ind3-sel-k12-o6 | 718 |
| ind3-sel-k14-o0 | 703 |
| ind3-sel-k14-o13 | 698 |
| ind3-sel-k14-o7 | 685 |
| ind3-sel-k2-o0 | 643 |
| ind3-sel-k2-o1 | 634 |
| ind3-sel-k3-o0 | 615 |
| ind3-sel-k3-o1 | 615 |
| ind3-sel-k3-o2 | 612 |
| ind3-sel-k4-o0 | 633 |
| ind3-sel-k4-o2 | 611 |
| ind3-sel-k4-o3 | 610 |
| ind3-sel-k5-o0 | 608 |
| ind3-sel-k5-o2 | 608 |
| ind3-sel-k5-o4 | 608 |
| ind3-sel-k5-q2 | 608 |
| ind3-sel-k6-o0 | 627 |
| ind3-sel-k6-o3 | 613 |
| ind3-sel-k6-o5 | 617 |
| ind3-sel-k7-o0 | 608 |
| ind3-sel-k7-o3 | 608 |
| ind3-sel-k7-o6 | 608 |
| ind3-sel-k7-q2 | 608 |
| ind3-sel-k8-o0 | 616 |
| ind3-sel-k8-o4 | 617 |
| ind3-sel-k8-o7 | 618 |
| ind3-sel-k9-o0 | 613 |
| ind3-sel-k9-o4 | 609 |
| ind3-sel-k9-o8 | 612 |
| pw-nobulk | 608 |
| pw-w16-p4 | 608 |
| pw-w24-p6 | 608 |
| pw-w32-p8 | 608 |
| pw-w64-p12 | 608 |

## Per-machine results (all machines)

best_* columns are log10(steps). L = long run. proofs: c=ctl b=brd i=ind3.

| line | dbid | machine | jobs | ind3 | pw | fastsim | hl2 | cas2 | best (cfg, log10, status) | long run (cfg, log10, status) | proofs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 279 | `1RB1RF_1LC1LB_1RD1LD_1RE0RA_---0LB_0LF0RC` | 88 | 9.7 | 7.67 | 8.84 | 14.16 | 8.69 | hl2-7 14.16 memcap | hl2-7 14.16 memcap | - |
| 2 | 696 | `1RB1LB_1LC0RD_0LE1LA_0RF1RA_1LE0LA_---0RB` | 88 | 9.32 | 7.62 | 11.39 | 7.88 | 7.96 | fs-auto 11.39 timeout | fs-auto 11.39 timeout | - |
| 3 | 726 | `1RB1LD_0LC0RA_1RA1LC_1RE0LC_---1RF_0RD0RB` | 87 | 8.93 | 7.69 | 9.71 | 13.08 | 8.65 | hl2-7 13.08 memcap | hl2-7 13.08 memcap | - |
| 4 | 1125 | `1RB0RE_1RC0RE_1LD1RB_1LA0LA_1RF0LC_---0RC` | 87 | 9.3 | 7.63 | 11.24 | 7.95 | 8.31 | fs-auto 11.24 timeout | fs-auto 11.24 timeout | - |
| 5 | 1309 | `1RB1LD_1LC0RF_0RD0LB_1LB0LE_1LA---_0RA0RF` | 87 | 9.61 | 7.59 | 8.97 | 14.09 | 8.76 | hl2-7 14.09 memcap | hl2-7 14.09 memcap | - |
| 6 | 1965 | `1RB1RC_0LC1RE_1RA0LD_1LB0RD_0RF---_0RA0RF` | 87 | 9.72 | 7.85 | 9.04 | 13.47 | 8.71 | hl2-7 13.47 memcap | hl2-7 13.47 memcap | - |
| 7 | 2090 | `1RB1LE_0RC1RC_0RD0RB_1RE0RF_1LA0LE_---1RB` | 87 | 18.03 | 12.53 | 12.64 | 11.72 | 8.52 | ind3-sel-k6-o0 18.03 timeout | ind3-sel-k6-o0 18.03 timeout | - |
| 8 | 2327 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_0LA---` | 87 | 9.33 | 7.59 | 11.34 | 8.29 | 9.06 | fs-auto 11.34 timeout | fs-auto 11.34 timeout | - |
| 9 | 2336 | `1RB0LD_0RC---_1LD0RF_0LE0RA_0RA1LF_0LA1LB` | 87 | 9.34 | 7.59 | 11.5 | 8.28 | 9.16 | fs-auto 11.5 timeout | fs-auto 11.5 timeout | - |
| 10 | 2968 | `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC` | 87 | 9.33 | 7.61 | 11.39 | 7.97 | 8.11 | fs-auto 11.39 timeout | fs-auto 11.39 timeout | - |
| 11 | 3006 | `1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---` | 87 | 11.04 | 8.06 | 8.97 | 13.38 | 8.54 | hl2-7 13.38 memcap | hl2-7 13.38 memcap | - |
| 12 | 3292 | `1RB1LF_1LC1RD_1RA1LA_0RA0RE_0RC---_1RF0LC` | 87 | 8.87 | 7.61 | 9.69 | 13.9 | 8.95 | hl2-8 13.9 memcap | hl2-8 13.9 memcap | - |
| 13 | 3389 | `1RB0LB_1RC0LA_1RD---_0RE1LD_1LF0RF_1LA1RB` | 87 | 8.72 | 7.56 | 8.96 | 13.05 | 9.81 | hl2-7 13.05 memcap | hl2-7 13.05 memcap | - |
| 14 | 3919 | `1RB0LA_0RC---_1RD0LE_0LC0RE_1RF0RB_1LA1RD` | 87 | 9.3 | 7.58 | 11.35 | 8.29 | 8.48 | fs-auto 11.35 timeout | fs-auto 11.35 timeout | - |
| 15 | 4176 | `1RB0RC_1LC1RE_0LE0LD_1LC0LB_0RA0RF_1RA---` | 87 | 8.9 | 7.69 | 9.63 | 8.3 | 11.65 | cas2-k48 11.65 timeout | cas2-k48 11.65 timeout | - |
| 16 | 4320 | `1RB0RE_0RC0RF_1LD1RA_1RE0LD_0LB1RC_1LE---` | 87 | 9.56 | 7.67 | 8.91 | 8.29 | 12.93 | cas2-k48 12.93 timeout | cas2-k48 12.93 timeout | - |
| 17 | 4608 | `1RB0LE_1RC1RF_1RD0RA_1LE0RC_1LC0LD_0RD---` | 87 | 10.83 | 8.89 | 9.01 | 13.53 | 8.49 | hl2-8 13.53 memcap | hl2-8 13.53 memcap | - |
| 18 | 4905 | `1RB1RE_1LC1RE_---1LD_1LE0LB_0RF0LD_1RD1RA` | 87 | 9.46 | 7.78 | 9.02 | 13.95 | 8.65 | hl2-9 13.95 memcap | hl2-9 13.95 memcap | - |
| 19 | 5088 | `1RB1LE_1LC0LF_1LA1RD_1LB0RD_0LC0LA_---1RA` | 87 | 8.8 | 7.58 | 9.73 | 8.3 | 12.67 | cas2-k48 12.67 timeout | cas2-k48 12.67 timeout | - |
| 20 | 5380 | `1RB1LD_1LC---_1RE0LD_1LC1LD_1RF0RE_1RA0RC` | 87 | 15.48 | 10.13 | 10.4 | 9.81 | 8.46 | ind3-sel-k12-o0 15.48 timeout | ind3-sel-k12-o0 15.48 timeout | - |
| 21 | 5788 | `1RB0LD_1RC0RF_1LA1RF_0LA0RE_1LD---_0RA0RD` | 87 | 9.97 | 7.64 | 9.12 | 13.59 | 8.62 | hl2-9 13.59 memcap | hl2-9 13.59 memcap | - |
| 22 | 6741 | `1RB1LD_1RC0LE_1LA1RE_0LF1LA_1RB0RB_---0LB` | 87 | 17.6 | 7.78 | 9.0 | 11.58 | 8.67 | ind3-sel-k12-o6 17.6 timeout | ind3-sel-k12-o6 17.6 timeout | - |
| 23 | 7085 | `1RB1RA_1LC0RF_1LD1LC_1LE0LB_0LF---_1RA1RB` | 87 | 9.35 | 7.79 | 11.49 | 7.86 | 7.94 | fs-auto 11.49 timeout | fs-auto 11.49 timeout | - |
| 24 | 7846 | `1RB0LA_1RC---_0LD1RD_0RA0RE_0RF1RC_1LF0LA` | 87 | 9.1 | 7.51 | 10.54 | 8.12 | 8.48 | fs-auto 10.54 timeout | fs-auto 10.54 timeout | - |
| 25 | 8002 | `1RB1RE_0RC---_1RD0RD_1LE0LF_1RA0LD_1LC1RB` | 87 | 9.76 | 7.64 | 8.89 | 13.97 | 8.65 | hl2-7 13.97 memcap | hl2-7 13.97 memcap | - |
| 26 | 8084 | `1RB1LC_1LC1RD_1LA0LB_0RB1RE_1RF0RA_---0RC` | 87 | 14.05 | 9.72 | 9.87 | 9.84 | 8.54 | ind3-sel-k14-o13 14.05 timeout | ind3-sel-k14-o13 14.05 timeout | - |
| 27 | 8646 | `1RB0RD_0LC1LD_1RA1LA_1RE1LB_---0RF_1RA1RF` | 87 | 13.12 | 7.56 | 8.7 | 7.96 | 8.23 | ind3-agg-k14 13.12 timeout | ind3-agg-k14 13.12 timeout | - |
| 28 | 8754 | `1RB0RE_1RC0RA_0LD0LB_0LA1LE_1LC1LF_0LA---` | 87 | 9.03 | 7.8 | 9.78 | 12.99 | 8.69 | hl2-7 12.99 memcap | hl2-7 12.99 memcap | - |
| 29 | 8805 | `1RB1RE_1LC1RC_0RF1LD_1LE0LB_1LB0RA_---1RA` | 87 | 8.69 | 7.57 | 9.7 | 11.87 | 9.45 | hl2-7 11.87 memcap | hl2-7 11.87 memcap | - |
| 30 | 9074 | `1RB1RA_1LC1LE_1RA1LD_0LB0LC_1LF0RE_1LB---` | 87 | 9.28 | 7.57 | 9.8 | 8.26 | 12.07 | cas2-k48 12.07 timeout | cas2-k48 12.07 timeout | - |
| 31 | 9123 | `1RB1LF_1LC1RB_1LF1LD_1LE0RD_1LB---_1LA0LA` | 87 | 8.8 | 7.56 | 9.76 | 13.97 | 8.86 | hl2-9 13.97 memcap | hl2-9 13.97 memcap | - |
| 32 | 9129 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0RC---` | 87 | 9.78 | 7.57 | 8.98 | 13.64 | 8.58 | hl2-7 13.64 memcap | hl2-7 13.64 memcap | - |
| 33 | 9146 | `1RB0LF_1LC0RB_0LD1LA_0RA1LE_0LA0RA_1LA---` | 87 | 8.81 | 7.73 | 9.71 | 13.8 | 8.97 | hl2-9 13.8 memcap | hl2-9 13.8 memcap | - |
| 34 | 9169 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_0LC---` | 87 | 8.8 | 7.6 | 11.48 | 8.29 | 9.6 | fs-auto 11.48 timeout | fs-auto 11.48 timeout | - |
| 35 | 9516 | `1RB0LE_1LC1RA_1RA1LD_0LC0LA_0RE1RF_0RC---` | 87 | 9.7 | 7.7 | 9.73 | 11.5 | 8.63 | hl2-7 11.5 memcap | hl2-7 11.5 memcap | - |
| 36 | 9785 | `1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA` | 87 | 110493.2 | 12.49 | 12.5 | 11.79 | 8.54 | ind3-sel-k2-o0 110493.2 timeout | ind3-sel-k2-o0 110493.2 timeout | - |
| 37 | 10442 | `1RB0RF_1LC0RA_1LD1LB_0LE---_1LA0LA_1RE1LD` | 87 | 9.59 | 7.65 | 8.97 | 13.93 | 8.72 | hl2-7 13.93 memcap | hl2-7 13.93 memcap | - |
| 38 | 10642 | `1RB1RD_1LC0LE_1LD0LB_0RB0RA_1RD1LF_0LC---` | 87 | 8.85 | 7.6 | 9.74 | 13.46 | 8.83 | hl2-7 13.46 memcap | hl2-7 13.46 memcap | - |
| 39 | 10681 | `1RB0LA_0RC1RD_0LD1RE_1LA0RF_0RD0LD_1RD---` | 87 | 8.81 | 7.74 | 9.74 | 13.33 | 8.97 | hl2-9 13.33 memcap | hl2-9 13.33 memcap | - |
| 40 | 10690 | `1RB0LE_1RC1RA_1RD0RF_1RE0RA_1LA1LD_1RA---` | 87 | 9.41 | 7.62 | 11.44 | 8.41 | 9.33 | fs-auto 11.44 timeout | fs-auto 11.44 timeout | - |
| 41 | 10753 | `1RB---_1LC0RF_1RF0LD_0LE1LC_0RC0LC_1RB0RA` | 87 | 9.54 | 7.64 | 11.48 | 8.81 | 8.71 | fs-auto 11.48 timeout | fs-auto 11.48 timeout | - |
| 42 | 11019 | `1RB0RD_1RC0LF_1LA0LB_---1RE_1LB1RA_0LC0RA` | 87 | 8.75 | 7.7 | 8.96 | 13.58 | 9.66 | hl2-8 13.58 memcap | hl2-8 13.58 memcap | - |
| 43 | 11545 | `1RB1LD_1LC0RD_0LA0RB_0LE1LF_1RF0LC_0RB---` | 87 | 9.49 | 7.63 | 11.38 | 8.3 | 9.38 | fs-auto 11.38 timeout | fs-auto 11.38 timeout | - |
| 44 | 11596 | `1RB0LF_1RC0RB_0RD1LE_0LE0RA_1LC1LA_0LD---` | 87 | 8.74 | 7.62 | 9.72 | 12.68 | 9.65 | hl2-7 12.68 memcap | hl2-7 12.68 memcap | - |
| 45 | 12189 | `1RB1RF_1LC0LA_---0LD_1LE1RB_0RA0LB_1RE0RE` | 87 | 8.8 | 7.68 | 9.72 | 13.92 | 8.92 | hl2-9 13.92 memcap | hl2-9 13.92 memcap | - |
| 46 | 12600 | `1RB0LF_1RC1RB_1LD0RA_1LA0LE_0LC1LC_1LE---` | 87 | 8.74 | 7.7 | 8.97 | 12.75 | 9.72 | hl2-8 12.75 memcap | hl2-8 12.75 memcap | - |
| 47 | 12692 | `1RB1LD_1RC1RE_1LA0RA_1RC0LB_0LA1RF_---1RB` | 87 | 10.54 | 7.61 | 8.83 | 13.83 | 8.7 | hl2-7 13.83 memcap | hl2-7 13.83 memcap | - |
| 48 | 12891 | `1RB0LD_0RC1RB_0RD0RA_1LE0RD_1LF---_0LA1LA` | 87 | 9.71 | 7.74 | 8.99 | 12.08 | 8.65 | hl2-7 12.08 memcap | hl2-7 12.08 memcap | - |
| 49 | 12989 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1RA---` | 87 | 9.83 | 7.59 | 8.93 | 13.42 | 8.62 | hl2-9 13.42 memcap | hl2-9 13.42 memcap | - |
| 50 | 13552 | `1RB0LB_1RC1LC_1LD1RE_---0LA_1RE0RF_1RA0LF` | 87 | 8.71 | 7.62 | 9.04 | 12.9 | 9.91 | hl2-7 12.9 memcap | hl2-7 12.9 memcap | - |
| 51 | 13743 | `1RB0LC_0LC1RF_1LE1RD_0RC1RC_0LA1LA_---1RA` | 87 | 8.84 | 7.73 | 8.96 | 13.65 | 9.63 | hl2-9 13.65 memcap | hl2-9 13.65 memcap | - |
| 52 | 13768 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_1RC---` | 87 | 9.82 | 7.56 | 8.94 | 13.81 | 8.57 | hl2-7 13.81 memcap | hl2-7 13.81 memcap | - |
| 53 | 14216 | `1RB1LE_1RC0RB_1RD1LF_1LA0LC_1LD0LA_---0RE` | 87 | 9.53 | 7.55 | 8.8 | 8.23 | 12.89 | cas2-k32 12.89 timeout | cas2-k32 12.89 timeout | - |
| 54 | 14847 | `1RB0LC_1RC0RA_1LA0LD_1LE0RB_1RD1LF_0LA---` | 87 | 10.97 | 8.51 | 8.95 | 13.42 | 8.54 | hl2-7 13.42 memcap | hl2-7 13.42 memcap | - |
| 55 | 15053 | `1RB1LC_0RC0RB_1LD0LA_1LE---_1LF1RA_1LA1LC` | 87 | 8.91 | 7.62 | 9.89 | 14.09 | 11.01 | hl2-7 14.09 memcap | hl2-7 14.09 memcap | - |
| 56 | 15252 | `1RB0LF_1LC0LD_1RD1LB_---1RE_0RA1RE_1LA0LE` | 87 | 18.36 | 7.78 | 9.15 | 11.79 | 8.65 | ind3-sel-k14-o0 18.36 timeout | ind3-sel-k14-o0 18.36 timeout | - |
| 57 | 15414 | `1RB---_0RC0LD_1LB1RC_0LE0LF_1RD1LE_1RF1RA` | 87 | 13.78 | 9.34 | 9.56 | 9.6 | 8.45 | ind3-sel-k12-o11 13.78 timeout | ind3-sel-k12-o11 13.78 timeout | - |
| 58 | 16113 | `1RB0LC_1RC1RF_1LD0RA_1LE0LD_1RC0LA_0LA---` | 87 | 18.22 | 7.75 | 8.95 | 11.21 | 8.43 | ind3-sel-k6-o0 18.22 timeout | ind3-sel-k6-o0 18.22 timeout | - |
| 59 | 16554 | `1RB0RD_1RC0RA_0LA0LE_1LC1RF_1LA1LC_0RB---` | 87 | 8.92 | 7.58 | 9.73 | 13.19 | 8.75 | hl2-8 13.19 memcap | hl2-8 13.19 memcap | - |
| 60 | 16609 | `1RB1RC_1LC1LE_1RD0RA_1LB0RA_0LD1LF_1LD---` | 87 | 9.57 | 7.7 | 8.87 | 13.85 | 8.68 | hl2-9 13.85 memcap | hl2-9 13.85 memcap | - |
| 61 | 16925 | `1RB0RC_1RC---_1LD1RE_1LE0LD_1RA0LF_0RC0RB` | 87 | 9.49 | 7.61 | 8.93 | 13.13 | 8.82 | hl2-7 13.13 memcap | hl2-7 13.13 memcap | - |
| 62 | 17454 | `1RB---_0RC0RE_1RD1RF_1LE0LB_1RC0LD_1RC1RA` | 87 | 9.69 | 7.81 | 8.96 | 14.03 | 8.73 | hl2-7 14.03 memcap | hl2-7 14.03 memcap | - |
| 63 | 17826 | `1RB0LD_1RC0RB_1LA0RD_1LA0RE_1RF---_0LC0LF` | 87 | 8.74 | 7.57 | 9.67 | 8.66 | 11.89 | cas2-k48 11.89 timeout | cas2-k48 11.89 timeout | - |
| 64 | 18046 | `1RB0RE_0RC1RE_1RD1LE_0LE---_1RA1LF_1RF0LC` | 87 | 9.7 | 7.75 | 8.89 | 13.31 | 8.63 | hl2-7 13.31 memcap | hl2-7 13.31 memcap | - |
| 65 | 18251 | `1RB0LD_1RC0RF_0LD0LE_1RF1LC_0LB1LE_0RA---` | 87 | 10.03 | 7.7 | 8.93 | 13.62 | 8.58 | hl2-8 13.62 memcap | hl2-8 13.62 memcap | - |
| 66 | 18358 | `1RB0LD_1RC0RB_1RD1RF_1LE0LD_1RB1LA_---0RE` | 87 | 15.12 | 7.71 | 8.96 | 8.91 | 8.54 | ind3-sel-k12-o11 15.12 timeout | ind3-sel-k12-o11 15.12 timeout | - |
| 67 | 18397 | `1RB1RD_1RC1LD_0LA1RA_1LE0RC_---1LF_0LA0LB` | 87 | 8.76 | 7.59 | 9.73 | 14.03 | 8.84 | hl2-8 14.03 memcap | hl2-8 14.03 memcap | - |
| 68 | 18495 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0RD---` | 87 | 9.8 | 7.53 | 8.99 | 13.52 | 8.55 | hl2-8 13.52 memcap | hl2-8 13.52 memcap | - |
| 69 | 19219 | `1RB1LD_1RC1RE_1LA0RA_1RC0LB_0LA1RF_---1RD` | 87 | 9.77 | 7.59 | 8.86 | 13.95 | 8.72 | hl2-7 13.95 memcap | hl2-7 13.95 memcap | - |
| 70 | 19442 | `1RB---_0RC0LA_1LD0RB_1LE0RF_1LF1LC_1LB0LD` | 87 | 17.36 | 7.64 | 9.01 | 12.13 | 8.69 | ind3-sel-k12-o11 17.36 timeout | ind3-sel-k12-o11 17.36 timeout | - |
| 71 | 19849 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0LC---` | 87 | 9.85 | 7.62 | 8.98 | 13.61 | 8.62 | hl2-8 13.61 memcap | hl2-8 13.61 memcap | - |
| 72 | 20053 | `1RB0LC_1LC0RD_1LF1LA_1LB1RE_1RB1LE_---0LE` | 87 | 8.89 | 7.64 | 8.98 | 13.6 | 9.6 | hl2-7 13.6 memcap | hl2-7 13.6 memcap | - |
| 73 | 20489 | `1RB1RE_1LC1RD_1LA1LC_0RA0RB_1RF0LE_1RA---` | 87 | 8.78 | 7.59 | 9.0 | 9.28 | 12.72 | cas2-k60 12.72 timeout | cas2-k60 12.72 timeout | - |
| 74 | 21160 | `1RB0RD_1LC0LE_0RA0LB_1RC1RF_1LB1RD_0RC---` | 87 | 8.89 | 7.76 | 9.77 | 13.8 | 8.81 | hl2-8 13.8 memcap | hl2-8 13.8 memcap | - |
| 75 | 21328 | `1RB---_1LC0RB_0LD0LC_1RE1RB_1RD1LF_1LA0LE` | 87 | 115059.8 | 12.36 | 12.7 | 11.92 | 8.52 | ind3-sel-k2-o0 115059.8 timeout | ind3-sel-k2-o0 115059.8 timeout | - |
| 76 | 21414 | `1RB0LD_1RC1RB_1RD0RA_0LE1LF_---1LA_1LA0LC` | 87 | 9.46 | 7.66 | 9.75 | 11.09 | 8.76 | hl2-7 11.09 memcap | hl2-7 11.09 memcap | - |
| 77 | 21494 | `1RB---_0RC0RF_0RD0RA_1RE0LB_1LF0LE_1RC0LE` | 87 | 15.34 | 9.35 | 9.72 | 10.51 | 8.47 | ind3-sel-k12-o11 15.34 timeout | ind3-sel-k12-o11 15.34 timeout | - |
| 78 | 21561 | `1RB---_0LC0LB_1RF0LD_1RE0RB_1LB0RC_0RD1RA` | 87 | 9.79 | 7.54 | 9.0 | 13.66 | 8.49 | hl2-7 13.66 memcap | hl2-7 13.66 memcap | - |
| 79 | 21606 | `1RB0LA_0RC1RF_0LD1RE_1LA0RB_0RD---_1RA1RD` | 87 | 9.25 | 7.61 | 9.71 | 7.26 | 12.5 | cas2-k48 12.5 timeout | cas2-k48 12.5 timeout | - |
| 80 | 21851 | `1RB0RC_1RC1RA_1LD0RA_0LE1RA_---1LF_1RB0LF` | 87 | 8.75 | 7.63 | 8.91 | 14.15 | 9.63 | hl2-9 14.15 memcap | hl2-9 14.15 memcap | - |
| 81 | 21883 | `1RB1LF_1RC1RF_0LD1RE_---1LC_0RB1RE_1LA0LE` | 87 | 11.68 | 7.7 | 8.77 | 10.19 | 8.69 | ind3-sel-k14-o13 11.68 timeout | ind3-sel-k14-o13 11.68 timeout | - |
| 82 | 22247 | `1RB---_1LC0RF_0RA0LD_1LE1LA_1RF0LF_0LC0RA` | 87 | 11.25 | 7.64 | 8.8 | 8.28 | 9.2 | ind3-sel-k14-o7 11.25 timeout | ind3-sel-k14-o7 11.25 timeout | - |
| 83 | 22262 | `1RB1RF_1RC0RA_1LD1RB_1LE0LD_0RA0LB_0RB---` | 87 | 9.37 | 7.62 | 9.78 | 8.27 | 11.78 | cas2-k32 11.78 timeout | cas2-k32 11.78 timeout | - |
| 84 | 22465 | `1RB1LE_1LC1RC_1LA1RD_1LD0RB_0LC0LF_0LB---` | 87 | 8.79 | 7.64 | 8.91 | 13.89 | 9.63 | hl2-9 13.89 memcap | hl2-9 13.89 memcap | - |
| 85 | 23154 | `1RB0LE_1RC0LD_1RD1RA_1RE0RB_0LA0RF_1LE---` | 87 | 11.43 | 7.6 | 8.98 | 13.81 | 8.64 | hl2-8 13.81 memcap | hl2-8 13.81 memcap | - |
| 86 | 23160 | `1RB1RA_1RC0RE_0RD1LE_0LE---_1LF0LC_0RA1LC` | 87 | 9.66 | 7.6 | 8.9 | 13.36 | 8.63 | hl2-8 13.36 memcap | hl2-8 13.36 memcap | - |
| 87 | 23376 | `1RB1LE_0LC1RE_---1LD_0RD1LA_0RF1RF_1RA0LB` | 88 | 8.75 | 7.62 | 8.97 | 13.03 | 9.53 | hl2-9-s 13.03 memcap | hl2-9-s 13.03 memcap | - |
| 88 | 23933 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_0RD1RB_0RC---` | 87 | 8.73 | 7.59 | 9.7 | 7.18 | 12.36 | cas2-k60 12.36 timeout | cas2-k60 12.36 timeout | - |
| 89 | 24009 | `1RB1RA_0RC1RC_1LD0LF_0LE1LE_1RA0LB_---0LC` | 87 | 9.66 | 7.65 | 8.97 | 14.13 | 8.71 | hl2-9 14.13 memcap | hl2-9 14.13 memcap | - |
| 90 | 24506 | `1RB---_0RC0LA_1LD0RB_1LE1LD_1LF0LC_1LB1RE` | 87 | 9.35 | 7.65 | 11.45 | 8.12 | 8.48 | fs-auto 11.45 timeout | fs-auto 11.45 timeout | - |
| 91 | 24566 | `1RB0LB_1LC1RE_1LA1LD_0RB1LF_1LA0RC_---1LC` | 87 | 10.15 | 7.59 | 9.01 | 13.74 | 8.68 | hl2-8 13.74 memcap | hl2-8 13.74 memcap | - |
| 92 | 25221 | `1RB0RB_1RC0LE_1LD1LA_---0LC_1RF1LE_1RA0RA` | 87 | 9.7 | 7.69 | 8.97 | 11.61 | 8.68 | hl2-7 11.61 memcap | hl2-7 11.61 memcap | - |
| 93 | 25239 | `1RB1LE_1LB1LC_1RD0LE_---0RB_1RF1LA_0RA0RD` | 88 | 8.91 | 7.64 | 9.76 | 12.94 | 8.81 | hl2-9-s 12.94 memcap | hl2-9-s 12.94 memcap | - |
| 94 | 25358 | `1RB0LC_1LC0RB_0LE0LD_1LC---_0RA1LF_1LA1LF` | 87 | 8.84 | 7.62 | 9.75 | 13.34 | 8.75 | hl2-7 13.34 memcap | hl2-7 13.34 memcap | - |
| 95 | 25604 | `1RB0RD_1LC1RE_0LD1LC_1RA0LA_1RF0RC_---1RA` | 87 | 9.35 | 7.55 | 9.81 | 8.59 | 13.16 | cas2-k48 13.16 timeout | cas2-k48 13.16 timeout | - |
| 96 | 25624 | `1RB0LA_0RC---_0RD0RF_1LD0LE_0LA1LE_1RA0RE` | 87 | 8.77 | 7.75 | 9.75 | 11.3 | 9.56 | hl2-7 11.3 memcap | hl2-7 11.3 memcap | - |
| 97 | 25702 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0LC---` | 87 | 9.87 | 7.55 | 8.97 | 13.46 | 8.64 | hl2-8 13.46 memcap | hl2-8 13.46 memcap | - |
| 98 | 25733 | `1RB1RA_1LC0RA_1LD0LC_0LE0LB_1LF1RF_1LA---` | 87 | 15.68 | 10.21 | 10.38 | 9.97 | 8.42 | ind3-sel-k12-o6 15.68 timeout | ind3-sel-k12-o6 15.68 timeout | - |
| 99 | 25821 | `1RB0RB_1RC1RA_0LD1LC_0RA1LE_1LF0LC_---1LA` | 87 | 17.62 | 7.46 | 8.95 | 10.99 | 8.49 | ind3-sel-k12-o6 17.62 timeout | ind3-sel-k12-o6 17.62 timeout | - |
| 100 | 25839 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_1LD---` | 87 | 9.87 | 7.57 | 8.97 | 13.42 | 8.6 | hl2-8 13.42 memcap | hl2-8 13.42 memcap | - |
| 101 | 25899 | `1RB1RF_1LC1LF_---1LD_1LE0RA_1RE1LB_1RD0LD` | 87 | 8.86 | 7.7 | 9.74 | 12.96 | 8.84 | hl2-7 12.96 memcap | hl2-7 12.96 memcap | - |
| 102 | 26127 | `1RB0RA_1LC0RC_1LF0RD_1RA1LE_0LC---_1LD0LA` | 87 | 9.63 | 7.71 | 8.99 | 13.83 | 8.72 | hl2-7 13.83 memcap | hl2-7 13.83 memcap | - |
| 103 | 26350 | `1RB---_1RC1LE_0RD0RF_0RE0LA_1LF0LB_1LA1LD` | 87 | 17.92 | 7.7 | 8.74 | 10.97 | 8.67 | ind3-sel-k14-o13 17.92 timeout | ind3-sel-k14-o13 17.92 timeout | - |
| 104 | 26463 | `1RB0LD_1LC0RD_1LA0LC_1RE0LB_1RB1RF_0LD---` | 87 | 20.21 | 7.69 | 9.0 | 11.32 | 8.48 | ind3-sel-k6-o3 20.21 timeout | ind3-sel-k6-o3 20.21 timeout | - |
| 105 | 26817 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0RB---` | 87 | 9.86 | 7.55 | 8.92 | 13.8 | 8.64 | hl2-9 13.8 memcap | hl2-9 13.8 memcap | - |
| 106 | 26895 | `1RB1LD_1LC0RE_1LA0LD_0LB0LE_0RB0LF_1RE---` | 87 | 10.56 | 7.65 | 9.08 | 13.54 | 8.6 | hl2-9 13.54 memcap | hl2-9 13.54 memcap | - |
| 107 | 27281 | `1RB1RF_1LC0RD_1RE0LD_0RE0LF_0LB0RA_0LC---` | 87 | 9.34 | 7.62 | 8.66 | 8.28 | 10.16 | cas2-k48 10.16 timeout | cas2-k48 10.16 timeout | - |
| 108 | 27795 | `1RB1RF_1LC0RE_1LE1LD_1RE0LC_1RA1RA_1RD---` | 87 | 8.76 | 7.59 | 9.72 | 8.22 | 11.69 | cas2-k48 11.69 timeout | cas2-k48 11.69 timeout | - |
| 109 | 28031 | `1RB1RA_1LC0LF_1RA1LD_1LB1LE_1LC0LC_---0RA` | 87 | 9.34 | 7.65 | 11.38 | 7.99 | 8.39 | fs-auto 11.38 timeout | fs-auto 11.38 timeout | - |
| 110 | 28035 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_1RB0RD_0RB---` | 87 | 8.79 | 7.59 | 9.66 | 7.19 | 12.46 | cas2-k60 12.46 timeout | cas2-k60 12.46 timeout | - |
| 111 | 28668 | `1RB0RA_1RC0RF_0RD1LE_0LE---_1LF1LE_1RA0LC` | 87 | 9.9 | 7.67 | 8.9 | 13.05 | 8.65 | hl2-7 13.05 memcap | hl2-7 13.05 memcap | - |
| 112 | 28830 | `1RB1LD_1RC0RA_1LA1RE_0LA0LB_0RB1RF_---1RD` | 87 | 17.49 | 11.66 | 11.99 | 11.16 | 8.48 | ind3-agg-k14 17.49 timeout | ind3-agg-k14 17.49 timeout | - |
| 113 | 29537 | `1RB0RA_0RC0LE_0LD1RA_1LB0RF_0LD1LC_1RD---` | 87 | 9.6 | 7.63 | 8.96 | 13.64 | 8.73 | hl2-9 13.64 memcap | hl2-9 13.64 memcap | - |
| 114 | 29687 | `1RB---_0RC0LF_1LD0RE_1RC0LB_1RD1RA_1LB0LC` | 87 | 12.54 | 7.74 | 8.97 | 9.26 | 8.51 | ind3-sel-k12-o6 12.54 timeout | ind3-sel-k12-o6 12.54 timeout | - |
| 115 | 29824 | `1RB0RF_1RC0RA_1LD1RB_1LE0LD_1LB0LB_0RB---` | 87 | 9.51 | 7.65 | 8.74 | 8.29 | 11.84 | cas2-k32 11.84 timeout | cas2-k32 11.84 timeout | - |
| 116 | 29825 | `1RB0RA_1LC0RA_0LD0LC_1RD1RE_1LF0LE_---0LB` | 87 | 9.95 | 7.79 | 8.82 | 13.69 | 8.58 | hl2-9 13.69 memcap | hl2-9 13.69 memcap | - |
| 117 | 30773 | `1RB---_1LC0RF_1LD0LC_0RE0LF_0RD1LA_1RB0LE` | 87 | 8.71 | 7.5 | 8.87 | 13.72 | 9.77 | hl2-7 13.72 memcap | hl2-7 13.72 memcap | - |
| 118 | 30875 | `1RB0LE_1LC0RD_0RA1LD_0LC1RA_1LF1LA_---1LA` | 87 | 19.59 | 7.71 | 8.93 | 11.73 | 8.51 | ind3-sel-k9-o8 19.59 timeout | ind3-sel-k9-o8 19.59 timeout | - |
| 119 | 31128 | `1RB0LC_0LA1RD_1LA0RE_1RE0RF_1LF---_1LB1RF` | 87 | 9.34 | 7.6 | 11.3 | 8.12 | 8.27 | fs-auto 11.3 timeout | fs-auto 11.3 timeout | - |
| 120 | 31371 | `1RB1LA_0LC0RC_1LE1RD_1RE1RC_1LF0LA_---1LE` | 87 | 17.73 | 11.77 | 12.05 | 11.33 | 8.46 | ind3-agg-k10 17.73 timeout | ind3-agg-k10 17.73 timeout | - |
| 121 | 31480 | `1RB0RE_1LC0LB_1RD0LB_1RF0LA_1RC---_0RA0LD` | 87 | 8.69 | 7.62 | 9.72 | 13.42 | 8.85 | hl2-8 13.42 memcap | hl2-8 13.42 memcap | - |
| 122 | 32070 | `1RB1LF_0LC0RE_1LA1RD_0LB1LB_1RC1RD_0LD---` | 87 | 8.72 | 7.7 | 8.93 | 13.41 | 9.56 | hl2-7 13.41 memcap | hl2-7 13.41 memcap | - |
| 123 | 32161 | `1RB0LB_0RC0LE_1RD0RF_1LB1RB_0LA0RE_1RE---` | 87 | 8.74 | 7.58 | 9.76 | 7.38 | 12.5 | cas2-k48 12.5 timeout | cas2-k48 12.5 timeout | - |
| 124 | 32304 | `1RB0RC_0LC0LE_1RA0RD_1LB1RF_1LC1LB_0RA---` | 87 | 9.38 | 7.57 | 8.93 | 13.85 | 8.67 | hl2-7 13.85 memcap | hl2-7 13.85 memcap | - |
| 125 | 32641 | `1RB0RC_1LA0LD_1RB0RD_1LE0RF_0LB0RB_1RC---` | 87 | 8.68 | 7.66 | 11.48 | 8.73 | 9.61 | fs-auto 11.48 timeout | fs-auto 11.48 timeout | - |
| 126 | 32883 | `1RB0RA_1LC0RE_0LD0LB_1LA1LF_1RA0LF_1LC---` | 86 | 17.44 | 11.47 | 11.66 | 11.13 | 8.56 | ind3-agg-k12 17.44 timeout | ind3-agg-k12 17.44 timeout | - |
| 127 | 33448 | `1RB0LB_1RC0LD_0LA1RD_1LC1LE_1LF0RE_1LD---` | 86 | 8.82 | 7.61 | 8.91 | 9.72 | 11.53 | cas2-k32 11.53 timeout | cas2-k32 11.53 timeout | - |
| 128 | 33818 | `1RB1RF_1RC0RF_0RD0LC_1LE1RA_1LC---_1RB0RE` | 86 | 8.75 | 7.66 | 9.82 | 7.71 | 12.53 | cas2-k48 12.53 timeout | cas2-k48 12.53 timeout | - |
| 129 | 34042 | `1RB1LF_1LC0RD_---1LD_1RB1RE_1LA0LB_0LA0LE` | 86 | 12.73 | 8.73 | 8.98 | 13.98 | 8.56 | hl2-8 13.98 memcap | hl2-8 13.98 memcap | - |
| 130 | 34090 | `1RB1LF_1LC1RB_1LE1LD_1LB0RD_1LF---_1LA0LA` | 86 | 8.81 | 7.64 | 9.71 | 13.94 | 8.88 | hl2-9 13.94 memcap | hl2-9 13.94 memcap | - |
| 131 | 34517 | `1RB0LA_1LC0RD_0LD1LA_1LF0RE_1LB1RE_1RD---` | 86 | 8.75 | 7.67 | 9.75 | 13.6 | 8.86 | hl2-8 13.6 memcap | hl2-8 13.6 memcap | - |
| 132 | 34590 | `1RB1RC_1LC0RC_0RA0LD_0LE---_0LF1LD_1LC1LE` | 86 | 23.75 | 11.21 | 11.16 | 10.69 | 8.55 | ind3-sel-k2-o0 23.75 timeout | ind3-sel-k2-o0 23.75 timeout | - |
| 133 | 35069 | `1RB0LC_1LC0RE_1LD1LB_1LA1LD_1RF0RA_---1RE` | 86 | 16.67 | 7.81 | 8.98 | 11.36 | 8.55 | ind3-agg-k12 16.67 timeout | ind3-agg-k12 16.67 timeout | - |
| 134 | 35160 | `1RB0LE_0RC---_1RD0LA_1RE0RA_0LF1LD_1LC1RF` | 86 | 8.79 | 7.69 | 8.98 | 13.7 | 9.7 | hl2-7 13.7 memcap | hl2-7 13.7 memcap | - |
| 135 | 35167 | `1RB1RD_0LC1RA_1LA1LC_1RA1LE_1RF0LD_---0RE` | 86 | 14.22 | 9.81 | 9.96 | 9.87 | 8.5 | ind3-sel-k4-o0 14.22 timeout | ind3-sel-k4-o0 14.22 timeout | - |
| 136 | 35366 | `1RB1LF_0RC1RD_1LA1LD_1LE0RA_---1LC_0LA1LA` | 86 | 8.83 | 7.64 | 8.96 | 13.6 | 9.6 | hl2-9 13.6 memcap | hl2-9 13.6 memcap | - |
| 137 | 35717 | `1RB0LA_0RC0LE_0RD1RC_1LD1RE_1LA1RF_---0RB` | 86 | 8.71 | 7.5 | 8.93 | 13.36 | 9.74 | hl2-7 13.36 memcap | hl2-7 13.36 memcap | - |
| 138 | 36364 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE1RF` | 86 | 8.76 | 7.66 | 9.73 | 12.52 | 8.79 | hl2-8 12.52 memcap | hl2-8 12.52 memcap | - |
| 139 | 36498 | `1RB1RA_1LC0RC_---0LD_0LE0RF_1RE0RA_0LF1LB` | 86 | 8.74 | 7.72 | 9.76 | 11.26 | 9.66 | hl2-7 11.26 memcap | hl2-7 11.26 memcap | - |
| 140 | 36670 | `1RB0LF_1LC0LA_1RA0RD_---1RE_1LA1RC_0LB0RC` | 86 | 8.72 | 7.55 | 8.96 | 13.59 | 9.52 | hl2-9 13.59 memcap | hl2-9 13.59 memcap | - |
| 141 | 36703 | `1RB0LE_0RC---_1RD0LA_1RE0RA_1LC0LF_0RC1LC` | 86 | 8.76 | 7.7 | 8.92 | 11.66 | 9.55 | hl2-9 11.66 memcap | hl2-9 11.66 memcap | - |
| 142 | 36869 | `1RB0LE_0LC0RA_1LE0RD_0RB---_0LF0LD_1LA0LF` | 86 | 8.76 | 7.59 | 9.71 | 8.41 | 11.85 | cas2-k48 11.85 timeout | cas2-k48 11.85 timeout | - |
| 143 | 37222 | `1RB0LB_0LC0RD_1LA1LB_0RE---_0RF1RD_1RB1RE` | 86 | 21.74 | 10.82 | 10.78 | 10.26 | 8.48 | ind3-sel-k2-o0 21.74 timeout | ind3-sel-k2-o0 21.74 timeout | - |
| 144 | 37401 | `1RB0RE_1LC1RA_1LD0LC_1LA0LA_1RA0RF_0RA---` | 86 | 9.3 | 7.64 | 9.82 | 8.29 | 12.16 | cas2-k32 12.16 timeout | cas2-k32 12.16 timeout | - |
| 145 | 37843 | `1RB0LC_1RC0RA_1LA0LD_1LE0RB_1RB1LF_0LA---` | 86 | 10.52 | 10.33 | 10.33 | 13.22 | 8.5 | hl2-9 13.22 memcap | hl2-9 13.22 memcap | - |
| 146 | 37988 | `1RB0LD_1RC1RE_1LA0LD_1LB1LC_0RA1RF_1RA---` | 86 | 9.54 | 7.71 | 8.86 | 13.85 | 8.76 | hl2-9 13.85 memcap | hl2-9 13.85 memcap | - |
| 147 | 38215 | `1RB0LE_0LC0RB_1RD1LD_1RA1LF_0LB1LE_---1LB` | 86 | 9.75 | 7.71 | 9.69 | 8.29 | 12.58 | cas2-k32 12.58 timeout | cas2-k32 12.58 timeout | - |
| 148 | 38519 | `1RB1RF_1LC1RD_1LA1LC_1RA0RE_1RD1LA_---0LE` | 86 | 20.28 | 7.68 | 9.15 | 12.22 | 8.7 | ind3-sel-k12-o0 20.28 timeout | ind3-sel-k12-o0 20.28 timeout | - |
| 149 | 39050 | `1RB0RE_1LC0LE_---1LD_1LE1LB_1RA0LF_0RD1LA` | 86 | 8.8 | 7.68 | 8.95 | 12.69 | 9.65 | hl2-8 12.69 memcap | hl2-8 12.69 memcap | - |
| 150 | 39511 | `1RB1LF_1RC1LD_1LB1LE_1LE0LD_0LA0RE_1RD---` | 86 | 8.68 | 7.66 | 8.94 | 13.95 | 9.85 | hl2-7 13.95 memcap | hl2-7 13.95 memcap | - |
| 151 | 39952 | `1RB0RF_1LC1LF_1RD1LC_---1RE_0RC1RF_1RA0LB` | 86 | 8.89 | 7.7 | 9.04 | 12.25 | 10.16 | hl2-7 12.25 memcap | hl2-7 12.25 memcap | - |
| 152 | 40254 | `1RB1RE_0LC0LF_0LA0LD_1LE1LC_1RA0LB_---0RE` | 86 | 17.13 | 10.72 | 10.88 | 10.87 | 8.52 | ind3-sel-k12-o11 17.13 timeout | ind3-sel-k12-o11 17.13 timeout | - |
| 153 | 40361 | `1RB1RF_1LC0RE_1RD0LC_0LB0RA_1LD1RD_1RB---` | 86 | 8.91 | 7.68 | 9.71 | 13.34 | 8.78 | hl2-7 13.34 memcap | hl2-7 13.34 memcap | - |
| 154 | 40600 | `1RB1RF_1LC0LB_1RE0LD_1LB0RF_0RA0RC_1RE---` | 86 | 17.44 | 11.55 | 11.67 | 11.29 | 8.43 | ind3-agg-k12 17.44 timeout | ind3-agg-k12 17.44 timeout | - |
| 155 | 40644 | `1RB1LA_1LC0RA_0LF0LD_1RE1LD_1RE0RB_---0LC` | 86 | 9.61 | 7.65 | 9.76 | 11.45 | 8.77 | hl2-7 11.45 memcap | hl2-7 11.45 memcap | - |
| 156 | 41157 | `1RB1RC_1LC0LE_1RD1RC_1LB0RA_---0LF_1RD1LF` | 86 | 15.29 | 10.29 | 10.55 | 10.62 | 8.45 | ind3-agg-k14 15.29 timeout | ind3-agg-k14 15.29 timeout | - |
| 157 | 41677 | `1RB1RA_0LC1RF_0LD1LD_1LE1LC_0RB0RA_---1RE` | 86 | 14.48 | 8.77 | 8.97 | 10.93 | 8.52 | ind3-sel-k12-o6 14.48 timeout | ind3-sel-k12-o6 14.48 timeout | - |
| 158 | 41716 | `1RB0LD_1RC1RE_1LA0RA_1LE1LC_1RF1RC_---1RA` | 87 | 10.12 | 7.8 | 8.95 | 12.63 | 8.76 | hl2-9-s 12.63 memcap | hl2-9-s 12.63 memcap | - |
| 159 | 41852 | `1RB1RA_1RC---_1RD0LD_1LE1RF_0RA1LD_0RC0LC` | 86 | 9.44 | 7.69 | 8.7 | 10.5 | 8.7 | hl2-7 10.5 memcap | hl2-7 10.5 memcap | - |
| 160 | 42011 | `1RB1LC_1LA1LD_1LD0LC_0LE0RD_1RA1LF_1RC---` | 87 | 8.73 | 7.66 | 8.95 | 13.03 | 9.83 | hl2-7-s 13.03 memcap | hl2-7-s 13.03 memcap | - |
| 161 | 42170 | `1RB0RF_0LC1LB_1RD1LA_1RE0LC_0RA1RD_---0RC` | 86 | 8.72 | 7.75 | 9.75 | 12.38 | 8.87 | hl2-7 12.38 memcap | hl2-7 12.38 memcap | - |
| 162 | 42815 | `1RB1RF_0RC0LE_1RD0RF_1LB---_1LB1LE_1RA0LC` | 86 | 8.47 | 7.7 | 11.49 | 9.64 | 9.21 | fs-auto 11.49 timeout | fs-auto 11.49 timeout | - |
| 163 | 43527 | `1RB---_1RC0LF_1RD1RD_1RE1RA_1LF0RC_1LC1LB` | 86 | 8.8 | 7.58 | 9.84 | 9.26 | 11.66 | cas2-k48 11.66 timeout | cas2-k48 11.66 timeout | - |
| 164 | 43701 | `1RB0LE_1LC0RE_0RA0LD_1LA0LF_0LC0RA_0RE---` | 86 | 9.51 | 7.66 | 9.64 | 8.29 | 11.3 | cas2-k32 11.3 timeout | cas2-k32 11.3 timeout | - |
| 165 | 44149 | `1RB0LC_1LA0RD_1RA0LA_1RE1RD_1RA1RF_1LC---` | 86 | 8.96 | 7.63 | 9.78 | 14.71 | 8.7 | hl2-8 14.71 memcap | hl2-8 14.71 memcap | - |
| 166 | 44531 | `1RB1RE_1LC0RC_1RA1LD_1RB0LA_0LC1RF_---1RD` | 87 | 9.91 | 7.67 | 9.08 | 13.29 | 8.73 | hl2-8-s 13.29 memcap | hl2-8-s 13.29 memcap | - |
| 167 | 44742 | `1RB1RD_1LC1RA_---1LD_1LE0RA_1LF0LE_0RB0LB` | 86 | 9.72 | 7.61 | 8.96 | 13.5 | 8.57 | hl2-8 13.5 memcap | hl2-8 13.5 memcap | - |
| 168 | 44840 | `1RB0LC_1RC0RA_1LA0LD_1LE0RB_1LC1LF_0LA---` | 86 | 10.86 | 8.89 | 9.02 | 13.53 | 8.45 | hl2-8 13.53 memcap | hl2-8 13.53 memcap | - |
| 169 | 44966 | `1RB0LA_1RC---_1RD1RA_1LE1RF_1LC1LE_0RC0RD` | 86 | 8.86 | 7.59 | 9.77 | 7.72 | 13.78 | cas2-k60 13.78 timeout | cas2-k60 13.78 timeout | - |
| 170 | 45197 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0RA---` | 86 | 9.8 | 7.63 | 8.95 | 13.78 | 8.66 | hl2-8 13.78 memcap | hl2-8 13.78 memcap | - |
| 171 | 45336 | `1RB0LA_0RC1LF_0RD0LA_1LD0LE_1RB1LF_---1LA` | 86 | 8.74 | 7.71 | 8.93 | 12.0 | 9.73 | hl2-9 12.0 memcap | hl2-9 12.0 memcap | - |
| 172 | 45361 | `1RB0RE_1LC0RA_1LD0LC_0LE0LB_1RA1RF_0LC---` | 86 | 8.89 | 7.81 | 9.77 | 13.6 | 8.83 | hl2-9 13.6 memcap | hl2-9 13.6 memcap | - |
| 173 | 45924 | `1RB0LE_1RC1RE_0RD1RC_1LA0LB_1LF0RB_---1LD` | 87 | 8.86 | 7.63 | 9.77 | 12.83 | 8.95 | hl2-7-s 12.83 memcap | hl2-7-s 12.83 memcap | - |
| 174 | 46435 | `1RB1RA_1LC0RB_1LE0LD_0LB1LD_0RA0LF_---0RE` | 86 | 8.8 | 7.66 | 9.76 | 13.15 | 8.74 | hl2-7 13.15 memcap | hl2-7 13.15 memcap | - |
| 175 | 47099 | `1RB0LD_0RC1RA_1RD1RE_1LA0LE_0RA0RF_1RC---` | 86 | 8.91 | 7.81 | 9.76 | 14.09 | 8.71 | hl2-7 14.09 memcap | hl2-7 14.09 memcap | - |
| 176 | 48016 | `1RB1RE_1LC0RA_1LA0LD_1LB0LF_0RB0LE_0LA---` | 86 | 8.79 | 7.65 | 8.96 | 13.43 | 9.6 | hl2-7 13.43 memcap | hl2-7 13.43 memcap | - |
| 177 | 48098 | `1RB0RA_0RC0LD_1LA1RF_1LE1LD_1LB1RE_---1RA` | 86 | 9.68 | 7.57 | 9.72 | 7.72 | 11.91 | cas2-k32 11.91 timeout | cas2-k32 11.91 timeout | - |
| 178 | 48565 | `1RB0LE_1RC0RE_1RD0RA_1RE1LC_0LA0RF_1LE---` | 86 | 9.38 | 7.6 | 11.46 | 8.1 | 8.48 | fs-auto 11.46 timeout | fs-auto 11.46 timeout | - |
| 179 | 48709 | `1RB0RE_1LC1LD_0RA0LD_1LB0LA_1RF1RA_---1LB` | 86 | 96739.42 | 12.14 | 12.49 | 11.73 | 8.56 | ind3-sel-k4-o0 96739.42 timeout | ind3-sel-k4-o0 96739.42 timeout | - |
| 180 | 48788 | `1RB0LB_1LC0RE_1LA1LD_0LC---_0RB0RF_1RE1RB` | 86 | 98215.13 | 12.31 | 12.54 | 11.81 | 8.47 | ind3-sel-k2-o1 98215.13 timeout | ind3-sel-k2-o1 98215.13 timeout | - |
| 181 | 48815 | `1RB0LD_0RC---_0RD0RF_1LE0LA_1LF1LE_1RA0RD` | 87 | 8.78 | 7.64 | 8.95 | 12.99 | 9.76 | hl2-8-s 12.99 memcap | hl2-8-s 12.99 memcap | - |
| 182 | 49413 | `1RB---_0RC0LA_1LD0RB_1LE0LF_1RC1LF_0LC0LB` | 86 | 9.92 | 7.67 | 8.85 | 13.85 | 8.65 | hl2-8 13.85 memcap | hl2-8 13.85 memcap | - |
| 183 | 49767 | `1RB1LC_0RC0RB_1LD0LA_1LE---_1LF0LA_1LA0LB` | 86 | 9.51 | 7.62 | 9.83 | 8.32 | 12.81 | cas2-k32 12.81 timeout | cas2-k32 12.81 timeout | - |
| 184 | 49956 | `1RB0RF_1LC0RC_0LD1LC_1RE1LB_1RF---_1LE1RA` | 86 | 8.88 | 7.5 | 9.77 | 12.86 | 8.67 | hl2-7 12.86 memcap | hl2-7 12.86 memcap | - |
| 185 | 50114 | `1RB---_0RC1RD_1LA0LA_1LE0RB_1LF1LE_1LC0LD` | 86 | 9.39 | 7.7 | 11.42 | 7.88 | 8.08 | fs-auto 11.42 timeout | fs-auto 11.42 timeout | - |
| 186 | 50372 | `1RB0LD_1LC0RA_1RA1LB_1LA1LE_1RF0LC_---0RE` | 86 | 17.78 | 12.21 | 12.23 | 11.23 | 8.51 | ind3-agg-k6-q8-r3000-s400 17.78 timeout | ind3-agg-k6-q8-r3000-s400 17.78 timeout | - |
| 187 | 50378 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1LA1LC_---1LA` | 86 | 17.66 | 7.62 | 8.98 | 11.11 | 8.5 | ind3-agg-k12 17.66 timeout | ind3-agg-k12 17.66 timeout | - |
| 188 | 50436 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE0RF` | 86 | 8.75 | 7.77 | 9.76 | 12.56 | 8.85 | hl2-7 12.56 memcap | hl2-7 12.56 memcap | - |
| 189 | 50923 | `1RB1RA_0LC0RE_1LF1LD_1LA0LA_1LC1RB_---1LC` | 86 | 14.04 | 9.71 | 9.71 | 9.76 | 8.44 | ind3-agg-k2 14.04 timeout | ind3-agg-k2 14.04 timeout | - |
| 190 | 51101 | `1RB1LE_1RC1LD_1RD0LF_0LA0RD_---1LB_0LD1LF` | 86 | 9.58 | 7.64 | 9.76 | 8.32 | 12.3 | cas2-k32 12.3 timeout | cas2-k32 12.3 timeout | - |
| 191 | 51276 | `1RB0LF_1RC0RB_0RD0RA_1RE0LD_1LF---_1LA1LF` | 86 | 15.66 | 10.03 | 10.2 | 9.72 | 8.5 | ind3-agg-k12 15.66 timeout | ind3-agg-k12 15.66 timeout | - |
| 192 | 51709 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA0RF_---1RE` | 86 | 17.73 | 7.83 | 9.17 | 10.96 | 8.66 | ind3-sel-k14-o0 17.73 timeout | ind3-sel-k14-o0 17.73 timeout | - |
| 193 | 52486 | `1RB0LC_1RC1RA_0RD1LE_1RE1RF_1LC0RB_---1RD` | 86 | 8.72 | 7.61 | 9.76 | 13.58 | 8.76 | hl2-9 13.58 memcap | hl2-9 13.58 memcap | - |
| 194 | 52677 | `1RB1LA_1LC0RE_---0LD_1LA0LF_1RA1RE_1LA0LB` | 86 | 14.12 | 9.54 | 9.83 | 9.74 | 8.42 | ind3-sel-k14-o13 14.12 timeout | ind3-sel-k14-o13 14.12 timeout | - |
| 195 | 52729 | `1RB0LE_0LC0RF_1LD1LC_1RA0RD_0LA1LA_1RD---` | 86 | 9.73 | 7.63 | 11.48 | 8.76 | 8.49 | fs-auto 11.48 timeout | fs-auto 11.48 timeout | - |
| 196 | 53104 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RB0RF_0RB---` | 86 | 9.51 | 7.61 | 9.88 | 7.73 | 12.3 | cas2-k32 12.3 timeout | cas2-k32 12.3 timeout | - |
| 197 | 53125 | `1RB0RE_0LC1LE_0RD1LD_1RA1LF_1LC0RA_0LB---` | 86 | 8.74 | 7.52 | 8.96 | 14.22 | 9.66 | hl2-9 14.22 memcap | hl2-9 14.22 memcap | - |
| 198 | 53489 | `1RB0RB_1LC1RE_1LF0LD_1RA1LD_1RC1RB_---1LC` | 86 | 18.23 | 11.91 | 12.04 | 11.03 | 8.46 | ind3-agg-k14 18.23 timeout | ind3-agg-k14 18.23 timeout | - |
| 199 | 54294 | `1RB0RA_0RC0LE_1LD1RF_1LB1RD_1LD1LE_---1RA` | 86 | 9.48 | 7.6 | 11.51 | 7.7 | 8.01 | fs-auto 11.51 timeout | fs-auto 11.51 timeout | - |
| 200 | 54407 | `1RB0RC_1LC0LD_1RA0LB_1LE0RA_1RD1LF_0LC---` | 86 | 10.78 | 9.13 | 8.94 | 13.36 | 8.48 | hl2-7 13.36 memcap | hl2-7 13.36 memcap | - |
| 201 | 54516 | `1RB0LD_0LB1RC_0RD---_1RE0RF_1LF0RA_0LA0LF` | 86 | 8.91 | 7.51 | 9.78 | 13.84 | 8.67 | hl2-8 13.84 memcap | hl2-8 13.84 memcap | - |
| 202 | 54596 | `1RB1RA_0LC0RA_1LF0LD_1LE0RC_1LB1LD_1RB---` | 86 | 8.41 | 7.57 | 11.51 | 9.55 | 9.21 | fs-auto 11.51 timeout | fs-auto 11.51 timeout | - |
| 203 | 54866 | `1RB1RA_1RC0RE_1RD1LB_0LE0RF_1RA0LD_1LD---` | 86 | 9.38 | 7.62 | 11.46 | 8.1 | 8.45 | fs-auto 11.46 timeout | fs-auto 11.46 timeout | - |
| 204 | 55074 | `1RB1RA_1LC0RB_1LD0LB_1RA0LE_---1LF_1LB0LA` | 86 | 9.72 | 7.68 | 8.86 | 13.97 | 8.96 | hl2-9 13.97 memcap | hl2-9 13.97 memcap | - |
| 205 | 55079 | `1RB---_0RC0LA_1LD0RB_1LE0LB_1LF0LC_1LB1RE` | 86 | 9.38 | 7.64 | 11.47 | 8.16 | 8.61 | fs-auto 11.47 timeout | fs-auto 11.47 timeout | - |
| 206 | 55410 | `1RB0LD_0LC0RE_1LA0RD_0RB0LF_1RC1LA_0RB---` | 86 | 9.58 | 7.67 | 9.7 | 8.33 | 11.83 | cas2-k32 11.83 timeout | cas2-k32 11.83 timeout | - |
| 207 | 55861 | `1RB0LC_1LC0RE_1RF1LD_1LA0LB_1RD1RA_1LB---` | 86 | 8.71 | 7.65 | 8.97 | 13.41 | 9.59 | hl2-8 13.41 memcap | hl2-8 13.41 memcap | - |
| 208 | 55875 | `1RB0RF_0LC1RE_---1LD_1LE0LB_0RF0LD_1RD1RA` | 86 | 9.98 | 7.91 | 8.97 | 14.11 | 8.7 | hl2-8 14.11 memcap | hl2-8 14.11 memcap | - |
| 209 | 56057 | `1RB1LC_1LA1RE_0RD0LA_---1LB_1LD0RF_0RE1RB` | 86 | 8.85 | 7.6 | 9.75 | 8.32 | 13.44 | cas2-k60 13.44 timeout | cas2-k60 13.44 timeout | - |
| 210 | 56722 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB1RE` | 86 | 9.39 | 7.71 | 11.53 | 8.15 | 8.52 | fs-auto 11.53 timeout | fs-auto 11.53 timeout | - |
| 211 | 57056 | `1RB1LF_0RC0RB_0LD1RB_1LE0LB_0LA1LC_0LB---` | 86 | 8.72 | 7.7 | 9.75 | 8.58 | 12.26 | cas2-k60 12.26 timeout | cas2-k60 12.26 timeout | - |
| 212 | 58362 | `1RB1RD_1LC0LE_1RA0LB_1RA1RF_0RA0RC_1RE---` | 86 | 9.73 | 7.81 | 8.97 | 14.04 | 8.71 | hl2-9 14.04 memcap | hl2-9 14.04 memcap | - |
| 213 | 58579 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1LA---` | 86 | 9.87 | 7.55 | 8.96 | 13.54 | 8.57 | hl2-8 13.54 memcap | hl2-8 13.54 memcap | - |
| 214 | 58767 | `1RB0RF_1LC1RF_1RA0LD_0LC0RE_1LD---_0RC0RD` | 86 | 10.44 | 7.59 | 8.94 | 13.54 | 8.57 | hl2-9 13.54 memcap | hl2-9 13.54 memcap | - |
| 215 | 58953 | `1RB0LE_1RC1RB_1RD0RA_0RE---_1LF1LA_1LA1LF` | 86 | 9.4 | 7.71 | 11.53 | 7.82 | 7.99 | fs-auto 11.53 timeout | fs-auto 11.53 timeout | - |
| 216 | 59221 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0LA---` | 86 | 9.85 | 7.55 | 8.94 | 13.81 | 8.56 | hl2-9 13.81 memcap | hl2-9 13.81 memcap | - |
| 217 | 59397 | `1RB0LE_0RC0RA_1LC1RD_0LB0LE_1LA0LF_1LE---` | 86 | 20.06 | 11.39 | 11.47 | 10.46 | 8.49 | ind3-sel-k2-o1 20.06 timeout | ind3-sel-k2-o1 20.06 timeout | - |
| 218 | 59536 | `1RB0RE_1LC0RE_1LA1LD_0LB1LF_1RC1RA_1LB---` | 86 | 9.61 | 7.72 | 9.09 | 13.85 | 8.66 | hl2-7 13.85 memcap | hl2-7 13.85 memcap | - |
| 219 | 59893 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0RE---` | 86 | 9.87 | 7.66 | 8.95 | 13.61 | 8.52 | hl2-8 13.61 memcap | hl2-8 13.61 memcap | - |
| 220 | 60274 | `1RB1RE_0RC0RF_1LC1RD_1RA0LE_0RA0LD_0RA---` | 86 | 8.75 | 7.64 | 9.78 | 13.29 | 8.88 | hl2-8 13.29 memcap | hl2-8 13.29 memcap | - |
| 221 | 60424 | `1RB1LF_1RC1RB_1RD0RB_0LE0LF_---1LD_0LE1LA` | 86 | 15.87 | 10.9 | 10.86 | 10.45 | 8.43 | ind3-sel-k14-o0 15.87 timeout | ind3-sel-k14-o0 15.87 timeout | - |
| 222 | 60438 | `1RB1LA_1RC1RE_1RD0RD_1LA1RC_1RF0LE_1RA---` | 86 | 8.81 | 7.56 | 9.75 | 13.9 | 8.82 | hl2-9 13.9 memcap | hl2-9 13.9 memcap | - |
| 223 | 60498 | `1RB0LB_0RC0LE_1RD0RF_1LB1RB_0LA1RB_1RE---` | 86 | 8.77 | 7.57 | 9.78 | 7.32 | 12.46 | cas2-k48 12.46 timeout | cas2-k48 12.46 timeout | - |
| 224 | 60575 | `1RB0RA_1RC1RD_1LD1LB_0RF1LE_1LE0LC_---1RA` | 86 | 9.72 | 7.81 | 8.86 | 13.41 | 8.76 | hl2-7 13.41 memcap | hl2-7 13.41 memcap | - |
| 225 | 60779 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_1LA---` | 86 | 9.45 | 7.64 | 11.52 | 8.32 | 8.6 | fs-auto 11.52 timeout | fs-auto 11.52 timeout | - |
| 226 | 61234 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LE---` | 86 | 9.42 | 7.63 | 11.4 | 8.33 | 9.55 | fs-auto 11.4 timeout | fs-auto 11.4 timeout | - |
| 227 | 63327 | `1RB0LC_1RC1RA_1RD0RF_0LE---_1LA1LE_0RA1RF` | 86 | 8.86 | 7.72 | 9.77 | 13.49 | 8.81 | hl2-7 13.49 memcap | hl2-7 13.49 memcap | - |
| 228 | 63822 | `1RB1RD_0LC0LB_0RE0LD_1LB0RB_1RF---_0RA0RC` | 86 | 16.9 | 7.74 | 8.97 | 11.31 | 8.49 | ind3-sel-k12-o6 16.9 timeout | ind3-sel-k12-o6 16.9 timeout | - |
| 229 | 64598 | `1RB0LD_1RC0RD_1LA0RC_1RE1LB_1LF0LA_---0LE` | 86 | 8.74 | 7.62 | 8.92 | 11.02 | 9.92 | hl2-7 11.02 memcap | hl2-7 11.02 memcap | - |
| 230 | 64715 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_1LE---` | 86 | 9.43 | 7.66 | 11.46 | 8.32 | 9.25 | fs-auto 11.46 timeout | fs-auto 11.46 timeout | - |
| 231 | 65140 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RA---` | 86 | 9.46 | 7.59 | 9.79 | 8.3 | 13.35 | cas2-k32 13.35 timeout | cas2-k32 13.35 timeout | - |
| 232 | 65180 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1LC---` | 86 | 9.89 | 7.56 | 8.98 | 13.56 | 8.53 | hl2-8 13.56 memcap | hl2-8 13.56 memcap | - |
| 233 | 65208 | `1RB1LE_0RC0RB_1RD1RF_1LA0LE_0LD0LB_---0RD` | 86 | 9.4 | 7.66 | 9.75 | 7.88 | 11.73 | cas2-k32 11.73 timeout | cas2-k32 11.73 timeout | - |
| 234 | 65352 | `1RB1RF_1RC0LD_1LB1RA_1RE1LE_0RC0LB_0RB---` | 86 | 3842.07 | 12.4 | 12.19 | 11.7 | 8.48 | ind3-sel-k3-o0 3842.07 timeout | ind3-sel-k3-o0 3842.07 timeout | - |
| 235 | 65692 | `1RB0RA_0RC0LE_1LC0LD_1RA1LF_---1LD_1LD1LB` | 86 | 9.49 | 7.62 | 11.4 | 7.73 | 9.68 | fs-auto 11.4 timeout | fs-auto 11.4 timeout | - |
| 236 | 65826 | `1RB0RC_0RC1RC_0LD0RA_1LE0LF_0LA1LC_---1LA` | 86 | 8.79 | 7.7 | 9.78 | 13.57 | 8.89 | hl2-8 13.57 memcap | hl2-8 13.57 memcap | - |
| 237 | 65944 | `1RB1LC_1LA0RD_0LB1LF_1RE1LC_1LC0RB_0LA---` | 86 | 21.57 | 7.8 | 8.99 | 11.75 | 8.48 | ind3-sel-k12-o11 21.57 timeout | ind3-sel-k12-o11 21.57 timeout | - |
| 238 | 65980 | `1RB1LC_1LA1RF_0RD1RD_0RA0LE_1LA0LE_0RC---` | 86 | 8.87 | 7.67 | 9.76 | 13.44 | 8.84 | hl2-7 13.44 memcap | hl2-7 13.44 memcap | - |
| 239 | 65987 | `1RB0RA_1LC0RD_0LD0LB_1RA0LE_1LF---_0RA1LB` | 86 | 15.87 | 10.01 | 10.21 | 9.9 | 8.4 | ind3-sel-k12-o11 15.87 timeout | ind3-sel-k12-o11 15.87 timeout | - |
| 240 | 66058 | `1RB0LF_0RC0LC_1LA1LD_1RE1LC_---1RA_0LC0RD` | 86 | 9.79 | 7.62 | 8.94 | 13.17 | 8.64 | hl2-7 13.17 memcap | hl2-7 13.17 memcap | - |
| 241 | 66128 | `1RB0RE_1RC0RF_1LD1RA_1LB1LD_1RA1LB_---0LD` | 86 | 20.28 | 7.67 | 9.16 | 12.22 | 8.7 | ind3-sel-k12-o6 20.28 timeout | ind3-sel-k12-o6 20.28 timeout | - |
| 242 | 66280 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LB---` | 86 | 9.55 | 7.65 | 11.5 | 8.32 | 8.54 | fs-auto 11.5 timeout | fs-auto 11.5 timeout | - |
| 243 | 66567 | `1RB0LB_1RC1LD_1LD0RD_1LE0RC_1LF---_0LA1RF` | 86 | 8.72 | 7.58 | 8.9 | 13.03 | 9.92 | hl2-7 13.03 memcap | hl2-7 13.03 memcap | - |
| 244 | 66704 | `1RB0LE_1RC1RA_1LD0RE_1LA1LD_1LD0RF_0RA---` | 86 | 8.69 | 7.74 | 9.77 | 12.66 | 8.59 | hl2-7 12.66 memcap | hl2-7 12.66 memcap | - |
| 245 | 66813 | `1RB1LC_1RC0RF_1RD0LB_1RE0LD_1LF---_0RA1LA` | 86 | 8.76 | 7.7 | 9.76 | 13.72 | 8.84 | hl2-9 13.72 memcap | hl2-9 13.72 memcap | - |
| 246 | 67116 | `1RB0RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_0LC---` | 86 | 9.74 | 7.53 | 9.85 | 7.72 | 13.0 | cas2-k32 13.0 timeout | cas2-k32 13.0 timeout | - |
| 247 | 67137 | `1RB0LE_1RC1RB_1LD0RA_1LA1LC_0LC0LF_0RB---` | 86 | 8.67 | 7.65 | 9.76 | 12.77 | 8.66 | hl2-7 12.77 memcap | hl2-7 12.77 memcap | - |
| 248 | 67596 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_1LB---` | 86 | 9.88 | 7.64 | 8.96 | 13.8 | 8.59 | hl2-7 13.8 memcap | hl2-7 13.8 memcap | - |
| 249 | 67635 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_1LD---` | 86 | 9.87 | 7.52 | 8.94 | 13.93 | 8.64 | hl2-8 13.93 memcap | hl2-8 13.93 memcap | - |
| 250 | 67840 | `1RB1RE_1LC0RA_1LD1LB_1LE0LF_1LA0LB_1LB---` | 86 | 9.4 | 7.69 | 11.5 | 8.34 | 8.65 | fs-auto 11.5 timeout | fs-auto 11.5 timeout | - |
| 251 | 67879 | `1RB---_0RC0RD_1LD0RF_0LE0LC_1RA0LC_1RC0RA` | 86 | 47.03 | 11.77 | 12.42 | 11.28 | 8.47 | ind3-sel-k8-o4 47.03 timeout | ind3-sel-k8-o4 47.03 timeout | - |
| 252 | 67956 | `1RB0LC_1LA0RE_0LD0LB_1RA1LD_0RC1RF_0RA---` | 86 | 9.84 | 7.77 | 8.99 | 13.76 | 8.65 | hl2-9 13.76 memcap | hl2-9 13.76 memcap | - |
| 253 | 68184 | `1RB0LF_1LC0RE_0LD1LC_1LA---_0RB1RA_0LE1LF` | 86 | 9.89 | 7.69 | 8.97 | 11.07 | 8.59 | hl2-7 11.07 memcap | hl2-7 11.07 memcap | - |
| 254 | 68273 | `1RB1LD_0RC0RF_1LC0LA_0LE1LD_1LA---_0RB0LF` | 86 | 9.49 | 7.86 | 9.75 | 11.69 | 8.84 | hl2-7 11.69 memcap | hl2-7 11.69 memcap | - |
| 255 | 68358 | `1RB1RF_0RC0LB_1LD1RE_1LB1RF_---0RF_1RD0RA` | 86 | 9.71 | 7.73 | 8.94 | 11.15 | 8.55 | hl2-7 11.15 memcap | hl2-7 11.15 memcap | - |
| 256 | 68492 | `1RB---_1RC0LD_0LB0RE_1LB1LC_1RD1RF_1RD1RA` | 86 | 9.76 | 7.72 | 8.92 | 11.69 | 8.74 | hl2-7 11.69 memcap | hl2-7 11.69 memcap | - |
| 257 | 69016 | `1RB1LF_1LC0RD_0LD0LC_1RE0LA_0RA0RC_0RE---` | 86 | 9.89 | 7.56 | 8.96 | 13.66 | 8.68 | hl2-8 13.66 memcap | hl2-8 13.66 memcap | - |
| 258 | 69308 | `1RB1RE_1LC0RA_---1LD_1LA0LF_0LB0LC_1RB0LB` | 86 | 9.36 | 7.7 | 11.47 | 7.92 | 8.68 | fs-auto 11.47 timeout | fs-auto 11.47 timeout | - |
| 259 | 69417 | `1RB0RA_1RC0RD_1RD0LC_1LE1RA_---1LF_1RB0LC` | 86 | 11.51 | 7.71 | 8.96 | 9.0 | 8.59 | ind3-sel-k12-o6 11.51 timeout | ind3-sel-k12-o6 11.51 timeout | - |
| 260 | 69718 | `1RB0LE_1LC0RA_1RD0RC_1LA0LD_1LB0LF_1LC---` | 86 | 9.34 | 7.64 | 9.64 | 8.1 | 11.69 | cas2-k32 11.69 timeout | cas2-k32 11.69 timeout | - |
| 261 | 69753 | `1RB0LA_0LC0RA_1LA1LD_1LC0LE_1RF0LF_0RB---` | 86 | 8.73 | 7.64 | 9.75 | 13.73 | 8.9 | hl2-8 13.73 memcap | hl2-8 13.73 memcap | - |
| 262 | 69875 | `1RB0LF_1LC1RA_0RD1LB_0LA0RE_1RC1RB_---0LD` | 86 | 8.92 | 7.67 | 9.75 | 12.67 | 8.67 | hl2-9 12.67 memcap | hl2-9 12.67 memcap | - |
| 263 | 69987 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_1RE---` | 86 | 9.86 | 7.49 | 8.95 | 13.61 | 8.56 | hl2-7 13.61 memcap | hl2-7 13.61 memcap | - |
| 264 | 70028 | `1RB1RD_0LC1RA_1RA1LC_0RB1LE_1RF0LD_---0RE` | 86 | 14.17 | 10.05 | 9.94 | 9.93 | 8.5 | ind3-sel-k12-o0 14.17 timeout | ind3-sel-k12-o0 14.17 timeout | - |
| 265 | 70169 | `1RB0RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RC---` | 86 | 9.57 | 7.65 | 9.78 | 7.7 | 13.69 | cas2-k32 13.69 timeout | cas2-k32 13.69 timeout | - |
| 266 | 70273 | `1RB1LD_1RC0RB_1LA1LE_1LC0LA_1LF0RD_0LB---` | 86 | 9.7 | 7.64 | 8.85 | 7.7 | 13.69 | cas2-k32 13.69 timeout | cas2-k32 13.69 timeout | - |
| 267 | 70490 | `1RB0LC_0RC0RB_1LD0RE_0LE0LB_1LA1RF_0LD---` | 86 | 9.87 | 7.64 | 8.99 | 13.77 | 8.62 | hl2-7 13.77 memcap | hl2-7 13.77 memcap | - |
| 268 | 70770 | `1RB---_1LC0LD_0RF0LD_0LE0RA_0LC1RA_1RC1RD` | 86 | 8.76 | 7.61 | 8.98 | 13.87 | 10.17 | hl2-8 13.87 memcap | hl2-8 13.87 memcap | - |
| 269 | 70977 | `1RB0LE_1RC0RF_0RD0RB_1RE0RC_1LA0LA_1RA---` | 86 | 33.88 | 12.24 | 12.54 | 12.21 | 8.58 | ind3-sel-k8-o4 33.88 timeout | ind3-sel-k8-o4 33.88 timeout | - |
| 270 | 71111 | `1RB1RD_1LC0RD_0LE1RD_1RA0RB_---1LF_1RA0LF` | 86 | 8.66 | 7.62 | 8.92 | 14.14 | 9.66 | hl2-8 14.14 memcap | hl2-8 14.14 memcap | - |
| 271 | 71252 | `1RB1RA_1LC1LD_1LD0LB_1RE0RF_---1RD_1RA1RB` | 86 | 8.73 | 7.71 | 8.88 | 11.37 | 9.86 | hl2-8 11.37 memcap | hl2-8 11.37 memcap | - |
| 272 | 71372 | `1RB0LC_1LA1RF_1LD0LE_1RE0RA_1LC0RD_0RE---` | 86 | 9.95 | 8.04 | 8.94 | 13.96 | 8.53 | hl2-9 13.96 memcap | hl2-9 13.96 memcap | - |
| 273 | 71477 | `1RB0RC_1RC1LB_1LD1RA_1LE0LB_---1LF_0LF0LC` | 86 | 8.67 | 7.58 | 9.04 | 12.67 | 10.13 | hl2-7 12.67 memcap | hl2-7 12.67 memcap | - |
| 274 | 71717 | `1RB0RE_1LC0RA_0LD1LB_1LA1LF_0LB0RD_0LB---` | 86 | 8.79 | 7.69 | 9.72 | 13.79 | 8.8 | hl2-8 13.79 memcap | hl2-8 13.79 memcap | - |
| 275 | 72026 | `1RB0LE_0RC0RA_1RD1RB_0LA0RB_1LF---_1LD1LF` | 86 | 8.67 | 7.63 | 9.76 | 11.24 | 8.78 | hl2-7 11.24 memcap | hl2-7 11.24 memcap | - |
| 276 | 72107 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_0RE---` | 86 | 9.86 | 7.57 | 8.93 | 13.77 | 8.59 | hl2-8 13.77 memcap | hl2-8 13.77 memcap | - |
| 277 | 72232 | `1RB1LC_1RC0LF_0LD0RC_1RA1LE_---1LA_0LC1LF` | 86 | 9.5 | 7.68 | 9.65 | 8.32 | 10.85 | cas2-k48 10.85 timeout | cas2-k48 10.85 timeout | - |
| 278 | 72270 | `1RB0RF_1LC1RA_0RD0LC_1LB1RE_---0RA_1RC1RA` | 86 | 9.77 | 7.71 | 8.92 | 11.15 | 8.66 | hl2-7 11.15 memcap | hl2-7 11.15 memcap | - |
| 279 | 72859 | `1RB0LC_1RC1RA_1LD0RE_1LA1LD_0RA1RF_0LC---` | 86 | 8.72 | 7.68 | 9.79 | 12.66 | 8.63 | hl2-7 12.66 memcap | hl2-7 12.66 memcap | - |
| 280 | 73071 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1RA1LC_---1LA` | 86 | 17.63 | 7.48 | 8.95 | 11.11 | 8.54 | ind3-sel-k12-o11 17.63 timeout | ind3-sel-k12-o11 17.63 timeout | - |
| 281 | 73584 | `1RB0RF_1LC1RD_1LA1LC_1RA1RE_0RB0LD_---0LC` | 86 | 9.41 | 7.67 | 11.47 | 7.96 | 8.4 | fs-auto 11.47 timeout | fs-auto 11.47 timeout | - |
| 282 | 74449 | `1RB0LC_1LC0RB_0LE1LD_1LB1LA_0RA1LF_0LA---` | 86 | 9.39 | 7.65 | 9.76 | 7.26 | 12.84 | cas2-k48 12.84 timeout | cas2-k48 12.84 timeout | - |
| 283 | 74982 | `1RB0RD_1LC0RA_1LF1LD_0RE0LC_---1LB_1RB1RC` | 86 | 18.01 | 7.62 | 8.72 | 10.52 | 8.65 | ind3-agg-k14 18.01 timeout | ind3-agg-k14 18.01 timeout | - |
| 284 | 74998 | `1RB0LC_0LC0RF_1RD1LC_0RA1LE_---0LD_1LF1LA` | 86 | 8.89 | 7.63 | 9.76 | 14.1 | 8.83 | hl2-8 14.1 memcap | hl2-8 14.1 memcap | - |
| 285 | 75094 | `1RB1RF_1RC0RA_1LD1RE_1LE0LE_0RA0LD_0RB---` | 86 | 14.34 | 9.73 | 9.98 | 9.15 | 8.51 | ind3-sel-k12-o6 14.34 timeout | ind3-sel-k12-o6 14.34 timeout | - |
| 286 | 75248 | `1RB0RD_1RC0LF_0LA0RB_1RE---_1LB1RA_0LE0LF` | 86 | 9.69 | 7.63 | 8.97 | 13.97 | 8.77 | hl2-7 13.97 memcap | hl2-7 13.97 memcap | - |
| 287 | 75404 | `1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---` | 86 | 11.06 | 8.79 | 8.97 | 13.44 | 8.47 | hl2-7 13.44 memcap | hl2-7 13.44 memcap | - |
| 288 | 75625 | `1RB0RE_0RC---_1LD1LE_1LE1LD_1RF0LC_1RA1RF` | 86 | 9.39 | 7.85 | 11.53 | 7.89 | 7.99 | fs-auto 11.53 timeout | fs-auto 11.53 timeout | - |
| 289 | 75665 | `1RB0RA_1LC0RD_---0LD_1LE1LF_1RA1LB_1RC0LD` | 86 | 9.53 | 7.69 | 11.52 | 9.64 | 8.7 | fs-auto 11.52 timeout | fs-auto 11.52 timeout | - |
| 290 | 76238 | `1RB1LC_1LA0RD_1LB1LF_1LE1RE_0LA0RB_0LB---` | 86 | 19118.03 | 12.28 | 12.32 | 11.7 | 8.56 | ind3-sel-k3-o2 19118.03 timeout | ind3-sel-k3-o2 19118.03 timeout | - |
| 291 | 76289 | `1RB0LA_1RC---_1RD1RA_0RE1LC_1LF0RF_1LD0RC` | 86 | 8.75 | 7.58 | 9.04 | 10.83 | 9.82 | hl2-7 10.83 memcap | hl2-7 10.83 memcap | - |
| 292 | 76942 | `1RB1LE_0LC0RF_1RD0LB_1RE1RD_1RA0RC_1LB---` | 86 | 9.36 | 7.62 | 11.46 | 8.13 | 8.5 | fs-auto 11.46 timeout | fs-auto 11.46 timeout | - |
| 293 | 77294 | `1RB0RB_0LC1RA_1RD1LC_1LA1LE_1LF0LD_---0LA` | 86 | 17.39 | 11.52 | 11.93 | 11.34 | 8.51 | ind3-sel-k12-o0 17.39 timeout | ind3-sel-k12-o0 17.39 timeout | - |
| 294 | 77933 | `1RB0LA_0RC0RF_0RD0RA_1LD0LE_0LA1LE_---1LB` | 86 | 8.8 | 7.73 | 9.76 | 11.3 | 9.65 | hl2-7 11.3 memcap | hl2-7 11.3 memcap | - |
| 295 | 78071 | `1RB1LC_1RC---_1LD1LC_1RE0LC_1RF0RE_1RA0RD` | 86 | 15.19 | 10.21 | 10.29 | 10.26 | 8.5 | ind3-sel-k12-o11 15.19 timeout | ind3-sel-k12-o11 15.19 timeout | - |
| 296 | 78424 | `1RB1LA_1LA0RC_1RD1RC_1LE0RC_---0LF_1LE0LA` | 86 | 14.05 | 9.86 | 10.16 | 9.29 | 8.4 | ind3-agg-k14 14.05 timeout | ind3-agg-k14 14.05 timeout | - |
| 297 | 78977 | `1RB---_1RC1RE_1LD0LE_1RF0LC_0RD0RA_0RB1RD` | 86 | 9.72 | 7.77 | 8.96 | 14.12 | 8.73 | hl2-9 14.12 memcap | hl2-9 14.12 memcap | - |
| 298 | 79009 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_1RB---` | 86 | 9.9 | 7.57 | 8.94 | 13.93 | 8.62 | hl2-7 13.93 memcap | hl2-7 13.93 memcap | - |
| 299 | 79385 | `1RB0LF_0RC1RD_0LD0RA_1RC0RE_1RF---_1LA0LB` | 86 | 8.91 | 7.71 | 9.77 | 13.59 | 8.82 | hl2-9 13.59 memcap | hl2-9 13.59 memcap | - |
| 300 | 80070 | `1RB0RE_1LC1LF_1RA0LD_1LB1LA_1RB1RC_---0LA` | 86 | 8.86 | 7.69 | 9.77 | 12.72 | 8.89 | hl2-7 12.72 memcap | hl2-7 12.72 memcap | - |
| 301 | 81504 | `1RB1RA_0LC0RF_1LD1LC_1RE1LB_---0RA_1RF0RD` | 86 | 16.82 | 9.87 | 10.34 | 9.95 | 8.49 | ind3-agg-k14 16.82 timeout | ind3-agg-k14 16.82 timeout | - |
| 302 | 82139 | `1RB1LC_1LA0RD_1LA0LA_---1RE_1RB0RF_1RC0RA` | 86 | 8.66 | 7.56 | 9.78 | 11.89 | 9.29 | hl2-7 11.89 memcap | hl2-7 11.89 memcap | - |
| 303 | 82614 | `1RB---_0RC0RB_1LD1LE_1LC1RF_1RB0LE_1RA0RD` | 86 | 123782.44 | 12.33 | 12.71 | 11.93 | 8.57 | ind3-sel-k4-o0 123782.44 timeout | ind3-sel-k4-o0 123782.44 timeout | - |
| 304 | 82729 | `1RB1LE_1RC1RF_0RD0LB_1LD0RA_0LA0LE_0RC---` | 86 | 8.62 | 7.57 | 9.73 | 12.08 | 9.59 | hl2-7 12.08 memcap | hl2-7 12.08 memcap | - |
| 305 | 82928 | `1RB---_1LC1RF_0LE0RD_0RB0LC_1RD0LD_0RC0RA` | 86 | 8.67 | 7.64 | 9.78 | 9.55 | 11.58 | cas2-k32 11.58 timeout | cas2-k32 11.58 timeout | - |
| 306 | 83065 | `1RB0LC_1RC0RC_1LD0RB_1LA0LE_1LD1LF_1LD---` | 86 | 9.79 | 7.94 | 8.96 | 13.46 | 8.59 | hl2-8 13.46 memcap | hl2-8 13.46 memcap | - |
| 307 | 83189 | `1RB0LF_1LC1RC_0RA0LD_0LE1RE_0RF0LC_1RC---` | 86 | 8.78 | 7.58 | 9.76 | 8.38 | 11.73 | cas2-k32 11.73 timeout | cas2-k32 11.73 timeout | - |
| 308 | 83242 | `1RB0RF_0LC---_1LD1LC_1RE0LA_1RA1RD_0RD1RF` | 86 | 8.72 | 7.67 | 9.78 | 13.36 | 8.8 | hl2-8 13.36 memcap | hl2-8 13.36 memcap | - |
| 309 | 83770 | `1RB---_1RC1RF_1LD1RA_1LB0LE_1LF1LF_0RB0LD` | 86 | 17.14 | 12.08 | 12.06 | 11.45 | 8.55 | ind3-agg-k12 17.14 timeout | ind3-agg-k12 17.14 timeout | - |
| 310 | 84927 | `1RB0RD_1LC0RA_1LA0LB_1RE0LC_1LC1RF_0RB---` | 86 | 9.94 | 8.37 | 8.96 | 13.61 | 8.54 | hl2-7 13.61 memcap | hl2-7 13.61 memcap | - |
| 311 | 85142 | `1RB0RA_0RC0RE_1LD1LF_1LE0LC_1RA0LD_0RA---` | 86 | 8.86 | 7.74 | 9.77 | 13.51 | 8.87 | hl2-9 13.51 memcap | hl2-9 13.51 memcap | - |
| 312 | 85227 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_0RD1RF_0RC---` | 86 | 8.67 | 7.55 | 9.7 | 7.26 | 12.39 | cas2-k60 12.39 timeout | cas2-k60 12.39 timeout | - |
| 313 | 86275 | `1RB0RC_1LC0LD_1RA0LB_1LE0RA_1RA1LF_0LC---` | 86 | 10.73 | 7.95 | 8.91 | 13.08 | 8.5 | hl2-7 13.08 memcap | hl2-7 13.08 memcap | - |
| 314 | 86694 | `1RB0RB_1LB0LC_1RD1LC_1RE0RA_0RF1RA_---1LB` | 86 | 9.81 | 7.78 | 8.97 | 13.46 | 8.68 | hl2-8 13.46 memcap | hl2-8 13.46 memcap | - |
| 315 | 87181 | `1RB0RF_1LC0RD_1LA0LD_1LE0RA_0LB---_0LB1RB` | 86 | 8.67 | 7.51 | 9.77 | 11.41 | 8.86 | hl2-8 11.41 memcap | hl2-8 11.41 memcap | - |
| 316 | 87199 | `1RB0RC_0LA0RA_0LD0RA_1LE---_0LF1LB_1LA1LD` | 86 | 9.39 | 7.71 | 11.47 | 8.12 | 9.44 | fs-auto 11.47 timeout | fs-auto 11.47 timeout | - |
| 317 | 87254 | `1RB1RE_1LC0RA_1RD0LB_1LB1RC_1LF0RD_---0LE` | 86 | 18.43 | 12.11 | 12.22 | 11.3 | 8.46 | ind3-sel-k12-o0 18.43 timeout | ind3-sel-k12-o0 18.43 timeout | - |
| 318 | 87823 | `1RB---_0RC1RA_1RD1RF_1LE0LF_1RB0LD_0RE0LC` | 86 | 8.75 | 7.66 | 9.81 | 13.79 | 8.85 | hl2-8 13.79 memcap | hl2-8 13.79 memcap | - |
| 319 | 88925 | `1RB1RF_1RC1LC_1LD0LE_---1LE_1RF0LB_0RA1RE` | 86 | 9.36 | 7.6 | 9.76 | 11.47 | 8.71 | hl2-7 11.47 memcap | hl2-7 11.47 memcap | - |
| 320 | 89542 | `1RB1LE_0LC0LB_1RD1LC_1RD1RA_1RF0LA_---1RE` | 86 | 123781.38 | 12.76 | 13.22 | 12.07 | 8.49 | ind3-agg-k2 123781.38 timeout | ind3-agg-k2 123781.38 timeout | - |
| 321 | 89641 | `1RB1LB_1LC1LA_1RD0LB_1RA1RE_1RF0RD_---1RD` | 86 | 9.77 | 7.58 | 8.93 | 14.25 | 8.73 | hl2-9 14.25 memcap | hl2-9 14.25 memcap | - |
| 322 | 89727 | `1RB1RF_1LC0LF_1RD0LB_0RA1RE_1RD---_0RC0LA` | 86 | 8.75 | 7.7 | 9.84 | 13.73 | 8.9 | hl2-8 13.73 memcap | hl2-8 13.73 memcap | - |
| 323 | 90097 | `1RB0LF_1RC1RA_0RD0RB_1LE---_0LA1LE_1RD1LA` | 86 | 14.5 | 10.06 | 10.31 | 10.25 | 8.56 | ind3-agg-k8-q8-r3000-s400 14.5 timeout | ind3-agg-k8-q8-r3000-s400 14.5 timeout | - |
| 324 | 91338 | `1RB0LC_1RC1RA_0LD0LF_0LB0LE_1LA1LD_---0RA` | 86 | 17.21 | 10.84 | 10.86 | 10.86 | 8.53 | ind3-sel-k12-o0 17.21 timeout | ind3-sel-k12-o0 17.21 timeout | - |
| 325 | 91443 | `1RB1LD_1RC1RE_0LA1LB_0LD1LC_1RF0RA_---0RC` | 86 | 8.82 | 7.6 | 9.79 | 14.47 | 8.91 | hl2-8 14.47 memcap | hl2-8 14.47 memcap | - |
| 326 | 91503 | `1RB0LA_1RC0RE_0LD0RF_1LA1LD_0RA1RE_---0LC` | 86 | 8.78 | 7.66 | 9.78 | 13.53 | 8.73 | hl2-9 13.53 memcap | hl2-9 13.53 memcap | - |
| 327 | 92022 | `1RB0RF_1RC0RD_1LD1LB_1RE0LC_1RA1RD_1RD---` | 86 | 9.46 | 7.7 | 11.5 | 8.58 | 8.62 | fs-auto 11.5 timeout | fs-auto 11.5 timeout | - |
| 328 | 92170 | `1RB1RD_1LC0RF_1LD0LB_1RE0RB_---1RA_0LA1RC` | 86 | 8.78 | 7.66 | 8.97 | 13.49 | 9.72 | hl2-8 13.49 memcap | hl2-8 13.49 memcap | - |
| 329 | 92364 | `1RB1RA_1LC1RE_---0LD_1LE1LD_0RA0LF_1LF0LB` | 86 | 16.78 | 9.83 | 10.38 | 9.95 | 8.44 | ind3-agg-k14 16.78 timeout | ind3-agg-k14 16.78 timeout | - |
| 330 | 92633 | `1RB0LF_1RC0RA_1LD0RB_0LE0LC_0LA0LC_0LB---` | 86 | 17.88 | 12.51 | 12.61 | 12.05 | 8.5 | ind3-sel-k14-o0 17.88 timeout | ind3-sel-k14-o0 17.88 timeout | - |
| 331 | 92948 | `1RB0RE_1RC---_0RD0RC_1LE1LF_1LD1RA_1RC0LF` | 86 | 122552.58 | 12.45 | 12.51 | 11.92 | 8.55 | ind3-sel-k2-o0 122552.58 timeout | ind3-sel-k2-o0 122552.58 timeout | - |
| 332 | 93459 | `1RB0RD_1LC0RA_1LA0LB_1RE0LC_1RA1RF_0RB---` | 86 | 10.03 | 8.58 | 8.93 | 13.01 | 8.41 | hl2-9 13.01 memcap | hl2-9 13.01 memcap | - |
| 333 | 93836 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0LE---` | 86 | 9.87 | 7.62 | 8.94 | 13.54 | 8.59 | hl2-8 13.54 memcap | hl2-8 13.54 memcap | - |
| 334 | 94115 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0RA---` | 86 | 9.9 | 7.55 | 8.97 | 13.52 | 8.59 | hl2-8 13.52 memcap | hl2-8 13.52 memcap | - |
| 335 | 95020 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_0RB---` | 86 | 9.9 | 7.62 | 8.93 | 13.77 | 8.65 | hl2-7 13.77 memcap | hl2-7 13.77 memcap | - |
| 336 | 95029 | `1RB0RB_1LC0LF_1RD0LB_1RE1RC_0RA---_1LA1RE` | 86 | 9.7 | 7.62 | 8.97 | 13.16 | 8.73 | hl2-8 13.16 memcap | hl2-8 13.16 memcap | - |
| 337 | 95121 | `1RB0RF_1RC1LB_1LD1RE_1LB0LD_1RF0RC_1RA---` | 86 | 8.97 | 7.66 | 9.86 | 8.32 | 12.17 | cas2-k32 12.17 timeout | cas2-k32 12.17 timeout | - |
| 338 | 95740 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0LE---` | 86 | 9.85 | 7.58 | 8.95 | 13.8 | 8.65 | hl2-9 13.8 memcap | hl2-9 13.8 memcap | - |
| 339 | 95765 | `1RB0LE_1RC1RB_1LD0RE_1LA1LC_1RB0LF_0LC---` | 86 | 8.72 | 7.78 | 9.77 | 12.5 | 8.77 | hl2-8 12.5 memcap | hl2-8 12.5 memcap | - |
| 340 | 95904 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_1RE---` | 86 | 9.89 | 7.6 | 8.96 | 13.71 | 8.65 | hl2-8 13.71 memcap | hl2-8 13.71 memcap | - |
| 341 | 95916 | `1RB0LE_0RC0RD_1LC0RB_0RE1RD_1LF1LE_0LA---` | 86 | 14.11 | 9.84 | 10.02 | 9.47 | 8.56 | ind3-sel-k14-o7 14.11 timeout | ind3-sel-k14-o7 14.11 timeout | - |
| 342 | 95984 | `1RB0RC_1LC0LD_1RA0LB_1LE0RA_1LB1LF_0LC---` | 86 | 10.63 | 10.47 | 10.47 | 13.33 | 8.51 | hl2-7 13.33 memcap | hl2-7 13.33 memcap | - |
| 343 | 96519 | `1RB0RE_1RC0LE_0RD---_0RE0RA_1LF0LB_1LA1LF` | 86 | 8.71 | 7.68 | 9.0 | 13.68 | 9.82 | hl2-8 13.68 memcap | hl2-8 13.68 memcap | - |
| 344 | 96840 | `1RB1LC_1LC0RD_0LE1LA_---1RA_1RF0LA_0RF0RB` | 87 | 8.93 | 7.63 | 8.91 | 12.68 | 9.68 | hl2-7-s 12.68 memcap | hl2-7-s 12.68 memcap | - |
| 345 | 97059 | `1RB0LA_0RC---_0RD0RF_1LD0LE_0LA1LE_0RA0LA` | 86 | 8.83 | 7.72 | 9.77 | 11.3 | 9.68 | hl2-7 11.3 memcap | hl2-7 11.3 memcap | - |
| 346 | 97237 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_0RC---` | 86 | 9.89 | 7.61 | 8.95 | 13.71 | 8.55 | hl2-9 13.71 memcap | hl2-9 13.71 memcap | - |
| 347 | 97302 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_1RA---` | 86 | 9.87 | 7.6 | 8.99 | 13.56 | 8.55 | hl2-8 13.56 memcap | hl2-8 13.56 memcap | - |
| 348 | 97431 | `1RB1LD_1LC0RE_1LA1RC_0LC0LA_0RF0RC_---0RB` | 86 | 9.48 | 7.63 | 9.78 | 7.7 | 12.08 | cas2-k32 12.08 timeout | cas2-k32 12.08 timeout | - |
| 349 | 97509 | `1RB0RA_0RC0LB_1LD1RF_1LE1RA_1RD1RB_1LA---` | 87 | 8.66 | 7.57 | 8.97 | 13.21 | 9.89 | hl2-8-s 13.21 memcap | hl2-8-s 13.21 memcap | - |
| 350 | 97525 | `1RB0RC_1LC1RE_1RA1LD_0LC0LA_1RF1RD_---0RD` | 86 | 14.19 | 9.82 | 10.0 | 9.76 | 8.56 | ind3-sel-k12-o6 14.19 timeout | ind3-sel-k12-o6 14.19 timeout | - |
| 351 | 97939 | `1RB1LF_0RC1RC_1LD0RD_0LE0LA_1RA0LB_---1LD` | 86 | 9.85 | 7.76 | 8.91 | 13.79 | 8.64 | hl2-9 13.79 memcap | hl2-9 13.79 memcap | - |
| 352 | 98225 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RE---` | 86 | 9.67 | 7.62 | 8.69 | 7.72 | 12.55 | cas2-k32 12.55 timeout | cas2-k32 12.55 timeout | - |
| 353 | 98520 | `1RB0RE_1LC0RA_0LD0LB_1RE0LB_1RF---_0RB0RC` | 86 | 51.93 | 11.83 | 12.13 | 11.81 | 8.48 | ind3-sel-k10-o5 51.93 timeout | ind3-sel-k10-o5 51.93 timeout | - |
| 354 | 98843 | `1RB---_1RC1RF_1LD1RE_1LB1LD_0RB0RC_1RA0LF` | 86 | 8.73 | 7.67 | 9.75 | 8.57 | 13.19 | cas2-k48 13.19 timeout | cas2-k48 13.19 timeout | - |
| 355 | 98995 | `1RB0RE_1RC1RE_1LD1LC_0RB0LC_1RF0RB_---1RA` | 86 | 9.39 | 7.64 | 11.49 | 8.11 | 8.11 | fs-auto 11.49 timeout | fs-auto 11.49 timeout | - |
| 356 | 99198 | `1RB1LE_1RC1LF_0RD1RD_1LE0RE_0LA0LB_---1LE` | 86 | 9.83 | 7.77 | 8.93 | 13.79 | 8.62 | hl2-9 13.79 memcap | hl2-9 13.79 memcap | - |
| 357 | 99408 | `1RB---_1LC0LD_1RD0LB_0RF1RE_1RF0RA_0LE0RC` | 86 | 8.97 | 7.77 | 9.78 | 13.72 | 8.86 | hl2-9 13.72 memcap | hl2-9 13.72 memcap | - |
| 358 | 99431 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB1LF` | 86 | 8.83 | 7.76 | 9.79 | 12.88 | 8.85 | hl2-8 12.88 memcap | hl2-8 12.88 memcap | - |
| 359 | 99697 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0LB---` | 86 | 9.89 | 7.61 | 9.0 | 13.54 | 8.56 | hl2-9 13.54 memcap | hl2-9 13.54 memcap | - |
| 360 | 100124 | `1RB1LA_1RC1RD_0LA0LD_1RE1LC_0RF0LF_---0RA` | 86 | 9.38 | 7.67 | 9.76 | 12.68 | 9.46 | hl2-9 12.68 memcap | hl2-9 12.68 memcap | - |
| 361 | 100296 | `1RB0LC_1LC0RE_1LD1LC_1LA1RD_---0RF_0LB0RD` | 86 | 15.63 | 10.21 | 10.45 | 10.27 | 8.49 | ind3-sel-k14-o0 15.63 timeout | ind3-sel-k14-o0 15.63 timeout | - |
| 362 | 100684 | `1RB0RE_1LC1RD_1LD0LD_0RE0LC_1RA1RF_0RA---` | 86 | 14.4 | 9.95 | 10.12 | 9.15 | 8.54 | ind3-sel-k14-o7 14.4 timeout | ind3-sel-k14-o7 14.4 timeout | - |
| 363 | 100726 | `1RB0LE_1RC---_0RD0RE_1LE0RB_0LA0LF_0RC0LD` | 86 | 8.72 | 7.71 | 8.94 | 13.27 | 9.85 | hl2-8 13.27 memcap | hl2-8 13.27 memcap | - |
| 364 | 101395 | `1RB0LE_1LC1RD_1LA0RB_1RC1RB_1LF0LC_---0RC` | 86 | 8.75 | 7.52 | 8.92 | 12.72 | 9.72 | hl2-8 12.72 memcap | hl2-8 12.72 memcap | - |
| 365 | 101586 | `1RB0LC_1RC0RF_1LA0LD_0LE0RA_0RB1LD_0LA---` | 86 | 9.88 | 7.77 | 8.83 | 11.34 | 8.69 | hl2-7 11.34 memcap | hl2-7 11.34 memcap | - |
| 366 | 101957 | `1RB1LA_1LC0RE_1LF1LD_0RB0LA_1RC1RE_---0LD` | 86 | 13.63 | 9.7 | 9.93 | 9.92 | 8.55 | ind3-sel-k14-o0 13.63 timeout | ind3-sel-k14-o0 13.63 timeout | - |
| 367 | 102105 | `1RB0LC_1LA0RD_0RB0LF_1RA1RE_1RC---_1LC0LB` | 86 | 12.57 | 7.79 | 8.97 | 9.25 | 8.6 | ind3-sel-k12-o6 12.57 timeout | ind3-sel-k12-o6 12.57 timeout | - |
| 368 | 103399 | `1RB1LE_0RC0RA_0RD1RF_1LD1LA_0LA0LE_0LB---` | 86 | 9.36 | 7.79 | 9.7 | 8.37 | 11.76 | cas2-k32 11.76 timeout | cas2-k32 11.76 timeout | - |
| 369 | 103424 | `1RB0RE_1LC0RA_1LA1LD_1LC1LF_0LC0LB_1LE---` | 86 | 9.71 | 7.8 | 8.99 | 14.19 | 8.7 | hl2-9 14.19 memcap | hl2-9 14.19 memcap | - |
| 370 | 103746 | `1RB0LE_0RC0RA_1RD1RF_1LA0LD_1LD0RF_1RB---` | 86 | 17.47 | 11.47 | 11.55 | 11.29 | 8.55 | ind3-sel-k12-o0 17.47 timeout | ind3-sel-k12-o0 17.47 timeout | - |
| 371 | 103901 | `1RB1LC_0LC---_1RE1LD_1RD0LA_1RF0RC_0RA1RC` | 86 | 9.7 | 7.79 | 8.94 | 13.27 | 8.65 | hl2-7 13.27 memcap | hl2-7 13.27 memcap | - |
| 372 | 103931 | `1RB0RF_1LC1RD_1LA1LC_1RA1RE_1RB0RB_---0LC` | 86 | 9.4 | 7.68 | 11.45 | 8.36 | 8.54 | fs-auto 11.45 timeout | fs-auto 11.45 timeout | - |
| 373 | 104106 | `1RB0LB_1RC0LA_1LB0RD_1RE1RD_1RB1RF_1LA---` | 86 | 9.65 | 7.61 | 8.99 | 14.71 | 8.7 | hl2-9 14.71 memcap | hl2-9 14.71 memcap | - |
| 374 | 104518 | `1RB0RD_1RC1RB_1LD0LA_1LE0RA_0LF---_0LA0LC` | 86 | 8.71 | 7.66 | 8.91 | 13.62 | 9.79 | hl2-7 13.62 memcap | hl2-7 13.62 memcap | - |
| 375 | 104840 | `1RB1LA_1LA1RC_1RD0RB_1LE1LD_---1LF_1RA0LF` | 86 | 8.87 | 7.63 | 9.71 | 13.72 | 10.74 | hl2-7 13.72 memcap | hl2-7 13.72 memcap | - |
| 376 | 104920 | `1RB0LC_0RC0RF_1RD0LE_1LA1RA_1LC1RB_0RB---` | 86 | 8.94 | 7.77 | 9.73 | 14.06 | 8.8 | hl2-9 14.06 memcap | hl2-9 14.06 memcap | - |
| 377 | 104936 | `1RB0LC_1RC1RE_1LA0LD_0RB0RA_1RB1RF_1RD---` | 86 | 9.72 | 7.83 | 9.01 | 14.05 | 8.71 | hl2-7 14.05 memcap | hl2-7 14.05 memcap | - |
| 378 | 105641 | `1RB0LC_1LA0RD_1LB1LF_0LA0RE_1RD0RA_1LD---` | 86 | 12.55 | 7.7 | 8.93 | 9.24 | 8.54 | ind3-sel-k6-o0 12.55 timeout | ind3-sel-k6-o0 12.55 timeout | - |
| 379 | 105737 | `1RB1RD_1LC0LE_1RA0LB_1RB---_0LF0RC_0RA1LE` | 86 | 9.84 | 7.77 | 9.8 | 11.5 | 8.74 | hl2-7 11.5 memcap | hl2-7 11.5 memcap | - |
| 380 | 105740 | `1RB1LD_1RC0LA_1LA0RE_1LB1LA_1RF0RB_---0LB` | 86 | 8.73 | 7.65 | 8.97 | 13.0 | 9.7 | hl2-7 13.0 memcap | hl2-7 13.0 memcap | - |
| 381 | 106698 | `1RB0RD_0LC0LF_1RD1LB_0RE---_1RA0LC_0LA1LF` | 86 | 10.11 | 7.75 | 8.99 | 13.98 | 8.54 | hl2-9 13.98 memcap | hl2-9 13.98 memcap | - |
| 382 | 106785 | `1RB1LD_1RC0RC_1LD0RE_0LB0LA_0RF1LA_---1RC` | 86 | 8.7 | 7.66 | 8.79 | 11.42 | 9.58 | hl2-7 11.42 memcap | hl2-7 11.42 memcap | - |
| 383 | 107208 | `1RB1RE_1LC0RA_0RD1LB_---1RC_1LF1RE_0LB0LE` | 86 | 9.77 | 7.81 | 8.96 | 13.64 | 8.61 | hl2-8 13.64 memcap | hl2-8 13.64 memcap | - |
| 384 | 107251 | `1RB1LC_1LA0RE_0LD---_1LB1LD_1RB1RF_0LA0RB` | 86 | 9.42 | 7.51 | 11.52 | 8.53 | 9.51 | fs-auto 11.52 timeout | fs-auto 11.52 timeout | - |
| 385 | 107543 | `1RB0LD_0RC1RD_1LA1RA_1LE0LE_1RF0LA_0RA---` | 86 | 19.66 | 7.79 | 8.94 | 11.96 | 8.55 | ind3-sel-k12-o6 19.66 timeout | ind3-sel-k12-o6 19.66 timeout | - |
| 386 | 108051 | `1RB0LF_1RC0LB_1RD1RB_1RE1RF_1LA---_0RC1LA` | 86 | 9.39 | 7.71 | 11.42 | 8.22 | 8.56 | fs-auto 11.42 timeout | fs-auto 11.42 timeout | - |
| 387 | 108865 | `1RB---_1RC0RA_1LD0RB_0LE0LC_1RE1LF_0RD0RB` | 86 | 21.64 | 11.59 | 11.6 | 10.39 | 8.47 | ind3-sel-k2-o0 21.64 timeout | ind3-sel-k2-o0 21.64 timeout | - |
| 388 | 110152 | `1RB0LA_0LC0RD_0RE1LA_0RC1LB_1LE0LF_1RD---` | 86 | 9.57 | 7.57 | 9.74 | 11.14 | 8.73 | hl2-7 11.14 memcap | hl2-7 11.14 memcap | - |
| 389 | 110453 | `1RB0LC_1LC0RE_1LD1LC_1LA1RD_1RF1RB_---0RB` | 86 | 14.02 | 9.95 | 10.23 | 9.8 | 8.54 | ind3-agg-k8 14.02 timeout | ind3-agg-k8 14.02 timeout | - |
| 390 | 110703 | `1RB0RA_0RC1LD_0LD0RE_1LB1LE_1RA0LF_0LC---` | 86 | 8.67 | 7.67 | 8.92 | 13.08 | 9.85 | hl2-7 13.08 memcap | hl2-7 13.08 memcap | - |
| 391 | 110862 | `1RB1RF_1LC1RD_1RA1LD_1RE0LA_---0RC_0LC1RB` | 86 | 9.91 | 7.6 | 9.03 | 13.8 | 8.75 | hl2-9 13.8 memcap | hl2-9 13.8 memcap | - |
| 392 | 111009 | `1RB0LB_1RC1LC_1LD1RE_---0LA_1LE0RF_1RA0LF` | 86 | 8.8 | 7.68 | 8.95 | 12.84 | 9.96 | hl2-7 12.84 memcap | hl2-7 12.84 memcap | - |
| 393 | 111043 | `1RB0RA_1RC0RF_1RD1LE_1RE---_1LF1LE_1RA0LE` | 86 | 15.19 | 10.42 | 10.5 | 10.28 | 8.52 | ind3-sel-k12-o0 15.19 timeout | ind3-sel-k12-o0 15.19 timeout | - |
| 394 | 111363 | `1RB1LB_1RC1LE_1RD0LF_0LA0RD_---1LD_0LD1LF` | 86 | 9.59 | 7.68 | 9.77 | 8.33 | 12.3 | cas2-k32 12.3 timeout | cas2-k32 12.3 timeout | - |
| 395 | 111805 | `1RB---_0RC0RD_1LD1RB_0LE0LC_1RA0LF_1LD1LE` | 86 | 14.06 | 9.79 | 9.95 | 9.81 | 8.52 | ind3-agg-k14 14.06 timeout | ind3-agg-k14 14.06 timeout | - |
| 396 | 112145 | `1RB0LB_0RC0LF_1LD1RE_0LA0RB_0RD0RF_0LA---` | 86 | 8.79 | 7.62 | 9.71 | 7.28 | 12.48 | cas2-k60 12.48 timeout | cas2-k60 12.48 timeout | - |
| 397 | 112382 | `1RB0RF_1RC0LE_1LD0LC_1RE0RD_1LB0RA_1RC---` | 86 | 9.35 | 7.64 | 9.68 | 8.17 | 11.72 | cas2-k32 11.72 timeout | cas2-k32 11.72 timeout | - |
| 398 | 112769 | `1RB0RA_1LC0LE_1RA1LD_0LB1LF_1LD0RC_1LB---` | 86 | 40942.2 | 7.82 | 9.0 | 11.63 | 8.62 | ind3-sel-k3-o1 40942.2 timeout | ind3-sel-k3-o1 40942.2 timeout | - |
| 399 | 113170 | `1RB1LE_1LC0RA_0RF0LD_1LE1LA_1RC0LB_---1RC` | 86 | 9.86 | 8.14 | 8.97 | 13.28 | 8.59 | hl2-8 13.28 memcap | hl2-8 13.28 memcap | - |
| 400 | 113619 | `1RB1RD_0LC1RA_0RA1LC_1RA1LE_1RF0LD_---0RE` | 86 | 14.19 | 10.1 | 10.07 | 9.97 | 8.58 | ind3-agg-k12 14.19 timeout | ind3-agg-k12 14.19 timeout | - |
| 401 | 113677 | `1RB0LE_1RC---_1RD1RE_1LA0RF_0RC0LA_0LC0RB` | 86 | 8.72 | 7.59 | 8.96 | 13.03 | 9.75 | hl2-8 13.03 memcap | hl2-8 13.03 memcap | - |
| 402 | 113824 | `1RB0RE_1LC1RA_1LD0LC_0RE0LA_1RA1RF_0RA---` | 86 | 9.55 | 7.64 | 8.86 | 8.19 | 11.98 | cas2-k60 11.98 timeout | cas2-k60 11.98 timeout | - |
| 403 | 114051 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_1LB---` | 86 | 9.88 | 7.59 | 8.97 | 13.77 | 8.61 | hl2-7 13.77 memcap | hl2-7 13.77 memcap | - |
| 404 | 114206 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RB0RF_1RC---` | 86 | 9.57 | 7.57 | 9.87 | 7.73 | 12.32 | cas2-k32 12.32 timeout | cas2-k32 12.32 timeout | - |
| 405 | 114265 | `1RB0RA_0LC0RF_0LB1RD_1LE---_1RA0LF_1LE0RC` | 86 | 8.71 | 7.67 | 8.97 | 13.63 | 9.83 | hl2-8 13.63 memcap | hl2-8 13.63 memcap | - |
| 406 | 114464 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_0LA---` | 86 | 9.89 | 7.56 | 8.95 | 13.64 | 8.62 | hl2-7 13.64 memcap | hl2-7 13.64 memcap | - |
| 407 | 114477 | `1RB0RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_0RB---` | 86 | 9.6 | 7.61 | 9.81 | 7.7 | 13.72 | cas2-k32 13.72 timeout | cas2-k32 13.72 timeout | - |
| 408 | 115768 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_1RE---` | 86 | 9.85 | 7.62 | 8.96 | 13.77 | 8.63 | hl2-8 13.77 memcap | hl2-8 13.77 memcap | - |
| 409 | 115779 | `1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---` | 86 | 9.6 | 7.59 | 8.97 | 13.95 | 8.64 | hl2-8 13.95 memcap | hl2-8 13.95 memcap | - |
| 410 | 116343 | `1RB1RE_1LC0LE_1RD0LB_0RA1RC_0RC0RF_1RA---` | 86 | 9.69 | 7.76 | 8.95 | 14.08 | 8.73 | hl2-9 14.08 memcap | hl2-9 14.08 memcap | - |
| 411 | 116372 | `1RB0LF_1RC1RB_0RD0RC_1LE1LF_1LD---_0LB1LA` | 86 | 9.68 | 7.8 | 8.93 | 14.04 | 8.77 | hl2-7 14.04 memcap | hl2-7 14.04 memcap | - |
| 412 | 116538 | `1RB1RE_1LC1LD_---1LA_1LB1LE_0RF0RA_1LD1RF` | 86 | 122284.03 | 12.63 | 12.84 | 12.18 | 8.57 | ind3-sel-k2-o0 122284.03 timeout | ind3-sel-k2-o0 122284.03 timeout | - |
| 413 | 117020 | `1RB1LD_1RC0RC_1LD1RB_1LF0LE_0LA1LE_---1LB` | 86 | 17.63 | 7.66 | 8.99 | 10.74 | 8.58 | ind3-sel-k12-o6 17.63 timeout | ind3-sel-k12-o6 17.63 timeout | - |
| 414 | 117456 | `1RB1LE_0RC1RA_0LD0RB_1LA1LF_0LC1RF_---0LA` | 86 | 9.4 | 7.65 | 9.69 | 8.3 | 12.39 | cas2-k32 12.39 timeout | cas2-k32 12.39 timeout | - |
| 415 | 117546 | `1RB0RF_0LC---_1LD1LC_1RE0LA_1RA1RD_0RD0RF` | 86 | 8.74 | 7.78 | 9.77 | 12.34 | 8.83 | hl2-7 12.34 memcap | hl2-7 12.34 memcap | - |
| 416 | 118184 | `1RB1LA_1RC0RF_1RD---_0LE1RB_---0LA_1LD1RF` | 86 | 14.01 | 9.9 | 10.14 | 9.51 | 8.59 | ind3-agg-k10 14.01 timeout | ind3-agg-k10 14.01 timeout | - |
| 417 | 118323 | `1RB0RF_1LC0RA_0LD0LB_1RD1LE_0RC0RA_1RA---` | 86 | 19.27 | 11.5 | 11.4 | 10.52 | 8.46 | ind3-sel-k2-o1 19.27 timeout | ind3-sel-k2-o1 19.27 timeout | - |
| 418 | 119197 | `1RB1LB_0RC0LD_1LD1RE_1RC0LA_1RD1RF_0RD---` | 86 | 3841.82 | 12.2 | 12.18 | 11.86 | 8.57 | ind3-sel-k3-o1 3841.82 timeout | ind3-sel-k3-o1 3841.82 timeout | - |
| 419 | 119593 | `1RB0RF_1LC---_1RD0LC_0RE0RD_1LF1LC_1LE1RA` | 86 | 118340.48 | 12.38 | 12.82 | 11.92 | 8.46 | ind3-agg-k2 118340.48 timeout | ind3-agg-k2 118340.48 timeout | - |
| 420 | 120990 | `1RB0RC_1LC0RB_1RE1LD_0LB0LF_---0RA_1LB1LD` | 86 | 9.42 | 7.46 | 11.35 | 8.05 | 8.39 | fs-auto 11.35 timeout | fs-auto 11.35 timeout | - |
| 421 | 121010 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LC---` | 86 | 118488.75 | 12.47 | 12.71 | 12.09 | 8.55 | ind3-sel-k2-o1 118488.75 timeout | ind3-sel-k2-o1 118488.75 timeout | - |
| 422 | 121862 | `1RB0RE_1RC0RC_1LD---_0LB1LE_1RF0LD_1RA1RF` | 86 | 9.34 | 7.78 | 11.42 | 7.92 | 8.13 | fs-auto 11.42 timeout | fs-auto 11.42 timeout | - |
| 423 | 122192 | `1RB0LE_1LC0RA_1LD0RC_1LE1LF_1LA0LC_0LA---` | 86 | 10.54 | 9.69 | 9.0 | 13.37 | 8.49 | hl2-8 13.37 memcap | hl2-8 13.37 memcap | - |
| 424 | 122390 | `1RB0LD_1RC---_0RD0RE_1LE0RF_0LA0LD_1RD0RB` | 86 | 29.77 | 11.13 | 11.52 | 10.9 | 8.55 | ind3-sel-k14-o0 29.77 timeout | ind3-sel-k14-o0 29.77 timeout | - |
| 425 | 122751 | `1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---` | 86 | 9.41 | 7.68 | 11.51 | 8.33 | 8.76 | fs-auto 11.51 timeout | fs-auto 11.51 timeout | - |
| 426 | 123029 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB0LF` | 86 | 8.78 | 7.76 | 9.76 | 12.86 | 8.86 | hl2-7 12.86 memcap | hl2-7 12.86 memcap | - |
| 427 | 123261 | `1RB0LC_0RC0RE_1RD1LF_1LE0RA_0LA0LE_0RB---` | 86 | 9.84 | 7.6 | 9.01 | 13.77 | 8.57 | hl2-7 13.77 memcap | hl2-7 13.77 memcap | - |
| 428 | 123390 | `1RB0RE_1LC0RA_1RE1LD_0LB0LF_1RA1RA_0LD---` | 86 | 9.45 | 7.61 | 9.84 | 10.11 | 12.55 | cas2-k32 12.55 timeout | cas2-k32 12.55 timeout | - |
| 429 | 123915 | `1RB0LC_1RC1RA_1RD0RF_0LE---_1LA1LE_0RA0RF` | 86 | 8.76 | 7.76 | 9.74 | 12.66 | 8.8 | hl2-7 12.66 memcap | hl2-7 12.66 memcap | - |
| 430 | 124060 | `1RB1RF_0RC0RE_0RD1RA_1LE0LA_1LB0LD_0RD---` | 86 | 9.94 | 7.82 | 9.02 | 13.94 | 8.72 | hl2-7 13.94 memcap | hl2-7 13.94 memcap | - |
| 431 | 124153 | `1RB0LC_1LA1RD_1LA1LF_0RE---_1RA1RE_0RB0LA` | 86 | 9.4 | 7.64 | 9.76 | 12.07 | 8.78 | hl2-7 12.07 memcap | hl2-7 12.07 memcap | - |
| 432 | 124651 | `1RB0LF_1LC0RE_0LD1LC_1LA---_0RB1RA_1LC1LF` | 86 | 14.1 | 7.64 | 8.95 | 9.26 | 8.52 | ind3-sel-k10-o9 14.1 timeout | ind3-sel-k10-o9 14.1 timeout | - |
| 433 | 124655 | `1RB1LC_1LA1RB_1LD0LA_1RE1RD_---1RF_1LB0RF` | 86 | 8.84 | 7.63 | 9.72 | 7.73 | 13.04 | cas2-k32 13.04 timeout | cas2-k32 13.04 timeout | - |
| 434 | 124869 | `1RB0LA_1RC1RA_1RD1RE_1LC---_0RB1LF_1RA0LE` | 86 | 9.41 | 7.69 | 11.4 | 8.17 | 8.53 | fs-auto 11.4 timeout | fs-auto 11.4 timeout | - |
| 435 | 124880 | `1RB0RD_1LC1RE_1LD0LC_0LE0LC_0RA0RF_1RA---` | 86 | 8.89 | 7.7 | 8.84 | 9.3 | 10.71 | cas2-k60 10.71 timeout | cas2-k60 10.71 timeout | - |
| 436 | 125234 | `1RB0LD_1LC1RE_1LF0RA_1LA1LD_1RC0RE_---1LC` | 86 | 9.57 | 7.61 | 9.75 | 8.94 | 11.72 | cas2-k48 11.72 timeout | cas2-k48 11.72 timeout | - |
| 437 | 125689 | `1RB0LF_1LC0LA_---1RD_1RF1RE_1LF1RD_1LB0RE` | 86 | 8.71 | 7.6 | 8.97 | 12.77 | 9.65 | hl2-8 12.77 memcap | hl2-8 12.77 memcap | - |
| 438 | 125786 | `1RB0RA_1RC1RF_1LD0LC_1RA1LE_1RA0LC_---0RD` | 86 | 16.0 | 7.67 | 8.94 | 9.69 | 8.54 | ind3-sel-k12-o11 16.0 timeout | ind3-sel-k12-o11 16.0 timeout | - |
| 439 | 126068 | `1RB0LC_1RC1RA_1RD0RF_0LE---_1LA1LE_0RA1LD` | 86 | 9.42 | 7.71 | 11.52 | 8.16 | 8.6 | fs-auto 11.52 timeout | fs-auto 11.52 timeout | - |
| 440 | 126070 | `1RB1LB_1RC1LD_1LA1RE_1RD0LA_0RB0RF_0RA---` | 86 | 8.74 | 7.6 | 8.97 | 13.91 | 9.67 | hl2-8 13.91 memcap | hl2-8 13.91 memcap | - |
| 441 | 126123 | `1RB0RB_1LC---_0LA1LD_1RE0LC_1RF1RE_1RA0RD` | 86 | 9.36 | 7.62 | 11.42 | 7.91 | 8.18 | fs-auto 11.42 timeout | fs-auto 11.42 timeout | - |
| 442 | 126128 | `1RB1LC_1LC0RF_0LF1LD_0LE---_1RF1LC_1LE0RA` | 86 | 21.7 | 7.78 | 9.0 | 11.8 | 8.55 | ind3-sel-k12-o0 21.7 timeout | ind3-sel-k12-o0 21.7 timeout | - |
| 443 | 126204 | `1RB0LC_1LA0RD_0LD1LF_0RE0RA_1LB1RE_0LB---` | 86 | 9.66 | 7.73 | 8.96 | 13.64 | 8.71 | hl2-7 13.64 memcap | hl2-7 13.64 memcap | - |
| 444 | 126530 | `1RB0RE_1LC0RA_1LA1LD_1LA---_0RF0LB_0LD1RE` | 86 | 9.87 | 7.84 | 9.0 | 11.5 | 8.72 | hl2-7 11.5 memcap | hl2-7 11.5 memcap | - |
| 445 | 127123 | `1RB0RE_1LC0RA_1RF0RD_---1LE_0LB1LE_1LE1RC` | 86 | 9.67 | 7.76 | 9.08 | 14.26 | 8.64 | hl2-7 14.26 memcap | hl2-7 14.26 memcap | - |
| 446 | 127566 | `1RB0LD_0RC0LE_1RD1RA_0RE1RF_1LF0RC_0LA---` | 86 | 8.8 | 7.68 | 9.76 | 12.02 | 8.95 | hl2-7 12.02 memcap | hl2-7 12.02 memcap | - |
| 447 | 127908 | `1RB1LB_1LC0LD_---1LD_1RE0LA_0RF1RD_1RA1RE` | 86 | 9.38 | 7.61 | 9.76 | 11.47 | 8.74 | hl2-7 11.47 memcap | hl2-7 11.47 memcap | - |
| 448 | 127983 | `1RB1RD_1LC0RE_1LD1LC_1RA0LB_0RD0RF_0LC---` | 86 | 8.78 | 7.75 | 9.77 | 12.82 | 8.76 | hl2-8 12.82 memcap | hl2-8 12.82 memcap | - |
| 449 | 128126 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_0RD0LC_0RC---` | 86 | 8.76 | 7.65 | 9.71 | 7.26 | 12.33 | cas2-k60 12.33 timeout | cas2-k60 12.33 timeout | - |
| 450 | 128426 | `1RB---_0LC0RB_1RA1LD_1LE1LF_1LB0LF_0RC0LA` | 86 | 8.82 | 7.64 | 9.69 | 7.77 | 11.96 | cas2-k48 11.96 timeout | cas2-k48 11.96 timeout | - |
| 451 | 128933 | `1RB0LF_1LC0RD_1LA1LC_---0RE_0RB1RA_1LC1LF` | 86 | 13.99 | 7.76 | 8.98 | 8.81 | 8.46 | ind3-agg-k12 13.99 timeout | ind3-agg-k12 13.99 timeout | - |
| 452 | 129533 | `1RB0RE_1LC1LF_1RA1LD_0LB---_1RF1LE_0LB0RA` | 86 | 17.02 | 7.75 | 8.98 | 11.64 | 8.5 | ind3-agg-k12 17.02 timeout | ind3-agg-k12 17.02 timeout | - |
| 453 | 129771 | `1RB0LF_0LC0RE_0RA1LD_1LB0LD_0RA1RC_1LA---` | 86 | 9.73 | 7.65 | 8.97 | 13.66 | 8.68 | hl2-8 13.66 memcap | hl2-8 13.66 memcap | - |
| 454 | 129887 | `1RB1RA_1LC0LF_1RA1LD_1LB1LE_0LC0RD_---0RA` | 86 | 9.42 | 7.61 | 11.46 | 8.17 | 8.48 | fs-auto 11.46 timeout | fs-auto 11.46 timeout | - |
| 455 | 129932 | `1RB0LF_1RC0RB_0RD0RA_1RE1LE_1RF---_1LA1LF` | 86 | 15.34 | 10.54 | 10.67 | 10.27 | 8.51 | ind3-sel-k12-o6 15.34 timeout | ind3-sel-k12-o6 15.34 timeout | - |
| 456 | 130046 | `1RB0RA_1RC0RC_1LD0LE_1RA1LC_1LC0LF_0LC---` | 86 | 9.42 | 7.7 | 9.85 | 8.84 | 12.19 | cas2-k48 12.19 timeout | cas2-k48 12.19 timeout | - |
| 457 | 130302 | `1RB---_1LC0LC_1RD1LB_1LE1RD_0LA1LF_1LD0RF` | 86 | 8.89 | 7.65 | 9.83 | 13.97 | 8.91 | hl2-9 13.97 memcap | hl2-9 13.97 memcap | - |
| 458 | 130321 | `1RB---_0LC0RB_1RA1LD_0RD1LE_1LF0LA_1LB0LE` | 86 | 8.81 | 7.62 | 9.68 | 7.78 | 11.89 | cas2-k48 11.89 timeout | cas2-k48 11.89 timeout | - |
| 459 | 130861 | `1RB1LA_1LC0RE_1LF1LD_1RE0LC_1LB1RA_---0LA` | 86 | 8.82 | 7.65 | 8.96 | 13.87 | 9.67 | hl2-8 13.87 memcap | hl2-8 13.87 memcap | - |
| 460 | 131324 | `1RB1RF_1RC0RB_0RD1LF_1LE1RE_1LA---_1RA0LC` | 86 | 14.45 | 9.91 | 10.24 | 10.02 | 8.54 | ind3-agg-k12 14.45 timeout | ind3-agg-k12 14.45 timeout | - |
| 461 | 131775 | `1RB0RE_1LC0RD_1LD0LD_1RA0LC_1RA1RF_1RA---` | 86 | 9.72 | 7.9 | 9.0 | 13.53 | 8.64 | hl2-8 13.53 memcap | hl2-8 13.53 memcap | - |
| 462 | 131953 | `1RB0RA_0LC0RE_1LE1LD_0LE---_1LF0LC_1RA1LE` | 86 | 9.43 | 7.64 | 9.81 | 7.76 | 12.62 | cas2-k60 12.62 timeout | cas2-k60 12.62 timeout | - |
| 463 | 131976 | `1RB0LF_1RC0RB_1LD0RA_0LE0LC_1LB1LF_1LD---` | 86 | 17.4 | 11.55 | 11.8 | 11.42 | 8.56 | ind3-agg-k12 17.4 timeout | ind3-agg-k12 17.4 timeout | - |
| 464 | 132148 | `1RB1RF_1LC---_1LE1RD_1RA0RC_0LF0LA_0LD0RB` | 86 | 18.01 | 7.69 | 8.84 | 11.02 | 8.76 | ind3-agg-k14 18.01 timeout | ind3-agg-k14 18.01 timeout | - |
| 465 | 132224 | `1RB0RC_1LC1RF_1RE0LD_1LC1LA_---1RD_0RB0RA` | 86 | 12.2 | 8.95 | 9.02 | 13.95 | 8.55 | hl2-8 13.95 memcap | hl2-8 13.95 memcap | - |
| 466 | 132322 | `1RB---_1LC1RE_0LD0LC_1RD0RB_1RF0RB_0LF1RA` | 86 | 9.67 | 7.65 | 9.88 | 8.31 | 13.25 | cas2-k32 13.25 timeout | cas2-k32 13.25 timeout | - |
| 467 | 132695 | `1RB1RE_1LC1LA_1RA0LD_1LC0LE_0LF0RA_---1RC` | 86 | 11.83 | 7.62 | 8.78 | 10.57 | 8.73 | ind3-sel-k14-o7 11.83 timeout | ind3-sel-k14-o7 11.83 timeout | - |
| 468 | 132708 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_0LD---` | 86 | 9.88 | 7.56 | 8.98 | 13.77 | 8.65 | hl2-7 13.77 memcap | hl2-7 13.77 memcap | - |
| 469 | 132972 | `1RB0LD_0RC1RA_1RD1RB_1RE1LE_1LF0LA_---1LA` | 86 | 9.38 | 7.58 | 9.77 | 12.14 | 8.73 | hl2-7 12.14 memcap | hl2-7 12.14 memcap | - |
| 470 | 133227 | `1RB0LE_0RC1RC_0RD1LA_1LD0LA_1LF1LC_---0LA` | 86 | 9.6 | 7.64 | 8.97 | 13.62 | 8.78 | hl2-8 13.62 memcap | hl2-8 13.62 memcap | - |
| 471 | 133258 | `1RB0LB_0RC0LD_1LD1RE_0LA0RB_0RD1RF_1LA---` | 86 | 8.78 | 7.68 | 9.8 | 8.32 | 11.57 | cas2-k32 11.57 timeout | cas2-k32 11.57 timeout | - |
| 472 | 133770 | `1RB0LC_1RC0RA_1LD1LA_1RE1LD_---1RF_0RD1RA` | 86 | 8.8 | 7.61 | 8.89 | 10.9 | 13.12 | cas2-k48 13.12 timeout | cas2-k48 13.12 timeout | - |
| 473 | 133909 | `1RB0LE_1RC1RB_1LD0RA_1LA1LC_0LC1LF_0RA---` | 86 | 8.73 | 7.77 | 9.76 | 12.5 | 8.72 | hl2-8 12.5 memcap | hl2-8 12.5 memcap | - |
| 474 | 134083 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_0RE---` | 86 | 9.83 | 7.56 | 8.93 | 13.66 | 8.6 | hl2-7 13.66 memcap | hl2-7 13.66 memcap | - |
| 475 | 134427 | `1RB1LC_1LC0RD_0LE1LA_0RF1RA_1LA0LA_---0RB` | 87 | 8.86 | 7.63 | 8.93 | 12.9 | 9.65 | hl2-7-s 12.9 memcap | hl2-7-s 12.9 memcap | - |
| 476 | 134470 | `1RB0RF_1LC---_1LF1LD_1RE0LD_0RC0RE_1LC1RA` | 86 | 111915.3 | 12.31 | 12.67 | 11.93 | 8.38 | ind3-sel-k2-o0 111915.3 timeout | ind3-sel-k2-o0 111915.3 timeout | - |
| 477 | 135173 | `1RB0RE_1LC---_0RA0LD_1LC1LD_1RF0LA_1RC1RE` | 86 | 8.4 | 7.54 | 11.43 | 9.63 | 9.24 | fs-auto 11.43 timeout | fs-auto 11.43 timeout | - |
| 478 | 135376 | `1RB1RD_1LC0RD_1RF1RB_1LE0RA_0LB0LE_---0RC` | 86 | 8.86 | 7.72 | 9.77 | 13.69 | 8.87 | hl2-8 13.69 memcap | hl2-8 13.69 memcap | - |
| 479 | 136111 | `1RB0LE_0RC0RA_1LD0LC_1LA0LB_1RA1LF_---0LC` | 86 | 17.77 | 7.75 | 8.88 | 11.26 | 8.69 | ind3-sel-k12-o11 17.77 timeout | ind3-sel-k12-o11 17.77 timeout | - |
| 480 | 136458 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_0RE---` | 86 | 9.89 | 7.61 | 8.99 | 13.93 | 8.67 | hl2-8 13.93 memcap | hl2-8 13.93 memcap | - |
| 481 | 136824 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA1RF_---1RD` | 86 | 16.91 | 7.88 | 8.8 | 10.7 | 8.75 | ind3-sel-k12-o11 16.91 timeout | ind3-sel-k12-o11 16.91 timeout | - |
| 482 | 137602 | `1RB0LD_0RC1RA_1LD1RC_1LE0RF_---1LA_1LF0LA` | 86 | 8.73 | 7.68 | 8.84 | 13.45 | 9.99 | hl2-7 13.45 memcap | hl2-7 13.45 memcap | - |
| 483 | 137865 | `1RB1LE_1RC1RA_0LD1RB_1LE1LD_1RF0LA_---0RE` | 86 | 14.15 | 10.1 | 10.05 | 9.88 | 8.56 | ind3-sel-k2-o0 14.15 timeout | ind3-sel-k2-o0 14.15 timeout | - |
| 484 | 138104 | `1RB0RA_1LC0RD_0LD0LB_1RA0LE_1LF---_0RD1LB` | 86 | 14.7 | 10.69 | 10.99 | 10.48 | 8.58 | ind3-sel-k12-o11 14.7 timeout | ind3-sel-k12-o11 14.7 timeout | - |
| 485 | 139315 | `1RB1RE_1LC0LD_1RA0LD_1LA1LB_0RC1RF_1RC---` | 86 | 9.63 | 7.76 | 8.94 | 13.85 | 8.75 | hl2-8 13.85 memcap | hl2-8 13.85 memcap | - |
| 486 | 139325 | `1RB1RA_1LC1LB_1RE0LD_1RA0LB_---0RF_1RC0RA` | 86 | 13.92 | 9.83 | 10.17 | 9.53 | 8.58 | ind3-sel-k14-o7 13.92 timeout | ind3-sel-k14-o7 13.92 timeout | - |
| 487 | 139327 | `1RB1RD_1LC---_1RF0LD_0RE1LC_1RA1RF_1RE0LF` | 86 | 9.35 | 7.74 | 11.36 | 8.17 | 8.5 | fs-auto 11.36 timeout | fs-auto 11.36 timeout | - |
| 488 | 139516 | `1RB---_1RC0LE_0LD0RF_1LB0RE_0RC0LE_1RD1RA` | 86 | 9.37 | 7.7 | 11.5 | 8.33 | 8.56 | fs-auto 11.5 timeout | fs-auto 11.5 timeout | - |
| 489 | 139727 | `1RB1RD_1LC0RE_1LD1LC_1RA0LE_1LC0RF_0RD---` | 86 | 8.77 | 7.77 | 9.77 | 12.44 | 8.78 | hl2-7 12.44 memcap | hl2-7 12.44 memcap | - |
| 490 | 139893 | `1RB0LF_1RC1RB_1RD0RA_1RE0RE_1LF---_0LD1LA` | 86 | 9.39 | 7.78 | 11.37 | 7.92 | 8.07 | fs-auto 11.37 timeout | fs-auto 11.37 timeout | - |
| 491 | 139962 | `1RB0RD_1RC0RE_1RD1LB_0LE0RF_1RA0LD_1LD---` | 86 | 9.37 | 7.66 | 11.42 | 8.07 | 8.38 | fs-auto 11.42 timeout | fs-auto 11.42 timeout | - |
| 492 | 140043 | `1RB1LA_1LC0RE_---0LD_1RE0LF_1RA1RE_1LA0LB` | 86 | 14.01 | 9.44 | 9.88 | 9.72 | 8.55 | ind3-agg-k14 14.01 timeout | ind3-agg-k14 14.01 timeout | - |
| 493 | 140108 | `1RB---_1RC0RD_1RD1RA_1LE1RB_0LF0LE_1RF0RD` | 86 | 9.48 | 7.57 | 9.86 | 7.79 | 12.39 | cas2-k32 12.39 timeout | cas2-k32 12.39 timeout | - |
| 494 | 140963 | `1RB0LF_1LC1RF_---1LD_0LE0LB_0RA0LA_0RA1RB` | 86 | 8.82 | 7.8 | 9.78 | 13.46 | 8.79 | hl2-7 13.46 memcap | hl2-7 13.46 memcap | - |
| 495 | 141118 | `1RB1RA_1LC0RC_1RE0LD_0RE0LF_1RA---_1RB1LF` | 86 | 15.21 | 10.23 | 10.58 | 10.62 | 8.47 | ind3-sel-k12-o6 15.21 timeout | ind3-sel-k12-o6 15.21 timeout | - |
| 496 | 141594 | `1RB0LD_1LC1RD_0LE1LA_0RB1RD_---0LF_1RA1LF` | 86 | 15.21 | 10.27 | 10.6 | 10.64 | 8.53 | ind3-sel-k12-o11 15.21 timeout | ind3-sel-k12-o11 15.21 timeout | - |
| 497 | 141950 | `1RB0LD_1RC1RF_1LA0RA_0LA0LE_1LD1LA_0RB---` | 86 | 92122.48 | 12.48 | 12.5 | 11.87 | 8.55 | ind3-sel-k4-o0 92122.48 timeout | ind3-sel-k4-o0 92122.48 timeout | - |
| 498 | 142609 | `1RB0RA_1LC0RA_0LF0LD_1LE---_0LC0LB_1LA0RE` | 86 | 15.3 | 9.35 | 9.61 | 10.34 | 8.57 | ind3-sel-k12-o11 15.3 timeout | ind3-sel-k12-o11 15.3 timeout | - |
| 499 | 143478 | `1RB0RF_1RC1RE_0LD---_1LE1LD_1RF0RF_0RA0LB` | 86 | 9.57 | 7.63 | 11.37 | 8.46 | 8.64 | fs-auto 11.37 timeout | fs-auto 11.37 timeout | - |
| 500 | 144438 | `1RB1LE_1LC1RE_1LE1LD_1LC0LA_1RF0LA_---0RA` | 86 | 9.71 | 7.69 | 9.0 | 13.89 | 8.74 | hl2-8 13.89 memcap | hl2-8 13.89 memcap | - |
| 501 | 144461 | `1RB1RF_1LC0RF_1LE0LD_1RC0LB_---1RA_1LB1RA` | 86 | 8.75 | 7.65 | 8.97 | 12.77 | 9.66 | hl2-8 12.77 memcap | hl2-8 12.77 memcap | - |
| 502 | 144803 | `1RB1RC_1RC1RB_1LD0RA_1LE1LD_1LF0LC_0LA---` | 86 | 9.4 | 7.84 | 11.48 | 7.91 | 8.05 | fs-auto 11.48 timeout | fs-auto 11.48 timeout | - |
| 503 | 144815 | `1RB0RF_1RC1RF_1LD0LE_---1LC_1RA1LE_1LC1RB` | 86 | 17.31 | 11.95 | 12.13 | 11.14 | 8.55 | ind3-sel-k14-o13 17.31 timeout | ind3-sel-k14-o13 17.31 timeout | - |
| 504 | 144929 | `1RB---_1RC1RB_1LD0RB_1LE0LD_0LF0LC_1LA1RA` | 86 | 13.92 | 10.45 | 10.38 | 10.11 | 8.47 | ind3-sel-k12-o11 13.92 timeout | ind3-sel-k12-o11 13.92 timeout | - |
| 505 | 144992 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0LE1RF_0RA---` | 86 | 9.68 | 7.65 | 8.98 | 13.74 | 8.73 | hl2-9 13.74 memcap | hl2-9 13.74 memcap | - |
| 506 | 145349 | `1RB0RC_1LC0RE_0LD0LB_1RA1LE_1LB1RF_---0RD` | 86 | 8.99 | 7.63 | 9.98 | 8.29 | 12.69 | cas2-k48 12.69 timeout | cas2-k48 12.69 timeout | - |
| 507 | 145615 | `1RB0RE_1LC0RA_0LD1LB_1LA1LE_0LB0LF_1LD---` | 86 | 9.74 | 7.85 | 8.99 | 14.33 | 8.76 | hl2-7 14.33 memcap | hl2-7 14.33 memcap | - |
| 508 | 145825 | `1RB0LE_1LB1RC_0RF0RD_1RE0LA_1LA1RE_---0RB` | 87 | 8.85 | 7.62 | 8.98 | 13.21 | 9.7 | hl2-8-s 13.21 memcap | hl2-8-s 13.21 memcap | - |
| 509 | 147101 | `1RB0LF_0LC1LB_0RD1LA_1RE0RA_---1RD_1RC1LF` | 86 | 9.67 | 7.67 | 8.97 | 13.38 | 8.69 | hl2-7 13.38 memcap | hl2-7 13.38 memcap | - |
| 510 | 147121 | `1RB1LC_1LA---_1LD0LA_1RE0LE_0RF1RE_1LB1RD` | 87 | 9.62 | 7.57 | 8.97 | 13.06 | 8.69 | hl2-9-s 13.06 memcap | hl2-9-s 13.06 memcap | - |
| 511 | 147183 | `1RB1RF_1LC0RB_1RD0LC_1LE1RA_0RC1LB_---1RE` | 86 | 9.39 | 7.62 | 11.44 | 9.48 | 9.4 | fs-auto 11.44 timeout | fs-auto 11.44 timeout | - |
| 512 | 147335 | `1RB1RC_1LC0LF_1RF0LD_0RE1LB_1RC---_1LD0RA` | 86 | 8.75 | 7.7 | 9.77 | 13.73 | 8.9 | hl2-8 13.73 memcap | hl2-8 13.73 memcap | - |
| 513 | 147837 | `1RB0LF_0RC0RB_1LC1LD_1RE0RD_---0RA_1LA0LF` | 86 | 9.99 | 7.85 | 8.95 | 13.74 | 8.68 | hl2-8 13.74 memcap | hl2-8 13.74 memcap | - |
| 514 | 147851 | `1RB1RA_1RC1LB_1LD0RA_---0LE_1LC0LF_1RE0LB` | 86 | 15.07 | 10.52 | 10.65 | 10.6 | 8.54 | ind3-agg-k14 15.07 timeout | ind3-agg-k14 15.07 timeout | - |
| 515 | 148028 | `1RB1LC_1LA1RD_1LA0LA_1LD0RE_0RF1RB_---0RC` | 86 | 9.45 | 7.58 | 9.63 | 8.2 | 11.93 | cas2-k32 11.93 timeout | cas2-k32 11.93 timeout | - |
| 516 | 148224 | `1RB1RD_1LC0LC_1RD1LB_1RF0RE_0RA1RE_---1RB` | 86 | 17.44 | 7.66 | 9.0 | 11.31 | 8.53 | ind3-sel-k12-o6 17.44 timeout | ind3-sel-k12-o6 17.44 timeout | - |
| 517 | 149024 | `1RB1RD_1LC0RD_1RE0LD_0RE0LF_0LB0RA_0LC---` | 86 | 9.43 | 7.68 | 9.69 | 8.33 | 12.13 | cas2-k32 12.13 timeout | cas2-k32 12.13 timeout | - |
| 518 | 149064 | `1RB0LD_0RC1RA_1RD1RF_1LA0LE_0RA0LC_0RA---` | 86 | 8.76 | 7.67 | 9.81 | 13.79 | 8.92 | hl2-9 13.79 memcap | hl2-9 13.79 memcap | - |
| 519 | 149506 | `1RB1LB_1LC0RE_0LE0LD_0LC---_1LA0RF_1RE1LC` | 86 | 8.9 | 7.73 | 9.76 | 14.06 | 8.83 | hl2-9 14.06 memcap | hl2-9 14.06 memcap | - |
| 520 | 149707 | `1RB1RF_1LC1LF_0RE1LD_0LB1LD_---1RC_1RA0RD` | 86 | 11.01 | 7.78 | 9.0 | 11.89 | 8.74 | hl2-7 11.89 memcap | hl2-7 11.89 memcap | - |
| 521 | 149962 | `1RB0LC_1LC0RE_1RA1LD_1LA1LC_1RF0RA_---0LA` | 86 | 8.75 | 7.65 | 8.96 | 13.02 | 9.71 | hl2-7 13.02 memcap | hl2-7 13.02 memcap | - |
| 522 | 150065 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RF0LE_1RA---` | 86 | 8.79 | 7.6 | 9.87 | 9.28 | 12.94 | cas2-k48 12.94 timeout | cas2-k48 12.94 timeout | - |
| 523 | 151599 | `1RB1RE_1RC0LD_1LB---_1RA1LD_1RA0RF_1RE0LC` | 86 | 8.77 | 7.68 | 8.92 | 12.85 | 9.72 | hl2-9 12.85 memcap | hl2-9 12.85 memcap | - |
| 524 | 151747 | `1RB1RC_1LC1LC_1RE0LD_1LB1RF_---1RA_0RD1RD` | 86 | 8.92 | 7.74 | 9.79 | 13.61 | 8.96 | hl2-8 13.61 memcap | hl2-8 13.61 memcap | - |
| 525 | 151878 | `1RB1RF_0LC0RF_1RD1LC_---0LE_0RC1LF_1RA0LE` | 86 | 14.04 | 9.91 | 10.05 | 9.85 | 8.47 | ind3-agg-k14 14.04 timeout | ind3-agg-k14 14.04 timeout | - |
| 526 | 152108 | `1RB1RA_1LC0RE_1LE0LD_0LB1LB_1RA0LF_1LD---` | 86 | 8.77 | 7.67 | 8.96 | 13.04 | 9.73 | hl2-7 13.04 memcap | hl2-7 13.04 memcap | - |
| 527 | 152404 | `1RB0LD_1LC0RE_---1LD_1LE1LA_1RA0LF_1LC1RE` | 86 | 9.38 | 7.59 | 11.27 | 7.94 | 8.39 | fs-auto 11.27 timeout | fs-auto 11.27 timeout | - |
| 528 | 152765 | `1RB1RA_0LC0RA_1RC1LD_0LB1LE_1LF0RC_---0LD` | 86 | 10.86 | 7.77 | 9.0 | 12.89 | 8.54 | hl2-7 12.89 memcap | hl2-7 12.89 memcap | - |
| 529 | 152797 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RC---` | 86 | 9.54 | 7.64 | 9.87 | 7.7 | 12.56 | cas2-k32 12.56 timeout | cas2-k32 12.56 timeout | - |
| 530 | 152969 | `1RB0RE_1LC1RD_1LA0LC_0RA1RF_1RD0LB_1RA---` | 86 | 19145.9 | 7.79 | 9.0 | 11.26 | 8.67 | ind3-sel-k6-o0 19145.9 timeout | ind3-sel-k6-o0 19145.9 timeout | - |
| 531 | 153488 | `1RB0LF_1LC0RC_1RA1LD_0RB0LE_1LC0LB_---1LA` | 86 | 8.9 | 7.73 | 9.77 | 13.73 | 8.82 | hl2-8 13.73 memcap | hl2-8 13.73 memcap | - |
| 532 | 154101 | `1RB1RF_1LC0LB_1RE1LD_1RE0LB_1RA0RE_---0RC` | 86 | 16.58 | 7.74 | 9.0 | 10.77 | 8.57 | ind3-agg-k12 16.58 timeout | ind3-agg-k12 16.58 timeout | - |
| 533 | 154458 | `1RB0LB_1RC1LE_1LD0RF_---1LB_0LA0LC_1LB1RA` | 86 | 9.41 | 7.7 | 11.35 | 8.17 | 9.55 | fs-auto 11.35 timeout | fs-auto 11.35 timeout | - |
| 534 | 154700 | `1RB1RE_0LC1RF_---1LD_1LE0LD_1LA1LB_1RF0RA` | 86 | 9.61 | 7.87 | 8.9 | 13.41 | 8.78 | hl2-7 13.41 memcap | hl2-7 13.41 memcap | - |
| 535 | 154944 | `1RB0RA_1LC1RA_0LD1LD_0LE0LC_1LA0LF_---1LC` | 86 | 17.92 | 12.79 | 12.75 | 11.9 | 8.56 | ind3-sel-k8-o7 17.92 timeout | ind3-sel-k8-o7 17.92 timeout | - |
| 536 | 155226 | `1RB0LD_1RC1RA_1LD0RB_1LE1LA_1RF0RC_---1RE` | 86 | 79981.28 | 12.69 | 12.9 | 11.9 | 8.56 | ind3-agg-k2 79981.28 timeout | ind3-agg-k2 79981.28 timeout | - |
| 537 | 155590 | `1RB0RB_1LC0LE_1RD1LB_1RA0RD_1LB0LF_0LB---` | 86 | 8.84 | 7.71 | 9.81 | 8.29 | 12.55 | cas2-k60 12.55 timeout | cas2-k60 12.55 timeout | - |
| 538 | 155803 | `1RB1RA_1RC0RF_1RD0RD_1LE---_0LC1LF_1RA0LE` | 86 | 9.39 | 7.79 | 11.38 | 7.94 | 8.14 | fs-auto 11.38 timeout | fs-auto 11.38 timeout | - |
| 539 | 155900 | `1RB0LC_1RC1RA_1LD0RE_1LA1LD_0RA0RF_0LD---` | 86 | 8.76 | 7.8 | 9.78 | 12.38 | 8.81 | hl2-7 12.38 memcap | hl2-7 12.38 memcap | - |
| 540 | 156554 | `1RB0RC_1LC1LA_1RD0LB_1RE1RC_1RA0RF_1RC---` | 86 | 9.45 | 7.73 | 11.45 | 8.52 | 8.76 | fs-auto 11.45 timeout | fs-auto 11.45 timeout | - |
| 541 | 156951 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1LB---` | 86 | 9.9 | 7.68 | 9.04 | 13.61 | 8.69 | hl2-8 13.61 memcap | hl2-8 13.61 memcap | - |
| 542 | 157319 | `1RB0RB_1LC1RA_0LE1LD_0RE1LF_---1LA_1LD0LC` | 86 | 17.63 | 12.36 | 12.75 | 10.99 | 8.59 | ind3-sel-k14-o13 17.63 timeout | ind3-sel-k14-o13 17.63 timeout | - |
| 543 | 157488 | `1RB1LD_1RC1RF_1LA1RD_1RE0LB_---0RA_0LA1RC` | 86 | 9.78 | 7.69 | 8.97 | 13.95 | 8.77 | hl2-9 13.95 memcap | hl2-9 13.95 memcap | - |
| 544 | 157503 | `1RB0RB_1LC1RA_0LF0LD_1LE1RB_1RA1LC_---1LA` | 86 | 8.92 | 7.75 | 9.76 | 13.68 | 8.87 | hl2-7 13.68 memcap | hl2-7 13.68 memcap | - |
| 545 | 157647 | `1RB0RD_1LC0RA_1LA0LB_1RE0LC_1LD1RF_0RB---` | 86 | 10.75 | 9.64 | 9.04 | 13.35 | 8.61 | hl2-7 13.35 memcap | hl2-7 13.35 memcap | - |
| 546 | 157718 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE1LC` | 86 | 9.39 | 7.76 | 11.47 | 8.19 | 8.61 | fs-auto 11.47 timeout | fs-auto 11.47 timeout | - |
| 547 | 158007 | `1RB1LE_1RC0RD_1LD0RE_0LA0LC_1LC1RF_---0RA` | 86 | 9.83 | 7.67 | 8.79 | 8.34 | 13.09 | cas2-k48 13.09 timeout | cas2-k48 13.09 timeout | - |
| 548 | 159080 | `1RB1RB_1LC0RE_---1LD_0RA1LB_1RA1LF_0LE1LE` | 86 | 8.87 | 7.77 | 8.96 | 13.66 | 9.66 | hl2-9 13.66 memcap | hl2-9 13.66 memcap | - |
| 549 | 159355 | `1RB1LA_0LC0RE_1LD1LB_1RE1LF_1RC0RA_0RC---` | 86 | 9.89 | 7.77 | 8.98 | 14.22 | 8.7 | hl2-9 14.22 memcap | hl2-9 14.22 memcap | - |
| 550 | 159639 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_0LB---` | 86 | 9.88 | 7.64 | 8.98 | 13.93 | 8.67 | hl2-8 13.93 memcap | hl2-8 13.93 memcap | - |
| 551 | 159749 | `1RB1LE_1RC0RB_1LD1RC_1LA1LE_1LF0LA_1LC---` | 86 | 9.46 | 7.57 | 9.71 | 8.6 | 12.09 | cas2-k32 12.09 timeout | cas2-k32 12.09 timeout | - |
| 552 | 160156 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LA---` | 86 | 113181.17 | 12.5 | 12.7 | 12.05 | 8.55 | ind3-sel-k2-o0 113181.17 timeout | ind3-sel-k2-o0 113181.17 timeout | - |
| 553 | 160345 | `1RB0LE_0RC1RA_1RD0RF_0LE1LD_1RA1LC_---0RE` | 86 | 8.76 | 7.81 | 9.76 | 12.44 | 8.94 | hl2-8 12.44 memcap | hl2-8 12.44 memcap | - |
| 554 | 161169 | `1RB1RD_0RC0RD_0LD1LE_1LC0RB_1LF---_1LA0LE` | 86 | 8.79 | 7.64 | 9.01 | 11.33 | 10.04 | hl2-7 11.33 memcap | hl2-7 11.33 memcap | - |
| 555 | 162010 | `1RB1RF_1RC0RF_0RD0LC_1LE1RA_1LC---_0LD0RE` | 86 | 8.86 | 7.7 | 9.89 | 7.71 | 12.52 | cas2-k48 12.52 timeout | cas2-k48 12.52 timeout | - |
| 556 | 162473 | `1RB0LC_1LA1RE_1LD1RE_1RE0LA_0RA1RF_0RB---` | 86 | 20.35 | 7.82 | 9.02 | 11.98 | 8.61 | ind3-sel-k9-o0 20.35 timeout | ind3-sel-k9-o0 20.35 timeout | - |
| 557 | 162730 | `1RB1LA_1RC0LD_1LB0RE_0LA0LC_0RD1RF_0RB---` | 86 | 9.84 | 7.82 | 9.03 | 13.51 | 8.67 | hl2-7 13.51 memcap | hl2-7 13.51 memcap | - |
| 558 | 163183 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RF1RC_1RA---` | 86 | 9.45 | 7.68 | 9.79 | 8.4 | 12.4 | cas2-k32 12.4 timeout | cas2-k32 12.4 timeout | - |
| 559 | 163594 | `1RB1LD_1RC0RB_1LA1RC_1LE0LA_1LF---_1LC---` | 86 | 9.48 | 7.7 | 9.88 | 8.37 | 12.03 | cas2-k32 12.03 timeout | cas2-k32 12.03 timeout | - |
| 560 | 163738 | `1RB0LD_0RC0RF_1LD0RB_1LE---_0LA0LB_0LE0RA` | 86 | 8.75 | 7.73 | 9.02 | 13.14 | 9.84 | hl2-7 13.14 memcap | hl2-7 13.14 memcap | - |
| 561 | 164326 | `1RB0RB_0LC0RA_1LE1LD_0LE---_1LF0LC_1RA1LB` | 86 | 14.3 | 10.01 | 10.17 | 9.2 | 8.61 | ind3-sel-k14-o13 14.3 timeout | ind3-sel-k14-o13 14.3 timeout | - |
| 562 | 164391 | `1RB1LD_1RC0LA_0RD1RB_1RE0RF_0LA1LE_---0RA` | 86 | 8.8 | 7.77 | 9.0 | 12.51 | 9.58 | hl2-8 12.51 memcap | hl2-8 12.51 memcap | - |
| 563 | 164766 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_1LD---` | 86 | 9.86 | 7.67 | 9.0 | 13.61 | 8.62 | hl2-7 13.61 memcap | hl2-7 13.61 memcap | - |
| 564 | 164904 | `1RB0LA_1RC---_0LD1RD_0RB0RE_0RF0LD_1LF0LA` | 86 | 9.19 | 7.63 | 10.48 | 7.99 | 8.43 | fs-auto 10.48 timeout | fs-auto 10.48 timeout | - |
| 565 | 165234 | `1RB0LF_1LC1RA_0RE0RD_---1LE_1LF1RC_1LC1LA` | 86 | 18.0 | 12.61 | 12.61 | 11.81 | 8.57 | ind3-sel-k14-o0 18.0 timeout | ind3-sel-k14-o0 18.0 timeout | - |
| 566 | 165799 | `1RB---_1RC0LE_1RD1RF_1LB0LB_0RD0LD_0RC0RA` | 86 | 9.84 | 7.71 | 9.0 | 13.5 | 8.76 | hl2-7 13.5 memcap | hl2-7 13.5 memcap | - |
| 567 | 166072 | `1RB0LD_0RC---_0LD0RF_1LE1LD_0LA0RD_0RB1RA` | 86 | 13.96 | 7.81 | 8.99 | 8.96 | 8.54 | ind3-sel-k12-o0 13.96 timeout | ind3-sel-k12-o0 13.96 timeout | - |
| 568 | 166286 | `1RB1LB_1RC0RD_0LA1RE_0RF1LC_1LA0RB_---1LC` | 86 | 9.61 | 7.68 | 8.87 | 13.7 | 8.9 | hl2-8 13.7 memcap | hl2-8 13.7 memcap | - |
| 569 | 166535 | `1RB0RD_0RC1RE_1RD0LA_1LE1LC_1RF0LD_---0RA` | 86 | 9.74 | 7.83 | 9.0 | 14.1 | 8.75 | hl2-7 14.1 memcap | hl2-7 14.1 memcap | - |
| 570 | 166700 | `1RB1LC_1LA0RE_0LD---_1RE0LF_1RF0RD_1LD0LB` | 86 | 11.18 | 9.28 | 8.98 | 13.36 | 8.53 | hl2-7 13.36 memcap | hl2-7 13.36 memcap | - |
| 571 | 166820 | `1RB1RA_1RC1LB_1LD0RA_1LB0LE_1LF1LD_---0LD` | 86 | 13.9 | 9.89 | 10.13 | 9.85 | 8.55 | ind3-sel-k12-o6 13.9 timeout | ind3-sel-k12-o6 13.9 timeout | - |
| 572 | 167030 | `1RB1RE_1RC0RF_1LD1RA_1LB1LD_1RC0RC_---0LD` | 86 | 9.39 | 7.67 | 11.34 | 7.89 | 8.39 | fs-auto 11.34 timeout | fs-auto 11.34 timeout | - |
| 573 | 167198 | `1RB1LC_1RC0LD_1LA0RB_1LB1LE_1RF0LA_---0RE` | 86 | 17.67 | 12.28 | 12.39 | 11.71 | 8.57 | ind3-sel-k6-o0 17.67 timeout | ind3-sel-k6-o0 17.67 timeout | - |
| 574 | 168016 | `1RB1RA_1RC1LB_0LD0RA_1RF1LE_---1LF_1LC0LF` | 86 | 9.71 | 7.59 | 11.45 | 7.7 | 9.39 | fs-auto 11.45 timeout | fs-auto 11.45 timeout | - |
| 575 | 168729 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_0LD---` | 86 | 9.88 | 7.59 | 8.95 | 13.78 | 8.69 | hl2-8 13.78 memcap | hl2-8 13.78 memcap | - |
| 576 | 168752 | `1RB---_0RC1RC_1RD0LE_1RE0RB_1LF0RA_1LC1LF` | 86 | 8.74 | 7.7 | 8.97 | 13.12 | 9.72 | hl2-7 13.12 memcap | hl2-7 13.12 memcap | - |
| 577 | 168919 | `1RB0LD_1LC1RE_1LA1RC_1RA0LC_0RF---_0LD1RB` | 86 | 8.77 | 7.63 | 8.95 | 13.1 | 9.59 | hl2-7 13.1 memcap | hl2-7 13.1 memcap | - |
| 578 | 169745 | `1RB0LA_1LC1RF_---1LD_1RE0LA_1RA0RB_1RE0RF` | 86 | 11.43 | 7.65 | 8.95 | 8.96 | 8.55 | ind3-sel-k12-o0 11.43 timeout | ind3-sel-k12-o0 11.43 timeout | - |
| 579 | 170561 | `1RB1LD_1LC0RC_0RF1RA_0LE1LA_1RC0LA_---0RB` | 86 | 8.9 | 7.63 | 8.96 | 13.71 | 9.62 | hl2-7 13.71 memcap | hl2-7 13.71 memcap | - |
| 580 | 170624 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0RA---` | 86 | 9.88 | 7.64 | 8.97 | 13.61 | 8.65 | hl2-9 13.61 memcap | hl2-9 13.61 memcap | - |
| 581 | 172044 | `1RB1RD_1RC1RB_1LD0RA_1RA0LE_1LF0LC_---1LE` | 86 | 16.34 | 7.77 | 9.02 | 11.62 | 8.57 | ind3-sel-k12-o11 16.34 timeout | ind3-sel-k12-o11 16.34 timeout | - |
| 582 | 172498 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_1RD---` | 86 | 9.87 | 7.56 | 8.98 | 13.58 | 8.69 | hl2-9 13.58 memcap | hl2-9 13.58 memcap | - |
| 583 | 172963 | `1RB1RD_1LC0LC_0RD0LB_1RF0LE_0RD---_0RA1RC` | 86 | 9.38 | 7.7 | 11.4 | 8.2 | 9.47 | fs-auto 11.4 timeout | fs-auto 11.4 timeout | - |
| 584 | 173393 | `1RB0RC_1LC0RB_1LD0LD_1RA1LE_---0LF_1LB1LF` | 86 | 8.74 | 7.62 | 8.83 | 11.53 | 9.59 | hl2-7 11.53 memcap | hl2-7 11.53 memcap | - |
| 585 | 173433 | `1RB0LE_1RC0LB_1RD0RC_1LA1RC_---1LF_1LB1LD` | 86 | 9.57 | 7.69 | 9.0 | 13.23 | 8.72 | hl2-7 13.23 memcap | hl2-7 13.23 memcap | - |
| 586 | 173562 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0LD---` | 86 | 9.86 | 7.62 | 8.72 | 13.61 | 8.66 | hl2-8 13.61 memcap | hl2-8 13.61 memcap | - |
| 587 | 173741 | `1RB1LD_0RC0LF_1LD1RE_0LA0RB_0RD1RB_0LD---` | 86 | 8.84 | 7.69 | 9.74 | 7.51 | 12.33 | cas2-k60 12.33 timeout | cas2-k60 12.33 timeout | - |
| 588 | 173888 | `1RB0RD_1RC1LE_1LD---_1RF0LE_1LD1LE_1RA0RF` | 86 | 15.38 | 10.43 | 10.53 | 10.05 | 8.52 | ind3-sel-k12-o6 15.38 timeout | ind3-sel-k12-o6 15.38 timeout | - |
| 589 | 174142 | `1RB0LC_1LC0RF_1LD1RC_1LA0RE_1LB1RD_---0RD` | 86 | 9.35 | 7.7 | 11.4 | 7.91 | 8.29 | fs-auto 11.4 timeout | fs-auto 11.4 timeout | - |
| 590 | 174393 | `1RB1LE_0RC---_1RD0LA_1RE0RB_0LA0LF_0LD1LF` | 86 | 10.52 | 7.74 | 9.0 | 14.04 | 8.71 | hl2-8 14.04 memcap | hl2-8 14.04 memcap | - |
| 591 | 174634 | `1RB1RC_1LC1LE_1RA1RD_0RF0RE_1LA0LB_---1RA` | 86 | 111665.5 | 12.39 | 12.69 | 12.05 | 8.6 | ind3-sel-k2-o0 111665.5 timeout | ind3-sel-k2-o0 111665.5 timeout | - |
| 592 | 175040 | `1RB1RD_1LC0RF_0LA0RA_1LE1RA_---1LB_0RA0LD` | 86 | 9.71 | 7.56 | 8.97 | 13.24 | 8.76 | hl2-9 13.24 memcap | hl2-9 13.24 memcap | - |
| 593 | 175438 | `1RB1RF_0RC1RD_1LC1LA_0LE1RE_1RA0RB_---0LC` | 86 | 9.23 | 7.62 | 10.72 | 7.96 | 8.39 | fs-auto 10.72 timeout | fs-auto 10.72 timeout | - |
| 594 | 175626 | `1RB1RE_1LC0RF_1LA0LD_1LE1LC_0RA0LC_1RA---` | 86 | 9.78 | 7.76 | 8.97 | 13.66 | 8.68 | hl2-8 13.66 memcap | hl2-8 13.66 memcap | - |
| 595 | 175628 | `1RB1RE_1LC1LB_1LE0LD_1LE1LC_0RF1RA_---1RA` | 86 | 850.1 | 12.12 | 12.61 | 12.11 | 8.54 | ind3-sel-k2-o0 850.1 timeout | ind3-sel-k2-o0 850.1 timeout | - |
| 596 | 176107 | `1RB1LF_1LC0RD_---1LA_0LA0RE_1LA1RA_1LB0LD` | 86 | 9.84 | 7.71 | 9.0 | 13.94 | 8.58 | hl2-9 13.94 memcap | hl2-9 13.94 memcap | - |
| 597 | 176216 | `1RB1LD_0LC1RC_1RA1RD_1LE0RB_---1LF_0LC0LA` | 86 | 8.88 | 7.64 | 9.74 | 13.91 | 8.86 | hl2-7 13.91 memcap | hl2-7 13.91 memcap | - |
| 598 | 178401 | `1RB1RD_1LC0RE_1LD1LC_1RA0LB_0RD0RF_0RD---` | 86 | 8.74 | 7.69 | 9.76 | 12.44 | 8.78 | hl2-8 12.44 memcap | hl2-8 12.44 memcap | - |
| 599 | 179721 | `1RB1LD_0RC1RC_1RD0RE_0LA0LF_0RF---_1RA1LA` | 86 | 8.81 | 7.64 | 9.75 | 14.06 | 8.96 | hl2-7 14.06 memcap | hl2-7 14.06 memcap | - |
| 600 | 179725 | `1RB0RF_1RC0LD_1RD0RA_1LB1LE_0LB0RE_0RD---` | 86 | 8.9 | 7.73 | 9.74 | 12.73 | 8.85 | hl2-7 12.73 memcap | hl2-7 12.73 memcap | - |
| 601 | 180047 | `1RB1LD_0RC1LE_1RD0LA_1RE0RF_1LF0LC_---1LB` | 86 | 8.84 | 7.67 | 8.93 | 13.41 | 9.63 | hl2-8 13.41 memcap | hl2-8 13.41 memcap | - |
| 602 | 180268 | `1RB1LF_1RC0RA_0RD1RA_1RE1LA_0LA---_1RF0LD` | 86 | 9.75 | 7.76 | 8.83 | 13.46 | 8.72 | hl2-8 13.46 memcap | hl2-8 13.46 memcap | - |
| 603 | 180313 | `1RB0RA_1RC0LC_0LD1RF_1RA1LE_1LD0LB_0RE---` | 86 | 9.36 | 7.7 | 8.74 | 8.78 | 12.59 | cas2-k32 12.59 timeout | cas2-k32 12.59 timeout | - |
| 604 | 180438 | `1RB0RE_0LC0RF_1LD1LC_1RA0LD_0RD1RE_---0LB` | 86 | 8.76 | 7.64 | 9.76 | 13.19 | 8.78 | hl2-7 13.19 memcap | hl2-7 13.19 memcap | - |
| 605 | 180739 | `1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD` | 86 | 9.36 | 7.79 | 11.22 | 7.98 | 8.5 | fs-auto 11.22 timeout | fs-auto 11.22 timeout | - |
| 606 | 181043 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA0RF_---0RC` | 86 | 11.33 | 7.83 | 9.14 | 10.93 | 8.69 | ind3-sel-k14-o0 11.33 timeout | ind3-sel-k14-o0 11.33 timeout | - |
| 607 | 181063 | `1RB1RB_0LC0LD_0LE1LD_1LB0RE_1RA0RF_1RD---` | 86 | 8.71 | 7.61 | 9.75 | 12.74 | 8.65 | hl2-7 12.74 memcap | hl2-7 12.74 memcap | - |
| 608 | 181655 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB0LE` | 86 | 8.72 | 7.73 | 9.75 | 12.58 | 8.78 | hl2-7 12.58 memcap | hl2-7 12.58 memcap | - |

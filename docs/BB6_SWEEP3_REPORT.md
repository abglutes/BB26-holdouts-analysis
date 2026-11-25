# BB(6) holdout sweep 3 report

Tools: **ind3** (uncapped bignum macro/inductive prover), **pw** (periodic-word transducer accelerator, new type), **ctl** (closed tape language prover, narrow class), **brd** (backward-reasoning prover, narrow class), plus fastsim / hl2 / cas2 for reference.
Jobs: 51813 over 608 machines; 81 configs. Phases: G1 (all configs, short), G2 (6 s re-run of each machine's top 4), L (long run, 300 s on each machine's best tool; 6/608 machines done).
Halts found: 0. Non-halting proofs: 0.

## Status counts

- timeout: 41997
- unknown_halt_reachable: 5472
- unknown_start_in_closure: 3648
- budget: 598
- leafcap: 94
- memcap: 4

## Reach by tool (log10 steps, over machines where the tool ran)

| tool | machines | median | max |
|---|---|---|---|
| ind3 | 608 | 9.57 | 6086.88 |
| pw | 608 | 7.68 | 12.79 |
| fastsim | 608 | 9.67 | 13.22 |
| hl2 | 608 | 11.28 | 14.16 |
| cas2 | 608 | 8.7 | 11.99 |

Best-tool wins (by reach): {'hl2': 319, 'fs': 70, 'ind3': 138, 'cas2': 81}
Machines reaching >= 1e38: 23; >= 1e19: 26; median best reach log10 = 11.88

## Configs run per machine

| config | jobs |
|---|---|
| brd-w2 | 608 |
| brd-w3 | 608 |
| brd-w4 | 608 |
| brd-w5 | 608 |
| brd-w6 | 608 |
| brd-w7 | 608 |
| cas2-k32 | 733 |
| cas2-k48 | 709 |
| cas2-k60 | 675 |
| ctl-10-2 | 608 |
| ctl-11-11 | 608 |
| ctl-11-6 | 608 |
| ctl-2-10 | 608 |
| ctl-3-3 | 608 |
| ctl-5-5 | 608 |
| ctl-6-11 | 608 |
| ctl-7-7 | 608 |
| ctl-9-9 | 608 |
| fs-auto | 977 |
| hl2-7 | 941 |
| hl2-8 | 914 |
| hl2-9 | 891 |
| ind3-agg-k10 | 622 |
| ind3-agg-k11 | 613 |
| ind3-agg-k12 | 709 |
| ind3-agg-k14 | 698 |
| ind3-agg-k2 | 631 |
| ind3-agg-k3 | 613 |
| ind3-agg-k4 | 612 |
| ind3-agg-k4-q8-r3000-s400 | 609 |
| ind3-agg-k5 | 608 |
| ind3-agg-k6 | 615 |
| ind3-agg-k6-q8-r3000-s400 | 616 |
| ind3-agg-k7 | 609 |
| ind3-agg-k8 | 616 |
| ind3-agg-k8-q8-r3000-s400 | 617 |
| ind3-agg-k9 | 610 |
| ind3-nochain-k6 | 608 |
| ind3-nochain-k8 | 608 |
| ind3-sel-k10-o0 | 624 |
| ind3-sel-k10-o5 | 623 |
| ind3-sel-k10-o9 | 615 |
| ind3-sel-k11-o0 | 613 |
| ind3-sel-k11-o10 | 609 |
| ind3-sel-k11-o5 | 616 |
| ind3-sel-k12-o0 | 694 |
| ind3-sel-k12-o11 | 696 |
| ind3-sel-k12-o6 | 700 |
| ind3-sel-k14-o0 | 694 |
| ind3-sel-k14-o13 | 691 |
| ind3-sel-k14-o7 | 680 |
| ind3-sel-k2-o0 | 631 |
| ind3-sel-k2-o1 | 630 |
| ind3-sel-k3-o0 | 614 |
| ind3-sel-k3-o1 | 613 |
| ind3-sel-k3-o2 | 611 |
| ind3-sel-k4-o0 | 629 |
| ind3-sel-k4-o2 | 611 |
| ind3-sel-k4-o3 | 610 |
| ind3-sel-k5-o0 | 608 |
| ind3-sel-k5-o2 | 608 |
| ind3-sel-k5-o4 | 608 |
| ind3-sel-k5-q2 | 608 |
| ind3-sel-k6-o0 | 622 |
| ind3-sel-k6-o3 | 612 |
| ind3-sel-k6-o5 | 617 |
| ind3-sel-k7-o0 | 608 |
| ind3-sel-k7-o3 | 608 |
| ind3-sel-k7-o6 | 608 |
| ind3-sel-k7-q2 | 608 |
| ind3-sel-k8-o0 | 616 |
| ind3-sel-k8-o4 | 615 |
| ind3-sel-k8-o7 | 617 |
| ind3-sel-k9-o0 | 612 |
| ind3-sel-k9-o4 | 609 |
| ind3-sel-k9-o8 | 611 |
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
| 7 | 2090 | `1RB1LE_0RC1RC_0RD0RB_1RE0RF_1LA0LE_---1RB` | 86 | 14.43 | 12.53 | 12.64 | 11.72 | 8.52 | ind3-sel-k6-o0 14.43 timeout |    | - |
| 8 | 2327 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_0LA---` | 86 | 9.33 | 7.59 | 9.69 | 8.29 | 9.06 | fs-auto 9.69 timeout |    | - |
| 9 | 2336 | `1RB0LD_0RC---_1LD0RF_0LE0RA_0RA1LF_0LA1LB` | 86 | 9.34 | 7.59 | 9.57 | 8.28 | 9.16 | fs-auto 9.57 timeout |    | - |
| 10 | 2968 | `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC` | 86 | 9.33 | 7.61 | 9.58 | 7.97 | 8.11 | fs-auto 9.58 timeout |    | - |
| 11 | 3006 | `1RB0LE_1RC0LB_1RD1RF_1RE0RB_1LA0RD_0RE---` | 86 | 11.04 | 8.06 | 8.97 | 11.94 | 8.54 | hl2-7 11.94 timeout |    | - |
| 12 | 3292 | `1RB1LF_1LC1RD_1RA1LA_0RA0RE_0RC---_1RF0LC` | 86 | 8.87 | 7.61 | 9.69 | 12.49 | 8.95 | hl2-8 12.49 timeout |    | - |
| 13 | 3389 | `1RB0LB_1RC0LA_1RD---_0RE1LD_1LF0RF_1LA1RB` | 86 | 8.72 | 7.56 | 8.96 | 11.54 | 9.81 | hl2-7 11.54 timeout |    | - |
| 14 | 3919 | `1RB0LA_0RC---_1RD0LE_0LC0RE_1RF0RB_1LA1RD` | 86 | 9.3 | 7.58 | 9.51 | 8.29 | 8.48 | fs-auto 9.51 timeout |    | - |
| 15 | 4176 | `1RB0RC_1LC1RE_0LE0LD_1LC0LB_0RA0RF_1RA---` | 86 | 8.9 | 7.69 | 9.63 | 8.3 | 10.23 | cas2-k48 10.23 timeout |    | - |
| 16 | 4320 | `1RB0RE_0RC0RF_1LD1RA_1RE0LD_0LB1RC_1LE---` | 86 | 9.56 | 7.67 | 8.91 | 8.29 | 11.15 | cas2-k48 11.15 timeout |    | - |
| 17 | 4608 | `1RB0LE_1RC1RF_1RD0RA_1LE0RC_1LC0LD_0RD---` | 86 | 10.83 | 8.89 | 9.01 | 11.87 | 8.49 | hl2-8 11.87 timeout |    | - |
| 18 | 4905 | `1RB1RE_1LC1RE_---1LD_1LE0LB_0RF0LD_1RD1RA` | 86 | 9.46 | 7.78 | 9.02 | 12.37 | 8.65 | hl2-9 12.37 timeout |    | - |
| 19 | 5088 | `1RB1LE_1LC0LF_1LA1RD_1LB0RD_0LC0LA_---1RA` | 86 | 8.8 | 7.58 | 9.73 | 8.3 | 10.91 | cas2-k48 10.91 timeout |    | - |
| 20 | 5380 | `1RB1LD_1LC---_1RE0LD_1LC1LD_1RF0RE_1RA0RC` | 86 | 11.99 | 10.13 | 10.4 | 9.81 | 8.46 | ind3-sel-k12-o0 11.99 timeout |    | - |
| 21 | 5788 | `1RB0LD_1RC0RF_1LA1RF_0LA0RE_1LD---_0RA0RD` | 86 | 9.97 | 7.64 | 9.12 | 12.53 | 8.62 | hl2-9 12.53 timeout |    | - |
| 22 | 6741 | `1RB1LD_1RC0LE_1LA1RE_0LF1LA_1RB0RB_---0LB` | 86 | 14.17 | 7.78 | 9.0 | 11.58 | 8.67 | ind3-sel-k12-o6 14.17 timeout |    | - |
| 23 | 7085 | `1RB1RA_1LC0RF_1LD1LC_1LE0LB_0LF---_1RA1RB` | 86 | 9.35 | 7.79 | 9.72 | 7.86 | 7.94 | fs-auto 9.72 timeout |    | - |
| 24 | 7846 | `1RB0LA_1RC---_0LD1RD_0RA0RE_0RF1RC_1LF0LA` | 86 | 9.1 | 7.51 | 9.62 | 8.12 | 8.48 | fs-auto 9.62 timeout |    | - |
| 25 | 8002 | `1RB1RE_0RC---_1RD0RD_1LE0LF_1RA0LD_1LC1RB` | 86 | 9.76 | 7.64 | 8.89 | 12.49 | 8.65 | hl2-7 12.49 timeout |    | - |
| 26 | 8084 | `1RB1LC_1LC1RD_1LA0LB_0RB1RE_1RF0RA_---0RC` | 86 | 11.48 | 9.72 | 9.87 | 9.84 | 8.54 | ind3-sel-k14-o13 11.48 timeout |    | - |
| 27 | 8646 | `1RB0RD_0LC1LD_1RA1LA_1RE1LB_---0RF_1RA1RF` | 86 | 9.79 | 7.56 | 8.7 | 7.96 | 8.23 | ind3-agg-k14 9.79 timeout |    | - |
| 28 | 8754 | `1RB0RE_1RC0RA_0LD0LB_0LA1LE_1LC1LF_0LA---` | 86 | 9.03 | 7.8 | 9.78 | 11.56 | 8.69 | hl2-7 11.56 timeout |    | - |
| 29 | 8805 | `1RB1RE_1LC1RC_0RF1LD_1LE0LB_1LB0RA_---1RA` | 86 | 8.69 | 7.57 | 9.7 | 10.39 | 9.45 | hl2-7 10.39 timeout |    | - |
| 30 | 9074 | `1RB1RA_1LC1LE_1RA1LD_0LB0LC_1LF0RE_1LB---` | 86 | 9.28 | 7.57 | 9.8 | 8.26 | 11.21 | cas2-k48 11.21 timeout |    | - |
| 31 | 9123 | `1RB1LF_1LC1RB_1LF1LD_1LE0RD_1LB---_1LA0LA` | 86 | 8.8 | 7.56 | 9.76 | 12.76 | 8.86 | hl2-9 12.76 timeout |    | - |
| 32 | 9129 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0RC---` | 86 | 9.78 | 7.57 | 8.98 | 12.26 | 8.58 | hl2-7 12.26 timeout |    | - |
| 33 | 9146 | `1RB0LF_1LC0RB_0LD1LA_0RA1LE_0LA0RA_1LA---` | 86 | 8.81 | 7.73 | 9.71 | 11.91 | 8.97 | hl2-9 11.91 timeout |    | - |
| 34 | 9169 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_0LC---` | 86 | 8.8 | 7.6 | 9.7 | 8.29 | 9.6 | fs-auto 9.7 timeout |    | - |
| 35 | 9516 | `1RB0LE_1LC1RA_1RA1LD_0LC0LA_0RE1RF_0RC---` | 86 | 9.7 | 7.7 | 9.73 | 10.54 | 8.63 | hl2-7 10.54 timeout |    | - |
| 36 | 9785 | `1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA` | 86 | 5264.94 | 12.49 | 12.5 | 11.79 | 8.54 | ind3-sel-k2-o0 5264.94 timeout |    | - |
| 37 | 10442 | `1RB0RF_1LC0RA_1LD1LB_0LE---_1LA0LA_1RE1LD` | 86 | 9.59 | 7.65 | 8.97 | 12.36 | 8.72 | hl2-7 12.36 timeout |    | - |
| 38 | 10642 | `1RB1RD_1LC0LE_1LD0LB_0RB0RA_1RD1LF_0LC---` | 86 | 8.85 | 7.6 | 9.74 | 11.98 | 8.83 | hl2-7 11.98 timeout |    | - |
| 39 | 10681 | `1RB0LA_0RC1RD_0LD1RE_1LA0RF_0RD0LD_1RD---` | 86 | 8.81 | 7.74 | 9.74 | 12.19 | 8.97 | hl2-9 12.19 timeout |    | - |
| 40 | 10690 | `1RB0LE_1RC1RA_1RD0RF_1RE0RA_1LA1LD_1RA---` | 86 | 9.41 | 7.62 | 9.72 | 8.41 | 9.33 | fs-auto 9.72 timeout |    | - |
| 41 | 10753 | `1RB---_1LC0RF_1RF0LD_0LE1LC_0RC0LC_1RB0RA` | 86 | 9.54 | 7.64 | 9.76 | 8.81 | 8.71 | fs-auto 9.76 timeout |    | - |
| 42 | 11019 | `1RB0RD_1RC0LF_1LA0LB_---1RE_1LB1RA_0LC0RA` | 86 | 8.75 | 7.7 | 8.96 | 11.88 | 9.66 | hl2-8 11.88 timeout |    | - |
| 43 | 11545 | `1RB1LD_1LC0RD_0LA0RB_0LE1LF_1RF0LC_0RB---` | 86 | 9.49 | 7.63 | 9.64 | 8.3 | 9.38 | fs-auto 9.64 timeout |    | - |
| 44 | 11596 | `1RB0LF_1RC0RB_0RD1LE_0LE0RA_1LC1LA_0LD---` | 86 | 8.74 | 7.62 | 9.72 | 9.73 | 9.65 | hl2-7 9.73 timeout |    | - |
| 45 | 12189 | `1RB1RF_1LC0LA_---0LD_1LE1RB_0RA0LB_1RE0RE` | 86 | 8.8 | 7.68 | 9.72 | 12.57 | 8.92 | hl2-9 12.57 timeout |    | - |
| 46 | 12600 | `1RB0LF_1RC1RB_1LD0RA_1LA0LE_0LC1LC_1LE---` | 86 | 8.74 | 7.7 | 8.97 | 11.17 | 9.72 | hl2-8 11.17 timeout |    | - |
| 47 | 12692 | `1RB1LD_1RC1RE_1LA0RA_1RC0LB_0LA1RF_---1RB` | 86 | 10.54 | 7.61 | 8.83 | 12.28 | 8.7 | hl2-7 12.28 timeout |    | - |
| 48 | 12891 | `1RB0LD_0RC1RB_0RD0RA_1LE0RD_1LF---_0LA1LA` | 86 | 9.71 | 7.74 | 8.99 | 10.61 | 8.65 | hl2-7 10.61 timeout |    | - |
| 49 | 12989 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1RA---` | 86 | 9.83 | 7.59 | 8.93 | 12.27 | 8.62 | hl2-9 12.27 timeout |    | - |
| 50 | 13552 | `1RB0LB_1RC1LC_1LD1RE_---0LA_1RE0RF_1RA0LF` | 86 | 8.71 | 7.62 | 9.04 | 11.09 | 9.91 | hl2-7 11.09 timeout |    | - |
| 51 | 13743 | `1RB0LC_0LC1RF_1LE1RD_0RC1RC_0LA1LA_---1RA` | 86 | 8.84 | 7.73 | 8.96 | 11.99 | 9.63 | hl2-9 11.99 timeout |    | - |
| 52 | 13768 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_1RC---` | 86 | 9.82 | 7.56 | 8.94 | 12.55 | 8.57 | hl2-7 12.55 timeout |    | - |
| 53 | 14216 | `1RB1LE_1RC0RB_1RD1LF_1LA0LC_1LD0LA_---0RE` | 86 | 9.53 | 7.55 | 8.8 | 8.23 | 10.77 | cas2-k32 10.77 timeout |    | - |
| 54 | 14847 | `1RB0LC_1RC0RA_1LA0LD_1LE0RB_1RD1LF_0LA---` | 86 | 10.97 | 8.51 | 8.95 | 11.84 | 8.54 | hl2-7 11.84 timeout |    | - |
| 55 | 15053 | `1RB1LC_0RC0RB_1LD0LA_1LE---_1LF1RA_1LA1LC` | 86 | 8.91 | 7.62 | 9.89 | 12.93 | 11.01 | hl2-7 12.93 timeout |    | - |
| 56 | 15252 | `1RB0LF_1LC0LD_1RD1LB_---1RE_0RA1RE_1LA0LE` | 86 | 15.23 | 7.78 | 9.15 | 11.79 | 8.65 | ind3-sel-k14-o0 15.23 timeout |    | - |
| 57 | 15414 | `1RB---_0RC0LD_1LB1RC_0LE0LF_1RD1LE_1RF1RA` | 86 | 11.2 | 9.34 | 9.56 | 9.6 | 8.45 | ind3-sel-k12-o11 11.2 timeout |    | - |
| 58 | 16113 | `1RB0LC_1RC1RF_1LD0RA_1LE0LD_1RC0LA_0LA---` | 86 | 14.66 | 7.75 | 8.95 | 11.21 | 8.43 | ind3-sel-k6-o0 14.66 timeout |    | - |
| 59 | 16554 | `1RB0RD_1RC0RA_0LA0LE_1LC1RF_1LA1LC_0RB---` | 86 | 8.92 | 7.58 | 9.73 | 11.82 | 8.75 | hl2-8 11.82 timeout |    | - |
| 60 | 16609 | `1RB1RC_1LC1LE_1RD0RA_1LB0RA_0LD1LF_1LD---` | 86 | 9.57 | 7.7 | 8.87 | 12.22 | 8.68 | hl2-9 12.22 timeout |    | - |
| 61 | 16925 | `1RB0RC_1RC---_1LD1RE_1LE0LD_1RA0LF_0RC0RB` | 86 | 9.49 | 7.61 | 8.93 | 11.35 | 8.82 | hl2-7 11.35 timeout |    | - |
| 62 | 17454 | `1RB---_0RC0RE_1RD1RF_1LE0LB_1RC0LD_1RC1RA` | 86 | 9.69 | 7.81 | 8.96 | 12.78 | 8.73 | hl2-7 12.78 timeout |    | - |
| 63 | 17826 | `1RB0LD_1RC0RB_1LA0RD_1LA0RE_1RF---_0LC0LF` | 86 | 8.74 | 7.57 | 9.67 | 8.66 | 10.18 | cas2-k48 10.18 timeout |    | - |
| 64 | 18046 | `1RB0RE_0RC1RE_1RD1LE_0LE---_1RA1LF_1RF0LC` | 86 | 9.7 | 7.75 | 8.89 | 12.03 | 8.63 | hl2-7 12.03 timeout |    | - |
| 65 | 18251 | `1RB0LD_1RC0RF_0LD0LE_1RF1LC_0LB1LE_0RA---` | 86 | 10.03 | 7.7 | 8.93 | 12.49 | 8.58 | hl2-8 12.49 timeout |    | - |
| 66 | 18358 | `1RB0LD_1RC0RB_1RD1RF_1LE0LD_1RB1LA_---0RE` | 86 | 11.59 | 7.71 | 8.96 | 8.91 | 8.54 | ind3-sel-k12-o11 11.59 timeout |    | - |
| 67 | 18397 | `1RB1RD_1RC1LD_0LA1RA_1LE0RC_---1LF_0LA0LB` | 86 | 8.76 | 7.59 | 9.73 | 12.21 | 8.84 | hl2-8 12.21 timeout |    | - |
| 68 | 18495 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0RD---` | 86 | 9.8 | 7.53 | 8.99 | 12.39 | 8.55 | hl2-8 12.39 timeout |    | - |
| 69 | 19219 | `1RB1LD_1RC1RE_1LA0RA_1RC0LB_0LA1RF_---1RD` | 86 | 9.77 | 7.59 | 8.86 | 12.41 | 8.72 | hl2-7 12.41 timeout |    | - |
| 70 | 19442 | `1RB---_0RC0LA_1LD0RB_1LE0RF_1LF1LC_1LB0LD` | 86 | 13.94 | 7.64 | 9.01 | 12.13 | 8.69 | ind3-sel-k12-o11 13.94 timeout |    | - |
| 71 | 19849 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0LC---` | 86 | 9.85 | 7.62 | 8.98 | 12.54 | 8.62 | hl2-8 12.54 timeout |    | - |
| 72 | 20053 | `1RB0LC_1LC0RD_1LF1LA_1LB1RE_1RB1LE_---0LE` | 86 | 8.89 | 7.64 | 8.98 | 12.46 | 9.6 | hl2-7 12.46 timeout |    | - |
| 73 | 20489 | `1RB1RE_1LC1RD_1LA1LC_0RA0RB_1RF0LE_1RA---` | 86 | 8.78 | 7.59 | 9.0 | 9.28 | 11.07 | cas2-k60 11.07 timeout |    | - |
| 74 | 21160 | `1RB0RD_1LC0LE_0RA0LB_1RC1RF_1LB1RD_0RC---` | 86 | 8.89 | 7.76 | 9.77 | 11.75 | 8.81 | hl2-8 11.75 timeout |    | - |
| 75 | 21328 | `1RB---_1LC0RB_0LD0LC_1RE1RB_1RD1LF_1LA0LE` | 86 | 6041.0 | 12.36 | 12.7 | 11.92 | 8.52 | ind3-sel-k2-o0 6041.0 timeout |    | - |
| 76 | 21414 | `1RB0LD_1RC1RB_1RD0RA_0LE1LF_---1LA_1LA0LC` | 86 | 9.46 | 7.66 | 9.75 | 10.14 | 8.76 | hl2-7 10.14 timeout |    | - |
| 77 | 21494 | `1RB---_0RC0RF_0RD0RA_1RE0LB_1LF0LE_1RC0LE` | 86 | 12.14 | 9.35 | 9.72 | 10.51 | 8.47 | ind3-sel-k12-o11 12.14 timeout |    | - |
| 78 | 21561 | `1RB---_0LC0LB_1RF0LD_1RE0RB_1LB0RC_0RD1RA` | 86 | 9.79 | 7.54 | 9.0 | 12.53 | 8.49 | hl2-7 12.53 timeout |    | - |
| 79 | 21606 | `1RB0LA_0RC1RF_0LD1RE_1LA0RB_0RD---_1RA1RD` | 86 | 9.25 | 7.61 | 9.71 | 7.26 | 10.68 | cas2-k48 10.68 timeout |    | - |
| 80 | 21851 | `1RB0RC_1RC1RA_1LD0RA_0LE1RA_---1LF_1RB0LF` | 86 | 8.75 | 7.63 | 8.91 | 12.46 | 9.63 | hl2-9 12.46 timeout |    | - |
| 81 | 21883 | `1RB1LF_1RC1RF_0LD1RE_---1LC_0RB1RE_1LA0LE` | 86 | 11.01 | 7.7 | 8.77 | 10.19 | 8.69 | ind3-sel-k14-o13 11.01 timeout |    | - |
| 82 | 22247 | `1RB---_1LC0RF_0RA0LD_1LE1LA_1RF0LF_0LC0RA` | 86 | 9.35 | 7.64 | 8.8 | 8.28 | 9.2 | ind3-sel-k14-o7 9.35 timeout |    | - |
| 83 | 22262 | `1RB1RF_1RC0RA_1LD1RB_1LE0LD_0RA0LB_0RB---` | 86 | 9.37 | 7.62 | 9.78 | 8.27 | 10.05 | cas2-k32 10.05 timeout |    | - |
| 84 | 22465 | `1RB1LE_1LC1RC_1LA1RD_1LD0RB_0LC0LF_0LB---` | 86 | 8.79 | 7.64 | 8.91 | 12.58 | 9.63 | hl2-9 12.58 timeout |    | - |
| 85 | 23154 | `1RB0LE_1RC0LD_1RD1RA_1RE0RB_0LA0RF_1LE---` | 86 | 11.43 | 7.6 | 8.98 | 11.73 | 8.64 | hl2-8 11.73 timeout |    | - |
| 86 | 23160 | `1RB1RA_1RC0RE_0RD1LE_0LE---_1LF0LC_0RA1LC` | 86 | 9.66 | 7.6 | 8.9 | 11.46 | 8.63 | hl2-8 11.46 timeout |    | - |
| 87 | 23376 | `1RB1LE_0LC1RE_---1LD_0RD1LA_0RF1RF_1RA0LB` | 86 | 8.75 | 7.62 | 8.97 | 12.36 | 9.53 | hl2-9 12.36 timeout |    | - |
| 88 | 23933 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_0RD1RB_0RC---` | 86 | 8.73 | 7.59 | 9.7 | 7.18 | 10.63 | cas2-k60 10.63 timeout |    | - |
| 89 | 24009 | `1RB1RA_0RC1RC_1LD0LF_0LE1LE_1RA0LB_---0LC` | 86 | 9.66 | 7.65 | 8.97 | 12.51 | 8.71 | hl2-9 12.51 timeout |    | - |
| 90 | 24506 | `1RB---_0RC0LA_1LD0RB_1LE1LD_1LF0LC_1LB1RE` | 86 | 9.35 | 7.65 | 9.64 | 8.12 | 8.48 | fs-auto 9.64 timeout |    | - |
| 91 | 24566 | `1RB0LB_1LC1RE_1LA1LD_0RB1LF_1LA0RC_---1LC` | 86 | 10.15 | 7.59 | 9.01 | 12.54 | 8.68 | hl2-8 12.54 timeout |    | - |
| 92 | 25221 | `1RB0RB_1RC0LE_1LD1LA_---0LC_1RF1LE_1RA0RA` | 86 | 9.7 | 7.69 | 8.97 | 10.26 | 8.68 | hl2-7 10.26 timeout |    | - |
| 93 | 25239 | `1RB1LE_1LB1LC_1RD0LE_---0RB_1RF1LA_0RA0RD` | 86 | 8.91 | 7.64 | 9.76 | 12.14 | 8.81 | hl2-9 12.14 timeout |    | - |
| 94 | 25358 | `1RB0LC_1LC0RB_0LE0LD_1LC---_0RA1LF_1LA1LF` | 86 | 8.84 | 7.62 | 9.75 | 11.86 | 8.75 | hl2-7 11.86 timeout |    | - |
| 95 | 25604 | `1RB0RD_1LC1RE_0LD1LC_1RA0LA_1RF0RC_---1RA` | 86 | 9.35 | 7.55 | 9.81 | 8.59 | 10.45 | cas2-k48 10.45 timeout |    | - |
| 96 | 25624 | `1RB0LA_0RC---_0RD0RF_1LD0LE_0LA1LE_1RA0RE` | 86 | 8.77 | 7.75 | 9.75 | 10.42 | 9.56 | hl2-7 10.42 timeout |    | - |
| 97 | 25702 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0LC---` | 86 | 9.87 | 7.55 | 8.97 | 12.44 | 8.64 | hl2-8 12.44 timeout |    | - |
| 98 | 25733 | `1RB1RA_1LC0RA_1LD0LC_0LE0LB_1LF1RF_1LA---` | 86 | 12.08 | 10.21 | 10.38 | 9.97 | 8.42 | ind3-sel-k12-o6 12.08 timeout |    | - |
| 99 | 25821 | `1RB0RB_1RC1RA_0LD1LC_0RA1LE_1LF0LC_---1LA` | 86 | 14.17 | 7.46 | 8.95 | 10.99 | 8.49 | ind3-sel-k12-o6 14.17 timeout |    | - |
| 100 | 25839 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_1LD---` | 86 | 9.87 | 7.57 | 8.97 | 12.37 | 8.6 | hl2-8 12.37 timeout |    | - |
| 101 | 25899 | `1RB1RF_1LC1LF_---1LD_1LE0RA_1RE1LB_1RD0LD` | 86 | 8.86 | 7.7 | 9.74 | 12.28 | 8.84 | hl2-7 12.28 timeout |    | - |
| 102 | 26127 | `1RB0RA_1LC0RC_1LF0RD_1RA1LE_0LC---_1LD0LA` | 86 | 9.63 | 7.71 | 8.99 | 12.15 | 8.72 | hl2-7 12.15 timeout |    | - |
| 103 | 26350 | `1RB---_1RC1LE_0RD0RF_0RE0LA_1LF0LB_1LA1LD` | 86 | 14.83 | 7.7 | 8.74 | 10.97 | 8.67 | ind3-sel-k14-o13 14.83 timeout |    | - |
| 104 | 26463 | `1RB0LD_1LC0RD_1LA0LC_1RE0LB_1RB1RF_0LD---` | 86 | 14.76 | 7.69 | 9.0 | 11.32 | 8.48 | ind3-sel-k6-o3 14.76 timeout |    | - |
| 105 | 26817 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0RB---` | 86 | 9.86 | 7.55 | 8.92 | 12.37 | 8.64 | hl2-9 12.37 timeout |    | - |
| 106 | 26895 | `1RB1LD_1LC0RE_1LA0LD_0LB0LE_0RB0LF_1RE---` | 86 | 10.56 | 7.65 | 9.08 | 12.2 | 8.6 | hl2-9 12.2 timeout |    | - |
| 107 | 27281 | `1RB1RF_1LC0RD_1RE0LD_0RE0LF_0LB0RA_0LC---` | 86 | 9.34 | 7.62 | 8.66 | 8.28 | 9.56 | cas2-k48 9.56 timeout |    | - |
| 108 | 27795 | `1RB1RF_1LC0RE_1LE1LD_1RE0LC_1RA1RA_1RD---` | 86 | 8.76 | 7.59 | 9.72 | 8.22 | 9.96 | cas2-k48 9.96 timeout |    | - |
| 109 | 28031 | `1RB1RA_1LC0LF_1RA1LD_1LB1LE_1LC0LC_---0RA` | 86 | 9.34 | 7.65 | 9.63 | 7.99 | 8.39 | fs-auto 9.63 timeout |    | - |
| 110 | 28035 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_1RB0RD_0RB---` | 86 | 8.79 | 7.59 | 9.66 | 7.19 | 10.72 | cas2-k60 10.72 timeout |    | - |
| 111 | 28668 | `1RB0RA_1RC0RF_0RD1LE_0LE---_1LF1LE_1RA0LC` | 86 | 9.9 | 7.67 | 8.9 | 11.06 | 8.65 | hl2-7 11.06 timeout |    | - |
| 112 | 28830 | `1RB1LD_1RC0RA_1LA1RE_0LA0LB_0RB1RF_---1RD` | 86 | 14.04 | 11.66 | 11.99 | 11.16 | 8.48 | ind3-agg-k14 14.04 timeout |    | - |
| 113 | 29537 | `1RB0RA_0RC0LE_0LD1RA_1LB0RF_0LD1LC_1RD---` | 86 | 9.6 | 7.63 | 8.96 | 12.16 | 8.73 | hl2-9 12.16 timeout |    | - |
| 114 | 29687 | `1RB---_0RC0LF_1LD0RE_1RC0LB_1RD1RA_1LB0LC` | 86 | 10.15 | 7.74 | 8.97 | 9.26 | 8.51 | ind3-sel-k12-o6 10.15 timeout |    | - |
| 115 | 29824 | `1RB0RF_1RC0RA_1LD1RB_1LE0LD_1LB0LB_0RB---` | 86 | 9.51 | 7.65 | 8.74 | 8.29 | 10.21 | cas2-k32 10.21 timeout |    | - |
| 116 | 29825 | `1RB0RA_1LC0RA_0LD0LC_1RD1RE_1LF0LE_---0LB` | 86 | 9.95 | 7.79 | 8.82 | 12.07 | 8.58 | hl2-9 12.07 timeout |    | - |
| 117 | 30773 | `1RB---_1LC0RF_1LD0LC_0RE0LF_0RD1LA_1RB0LE` | 86 | 8.71 | 7.5 | 8.87 | 11.86 | 9.77 | hl2-7 11.86 timeout |    | - |
| 118 | 30875 | `1RB0LE_1LC0RD_0RA1LD_0LC1RA_1LF1LA_---1LA` | 86 | 16.59 | 7.71 | 8.93 | 11.73 | 8.51 | ind3-sel-k9-o8 16.59 timeout |    | - |
| 119 | 31128 | `1RB0LC_0LA1RD_1LA0RE_1RE0RF_1LF---_1LB1RF` | 86 | 9.34 | 7.6 | 9.54 | 8.12 | 8.27 | fs-auto 9.54 timeout |    | - |
| 120 | 31371 | `1RB1LA_0LC0RC_1LE1RD_1RE1RC_1LF0LA_---1LE` | 86 | 14.98 | 11.77 | 12.05 | 11.33 | 8.46 | ind3-agg-k10 14.98 timeout |    | - |
| 121 | 31480 | `1RB0RE_1LC0LB_1RD0LB_1RF0LA_1RC---_0RA0LD` | 86 | 8.69 | 7.62 | 9.72 | 11.86 | 8.85 | hl2-8 11.86 timeout |    | - |
| 122 | 32070 | `1RB1LF_0LC0RE_1LA1RD_0LB1LB_1RC1RD_0LD---` | 86 | 8.72 | 7.7 | 8.93 | 11.66 | 9.56 | hl2-7 11.66 timeout |    | - |
| 123 | 32161 | `1RB0LB_0RC0LE_1RD0RF_1LB1RB_0LA0RE_1RE---` | 86 | 8.74 | 7.58 | 9.76 | 7.38 | 10.6 | cas2-k48 10.6 timeout |    | - |
| 124 | 32304 | `1RB0RC_0LC0LE_1RA0RD_1LB1RF_1LC1LB_0RA---` | 86 | 9.38 | 7.57 | 8.93 | 11.81 | 8.67 | hl2-7 11.81 timeout |    | - |
| 125 | 32641 | `1RB0RC_1LA0LD_1RB0RD_1LE0RF_0LB0RB_1RC---` | 86 | 8.68 | 7.66 | 9.68 | 8.73 | 9.61 | fs-auto 9.68 timeout |    | - |
| 126 | 32883 | `1RB0RA_1LC0RE_0LD0LB_1LA1LF_1RA0LF_1LC---` | 85 | 14.08 | 11.47 | 11.66 | 11.13 | 8.56 | ind3-agg-k12 14.08 timeout |    | - |
| 127 | 33448 | `1RB0LB_1RC0LD_0LA1RD_1LC1LE_1LF0RE_1LD---` | 85 | 8.82 | 7.61 | 8.91 | 9.72 | 9.81 | cas2-k32 9.81 timeout |    | - |
| 128 | 33818 | `1RB1RF_1RC0RF_0RD0LC_1LE1RA_1LC---_1RB0RE` | 85 | 8.75 | 7.66 | 9.82 | 7.71 | 11.16 | cas2-k48 11.16 timeout |    | - |
| 129 | 34042 | `1RB1LF_1LC0RD_---1LD_1RB1RE_1LA0LB_0LA0LE` | 85 | 12.73 | 8.73 | 8.98 | 12.78 | 8.56 | hl2-8 12.78 timeout |    | - |
| 130 | 34090 | `1RB1LF_1LC1RB_1LE1LD_1LB0RD_1LF---_1LA0LA` | 85 | 8.81 | 7.64 | 9.71 | 12.53 | 8.88 | hl2-9 12.53 timeout |    | - |
| 131 | 34517 | `1RB0LA_1LC0RD_0LD1LA_1LF0RE_1LB1RE_1RD---` | 85 | 8.75 | 7.67 | 9.75 | 11.94 | 8.86 | hl2-8 11.94 timeout |    | - |
| 132 | 34590 | `1RB1RC_1LC0RC_0RA0LD_0LE---_0LF1LD_1LC1LE` | 85 | 18.66 | 11.21 | 11.16 | 10.69 | 8.55 | ind3-sel-k2-o0 18.66 timeout |    | - |
| 133 | 35069 | `1RB0LC_1LC0RE_1LD1LB_1LA1LD_1RF0RA_---1RE` | 85 | 13.16 | 7.81 | 8.98 | 11.36 | 8.55 | ind3-agg-k12 13.16 timeout |    | - |
| 134 | 35160 | `1RB0LE_0RC---_1RD0LA_1RE0RA_0LF1LD_1LC1RF` | 85 | 8.79 | 7.69 | 8.98 | 11.95 | 9.7 | hl2-7 11.95 timeout |    | - |
| 135 | 35167 | `1RB1RD_0LC1RA_1LA1LC_1RA1LE_1RF0LD_---0RE` | 85 | 11.55 | 9.81 | 9.96 | 9.87 | 8.5 | ind3-sel-k4-o0 11.55 timeout |    | - |
| 136 | 35366 | `1RB1LF_0RC1RD_1LA1LD_1LE0RA_---1LC_0LA1LA` | 85 | 8.83 | 7.64 | 8.96 | 11.98 | 9.6 | hl2-9 11.98 timeout |    | - |
| 137 | 35717 | `1RB0LA_0RC0LE_0RD1RC_1LD1RE_1LA1RF_---0RB` | 85 | 8.71 | 7.5 | 8.93 | 11.45 | 9.74 | hl2-7 11.45 timeout |    | - |
| 138 | 36364 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE1RF` | 85 | 8.76 | 7.66 | 9.73 | 11.7 | 8.79 | hl2-8 11.7 timeout |    | - |
| 139 | 36498 | `1RB1RA_1LC0RC_---0LD_0LE0RF_1RE0RA_0LF1LB` | 85 | 8.74 | 7.72 | 9.76 | 10.04 | 9.66 | hl2-7 10.04 timeout |    | - |
| 140 | 36670 | `1RB0LF_1LC0LA_1RA0RD_---1RE_1LA1RC_0LB0RC` | 85 | 8.72 | 7.55 | 8.96 | 11.72 | 9.52 | hl2-9 11.72 timeout |    | - |
| 141 | 36703 | `1RB0LE_0RC---_1RD0LA_1RE0RA_1LC0LF_0RC1LC` | 85 | 8.76 | 7.7 | 8.92 | 10.31 | 9.55 | hl2-9 10.31 timeout |    | - |
| 142 | 36869 | `1RB0LE_0LC0RA_1LE0RD_0RB---_0LF0LD_1LA0LF` | 85 | 8.76 | 7.59 | 9.71 | 8.41 | 9.98 | cas2-k48 9.98 timeout |    | - |
| 143 | 37222 | `1RB0LB_0LC0RD_1LA1LB_0RE---_0RF1RD_1RB1RE` | 85 | 19.74 | 10.82 | 10.78 | 10.26 | 8.48 | ind3-sel-k2-o0 19.74 timeout |    | - |
| 144 | 37401 | `1RB0RE_1LC1RA_1LD0LC_1LA0LA_1RA0RF_0RA---` | 85 | 9.3 | 7.64 | 9.82 | 8.29 | 10.23 | cas2-k32 10.23 timeout |    | - |
| 145 | 37843 | `1RB0LC_1RC0RA_1LA0LD_1LE0RB_1RB1LF_0LA---` | 85 | 10.52 | 10.33 | 10.33 | 11.94 | 8.5 | hl2-9 11.94 timeout |    | - |
| 146 | 37988 | `1RB0LD_1RC1RE_1LA0LD_1LB1LC_0RA1RF_1RA---` | 85 | 9.54 | 7.71 | 8.86 | 12.22 | 8.76 | hl2-9 12.22 timeout |    | - |
| 147 | 38215 | `1RB0LE_0LC0RB_1RD1LD_1RA1LF_0LB1LE_---1LB` | 85 | 9.75 | 7.71 | 9.69 | 8.29 | 9.98 | cas2-k32 9.98 timeout |    | - |
| 148 | 38519 | `1RB1RF_1LC1RD_1LA1LC_1RA0RE_1RD1LA_---0LE` | 85 | 16.76 | 7.68 | 9.15 | 12.22 | 8.7 | ind3-sel-k12-o0 16.76 timeout |    | - |
| 149 | 39050 | `1RB0RE_1LC0LE_---1LD_1LE1LB_1RA0LF_0RD1LA` | 85 | 8.8 | 7.68 | 8.95 | 11.71 | 9.65 | hl2-8 11.71 timeout |    | - |
| 150 | 39511 | `1RB1LF_1RC1LD_1LB1LE_1LE0LD_0LA0RE_1RD---` | 85 | 8.68 | 7.66 | 8.94 | 12.29 | 9.85 | hl2-7 12.29 timeout |    | - |
| 151 | 39952 | `1RB0RF_1LC1LF_1RD1LC_---1RE_0RC1RF_1RA0LB` | 85 | 8.89 | 7.7 | 9.04 | 11.41 | 10.16 | hl2-7 11.41 timeout |    | - |
| 152 | 40254 | `1RB1RE_0LC0LF_0LA0LD_1LE1LC_1RA0LB_---0RE` | 85 | 13.57 | 10.72 | 10.88 | 10.87 | 8.52 | ind3-sel-k12-o11 13.57 timeout |    | - |
| 153 | 40361 | `1RB1RF_1LC0RE_1RD0LC_0LB0RA_1LD1RD_1RB---` | 85 | 8.91 | 7.68 | 9.71 | 11.91 | 8.78 | hl2-7 11.91 timeout |    | - |
| 154 | 40600 | `1RB1RF_1LC0LB_1RE0LD_1LB0RF_0RA0RC_1RE---` | 85 | 14.06 | 11.55 | 11.67 | 11.29 | 8.43 | ind3-agg-k12 14.06 timeout |    | - |
| 155 | 40644 | `1RB1LA_1LC0RA_0LF0LD_1RE1LD_1RE0RB_---0LC` | 85 | 9.61 | 7.65 | 9.76 | 10.22 | 8.77 | hl2-7 10.22 timeout |    | - |
| 156 | 41157 | `1RB1RC_1LC0LE_1RD1RC_1LB0RA_---0LF_1RD1LF` | 85 | 12.1 | 10.29 | 10.55 | 10.62 | 8.45 | ind3-agg-k14 12.1 timeout |    | - |
| 157 | 41677 | `1RB1RA_0LC1RF_0LD1LD_1LE1LC_0RB0RA_---1RE` | 85 | 11.82 | 8.77 | 8.97 | 10.93 | 8.52 | ind3-sel-k12-o6 11.82 timeout |    | - |
| 158 | 41716 | `1RB0LD_1RC1RE_1LA0RA_1LE1LC_1RF1RC_---1RA` | 85 | 10.12 | 7.8 | 8.95 | 12.39 | 8.76 | hl2-9 12.39 timeout |    | - |
| 159 | 41852 | `1RB1RA_1RC---_1RD0LD_1LE1RF_0RA1LD_0RC0LC` | 85 | 9.44 | 7.69 | 8.7 | 9.55 | 8.7 | hl2-7 9.55 timeout |    | - |
| 160 | 42011 | `1RB1LC_1LA1LD_1LD0LC_0LE0RD_1RA1LF_1RC---` | 85 | 8.73 | 7.66 | 8.95 | 12.2 | 9.83 | hl2-7 12.2 timeout |    | - |
| 161 | 42170 | `1RB0RF_0LC1LB_1RD1LA_1RE0LC_0RA1RD_---0RC` | 85 | 8.72 | 7.75 | 9.75 | 10.82 | 8.87 | hl2-7 10.82 timeout |    | - |
| 162 | 42815 | `1RB1RF_0RC0LE_1RD0RF_1LB---_1LB1LE_1RA0LC` | 85 | 8.47 | 7.7 | 9.73 | 9.64 | 9.21 | fs-auto 9.73 timeout |    | - |
| 163 | 43527 | `1RB---_1RC0LF_1RD1RD_1RE1RA_1LF0RC_1LC1LB` | 85 | 8.8 | 7.58 | 9.84 | 9.26 | 10.2 | cas2-k48 10.2 timeout |    | - |
| 164 | 43701 | `1RB0LE_1LC0RE_0RA0LD_1LA0LF_0LC0RA_0RE---` | 85 | 9.51 | 7.66 | 9.64 | 8.29 | 9.88 | cas2-k32 9.88 timeout |    | - |
| 165 | 44149 | `1RB0LC_1LA0RD_1RA0LA_1RE1RD_1RA1RF_1LC---` | 85 | 8.96 | 7.63 | 9.78 | 13.1 | 8.7 | hl2-8 13.1 timeout |    | - |
| 166 | 44531 | `1RB1RE_1LC0RC_1RA1LD_1RB0LA_0LC1RF_---1RD` | 85 | 9.91 | 7.67 | 9.08 | 12.36 | 8.73 | hl2-8 12.36 timeout |    | - |
| 167 | 44742 | `1RB1RD_1LC1RA_---1LD_1LE0RA_1LF0LE_0RB0LB` | 85 | 9.72 | 7.61 | 8.96 | 11.82 | 8.57 | hl2-8 11.82 timeout |    | - |
| 168 | 44840 | `1RB0LC_1RC0RA_1LA0LD_1LE0RB_1LC1LF_0LA---` | 85 | 10.86 | 8.89 | 9.02 | 11.87 | 8.45 | hl2-8 11.87 timeout |    | - |
| 169 | 44966 | `1RB0LA_1RC---_1RD1RA_1LE1RF_1LC1LE_0RC0RD` | 85 | 8.86 | 7.59 | 9.77 | 7.72 | 11.99 | cas2-k60 11.99 timeout |    | - |
| 170 | 45197 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0RA---` | 85 | 9.8 | 7.63 | 8.95 | 12.5 | 8.66 | hl2-8 12.5 timeout |    | - |
| 171 | 45336 | `1RB0LA_0RC1LF_0RD0LA_1LD0LE_1RB1LF_---1LA` | 85 | 8.74 | 7.71 | 8.93 | 10.21 | 9.73 | hl2-9 10.21 timeout |    | - |
| 172 | 45361 | `1RB0RE_1LC0RA_1LD0LC_0LE0LB_1RA1RF_0LC---` | 85 | 8.89 | 7.81 | 9.77 | 11.84 | 8.83 | hl2-9 11.84 timeout |    | - |
| 173 | 45924 | `1RB0LE_1RC1RE_0RD1RC_1LA0LB_1LF0RB_---1LD` | 85 | 8.86 | 7.63 | 9.77 | 12.07 | 8.95 | hl2-7 12.07 timeout |    | - |
| 174 | 46435 | `1RB1RA_1LC0RB_1LE0LD_0LB1LD_0RA0LF_---0RE` | 85 | 8.8 | 7.66 | 9.76 | 12.27 | 8.74 | hl2-7 12.27 timeout |    | - |
| 175 | 47099 | `1RB0LD_0RC1RA_1RD1RE_1LA0LE_0RA0RF_1RC---` | 85 | 8.91 | 7.81 | 9.76 | 12.89 | 8.71 | hl2-7 12.89 timeout |    | - |
| 176 | 48016 | `1RB1RE_1LC0RA_1LA0LD_1LB0LF_0RB0LE_0LA---` | 85 | 8.79 | 7.65 | 8.96 | 12.01 | 9.6 | hl2-7 12.01 timeout |    | - |
| 177 | 48098 | `1RB0RA_0RC0LD_1LA1RF_1LE1LD_1LB1RE_---1RA` | 85 | 9.68 | 7.57 | 9.72 | 7.72 | 11.22 | cas2-k32 11.22 timeout |    | - |
| 178 | 48565 | `1RB0LE_1RC0RE_1RD0RA_1RE1LC_0LA0RF_1LE---` | 85 | 9.38 | 7.6 | 9.71 | 8.1 | 8.48 | fs-auto 9.71 timeout |    | - |
| 179 | 48709 | `1RB0RE_1LC1LD_0RA0LD_1LB0LA_1RF1RA_---1LB` | 85 | 5598.46 | 12.14 | 12.49 | 11.73 | 8.56 | ind3-sel-k4-o0 5598.46 timeout |    | - |
| 180 | 48788 | `1RB0LB_1LC0RE_1LA1LD_0LC---_0RB0RF_1RE1RB` | 85 | 4398.13 | 12.31 | 12.54 | 11.81 | 8.47 | ind3-sel-k2-o1 4398.13 timeout |    | - |
| 181 | 48815 | `1RB0LD_0RC---_0RD0RF_1LE0LA_1LF1LE_1RA0RD` | 85 | 8.78 | 7.64 | 8.95 | 12.01 | 9.76 | hl2-8 12.01 timeout |    | - |
| 182 | 49413 | `1RB---_0RC0LA_1LD0RB_1LE0LF_1RC1LF_0LC0LB` | 85 | 9.92 | 7.67 | 8.85 | 12.36 | 8.65 | hl2-8 12.36 timeout |    | - |
| 183 | 49767 | `1RB1LC_0RC0RB_1LD0LA_1LE---_1LF0LA_1LA0LB` | 85 | 9.51 | 7.62 | 9.83 | 8.32 | 11.12 | cas2-k32 11.12 timeout |    | - |
| 184 | 49956 | `1RB0RF_1LC0RC_0LD1LC_1RE1LB_1RF---_1LE1RA` | 85 | 8.88 | 7.5 | 9.77 | 12.46 | 8.67 | hl2-7 12.46 timeout |    | - |
| 185 | 50114 | `1RB---_0RC1RD_1LA0LA_1LE0RB_1LF1LE_1LC0LD` | 85 | 9.39 | 7.7 | 9.67 | 7.88 | 8.08 | fs-auto 9.67 timeout |    | - |
| 186 | 50372 | `1RB0LD_1LC0RA_1RA1LB_1LA1LE_1RF0LC_---0RE` | 85 | 14.8 | 12.21 | 12.23 | 11.23 | 8.51 | ind3-agg-k6-q8-r3000-s400 14.8 timeout |    | - |
| 187 | 50378 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1LA1LC_---1LA` | 85 | 14.22 | 7.62 | 8.98 | 11.11 | 8.5 | ind3-agg-k12 14.22 timeout |    | - |
| 188 | 50436 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE0RF` | 85 | 8.75 | 7.77 | 9.76 | 10.99 | 8.85 | hl2-7 10.99 timeout |    | - |
| 189 | 50923 | `1RB1RA_0LC0RE_1LF1LD_1LA0LA_1LC1RB_---1LC` | 85 | 11.4 | 9.71 | 9.71 | 9.76 | 8.44 | ind3-agg-k2 11.4 timeout |    | - |
| 190 | 51101 | `1RB1LE_1RC1LD_1RD0LF_0LA0RD_---1LB_0LD1LF` | 85 | 9.58 | 7.64 | 9.76 | 8.32 | 10.49 | cas2-k32 10.49 timeout |    | - |
| 191 | 51276 | `1RB0LF_1RC0RB_0RD0RA_1RE0LD_1LF---_1LA1LF` | 85 | 11.99 | 10.03 | 10.2 | 9.72 | 8.5 | ind3-agg-k12 11.99 timeout |    | - |
| 192 | 51709 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA0RF_---1RE` | 85 | 14.18 | 7.83 | 9.17 | 10.96 | 8.66 | ind3-sel-k14-o0 14.18 timeout |    | - |
| 193 | 52486 | `1RB0LC_1RC1RA_0RD1LE_1RE1RF_1LC0RB_---1RD` | 85 | 8.72 | 7.61 | 9.76 | 11.79 | 8.76 | hl2-9 11.79 timeout |    | - |
| 194 | 52677 | `1RB1LA_1LC0RE_---0LD_1LA0LF_1RA1RE_1LA0LB` | 85 | 11.48 | 9.54 | 9.83 | 9.74 | 8.42 | ind3-sel-k14-o13 11.48 timeout |    | - |
| 195 | 52729 | `1RB0LE_0LC0RF_1LD1LC_1RA0RD_0LA1LA_1RD---` | 85 | 9.73 | 7.63 | 9.74 | 8.76 | 8.49 | fs-auto 9.74 timeout |    | - |
| 196 | 53104 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RB0RF_0RB---` | 85 | 9.51 | 7.61 | 9.88 | 7.73 | 10.63 | cas2-k32 10.63 timeout |    | - |
| 197 | 53125 | `1RB0RE_0LC1LE_0RD1LD_1RA1LF_1LC0RA_0LB---` | 85 | 8.74 | 7.52 | 8.96 | 12.66 | 9.66 | hl2-9 12.66 timeout |    | - |
| 198 | 53489 | `1RB0RB_1LC1RE_1LF0LD_1RA1LD_1RC1RB_---1LC` | 85 | 14.36 | 11.91 | 12.04 | 11.03 | 8.46 | ind3-agg-k14 14.36 timeout |    | - |
| 199 | 54294 | `1RB0RA_0RC0LE_1LD1RF_1LB1RD_1LD1LE_---1RA` | 85 | 9.48 | 7.6 | 9.73 | 7.7 | 8.01 | fs-auto 9.73 timeout |    | - |
| 200 | 54407 | `1RB0RC_1LC0LD_1RA0LB_1LE0RA_1RD1LF_0LC---` | 85 | 10.78 | 9.13 | 8.94 | 12.21 | 8.48 | hl2-7 12.21 timeout |    | - |
| 201 | 54516 | `1RB0LD_0LB1RC_0RD---_1RE0RF_1LF0RA_0LA0LF` | 85 | 8.91 | 7.51 | 9.78 | 12.37 | 8.67 | hl2-8 12.37 timeout |    | - |
| 202 | 54596 | `1RB1RA_0LC0RA_1LF0LD_1LE0RC_1LB1LD_1RB---` | 85 | 8.41 | 7.57 | 9.73 | 9.55 | 9.21 | fs-auto 9.73 timeout |    | - |
| 203 | 54866 | `1RB1RA_1RC0RE_1RD1LB_0LE0RF_1RA0LD_1LD---` | 85 | 9.38 | 7.62 | 9.71 | 8.1 | 8.45 | fs-auto 9.71 timeout |    | - |
| 204 | 55074 | `1RB1RA_1LC0RB_1LD0LB_1RA0LE_---1LF_1LB0LA` | 85 | 9.72 | 7.68 | 8.86 | 12.66 | 8.96 | hl2-9 12.66 timeout |    | - |
| 205 | 55079 | `1RB---_0RC0LA_1LD0RB_1LE0LB_1LF0LC_1LB1RE` | 85 | 9.38 | 7.64 | 9.72 | 8.16 | 8.61 | fs-auto 9.72 timeout |    | - |
| 206 | 55410 | `1RB0LD_0LC0RE_1LA0RD_0RB0LF_1RC1LA_0RB---` | 85 | 9.58 | 7.67 | 9.7 | 8.33 | 9.84 | cas2-k32 9.84 timeout |    | - |
| 207 | 55861 | `1RB0LC_1LC0RE_1RF1LD_1LA0LB_1RD1RA_1LB---` | 85 | 8.71 | 7.65 | 8.97 | 11.95 | 9.59 | hl2-8 11.95 timeout |    | - |
| 208 | 55875 | `1RB0RF_0LC1RE_---1LD_1LE0LB_0RF0LD_1RD1RA` | 85 | 9.98 | 7.91 | 8.97 | 12.6 | 8.7 | hl2-8 12.6 timeout |    | - |
| 209 | 56057 | `1RB1LC_1LA1RE_0RD0LA_---1LB_1LD0RF_0RE1RB` | 85 | 8.85 | 7.6 | 9.75 | 8.32 | 10.91 | cas2-k60 10.91 timeout |    | - |
| 210 | 56722 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB1RE` | 85 | 9.39 | 7.71 | 9.73 | 8.15 | 8.52 | fs-auto 9.73 timeout |    | - |
| 211 | 57056 | `1RB1LF_0RC0RB_0LD1RB_1LE0LB_0LA1LC_0LB---` | 85 | 8.72 | 7.7 | 9.75 | 8.58 | 10.58 | cas2-k60 10.58 timeout |    | - |
| 212 | 58362 | `1RB1RD_1LC0LE_1RA0LB_1RA1RF_0RA0RC_1RE---` | 85 | 9.73 | 7.81 | 8.97 | 12.96 | 8.71 | hl2-9 12.96 timeout |    | - |
| 213 | 58579 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1LA---` | 85 | 9.87 | 7.55 | 8.96 | 12.36 | 8.57 | hl2-8 12.36 timeout |    | - |
| 214 | 58767 | `1RB0RF_1LC1RF_1RA0LD_0LC0RE_1LD---_0RC0RD` | 85 | 10.44 | 7.59 | 8.94 | 12.18 | 8.57 | hl2-9 12.18 timeout |    | - |
| 215 | 58953 | `1RB0LE_1RC1RB_1RD0RA_0RE---_1LF1LA_1LA1LF` | 85 | 9.4 | 7.71 | 9.77 | 7.82 | 7.99 | fs-auto 9.77 timeout |    | - |
| 216 | 59221 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0LA---` | 85 | 9.85 | 7.55 | 8.94 | 12.59 | 8.56 | hl2-9 12.59 timeout |    | - |
| 217 | 59397 | `1RB0LE_0RC0RA_1LC1RD_0LB0LE_1LA0LF_1LE---` | 85 | 15.3 | 11.39 | 11.47 | 10.46 | 8.49 | ind3-sel-k2-o1 15.3 timeout |    | - |
| 218 | 59536 | `1RB0RE_1LC0RE_1LA1LD_0LB1LF_1RC1RA_1LB---` | 85 | 9.61 | 7.72 | 9.09 | 12.29 | 8.66 | hl2-7 12.29 timeout |    | - |
| 219 | 59893 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0RE---` | 85 | 9.87 | 7.66 | 8.95 | 12.51 | 8.52 | hl2-8 12.51 timeout |    | - |
| 220 | 60274 | `1RB1RE_0RC0RF_1LC1RD_1RA0LE_0RA0LD_0RA---` | 85 | 8.75 | 7.64 | 9.78 | 11.53 | 8.88 | hl2-8 11.53 timeout |    | - |
| 221 | 60424 | `1RB1LF_1RC1RB_1RD0RB_0LE0LF_---1LD_0LE1LA` | 85 | 12.64 | 10.9 | 10.86 | 10.45 | 8.43 | ind3-sel-k14-o0 12.64 timeout |    | - |
| 222 | 60438 | `1RB1LA_1RC1RE_1RD0RD_1LA1RC_1RF0LE_1RA---` | 85 | 8.81 | 7.56 | 9.75 | 12.7 | 8.82 | hl2-9 12.7 timeout |    | - |
| 223 | 60498 | `1RB0LB_0RC0LE_1RD0RF_1LB1RB_0LA1RB_1RE---` | 85 | 8.77 | 7.57 | 9.78 | 7.32 | 10.67 | cas2-k48 10.67 timeout |    | - |
| 224 | 60575 | `1RB0RA_1RC1RD_1LD1LB_0RF1LE_1LE0LC_---1RA` | 85 | 9.72 | 7.81 | 8.86 | 11.81 | 8.76 | hl2-7 11.81 timeout |    | - |
| 225 | 60779 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_1LA---` | 85 | 9.45 | 7.64 | 9.85 | 8.32 | 8.6 | fs-auto 9.85 timeout |    | - |
| 226 | 61234 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LE---` | 85 | 9.42 | 7.63 | 9.68 | 8.33 | 9.55 | fs-auto 9.68 timeout |    | - |
| 227 | 63327 | `1RB0LC_1RC1RA_1RD0RF_0LE---_1LA1LE_0RA1RF` | 85 | 8.86 | 7.72 | 9.77 | 11.3 | 8.81 | hl2-7 11.3 timeout |    | - |
| 228 | 63822 | `1RB1RD_0LC0LB_0RE0LD_1LB0RB_1RF---_0RA0RC` | 85 | 13.68 | 7.74 | 8.97 | 11.31 | 8.49 | ind3-sel-k12-o6 13.68 timeout |    | - |
| 229 | 64598 | `1RB0LD_1RC0RD_1LA0RC_1RE1LB_1LF0LA_---0LE` | 85 | 8.74 | 7.62 | 8.92 | 10.15 | 9.92 | hl2-7 10.15 timeout |    | - |
| 230 | 64715 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RE_1LE---` | 85 | 9.43 | 7.66 | 9.7 | 8.32 | 9.25 | fs-auto 9.7 timeout |    | - |
| 231 | 65140 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RA---` | 85 | 9.46 | 7.59 | 9.79 | 8.3 | 11.49 | cas2-k32 11.49 timeout |    | - |
| 232 | 65180 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1LC---` | 85 | 9.89 | 7.56 | 8.98 | 12.54 | 8.53 | hl2-8 12.54 timeout |    | - |
| 233 | 65208 | `1RB1LE_0RC0RB_1RD1RF_1LA0LE_0LD0LB_---0RD` | 85 | 9.4 | 7.66 | 9.75 | 7.88 | 10.14 | cas2-k32 10.14 timeout |    | - |
| 234 | 65352 | `1RB1RF_1RC0LD_1LB1RA_1RE1LE_0RC0LB_0RB---` | 85 | 2291.83 | 12.4 | 12.19 | 11.7 | 8.48 | ind3-sel-k3-o0 2291.83 timeout |    | - |
| 235 | 65692 | `1RB0RA_0RC0LE_1LC0LD_1RA1LF_---1LD_1LD1LB` | 85 | 9.49 | 7.62 | 9.73 | 7.73 | 9.68 | fs-auto 9.73 timeout |    | - |
| 236 | 65826 | `1RB0RC_0RC1RC_0LD0RA_1LE0LF_0LA1LC_---1LA` | 85 | 8.79 | 7.7 | 9.78 | 12.16 | 8.89 | hl2-8 12.16 timeout |    | - |
| 237 | 65944 | `1RB1LC_1LA0RD_0LB1LF_1RE1LC_1LC0RB_0LA---` | 85 | 18.04 | 7.8 | 8.99 | 11.75 | 8.48 | ind3-sel-k12-o11 18.04 timeout |    | - |
| 238 | 65980 | `1RB1LC_1LA1RF_0RD1RD_0RA0LE_1LA0LE_0RC---` | 85 | 8.87 | 7.67 | 9.76 | 11.73 | 8.84 | hl2-7 11.73 timeout |    | - |
| 239 | 65987 | `1RB0RA_1LC0RD_0LD0LB_1RA0LE_1LF---_0RA1LB` | 85 | 12.4 | 10.01 | 10.21 | 9.9 | 8.4 | ind3-sel-k12-o11 12.4 timeout |    | - |
| 240 | 66058 | `1RB0LF_0RC0LC_1LA1LD_1RE1LC_---1RA_0LC0RD` | 85 | 9.79 | 7.62 | 8.94 | 12.18 | 8.64 | hl2-7 12.18 timeout |    | - |
| 241 | 66128 | `1RB0RE_1RC0RF_1LD1RA_1LB1LD_1RA1LB_---0LD` | 85 | 16.76 | 7.67 | 9.16 | 12.22 | 8.7 | ind3-sel-k12-o6 16.76 timeout |    | - |
| 242 | 66280 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LB---` | 85 | 9.55 | 7.65 | 9.71 | 8.32 | 8.54 | fs-auto 9.71 timeout |    | - |
| 243 | 66567 | `1RB0LB_1RC1LD_1LD0RD_1LE0RC_1LF---_0LA1RF` | 85 | 8.72 | 7.58 | 8.9 | 11.64 | 9.92 | hl2-7 11.64 timeout |    | - |
| 244 | 66704 | `1RB0LE_1RC1RA_1LD0RE_1LA1LD_1LD0RF_0RA---` | 85 | 8.69 | 7.74 | 9.77 | 11.08 | 8.59 | hl2-7 11.08 timeout |    | - |
| 245 | 66813 | `1RB1LC_1RC0RF_1RD0LB_1RE0LD_1LF---_0RA1LA` | 85 | 8.76 | 7.7 | 9.76 | 12.51 | 8.84 | hl2-9 12.51 timeout |    | - |
| 246 | 67116 | `1RB0RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_0LC---` | 85 | 9.74 | 7.53 | 9.85 | 7.72 | 11.69 | cas2-k32 11.69 timeout |    | - |
| 247 | 67137 | `1RB0LE_1RC1RB_1LD0RA_1LA1LC_0LC0LF_0RB---` | 85 | 8.67 | 7.65 | 9.76 | 11.14 | 8.66 | hl2-7 11.14 timeout |    | - |
| 248 | 67596 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_1LB---` | 85 | 9.88 | 7.64 | 8.96 | 12.47 | 8.59 | hl2-7 12.47 timeout |    | - |
| 249 | 67635 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_1LD---` | 85 | 9.87 | 7.52 | 8.94 | 12.61 | 8.64 | hl2-8 12.61 timeout |    | - |
| 250 | 67840 | `1RB1RE_1LC0RA_1LD1LB_1LE0LF_1LA0LB_1LB---` | 85 | 9.4 | 7.69 | 9.71 | 8.34 | 8.65 | fs-auto 9.71 timeout |    | - |
| 251 | 67879 | `1RB---_0RC0RD_1LD0RF_0LE0LC_1RA0LC_1RC0RA` | 85 | 47.03 | 11.77 | 12.42 | 11.28 | 8.47 | ind3-sel-k8-o4 47.03 timeout |    | - |
| 252 | 67956 | `1RB0LC_1LA0RE_0LD0LB_1RA1LD_0RC1RF_0RA---` | 85 | 9.84 | 7.77 | 8.99 | 12.31 | 8.65 | hl2-9 12.31 timeout |    | - |
| 253 | 68184 | `1RB0LF_1LC0RE_0LD1LC_1LA---_0RB1RA_0LE1LF` | 85 | 9.89 | 7.69 | 8.97 | 9.94 | 8.59 | hl2-7 9.94 timeout |    | - |
| 254 | 68273 | `1RB1LD_0RC0RF_1LC0LA_0LE1LD_1LA---_0RB0LF` | 85 | 9.49 | 7.86 | 9.75 | 10.35 | 8.84 | hl2-7 10.35 timeout |    | - |
| 255 | 68358 | `1RB1RF_0RC0LB_1LD1RE_1LB1RF_---0RF_1RD0RA` | 85 | 9.71 | 7.73 | 8.94 | 9.88 | 8.55 | hl2-7 9.88 timeout |    | - |
| 256 | 68492 | `1RB---_1RC0LD_0LB0RE_1LB1LC_1RD1RF_1RD1RA` | 85 | 9.76 | 7.72 | 8.92 | 10.31 | 8.74 | hl2-7 10.31 timeout |    | - |
| 257 | 69016 | `1RB1LF_1LC0RD_0LD0LC_1RE0LA_0RA0RC_0RE---` | 85 | 9.89 | 7.56 | 8.96 | 12.58 | 8.68 | hl2-8 12.58 timeout |    | - |
| 258 | 69308 | `1RB1RE_1LC0RA_---1LD_1LA0LF_0LB0LC_1RB0LB` | 85 | 9.36 | 7.7 | 9.7 | 7.92 | 8.68 | fs-auto 9.7 timeout |    | - |
| 259 | 69417 | `1RB0RA_1RC0RD_1RD0LC_1LE1RA_---1LF_1RB0LC` | 85 | 9.73 | 7.71 | 8.96 | 9.0 | 8.59 | ind3-sel-k12-o6 9.73 timeout |    | - |
| 260 | 69718 | `1RB0LE_1LC0RA_1RD0RC_1LA0LD_1LB0LF_1LC---` | 85 | 9.34 | 7.64 | 9.64 | 8.1 | 9.71 | cas2-k32 9.71 timeout |    | - |
| 261 | 69753 | `1RB0LA_0LC0RA_1LA1LD_1LC0LE_1RF0LF_0RB---` | 85 | 8.73 | 7.64 | 9.75 | 11.57 | 8.9 | hl2-8 11.57 timeout |    | - |
| 262 | 69875 | `1RB0LF_1LC1RA_0RD1LB_0LA0RE_1RC1RB_---0LD` | 85 | 8.92 | 7.67 | 9.75 | 11.73 | 8.67 | hl2-9 11.73 timeout |    | - |
| 263 | 69987 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_1RE---` | 85 | 9.86 | 7.49 | 8.95 | 12.44 | 8.56 | hl2-7 12.44 timeout |    | - |
| 264 | 70028 | `1RB1RD_0LC1RA_1RA1LC_0RB1LE_1RF0LD_---0RE` | 85 | 11.59 | 10.05 | 9.94 | 9.93 | 8.5 | ind3-sel-k12-o0 11.59 timeout |    | - |
| 265 | 70169 | `1RB0RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RC---` | 85 | 9.57 | 7.65 | 9.78 | 7.7 | 11.85 | cas2-k32 11.85 timeout |    | - |
| 266 | 70273 | `1RB1LD_1RC0RB_1LA1LE_1LC0LA_1LF0RD_0LB---` | 85 | 9.7 | 7.64 | 8.85 | 7.7 | 11.87 | cas2-k32 11.87 timeout |    | - |
| 267 | 70490 | `1RB0LC_0RC0RB_1LD0RE_0LE0LB_1LA1RF_0LD---` | 85 | 9.87 | 7.64 | 8.99 | 12.4 | 8.62 | hl2-7 12.4 timeout |    | - |
| 268 | 70770 | `1RB---_1LC0LD_0RF0LD_0LE0RA_0LC1RA_1RC1RD` | 85 | 8.76 | 7.61 | 8.98 | 11.89 | 10.17 | hl2-8 11.89 timeout |    | - |
| 269 | 70977 | `1RB0LE_1RC0RF_0RD0RB_1RE0RC_1LA0LA_1RA---` | 85 | 27.86 | 12.24 | 12.54 | 12.21 | 8.58 | ind3-sel-k8-o4 27.86 timeout |    | - |
| 270 | 71111 | `1RB1RD_1LC0RD_0LE1RD_1RA0RB_---1LF_1RA0LF` | 85 | 8.66 | 7.62 | 8.92 | 12.46 | 9.66 | hl2-8 12.46 timeout |    | - |
| 271 | 71252 | `1RB1RA_1LC1LD_1LD0LB_1RE0RF_---1RD_1RA1RB` | 85 | 8.73 | 7.71 | 8.88 | 10.31 | 9.86 | hl2-8 10.31 timeout |    | - |
| 272 | 71372 | `1RB0LC_1LA1RF_1LD0LE_1RE0RA_1LC0RD_0RE---` | 85 | 9.95 | 8.04 | 8.94 | 12.14 | 8.53 | hl2-9 12.14 timeout |    | - |
| 273 | 71477 | `1RB0RC_1RC1LB_1LD1RA_1LE0LB_---1LF_0LF0LC` | 85 | 8.67 | 7.58 | 9.04 | 11.44 | 10.13 | hl2-7 11.44 timeout |    | - |
| 274 | 71717 | `1RB0RE_1LC0RA_0LD1LB_1LA1LF_0LB0RD_0LB---` | 85 | 8.79 | 7.69 | 9.72 | 12.37 | 8.8 | hl2-8 12.37 timeout |    | - |
| 275 | 72026 | `1RB0LE_0RC0RA_1RD1RB_0LA0RB_1LF---_1LD1LF` | 85 | 8.67 | 7.63 | 9.76 | 10.23 | 8.78 | hl2-7 10.23 timeout |    | - |
| 276 | 72107 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_0RE---` | 85 | 9.86 | 7.57 | 8.93 | 12.33 | 8.59 | hl2-8 12.33 timeout |    | - |
| 277 | 72232 | `1RB1LC_1RC0LF_0LD0RC_1RA1LE_---1LA_0LC1LF` | 85 | 9.5 | 7.68 | 9.65 | 8.32 | 10.83 | cas2-k48 10.83 timeout |    | - |
| 278 | 72270 | `1RB0RF_1LC1RA_0RD0LC_1LB1RE_---0RA_1RC1RA` | 85 | 9.77 | 7.71 | 8.92 | 9.89 | 8.66 | hl2-7 9.89 timeout |    | - |
| 279 | 72859 | `1RB0LC_1RC1RA_1LD0RE_1LA1LD_0RA1RF_0LC---` | 85 | 8.72 | 7.68 | 9.79 | 11.12 | 8.63 | hl2-7 11.12 timeout |    | - |
| 280 | 73071 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1RA1LC_---1LA` | 85 | 14.29 | 7.48 | 8.95 | 11.11 | 8.54 | ind3-sel-k12-o11 14.29 timeout |    | - |
| 281 | 73584 | `1RB0RF_1LC1RD_1LA1LC_1RA1RE_0RB0LD_---0LC` | 85 | 9.41 | 7.67 | 9.72 | 7.96 | 8.4 | fs-auto 9.72 timeout |    | - |
| 282 | 74449 | `1RB0LC_1LC0RB_0LE1LD_1LB1LA_0RA1LF_0LA---` | 85 | 9.39 | 7.65 | 9.76 | 7.26 | 11.08 | cas2-k48 11.08 timeout |    | - |
| 283 | 74982 | `1RB0RD_1LC0RA_1LF1LD_0RE0LC_---1LB_1RB1RC` | 85 | 14.53 | 7.62 | 8.72 | 10.52 | 8.65 | ind3-agg-k14 14.53 timeout |    | - |
| 284 | 74998 | `1RB0LC_0LC0RF_1RD1LC_0RA1LE_---0LD_1LF1LA` | 85 | 8.89 | 7.63 | 9.76 | 12.61 | 8.83 | hl2-8 12.61 timeout |    | - |
| 285 | 75094 | `1RB1RF_1RC0RA_1LD1RE_1LE0LE_0RA0LD_0RB---` | 85 | 11.74 | 9.73 | 9.98 | 9.15 | 8.51 | ind3-sel-k12-o6 11.74 timeout |    | - |
| 286 | 75248 | `1RB0RD_1RC0LF_0LA0RB_1RE---_1LB1RA_0LE0LF` | 85 | 9.69 | 7.63 | 8.97 | 12.26 | 8.77 | hl2-7 12.26 timeout |    | - |
| 287 | 75404 | `1RB1RF_1RC0RE_1LD0RB_1RE0LC_1RA0LE_0RC---` | 85 | 11.06 | 8.79 | 8.97 | 12.07 | 8.47 | hl2-7 12.07 timeout |    | - |
| 288 | 75625 | `1RB0RE_0RC---_1LD1LE_1LE1LD_1RF0LC_1RA1RF` | 85 | 9.39 | 7.85 | 9.75 | 7.89 | 7.99 | fs-auto 9.75 timeout |    | - |
| 289 | 75665 | `1RB0RA_1LC0RD_---0LD_1LE1LF_1RA1LB_1RC0LD` | 85 | 9.53 | 7.69 | 9.75 | 9.64 | 8.7 | fs-auto 9.75 timeout |    | - |
| 290 | 76238 | `1RB1LC_1LA0RD_1LB1LF_1LE1RE_0LA0RB_0LB---` | 85 | 2088.38 | 12.28 | 12.32 | 11.7 | 8.56 | ind3-sel-k3-o2 2088.38 timeout |    | - |
| 291 | 76289 | `1RB0LA_1RC---_1RD1RA_0RE1LC_1LF0RF_1LD0RC` | 85 | 8.75 | 7.58 | 9.04 | 9.85 | 9.82 | hl2-7 9.85 timeout |    | - |
| 292 | 76942 | `1RB1LE_0LC0RF_1RD0LB_1RE1RD_1RA0RC_1LB---` | 85 | 9.36 | 7.62 | 9.69 | 8.13 | 8.5 | fs-auto 9.69 timeout |    | - |
| 293 | 77294 | `1RB0RB_0LC1RA_1RD1LC_1LA1LE_1LF0LD_---0LA` | 85 | 13.95 | 11.52 | 11.93 | 11.34 | 8.51 | ind3-sel-k12-o0 13.95 timeout |    | - |
| 294 | 77933 | `1RB0LA_0RC0RF_0RD0RA_1LD0LE_0LA1LE_---1LB` | 85 | 8.8 | 7.73 | 9.76 | 10.43 | 9.65 | hl2-7 10.43 timeout |    | - |
| 295 | 78071 | `1RB1LC_1RC---_1LD1LC_1RE0LC_1RF0RE_1RA0RD` | 85 | 12.34 | 10.21 | 10.29 | 10.26 | 8.5 | ind3-sel-k12-o11 12.34 timeout |    | - |
| 296 | 78424 | `1RB1LA_1LA0RC_1RD1RC_1LE0RC_---0LF_1LE0LA` | 85 | 11.4 | 9.86 | 10.16 | 9.29 | 8.4 | ind3-agg-k14 11.4 timeout |    | - |
| 297 | 78977 | `1RB---_1RC1RE_1LD0LE_1RF0LC_0RD0RA_0RB1RD` | 85 | 9.72 | 7.77 | 8.96 | 12.93 | 8.73 | hl2-9 12.93 timeout |    | - |
| 298 | 79009 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_1RB---` | 85 | 9.9 | 7.57 | 8.94 | 12.73 | 8.62 | hl2-7 12.73 timeout |    | - |
| 299 | 79385 | `1RB0LF_0RC1RD_0LD0RA_1RC0RE_1RF---_1LA0LB` | 85 | 8.91 | 7.71 | 9.77 | 12.36 | 8.82 | hl2-9 12.36 timeout |    | - |
| 300 | 80070 | `1RB0RE_1LC1LF_1RA0LD_1LB1LA_1RB1RC_---0LA` | 85 | 8.86 | 7.69 | 9.77 | 11.33 | 8.89 | hl2-7 11.33 timeout |    | - |
| 301 | 81504 | `1RB1RA_0LC0RF_1LD1LC_1RE1LB_---0RA_1RF0RD` | 85 | 13.1 | 9.87 | 10.34 | 9.95 | 8.49 | ind3-agg-k14 13.1 timeout |    | - |
| 302 | 82139 | `1RB1LC_1LA0RD_1LA0LA_---1RE_1RB0RF_1RC0RA` | 85 | 8.66 | 7.56 | 9.78 | 10.33 | 9.29 | hl2-7 10.33 timeout |    | - |
| 303 | 82614 | `1RB---_0RC0RB_1LD1LE_1LC1RF_1RB0LE_1RA0RD` | 85 | 6030.57 | 12.33 | 12.71 | 11.93 | 8.57 | ind3-sel-k4-o0 6030.57 timeout |    | - |
| 304 | 82729 | `1RB1LE_1RC1RF_0RD0LB_1LD0RA_0LA0LE_0RC---` | 85 | 8.62 | 7.57 | 9.73 | 10.54 | 9.59 | hl2-7 10.54 timeout |    | - |
| 305 | 82928 | `1RB---_1LC1RF_0LE0RD_0RB0LC_1RD0LD_0RC0RA` | 85 | 8.67 | 7.64 | 9.78 | 9.55 | 9.99 | cas2-k32 9.99 timeout |    | - |
| 306 | 83065 | `1RB0LC_1RC0RC_1LD0RB_1LA0LE_1LD1LF_1LD---` | 85 | 9.79 | 7.94 | 8.96 | 11.97 | 8.59 | hl2-8 11.97 timeout |    | - |
| 307 | 83189 | `1RB0LF_1LC1RC_0RA0LD_0LE1RE_0RF0LC_1RC---` | 85 | 8.78 | 7.58 | 9.76 | 8.38 | 9.95 | cas2-k32 9.95 timeout |    | - |
| 308 | 83242 | `1RB0RF_0LC---_1LD1LC_1RE0LA_1RA1RD_0RD1RF` | 85 | 8.72 | 7.67 | 9.78 | 11.41 | 8.8 | hl2-8 11.41 timeout |    | - |
| 309 | 83770 | `1RB---_1RC1RF_1LD1RA_1LB0LE_1LF1LF_0RB0LD` | 85 | 13.86 | 12.08 | 12.06 | 11.45 | 8.55 | ind3-agg-k12 13.86 timeout |    | - |
| 310 | 84927 | `1RB0RD_1LC0RA_1LA0LB_1RE0LC_1LC1RF_0RB---` | 85 | 9.94 | 8.37 | 8.96 | 12.02 | 8.54 | hl2-7 12.02 timeout |    | - |
| 311 | 85142 | `1RB0RA_0RC0RE_1LD1LF_1LE0LC_1RA0LD_0RA---` | 85 | 8.86 | 7.74 | 9.77 | 11.9 | 8.87 | hl2-9 11.9 timeout |    | - |
| 312 | 85227 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_0RD1RF_0RC---` | 85 | 8.67 | 7.55 | 9.7 | 7.26 | 10.7 | cas2-k60 10.7 timeout |    | - |
| 313 | 86275 | `1RB0RC_1LC0LD_1RA0LB_1LE0RA_1RA1LF_0LC---` | 85 | 10.73 | 7.95 | 8.91 | 12.19 | 8.5 | hl2-7 12.19 timeout |    | - |
| 314 | 86694 | `1RB0RB_1LB0LC_1RD1LC_1RE0RA_0RF1RA_---1LB` | 85 | 9.81 | 7.78 | 8.97 | 12.01 | 8.68 | hl2-8 12.01 timeout |    | - |
| 315 | 87181 | `1RB0RF_1LC0RD_1LA0LD_1LE0RA_0LB---_0LB1RB` | 85 | 8.67 | 7.51 | 9.77 | 10.36 | 8.86 | hl2-8 10.36 timeout |    | - |
| 316 | 87199 | `1RB0RC_0LA0RA_0LD0RA_1LE---_0LF1LB_1LA1LD` | 85 | 9.39 | 7.71 | 9.68 | 8.12 | 9.44 | fs-auto 9.68 timeout |    | - |
| 317 | 87254 | `1RB1RE_1LC0RA_1RD0LB_1LB1RC_1LF0RD_---0LE` | 85 | 14.91 | 12.11 | 12.22 | 11.3 | 8.46 | ind3-sel-k12-o0 14.91 timeout |    | - |
| 318 | 87823 | `1RB---_0RC1RA_1RD1RF_1LE0LF_1RB0LD_0RE0LC` | 85 | 8.75 | 7.66 | 9.81 | 12.57 | 8.85 | hl2-8 12.57 timeout |    | - |
| 319 | 88925 | `1RB1RF_1RC1LC_1LD0LE_---1LE_1RF0LB_0RA1RE` | 85 | 9.36 | 7.6 | 9.76 | 10.13 | 8.71 | hl2-7 10.13 timeout |    | - |
| 320 | 89542 | `1RB1LE_0LC0LB_1RD1LC_1RD1RA_1RF0LA_---1RE` | 85 | 3884.02 | 12.76 | 13.22 | 12.07 | 8.49 | ind3-agg-k2 3884.02 timeout |    | - |
| 321 | 89641 | `1RB1LB_1LC1LA_1RD0LB_1RA1RE_1RF0RD_---1RD` | 85 | 9.77 | 7.58 | 8.93 | 12.92 | 8.73 | hl2-9 12.92 timeout |    | - |
| 322 | 89727 | `1RB1RF_1LC0LF_1RD0LB_0RA1RE_1RD---_0RC0LA` | 85 | 8.75 | 7.7 | 9.84 | 12.45 | 8.9 | hl2-8 12.45 timeout |    | - |
| 323 | 90097 | `1RB0LF_1RC1RA_0RD0RB_1LE---_0LA1LE_1RD1LA` | 85 | 11.87 | 10.06 | 10.31 | 10.25 | 8.56 | ind3-agg-k8-q8-r3000-s400 11.87 timeout |    | - |
| 324 | 91338 | `1RB0LC_1RC1RA_0LD0LF_0LB0LE_1LA1LD_---0RA` | 85 | 13.85 | 10.84 | 10.86 | 10.86 | 8.53 | ind3-sel-k12-o0 13.85 timeout |    | - |
| 325 | 91443 | `1RB1LD_1RC1RE_0LA1LB_0LD1LC_1RF0RA_---0RC` | 85 | 8.82 | 7.6 | 9.79 | 12.69 | 8.91 | hl2-8 12.69 timeout |    | - |
| 326 | 91503 | `1RB0LA_1RC0RE_0LD0RF_1LA1LD_0RA1RE_---0LC` | 85 | 8.78 | 7.66 | 9.78 | 12.09 | 8.73 | hl2-9 12.09 timeout |    | - |
| 327 | 92022 | `1RB0RF_1RC0RD_1LD1LB_1RE0LC_1RA1RD_1RD---` | 85 | 9.46 | 7.7 | 9.74 | 8.58 | 8.62 | fs-auto 9.74 timeout |    | - |
| 328 | 92170 | `1RB1RD_1LC0RF_1LD0LB_1RE0RB_---1RA_0LA1RC` | 85 | 8.78 | 7.66 | 8.97 | 11.97 | 9.72 | hl2-8 11.97 timeout |    | - |
| 329 | 92364 | `1RB1RA_1LC1RE_---0LD_1LE1LD_0RA0LF_1LF0LB` | 85 | 13.1 | 9.83 | 10.38 | 9.95 | 8.44 | ind3-agg-k14 13.1 timeout |    | - |
| 330 | 92633 | `1RB0LF_1RC0RA_1LD0RB_0LE0LC_0LA0LC_0LB---` | 85 | 17.88 | 12.51 | 12.61 | 12.05 | 8.5 | ind3-sel-k14-o0 17.88 timeout |    | - |
| 331 | 92948 | `1RB0RE_1RC---_0RD0RC_1LE1LF_1LD1RA_1RC0LF` | 85 | 6086.88 | 12.45 | 12.51 | 11.92 | 8.55 | ind3-sel-k2-o0 6086.88 timeout |    | - |
| 332 | 93459 | `1RB0RD_1LC0RA_1LA0LB_1RE0LC_1RA1RF_0RB---` | 85 | 10.03 | 8.58 | 8.93 | 12.11 | 8.41 | hl2-9 12.11 timeout |    | - |
| 333 | 93836 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0LE---` | 85 | 9.87 | 7.62 | 8.94 | 12.4 | 8.59 | hl2-8 12.4 timeout |    | - |
| 334 | 94115 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0RA---` | 85 | 9.9 | 7.55 | 8.97 | 12.26 | 8.59 | hl2-8 12.26 timeout |    | - |
| 335 | 95020 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_0RB---` | 85 | 9.9 | 7.62 | 8.93 | 12.33 | 8.65 | hl2-7 12.33 timeout |    | - |
| 336 | 95029 | `1RB0RB_1LC0LF_1RD0LB_1RE1RC_0RA---_1LA1RE` | 85 | 9.7 | 7.62 | 8.97 | 12.43 | 8.73 | hl2-8 12.43 timeout |    | - |
| 337 | 95121 | `1RB0RF_1RC1LB_1LD1RE_1LB0LD_1RF0RC_1RA---` | 85 | 8.97 | 7.66 | 9.86 | 8.32 | 10.39 | cas2-k32 10.39 timeout |    | - |
| 338 | 95740 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0LE---` | 85 | 9.85 | 7.58 | 8.95 | 12.37 | 8.65 | hl2-9 12.37 timeout |    | - |
| 339 | 95765 | `1RB0LE_1RC1RB_1LD0RE_1LA1LC_1RB0LF_0LC---` | 85 | 8.72 | 7.78 | 9.77 | 11.07 | 8.77 | hl2-8 11.07 timeout |    | - |
| 340 | 95904 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_1RE---` | 85 | 9.89 | 7.6 | 8.96 | 12.51 | 8.65 | hl2-8 12.51 timeout |    | - |
| 341 | 95916 | `1RB0LE_0RC0RD_1LC0RB_0RE1RD_1LF1LE_0LA---` | 85 | 11.46 | 9.84 | 10.02 | 9.47 | 8.56 | ind3-sel-k14-o7 11.46 timeout |    | - |
| 342 | 95984 | `1RB0RC_1LC0LD_1RA0LB_1LE0RA_1LB1LF_0LC---` | 85 | 10.63 | 10.47 | 10.47 | 12.2 | 8.51 | hl2-7 12.2 timeout |    | - |
| 343 | 96519 | `1RB0RE_1RC0LE_0RD---_0RE0RA_1LF0LB_1LA1LF` | 85 | 8.71 | 7.68 | 9.0 | 11.95 | 9.82 | hl2-8 11.95 timeout |    | - |
| 344 | 96840 | `1RB1LC_1LC0RD_0LE1LA_---1RA_1RF0LA_0RF0RB` | 85 | 8.93 | 7.63 | 8.91 | 11.71 | 9.68 | hl2-7 11.71 timeout |    | - |
| 345 | 97059 | `1RB0LA_0RC---_0RD0RF_1LD0LE_0LA1LE_0RA0LA` | 85 | 8.83 | 7.72 | 9.77 | 10.48 | 9.68 | hl2-7 10.48 timeout |    | - |
| 346 | 97237 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_0RC---` | 85 | 9.89 | 7.61 | 8.95 | 12.43 | 8.55 | hl2-9 12.43 timeout |    | - |
| 347 | 97302 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_1RA---` | 85 | 9.87 | 7.6 | 8.99 | 12.54 | 8.55 | hl2-8 12.54 timeout |    | - |
| 348 | 97431 | `1RB1LD_1LC0RE_1LA1RC_0LC0LA_0RF0RC_---0RB` | 85 | 9.48 | 7.63 | 9.78 | 7.7 | 10.95 | cas2-k32 10.95 timeout |    | - |
| 349 | 97509 | `1RB0RA_0RC0LB_1LD1RF_1LE1RA_1RD1RB_1LA---` | 85 | 8.66 | 7.57 | 8.97 | 12.42 | 9.89 | hl2-8 12.42 timeout |    | - |
| 350 | 97525 | `1RB0RC_1LC1RE_1RA1LD_0LC0LA_1RF1RD_---0RD` | 85 | 11.58 | 9.82 | 10.0 | 9.76 | 8.56 | ind3-sel-k12-o6 11.58 timeout |    | - |
| 351 | 97939 | `1RB1LF_0RC1RC_1LD0RD_0LE0LA_1RA0LB_---1LD` | 85 | 9.85 | 7.76 | 8.91 | 12.45 | 8.64 | hl2-9 12.45 timeout |    | - |
| 352 | 98225 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RE---` | 85 | 9.67 | 7.62 | 8.69 | 7.72 | 11.89 | cas2-k32 11.89 timeout |    | - |
| 353 | 98520 | `1RB0RE_1LC0RA_0LD0LB_1RE0LB_1RF---_0RB0RC` | 85 | 51.93 | 11.83 | 12.13 | 11.81 | 8.48 | ind3-sel-k10-o5 51.93 timeout |    | - |
| 354 | 98843 | `1RB---_1RC1RF_1LD1RE_1LB1LD_0RB0RC_1RA0LF` | 85 | 8.73 | 7.67 | 9.75 | 8.57 | 11.41 | cas2-k48 11.41 timeout |    | - |
| 355 | 98995 | `1RB0RE_1RC1RE_1LD1LC_0RB0LC_1RF0RB_---1RA` | 85 | 9.39 | 7.64 | 9.71 | 8.11 | 8.11 | fs-auto 9.71 timeout |    | - |
| 356 | 99198 | `1RB1LE_1RC1LF_0RD1RD_1LE0RE_0LA0LB_---1LE` | 85 | 9.83 | 7.77 | 8.93 | 12.45 | 8.62 | hl2-9 12.45 timeout |    | - |
| 357 | 99408 | `1RB---_1LC0LD_1RD0LB_0RF1RE_1RF0RA_0LE0RC` | 85 | 8.97 | 7.77 | 9.78 | 12.28 | 8.86 | hl2-9 12.28 timeout |    | - |
| 358 | 99431 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB1LF` | 85 | 8.83 | 7.76 | 9.79 | 11.03 | 8.85 | hl2-8 11.03 timeout |    | - |
| 359 | 99697 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_0LB---` | 85 | 9.89 | 7.61 | 9.0 | 12.46 | 8.56 | hl2-9 12.46 timeout |    | - |
| 360 | 100124 | `1RB1LA_1RC1RD_0LA0LD_1RE1LC_0RF0LF_---0RA` | 85 | 9.38 | 7.67 | 9.76 | 9.92 | 9.46 | hl2-9 9.92 timeout |    | - |
| 361 | 100296 | `1RB0LC_1LC0RE_1LD1LC_1LA1RD_---0RF_0LB0RD` | 85 | 12.12 | 10.21 | 10.45 | 10.27 | 8.49 | ind3-sel-k14-o0 12.12 timeout |    | - |
| 362 | 100684 | `1RB0RE_1LC1RD_1LD0LD_0RE0LC_1RA1RF_0RA---` | 85 | 11.76 | 9.95 | 10.12 | 9.15 | 8.54 | ind3-sel-k14-o7 11.76 timeout |    | - |
| 363 | 100726 | `1RB0LE_1RC---_0RD0RE_1LE0RB_0LA0LF_0RC0LD` | 85 | 8.72 | 7.71 | 8.94 | 11.9 | 9.85 | hl2-8 11.9 timeout |    | - |
| 364 | 101395 | `1RB0LE_1LC1RD_1LA0RB_1RC1RB_1LF0LC_---0RC` | 85 | 8.75 | 7.52 | 8.92 | 11.27 | 9.72 | hl2-8 11.27 timeout |    | - |
| 365 | 101586 | `1RB0LC_1RC0RF_1LA0LD_0LE0RA_0RB1LD_0LA---` | 85 | 9.88 | 7.77 | 8.83 | 10.49 | 8.69 | hl2-7 10.49 timeout |    | - |
| 366 | 101957 | `1RB1LA_1LC0RE_1LF1LD_0RB0LA_1RC1RE_---0LD` | 85 | 11.04 | 9.7 | 9.93 | 9.92 | 8.55 | ind3-sel-k14-o0 11.04 timeout |    | - |
| 367 | 102105 | `1RB0LC_1LA0RD_0RB0LF_1RA1RE_1RC---_1LC0LB` | 85 | 10.25 | 7.79 | 8.97 | 9.25 | 8.6 | ind3-sel-k12-o6 10.25 timeout |    | - |
| 368 | 103399 | `1RB1LE_0RC0RA_0RD1RF_1LD1LA_0LA0LE_0LB---` | 85 | 9.36 | 7.79 | 9.7 | 8.37 | 10.01 | cas2-k32 10.01 timeout |    | - |
| 369 | 103424 | `1RB0RE_1LC0RA_1LA1LD_1LC1LF_0LC0LB_1LE---` | 85 | 9.71 | 7.8 | 8.99 | 12.81 | 8.7 | hl2-9 12.81 timeout |    | - |
| 370 | 103746 | `1RB0LE_0RC0RA_1RD1RF_1LA0LD_1LD0RF_1RB---` | 85 | 14.09 | 11.47 | 11.55 | 11.29 | 8.55 | ind3-sel-k12-o0 14.09 timeout |    | - |
| 371 | 103901 | `1RB1LC_0LC---_1RE1LD_1RD0LA_1RF0RC_0RA1RC` | 85 | 9.7 | 7.79 | 8.94 | 11.88 | 8.65 | hl2-7 11.88 timeout |    | - |
| 372 | 103931 | `1RB0RF_1LC1RD_1LA1LC_1RA1RE_1RB0RB_---0LC` | 85 | 9.4 | 7.68 | 9.7 | 8.36 | 8.54 | fs-auto 9.7 timeout |    | - |
| 373 | 104106 | `1RB0LB_1RC0LA_1LB0RD_1RE1RD_1RB1RF_1LA---` | 85 | 9.65 | 7.61 | 8.99 | 13.1 | 8.7 | hl2-9 13.1 timeout |    | - |
| 374 | 104518 | `1RB0RD_1RC1RB_1LD0LA_1LE0RA_0LF---_0LA0LC` | 85 | 8.71 | 7.66 | 8.91 | 11.86 | 9.79 | hl2-7 11.86 timeout |    | - |
| 375 | 104840 | `1RB1LA_1LA1RC_1RD0RB_1LE1LD_---1LF_1RA0LF` | 85 | 8.87 | 7.63 | 9.71 | 12.83 | 10.74 | hl2-7 12.83 timeout |    | - |
| 376 | 104920 | `1RB0LC_0RC0RF_1RD0LE_1LA1RA_1LC1RB_0RB---` | 85 | 8.94 | 7.77 | 9.73 | 11.93 | 8.8 | hl2-9 11.93 timeout |    | - |
| 377 | 104936 | `1RB0LC_1RC1RE_1LA0LD_0RB0RA_1RB1RF_1RD---` | 85 | 9.72 | 7.83 | 9.01 | 12.93 | 8.71 | hl2-7 12.93 timeout |    | - |
| 378 | 105641 | `1RB0LC_1LA0RD_1LB1LF_0LA0RE_1RD0RA_1LD---` | 85 | 10.22 | 7.7 | 8.93 | 9.24 | 8.54 | ind3-sel-k6-o0 10.22 timeout |    | - |
| 379 | 105737 | `1RB1RD_1LC0LE_1RA0LB_1RB---_0LF0RC_0RA1LE` | 85 | 9.84 | 7.77 | 9.8 | 10.65 | 8.74 | hl2-7 10.65 timeout |    | - |
| 380 | 105740 | `1RB1LD_1RC0LA_1LA0RE_1LB1LA_1RF0RB_---0LB` | 85 | 8.73 | 7.65 | 8.97 | 11.24 | 9.7 | hl2-7 11.24 timeout |    | - |
| 381 | 106698 | `1RB0RD_0LC0LF_1RD1LB_0RE---_1RA0LC_0LA1LF` | 85 | 10.11 | 7.75 | 8.99 | 12.79 | 8.54 | hl2-9 12.79 timeout |    | - |
| 382 | 106785 | `1RB1LD_1RC0RC_1LD0RE_0LB0LA_0RF1LA_---1RC` | 85 | 8.7 | 7.66 | 8.79 | 10.17 | 9.58 | hl2-7 10.17 timeout |    | - |
| 383 | 107208 | `1RB1RE_1LC0RA_0RD1LB_---1RC_1LF1RE_0LB0LE` | 85 | 9.77 | 7.81 | 8.96 | 12.31 | 8.61 | hl2-8 12.31 timeout |    | - |
| 384 | 107251 | `1RB1LC_1LA0RE_0LD---_1LB1LD_1RB1RF_0LA0RB` | 85 | 9.42 | 7.51 | 9.78 | 8.53 | 9.51 | fs-auto 9.78 timeout |    | - |
| 385 | 107543 | `1RB0LD_0RC1RD_1LA1RA_1LE0LE_1RF0LA_0RA---` | 85 | 16.42 | 7.79 | 8.94 | 11.96 | 8.55 | ind3-sel-k12-o6 16.42 timeout |    | - |
| 386 | 108051 | `1RB0LF_1RC0LB_1RD1RB_1RE1RF_1LA---_0RC1LA` | 85 | 9.39 | 7.71 | 9.67 | 8.22 | 8.56 | fs-auto 9.67 timeout |    | - |
| 387 | 108865 | `1RB---_1RC0RA_1LD0RB_0LE0LC_1RE1LF_0RD0RB` | 85 | 16.34 | 11.59 | 11.6 | 10.39 | 8.47 | ind3-sel-k2-o0 16.34 timeout |    | - |
| 388 | 110152 | `1RB0LA_0LC0RD_0RE1LA_0RC1LB_1LE0LF_1RD---` | 85 | 9.57 | 7.57 | 9.74 | 9.84 | 8.73 | hl2-7 9.84 timeout |    | - |
| 389 | 110453 | `1RB0LC_1LC0RE_1LD1LC_1LA1RD_1RF1RB_---0RB` | 85 | 11.46 | 9.95 | 10.23 | 9.8 | 8.54 | ind3-agg-k8 11.46 timeout |    | - |
| 390 | 110703 | `1RB0RA_0RC1LD_0LD0RE_1LB1LE_1RA0LF_0LC---` | 85 | 8.67 | 7.67 | 8.92 | 11.27 | 9.85 | hl2-7 11.27 timeout |    | - |
| 391 | 110862 | `1RB1RF_1LC1RD_1RA1LD_1RE0LA_---0RC_0LC1RB` | 85 | 9.91 | 7.6 | 9.03 | 12.36 | 8.75 | hl2-9 12.36 timeout |    | - |
| 392 | 111009 | `1RB0LB_1RC1LC_1LD1RE_---0LA_1LE0RF_1RA0LF` | 85 | 8.8 | 7.68 | 8.95 | 10.65 | 9.96 | hl2-7 10.65 timeout |    | - |
| 393 | 111043 | `1RB0RA_1RC0RF_1RD1LE_1RE---_1LF1LE_1RA0LE` | 85 | 12.43 | 10.42 | 10.5 | 10.28 | 8.52 | ind3-sel-k12-o0 12.43 timeout |    | - |
| 394 | 111363 | `1RB1LB_1RC1LE_1RD0LF_0LA0RD_---1LD_0LD1LF` | 85 | 9.59 | 7.68 | 9.77 | 8.33 | 10.5 | cas2-k32 10.5 timeout |    | - |
| 395 | 111805 | `1RB---_0RC0RD_1LD1RB_0LE0LC_1RA0LF_1LD1LE` | 85 | 11.48 | 9.79 | 9.95 | 9.81 | 8.52 | ind3-agg-k14 11.48 timeout |    | - |
| 396 | 112145 | `1RB0LB_0RC0LF_1LD1RE_0LA0RB_0RD0RF_0LA---` | 85 | 8.79 | 7.62 | 9.71 | 7.28 | 10.7 | cas2-k60 10.7 timeout |    | - |
| 397 | 112382 | `1RB0RF_1RC0LE_1LD0LC_1RE0RD_1LB0RA_1RC---` | 85 | 9.35 | 7.64 | 9.68 | 8.17 | 9.77 | cas2-k32 9.77 timeout |    | - |
| 398 | 112769 | `1RB0RA_1LC0LE_1RA1LD_0LB1LF_1LD0RC_1LB---` | 85 | 3889.25 | 7.82 | 9.0 | 11.63 | 8.62 | ind3-sel-k3-o1 3889.25 timeout |    | - |
| 399 | 113170 | `1RB1LE_1LC0RA_0RF0LD_1LE1LA_1RC0LB_---1RC` | 85 | 9.86 | 8.14 | 8.97 | 11.4 | 8.59 | hl2-8 11.4 timeout |    | - |
| 400 | 113619 | `1RB1RD_0LC1RA_0RA1LC_1RA1LE_1RF0LD_---0RE` | 85 | 11.58 | 10.1 | 10.07 | 9.97 | 8.58 | ind3-agg-k12 11.58 timeout |    | - |
| 401 | 113677 | `1RB0LE_1RC---_1RD1RE_1LA0RF_0RC0LA_0LC0RB` | 85 | 8.72 | 7.59 | 8.96 | 11.65 | 9.75 | hl2-8 11.65 timeout |    | - |
| 402 | 113824 | `1RB0RE_1LC1RA_1LD0LC_0RE0LA_1RA1RF_0RA---` | 85 | 9.55 | 7.64 | 8.86 | 8.19 | 10.8 | cas2-k60 10.8 timeout |    | - |
| 403 | 114051 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_1LB---` | 85 | 9.88 | 7.59 | 8.97 | 12.29 | 8.61 | hl2-7 12.29 timeout |    | - |
| 404 | 114206 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RB0RF_1RC---` | 85 | 9.57 | 7.57 | 9.87 | 7.73 | 10.63 | cas2-k32 10.63 timeout |    | - |
| 405 | 114265 | `1RB0RA_0LC0RF_0LB1RD_1LE---_1RA0LF_1LE0RC` | 85 | 8.71 | 7.67 | 8.97 | 11.91 | 9.83 | hl2-8 11.91 timeout |    | - |
| 406 | 114464 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_0LA---` | 85 | 9.89 | 7.56 | 8.95 | 12.45 | 8.62 | hl2-7 12.45 timeout |    | - |
| 407 | 114477 | `1RB0RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_0RB---` | 85 | 9.6 | 7.61 | 9.81 | 7.7 | 11.93 | cas2-k32 11.93 timeout |    | - |
| 408 | 115768 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_1RE---` | 85 | 9.85 | 7.62 | 8.96 | 12.44 | 8.63 | hl2-8 12.44 timeout |    | - |
| 409 | 115779 | `1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---` | 85 | 9.6 | 7.59 | 8.97 | 12.61 | 8.64 | hl2-8 12.61 timeout |    | - |
| 410 | 116343 | `1RB1RE_1LC0LE_1RD0LB_0RA1RC_0RC0RF_1RA---` | 85 | 9.69 | 7.76 | 8.95 | 12.91 | 8.73 | hl2-9 12.91 timeout |    | - |
| 411 | 116372 | `1RB0LF_1RC1RB_0RD0RC_1LE1LF_1LD---_0LB1LA` | 85 | 9.68 | 7.8 | 8.93 | 12.41 | 8.77 | hl2-7 12.41 timeout |    | - |
| 412 | 116538 | `1RB1RE_1LC1LD_---1LA_1LB1LE_0RF0RA_1LD1RF` | 85 | 5996.18 | 12.63 | 12.84 | 12.18 | 8.57 | ind3-sel-k2-o0 5996.18 timeout |    | - |
| 413 | 117020 | `1RB1LD_1RC0RC_1LD1RB_1LF0LE_0LA1LE_---1LB` | 85 | 14.25 | 7.66 | 8.99 | 10.74 | 8.58 | ind3-sel-k12-o6 14.25 timeout |    | - |
| 414 | 117456 | `1RB1LE_0RC1RA_0LD0RB_1LA1LF_0LC1RF_---0LA` | 85 | 9.4 | 7.65 | 9.69 | 8.3 | 10.39 | cas2-k32 10.39 timeout |    | - |
| 415 | 117546 | `1RB0RF_0LC---_1LD1LC_1RE0LA_1RA1RD_0RD0RF` | 85 | 8.74 | 7.78 | 9.77 | 10.96 | 8.83 | hl2-7 10.96 timeout |    | - |
| 416 | 118184 | `1RB1LA_1RC0RF_1RD---_0LE1RB_---0LA_1LD1RF` | 85 | 11.38 | 9.9 | 10.14 | 9.51 | 8.59 | ind3-agg-k10 11.38 timeout |    | - |
| 417 | 118323 | `1RB0RF_1LC0RA_0LD0LB_1RD1LE_0RC0RA_1RA---` | 85 | 16.36 | 11.5 | 11.4 | 10.52 | 8.46 | ind3-sel-k2-o1 16.36 timeout |    | - |
| 418 | 119197 | `1RB1LB_0RC0LD_1LD1RE_1RC0LA_1RD1RF_0RD---` | 85 | 2333.31 | 12.2 | 12.18 | 11.86 | 8.57 | ind3-sel-k3-o1 2333.31 timeout |    | - |
| 419 | 119593 | `1RB0RF_1LC---_1RD0LC_0RE0RD_1LF1LC_1LE1RA` | 85 | 5823.45 | 12.38 | 12.82 | 11.92 | 8.46 | ind3-agg-k2 5823.45 timeout |    | - |
| 420 | 120990 | `1RB0RC_1LC0RB_1RE1LD_0LB0LF_---0RA_1LB1LD` | 85 | 9.42 | 7.46 | 9.61 | 8.05 | 8.39 | fs-auto 9.61 timeout |    | - |
| 421 | 121010 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LC---` | 85 | 5875.92 | 12.47 | 12.71 | 12.09 | 8.55 | ind3-sel-k2-o1 5875.92 timeout |    | - |
| 422 | 121862 | `1RB0RE_1RC0RC_1LD---_0LB1LE_1RF0LD_1RA1RF` | 85 | 9.34 | 7.78 | 9.64 | 7.92 | 8.13 | fs-auto 9.64 timeout |    | - |
| 423 | 122192 | `1RB0LE_1LC0RA_1LD0RC_1LE1LF_1LA0LC_0LA---` | 85 | 10.54 | 9.69 | 9.0 | 11.94 | 8.49 | hl2-8 11.94 timeout |    | - |
| 424 | 122390 | `1RB0LD_1RC---_0RD0RE_1LE0RF_0LA0LD_1RD0RB` | 85 | 29.77 | 11.13 | 11.52 | 10.9 | 8.55 | ind3-sel-k14-o0 29.77 timeout |    | - |
| 425 | 122751 | `1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---` | 85 | 9.41 | 7.68 | 9.66 | 8.33 | 8.76 | fs-auto 9.66 timeout |    | - |
| 426 | 123029 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB0LF` | 85 | 8.78 | 7.76 | 9.76 | 10.89 | 8.86 | hl2-7 10.89 timeout |    | - |
| 427 | 123261 | `1RB0LC_0RC0RE_1RD1LF_1LE0RA_0LA0LE_0RB---` | 85 | 9.84 | 7.6 | 9.01 | 12.29 | 8.57 | hl2-7 12.29 timeout |    | - |
| 428 | 123390 | `1RB0RE_1LC0RA_1RE1LD_0LB0LF_1RA1RA_0LD---` | 85 | 9.45 | 7.61 | 9.84 | 10.11 | 10.72 | cas2-k32 10.72 timeout |    | - |
| 429 | 123915 | `1RB0LC_1RC1RA_1RD0RF_0LE---_1LA1LE_0RA0RF` | 85 | 8.76 | 7.76 | 9.74 | 10.98 | 8.8 | hl2-7 10.98 timeout |    | - |
| 430 | 124060 | `1RB1RF_0RC0RE_0RD1RA_1LE0LA_1LB0LD_0RD---` | 85 | 9.94 | 7.82 | 9.02 | 11.77 | 8.72 | hl2-7 11.77 timeout |    | - |
| 431 | 124153 | `1RB0LC_1LA1RD_1LA1LF_0RE---_1RA1RE_0RB0LA` | 85 | 9.4 | 7.64 | 9.76 | 10.07 | 8.78 | hl2-7 10.07 timeout |    | - |
| 432 | 124651 | `1RB0LF_1LC0RE_0LD1LC_1LA---_0RB1RA_1LC1LF` | 85 | 11.53 | 7.64 | 8.95 | 9.26 | 8.52 | ind3-sel-k10-o9 11.53 timeout |    | - |
| 433 | 124655 | `1RB1LC_1LA1RB_1LD0LA_1RE1RD_---1RF_1LB0RF` | 85 | 8.84 | 7.63 | 9.72 | 7.73 | 11.32 | cas2-k32 11.32 timeout |    | - |
| 434 | 124869 | `1RB0LA_1RC1RA_1RD1RE_1LC---_0RB1LF_1RA0LE` | 85 | 9.41 | 7.69 | 9.64 | 8.17 | 8.53 | fs-auto 9.64 timeout |    | - |
| 435 | 124880 | `1RB0RD_1LC1RE_1LD0LC_0LE0LC_0RA0RF_1RA---` | 85 | 8.89 | 7.7 | 8.84 | 9.3 | 10.4 | cas2-k60 10.4 timeout |    | - |
| 436 | 125234 | `1RB0LD_1LC1RE_1LF0RA_1LA1LD_1RC0RE_---1LC` | 85 | 9.57 | 7.61 | 9.75 | 8.94 | 10.14 | cas2-k48 10.14 timeout |    | - |
| 437 | 125689 | `1RB0LF_1LC0LA_---1RD_1RF1RE_1LF1RD_1LB0RE` | 85 | 8.71 | 7.6 | 8.97 | 11.32 | 9.65 | hl2-8 11.32 timeout |    | - |
| 438 | 125786 | `1RB0RA_1RC1RF_1LD0LC_1RA1LE_1RA0LC_---0RD` | 85 | 12.54 | 7.67 | 8.94 | 9.69 | 8.54 | ind3-sel-k12-o11 12.54 timeout |    | - |
| 439 | 126068 | `1RB0LC_1RC1RA_1RD0RF_0LE---_1LA1LE_0RA1LD` | 85 | 9.42 | 7.71 | 9.76 | 8.16 | 8.6 | fs-auto 9.76 timeout |    | - |
| 440 | 126070 | `1RB1LB_1RC1LD_1LA1RE_1RD0LA_0RB0RF_0RA---` | 85 | 8.74 | 7.6 | 8.97 | 12.76 | 9.67 | hl2-8 12.76 timeout |    | - |
| 441 | 126123 | `1RB0RB_1LC---_0LA1LD_1RE0LC_1RF1RE_1RA0RD` | 85 | 9.36 | 7.62 | 9.66 | 7.91 | 8.18 | fs-auto 9.66 timeout |    | - |
| 442 | 126128 | `1RB1LC_1LC0RF_0LF1LD_0LE---_1RF1LC_1LE0RA` | 85 | 17.48 | 7.78 | 9.0 | 11.8 | 8.55 | ind3-sel-k12-o0 17.48 timeout |    | - |
| 443 | 126204 | `1RB0LC_1LA0RD_0LD1LF_0RE0RA_1LB1RE_0LB---` | 85 | 9.66 | 7.73 | 8.96 | 12.02 | 8.71 | hl2-7 12.02 timeout |    | - |
| 444 | 126530 | `1RB0RE_1LC0RA_1LA1LD_1LA---_0RF0LB_0LD1RE` | 85 | 9.87 | 7.84 | 9.0 | 10.72 | 8.72 | hl2-7 10.72 timeout |    | - |
| 445 | 127123 | `1RB0RE_1LC0RA_1RF0RD_---1LE_0LB1LE_1LE1RC` | 85 | 9.67 | 7.76 | 9.08 | 12.82 | 8.64 | hl2-7 12.82 timeout |    | - |
| 446 | 127566 | `1RB0LD_0RC0LE_1RD1RA_0RE1RF_1LF0RC_0LA---` | 85 | 8.8 | 7.68 | 9.76 | 11.39 | 8.95 | hl2-7 11.39 timeout |    | - |
| 447 | 127908 | `1RB1LB_1LC0LD_---1LD_1RE0LA_0RF1RD_1RA1RE` | 85 | 9.38 | 7.61 | 9.76 | 10.25 | 8.74 | hl2-7 10.25 timeout |    | - |
| 448 | 127983 | `1RB1RD_1LC0RE_1LD1LC_1RA0LB_0RD0RF_0LC---` | 85 | 8.78 | 7.75 | 9.77 | 11.17 | 8.76 | hl2-8 11.17 timeout |    | - |
| 449 | 128126 | `1RB0LB_0RC0LD_1LD1RE_0LA0RF_0RD0LC_0RC---` | 85 | 8.76 | 7.65 | 9.71 | 7.26 | 10.73 | cas2-k60 10.73 timeout |    | - |
| 450 | 128426 | `1RB---_0LC0RB_1RA1LD_1LE1LF_1LB0LF_0RC0LA` | 85 | 8.82 | 7.64 | 9.69 | 7.77 | 10.12 | cas2-k48 10.12 timeout |    | - |
| 451 | 128933 | `1RB0LF_1LC0RD_1LA1LC_---0RE_0RB1RA_1LC1LF` | 85 | 11.5 | 7.76 | 8.98 | 8.81 | 8.46 | ind3-agg-k12 11.5 timeout |    | - |
| 452 | 129533 | `1RB0RE_1LC1LF_1RA1LD_0LB---_1RF1LE_0LB0RA` | 85 | 13.76 | 7.75 | 8.98 | 11.64 | 8.5 | ind3-agg-k12 13.76 timeout |    | - |
| 453 | 129771 | `1RB0LF_0LC0RE_0RA1LD_1LB0LD_0RA1RC_1LA---` | 85 | 9.73 | 7.65 | 8.97 | 12.22 | 8.68 | hl2-8 12.22 timeout |    | - |
| 454 | 129887 | `1RB1RA_1LC0LF_1RA1LD_1LB1LE_0LC0RD_---0RA` | 85 | 9.42 | 7.61 | 9.74 | 8.17 | 8.48 | fs-auto 9.74 timeout |    | - |
| 455 | 129932 | `1RB0LF_1RC0RB_0RD0RA_1RE1LE_1RF---_1LA1LF` | 85 | 12.17 | 10.54 | 10.67 | 10.27 | 8.51 | ind3-sel-k12-o6 12.17 timeout |    | - |
| 456 | 130046 | `1RB0RA_1RC0RC_1LD0LE_1RA1LC_1LC0LF_0LC---` | 85 | 9.42 | 7.7 | 9.85 | 8.84 | 11.08 | cas2-k48 11.08 timeout |    | - |
| 457 | 130302 | `1RB---_1LC0LC_1RD1LB_1LE1RD_0LA1LF_1LD0RF` | 85 | 8.89 | 7.65 | 9.83 | 12.86 | 8.91 | hl2-9 12.86 timeout |    | - |
| 458 | 130321 | `1RB---_0LC0RB_1RA1LD_0RD1LE_1LF0LA_1LB0LE` | 85 | 8.81 | 7.62 | 9.68 | 7.78 | 10.11 | cas2-k48 10.11 timeout |    | - |
| 459 | 130861 | `1RB1LA_1LC0RE_1LF1LD_1RE0LC_1LB1RA_---0LA` | 85 | 8.82 | 7.65 | 8.96 | 12.47 | 9.67 | hl2-8 12.47 timeout |    | - |
| 460 | 131324 | `1RB1RF_1RC0RB_0RD1LF_1LE1RE_1LA---_1RA0LC` | 85 | 11.9 | 9.91 | 10.24 | 10.02 | 8.54 | ind3-agg-k12 11.9 timeout |    | - |
| 461 | 131775 | `1RB0RE_1LC0RD_1LD0LD_1RA0LC_1RA1RF_1RA---` | 85 | 9.72 | 7.9 | 9.0 | 11.98 | 8.64 | hl2-8 11.98 timeout |    | - |
| 462 | 131953 | `1RB0RA_0LC0RE_1LE1LD_0LE---_1LF0LC_1RA1LE` | 85 | 9.43 | 7.64 | 9.81 | 7.76 | 11.65 | cas2-k60 11.65 timeout |    | - |
| 463 | 131976 | `1RB0LF_1RC0RB_1LD0RA_0LE0LC_1LB1LF_1LD---` | 85 | 14.1 | 11.55 | 11.8 | 11.42 | 8.56 | ind3-agg-k12 14.1 timeout |    | - |
| 464 | 132148 | `1RB1RF_1LC---_1LE1RD_1RA0RC_0LF0LA_0LD0RB` | 85 | 14.64 | 7.69 | 8.84 | 11.02 | 8.76 | ind3-agg-k14 14.64 timeout |    | - |
| 465 | 132224 | `1RB0RC_1LC1RF_1RE0LD_1LC1LA_---1RD_0RB0RA` | 85 | 12.2 | 8.95 | 9.02 | 12.75 | 8.55 | hl2-8 12.75 timeout |    | - |
| 466 | 132322 | `1RB---_1LC1RE_0LD0LC_1RD0RB_1RF0RB_0LF1RA` | 85 | 9.67 | 7.65 | 9.88 | 8.31 | 11.98 | cas2-k32 11.98 timeout |    | - |
| 467 | 132695 | `1RB1RE_1LC1LA_1RA0LD_1LC0LE_0LF0RA_---1RC` | 85 | 11.71 | 7.62 | 8.78 | 10.57 | 8.73 | ind3-sel-k14-o7 11.71 timeout |    | - |
| 468 | 132708 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_0LD---` | 85 | 9.88 | 7.56 | 8.98 | 12.4 | 8.65 | hl2-7 12.4 timeout |    | - |
| 469 | 132972 | `1RB0LD_0RC1RA_1RD1RB_1RE1LE_1LF0LA_---1LA` | 85 | 9.38 | 7.58 | 9.77 | 10.3 | 8.73 | hl2-7 10.3 timeout |    | - |
| 470 | 133227 | `1RB0LE_0RC1RC_0RD1LA_1LD0LA_1LF1LC_---0LA` | 85 | 9.6 | 7.64 | 8.97 | 11.8 | 8.78 | hl2-8 11.8 timeout |    | - |
| 471 | 133258 | `1RB0LB_0RC0LD_1LD1RE_0LA0RB_0RD1RF_1LA---` | 85 | 8.78 | 7.68 | 9.8 | 8.32 | 9.92 | cas2-k32 9.92 timeout |    | - |
| 472 | 133770 | `1RB0LC_1RC0RA_1LD1LA_1RE1LD_---1RF_0RD1RA` | 85 | 8.8 | 7.61 | 8.89 | 10.9 | 11.17 | cas2-k48 11.17 timeout |    | - |
| 473 | 133909 | `1RB0LE_1RC1RB_1LD0RA_1LA1LC_0LC1LF_0RA---` | 85 | 8.73 | 7.77 | 9.76 | 11.07 | 8.72 | hl2-8 11.07 timeout |    | - |
| 474 | 134083 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_0RE---` | 85 | 9.83 | 7.56 | 8.93 | 12.53 | 8.6 | hl2-7 12.53 timeout |    | - |
| 475 | 134427 | `1RB1LC_1LC0RD_0LE1LA_0RF1RA_1LA0LA_---0RB` | 85 | 8.86 | 7.63 | 8.93 | 11.59 | 9.65 | hl2-7 11.59 timeout |    | - |
| 476 | 134470 | `1RB0RF_1LC---_1LF1LD_1RE0LD_0RC0RE_1LC1RA` | 85 | 5763.61 | 12.31 | 12.67 | 11.93 | 8.38 | ind3-sel-k2-o0 5763.61 timeout |    | - |
| 477 | 135173 | `1RB0RE_1LC---_0RA0LD_1LC1LD_1RF0LA_1RC1RE` | 85 | 8.4 | 7.54 | 9.73 | 9.63 | 9.24 | fs-auto 9.73 timeout |    | - |
| 478 | 135376 | `1RB1RD_1LC0RD_1RF1RB_1LE0RA_0LB0LE_---0RC` | 85 | 8.86 | 7.72 | 9.77 | 12.35 | 8.87 | hl2-8 12.35 timeout |    | - |
| 479 | 136111 | `1RB0LE_0RC0RA_1LD0LC_1LA0LB_1RA1LF_---0LC` | 85 | 14.47 | 7.75 | 8.88 | 11.26 | 8.69 | ind3-sel-k12-o11 14.47 timeout |    | - |
| 480 | 136458 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_0RE---` | 85 | 9.89 | 7.61 | 8.99 | 12.73 | 8.67 | hl2-8 12.73 timeout |    | - |
| 481 | 136824 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA1RF_---1RD` | 85 | 13.54 | 7.88 | 8.8 | 10.7 | 8.75 | ind3-sel-k12-o11 13.54 timeout |    | - |
| 482 | 137602 | `1RB0LD_0RC1RA_1LD1RC_1LE0RF_---1LA_1LF0LA` | 85 | 8.73 | 7.68 | 8.84 | 11.61 | 9.99 | hl2-7 11.61 timeout |    | - |
| 483 | 137865 | `1RB1LE_1RC1RA_0LD1RB_1LE1LD_1RF0LA_---0RE` | 85 | 11.64 | 10.1 | 10.05 | 9.88 | 8.56 | ind3-sel-k2-o0 11.64 timeout |    | - |
| 484 | 138104 | `1RB0RA_1LC0RD_0LD0LB_1RA0LE_1LF---_0RD1LB` | 85 | 12.63 | 10.69 | 10.99 | 10.48 | 8.58 | ind3-sel-k12-o11 12.63 timeout |    | - |
| 485 | 139315 | `1RB1RE_1LC0LD_1RA0LD_1LA1LB_0RC1RF_1RC---` | 85 | 9.63 | 7.76 | 8.94 | 12.32 | 8.75 | hl2-8 12.32 timeout |    | - |
| 486 | 139325 | `1RB1RA_1LC1LB_1RE0LD_1RA0LB_---0RF_1RC0RA` | 85 | 11.42 | 9.83 | 10.17 | 9.53 | 8.58 | ind3-sel-k14-o7 11.42 timeout |    | - |
| 487 | 139327 | `1RB1RD_1LC---_1RF0LD_0RE1LC_1RA1RF_1RE0LF` | 85 | 9.35 | 7.74 | 9.66 | 8.17 | 8.5 | fs-auto 9.66 timeout |    | - |
| 488 | 139516 | `1RB---_1RC0LE_0LD0RF_1LB0RE_0RC0LE_1RD1RA` | 85 | 9.37 | 7.7 | 9.72 | 8.33 | 8.56 | fs-auto 9.72 timeout |    | - |
| 489 | 139727 | `1RB1RD_1LC0RE_1LD1LC_1RA0LE_1LC0RF_0RD---` | 85 | 8.77 | 7.77 | 9.77 | 11.15 | 8.78 | hl2-7 11.15 timeout |    | - |
| 490 | 139893 | `1RB0LF_1RC1RB_1RD0RA_1RE0RE_1LF---_0LD1LA` | 85 | 9.39 | 7.78 | 9.66 | 7.92 | 8.07 | fs-auto 9.66 timeout |    | - |
| 491 | 139962 | `1RB0RD_1RC0RE_1RD1LB_0LE0RF_1RA0LD_1LD---` | 85 | 9.37 | 7.66 | 9.71 | 8.07 | 8.38 | fs-auto 9.71 timeout |    | - |
| 492 | 140043 | `1RB1LA_1LC0RE_---0LD_1RE0LF_1RA1RE_1LA0LB` | 85 | 11.48 | 9.44 | 9.88 | 9.72 | 8.55 | ind3-agg-k14 11.48 timeout |    | - |
| 493 | 140108 | `1RB---_1RC0RD_1RD1RA_1LE1RB_0LF0LE_1RF0RD` | 85 | 9.48 | 7.57 | 9.86 | 7.79 | 11.79 | cas2-k32 11.79 timeout |    | - |
| 494 | 140963 | `1RB0LF_1LC1RF_---1LD_0LE0LB_0RA0LA_0RA1RB` | 85 | 8.82 | 7.8 | 9.78 | 12.08 | 8.79 | hl2-7 12.08 timeout |    | - |
| 495 | 141118 | `1RB1RA_1LC0RC_1RE0LD_0RE0LF_1RA---_1RB1LF` | 85 | 12.11 | 10.23 | 10.58 | 10.62 | 8.47 | ind3-sel-k12-o6 12.11 timeout |    | - |
| 496 | 141594 | `1RB0LD_1LC1RD_0LE1LA_0RB1RD_---0LF_1RA1LF` | 85 | 12.09 | 10.27 | 10.6 | 10.64 | 8.53 | ind3-sel-k12-o11 12.09 timeout |    | - |
| 497 | 141950 | `1RB0LD_1RC1RF_1LA0RA_0LA0LE_1LD1LA_0RB---` | 85 | 4272.81 | 12.48 | 12.5 | 11.87 | 8.55 | ind3-sel-k4-o0 4272.81 timeout |    | - |
| 498 | 142609 | `1RB0RA_1LC0RA_0LF0LD_1LE---_0LC0LB_1LA0RE` | 85 | 12.16 | 9.35 | 9.61 | 10.34 | 8.57 | ind3-sel-k12-o11 12.16 timeout |    | - |
| 499 | 143478 | `1RB0RF_1RC1RE_0LD---_1LE1LD_1RF0RF_0RA0LB` | 85 | 9.57 | 7.63 | 9.65 | 8.46 | 8.64 | fs-auto 9.65 timeout |    | - |
| 500 | 144438 | `1RB1LE_1LC1RE_1LE1LD_1LC0LA_1RF0LA_---0RA` | 85 | 9.71 | 7.69 | 9.0 | 12.19 | 8.74 | hl2-8 12.19 timeout |    | - |
| 501 | 144461 | `1RB1RF_1LC0RF_1LE0LD_1RC0LB_---1RA_1LB1RA` | 85 | 8.75 | 7.65 | 8.97 | 11.32 | 9.66 | hl2-8 11.32 timeout |    | - |
| 502 | 144803 | `1RB1RC_1RC1RB_1LD0RA_1LE1LD_1LF0LC_0LA---` | 85 | 9.4 | 7.84 | 9.78 | 7.91 | 8.05 | fs-auto 9.78 timeout |    | - |
| 503 | 144815 | `1RB0RF_1RC1RF_1LD0LE_---1LC_1RA1LE_1LC1RB` | 85 | 15.34 | 11.95 | 12.13 | 11.14 | 8.55 | ind3-sel-k14-o13 15.34 timeout |    | - |
| 504 | 144929 | `1RB---_1RC1RB_1LD0RB_1LE0LD_0LF0LC_1LA1RA` | 85 | 12.05 | 10.45 | 10.38 | 10.11 | 8.47 | ind3-sel-k12-o11 12.05 timeout |    | - |
| 505 | 144992 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0LE1RF_0RA---` | 85 | 9.68 | 7.65 | 8.98 | 12.41 | 8.73 | hl2-9 12.41 timeout |    | - |
| 506 | 145349 | `1RB0RC_1LC0RE_0LD0LB_1RA1LE_1LB1RF_---0RD` | 85 | 8.99 | 7.63 | 9.98 | 8.29 | 11.95 | cas2-k48 11.95 timeout |    | - |
| 507 | 145615 | `1RB0RE_1LC0RA_0LD1LB_1LA1LE_0LB0LF_1LD---` | 85 | 9.74 | 7.85 | 8.99 | 13.12 | 8.76 | hl2-7 13.12 timeout |    | - |
| 508 | 145825 | `1RB0LE_1LB1RC_0RF0RD_1RE0LA_1LA1RE_---0RB` | 85 | 8.85 | 7.62 | 8.98 | 11.88 | 9.7 | hl2-8 11.88 timeout |    | - |
| 509 | 147101 | `1RB0LF_0LC1LB_0RD1LA_1RE0RA_---1RD_1RC1LF` | 85 | 9.67 | 7.67 | 8.97 | 11.79 | 8.69 | hl2-7 11.79 timeout |    | - |
| 510 | 147121 | `1RB1LC_1LA---_1LD0LA_1RE0LE_0RF1RE_1LB1RD` | 85 | 9.62 | 7.57 | 8.97 | 12.74 | 8.69 | hl2-9 12.74 timeout |    | - |
| 511 | 147183 | `1RB1RF_1LC0RB_1RD0LC_1LE1RA_0RC1LB_---1RE` | 85 | 9.39 | 7.62 | 9.77 | 9.48 | 9.4 | fs-auto 9.77 timeout |    | - |
| 512 | 147335 | `1RB1RC_1LC0LF_1RF0LD_0RE1LB_1RC---_1LD0RA` | 85 | 8.75 | 7.7 | 9.77 | 11.98 | 8.9 | hl2-8 11.98 timeout |    | - |
| 513 | 147837 | `1RB0LF_0RC0RB_1LC1LD_1RE0RD_---0RA_1LA0LF` | 85 | 9.99 | 7.85 | 8.95 | 12.18 | 8.68 | hl2-8 12.18 timeout |    | - |
| 514 | 147851 | `1RB1RA_1RC1LB_1LD0RA_---0LE_1LC0LF_1RE0LB` | 85 | 12.15 | 10.52 | 10.65 | 10.6 | 8.54 | ind3-agg-k14 12.15 timeout |    | - |
| 515 | 148028 | `1RB1LC_1LA1RD_1LA0LA_1LD0RE_0RF1RB_---0RC` | 85 | 9.45 | 7.58 | 9.63 | 8.2 | 10.11 | cas2-k32 10.11 timeout |    | - |
| 516 | 148224 | `1RB1RD_1LC0LC_1RD1LB_1RF0RE_0RA1RE_---1RB` | 85 | 14.29 | 7.66 | 9.0 | 11.31 | 8.53 | ind3-sel-k12-o6 14.29 timeout |    | - |
| 517 | 149024 | `1RB1RD_1LC0RD_1RE0LD_0RE0LF_0LB0RA_0LC---` | 85 | 9.43 | 7.68 | 9.69 | 8.33 | 10.08 | cas2-k32 10.08 timeout |    | - |
| 518 | 149064 | `1RB0LD_0RC1RA_1RD1RF_1LA0LE_0RA0LC_0RA---` | 85 | 8.76 | 7.67 | 9.81 | 12.57 | 8.92 | hl2-9 12.57 timeout |    | - |
| 519 | 149506 | `1RB1LB_1LC0RE_0LE0LD_0LC---_1LA0RF_1RE1LC` | 85 | 8.9 | 7.73 | 9.76 | 12.23 | 8.83 | hl2-9 12.23 timeout |    | - |
| 520 | 149707 | `1RB1RF_1LC1LF_0RE1LD_0LB1LD_---1RC_1RA0RD` | 85 | 11.01 | 7.78 | 9.0 | 11.12 | 8.74 | hl2-7 11.12 timeout |    | - |
| 521 | 149962 | `1RB0LC_1LC0RE_1RA1LD_1LA1LC_1RF0RA_---0LA` | 85 | 8.75 | 7.65 | 8.96 | 11.27 | 9.71 | hl2-7 11.27 timeout |    | - |
| 522 | 150065 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RF0LE_1RA---` | 85 | 8.79 | 7.6 | 9.87 | 9.28 | 10.69 | cas2-k48 10.69 timeout |    | - |
| 523 | 151599 | `1RB1RE_1RC0LD_1LB---_1RA1LD_1RA0RF_1RE0LC` | 85 | 8.77 | 7.68 | 8.92 | 10.57 | 9.72 | hl2-9 10.57 timeout |    | - |
| 524 | 151747 | `1RB1RC_1LC1LC_1RE0LD_1LB1RF_---1RA_0RD1RD` | 85 | 8.92 | 7.74 | 9.79 | 12.14 | 8.96 | hl2-8 12.14 timeout |    | - |
| 525 | 151878 | `1RB1RF_0LC0RF_1RD1LC_---0LE_0RC1LF_1RA0LE` | 85 | 11.6 | 9.91 | 10.05 | 9.85 | 8.47 | ind3-agg-k14 11.6 timeout |    | - |
| 526 | 152108 | `1RB1RA_1LC0RE_1LE0LD_0LB1LB_1RA0LF_1LD---` | 85 | 8.77 | 7.67 | 8.96 | 11.57 | 9.73 | hl2-7 11.57 timeout |    | - |
| 527 | 152404 | `1RB0LD_1LC0RE_---1LD_1LE1LA_1RA0LF_1LC1RE` | 85 | 9.38 | 7.59 | 9.57 | 7.94 | 8.39 | fs-auto 9.57 timeout |    | - |
| 528 | 152765 | `1RB1RA_0LC0RA_1RC1LD_0LB1LE_1LF0RC_---0LD` | 85 | 10.86 | 7.77 | 9.0 | 11.89 | 8.54 | hl2-7 11.89 timeout |    | - |
| 529 | 152797 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RC---` | 85 | 9.54 | 7.64 | 9.87 | 7.7 | 11.94 | cas2-k32 11.94 timeout |    | - |
| 530 | 152969 | `1RB0RE_1LC1RD_1LA0LC_0RA1RF_1RD0LB_1RA---` | 85 | 3876.64 | 7.79 | 9.0 | 11.26 | 8.67 | ind3-sel-k6-o0 3876.64 timeout |    | - |
| 531 | 153488 | `1RB0LF_1LC0RC_1RA1LD_0RB0LE_1LC0LB_---1LA` | 85 | 8.9 | 7.73 | 9.77 | 12.15 | 8.82 | hl2-8 12.15 timeout |    | - |
| 532 | 154101 | `1RB1RF_1LC0LB_1RE1LD_1RE0LB_1RA0RE_---0RC` | 85 | 13.39 | 7.74 | 9.0 | 10.77 | 8.57 | ind3-agg-k12 13.39 timeout |    | - |
| 533 | 154458 | `1RB0LB_1RC1LE_1LD0RF_---1LB_0LA0LC_1LB1RA` | 85 | 9.41 | 7.7 | 9.68 | 8.17 | 9.55 | fs-auto 9.68 timeout |    | - |
| 534 | 154700 | `1RB1RE_0LC1RF_---1LD_1LE0LD_1LA1LB_1RF0RA` | 85 | 9.61 | 7.87 | 8.9 | 11.45 | 8.78 | hl2-7 11.45 timeout |    | - |
| 535 | 154944 | `1RB0RA_1LC1RA_0LD1LD_0LE0LC_1LA0LF_---1LC` | 85 | 14.94 | 12.79 | 12.75 | 11.9 | 8.56 | ind3-sel-k8-o7 14.94 timeout |    | - |
| 536 | 155226 | `1RB0LD_1RC1RA_1LD0RB_1LE1LA_1RF0RC_---1RE` | 85 | 5954.98 | 12.69 | 12.9 | 11.9 | 8.56 | ind3-agg-k2 5954.98 timeout |    | - |
| 537 | 155590 | `1RB0RB_1LC0LE_1RD1LB_1RA0RD_1LB0LF_0LB---` | 85 | 8.84 | 7.71 | 9.81 | 8.29 | 10.87 | cas2-k60 10.87 timeout |    | - |
| 538 | 155803 | `1RB1RA_1RC0RF_1RD0RD_1LE---_0LC1LF_1RA0LE` | 85 | 9.39 | 7.79 | 9.67 | 7.94 | 8.14 | fs-auto 9.67 timeout |    | - |
| 539 | 155900 | `1RB0LC_1RC1RA_1LD0RE_1LA1LD_0RA0RF_0LD---` | 85 | 8.76 | 7.8 | 9.78 | 11.2 | 8.81 | hl2-7 11.2 timeout |    | - |
| 540 | 156554 | `1RB0RC_1LC1LA_1RD0LB_1RE1RC_1RA0RF_1RC---` | 85 | 9.45 | 7.73 | 9.74 | 8.52 | 8.76 | fs-auto 9.74 timeout |    | - |
| 541 | 156951 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_1LB---` | 85 | 9.9 | 7.68 | 9.04 | 12.51 | 8.69 | hl2-8 12.51 timeout |    | - |
| 542 | 157319 | `1RB0RB_1LC1RA_0LE1LD_0RE1LF_---1LA_1LD0LC` | 85 | 14.39 | 12.36 | 12.75 | 10.99 | 8.59 | ind3-sel-k14-o13 14.39 timeout |    | - |
| 543 | 157488 | `1RB1LD_1RC1RF_1LA1RD_1RE0LB_---0RA_0LA1RC` | 85 | 9.78 | 7.69 | 8.97 | 12.41 | 8.77 | hl2-9 12.41 timeout |    | - |
| 544 | 157503 | `1RB0RB_1LC1RA_0LF0LD_1LE1RB_1RA1LC_---1LA` | 85 | 8.92 | 7.75 | 9.76 | 12.03 | 8.87 | hl2-7 12.03 timeout |    | - |
| 545 | 157647 | `1RB0RD_1LC0RA_1LA0LB_1RE0LC_1LD1RF_0RB---` | 85 | 10.75 | 9.64 | 9.04 | 11.65 | 8.61 | hl2-7 11.65 timeout |    | - |
| 546 | 157718 | `1RB1RE_1RC0RF_0LD---_1LE1LD_1RA0LB_0RE1LC` | 85 | 9.39 | 7.76 | 9.76 | 8.19 | 8.61 | fs-auto 9.76 timeout |    | - |
| 547 | 158007 | `1RB1LE_1RC0RD_1LD0RE_0LA0LC_1LC1RF_---0RA` | 85 | 9.83 | 7.67 | 8.79 | 8.34 | 11.82 | cas2-k48 11.82 timeout |    | - |
| 548 | 159080 | `1RB1RB_1LC0RE_---1LD_0RA1LB_1RA1LF_0LE1LE` | 85 | 8.87 | 7.77 | 8.96 | 12.08 | 9.66 | hl2-9 12.08 timeout |    | - |
| 549 | 159355 | `1RB1LA_0LC0RE_1LD1LB_1RE1LF_1RC0RA_0RC---` | 85 | 9.89 | 7.77 | 8.98 | 12.58 | 8.7 | hl2-9 12.58 timeout |    | - |
| 550 | 159639 | `1RB0LC_0RC0RB_1LD0RE_0LE1LF_1LA0LB_0LB---` | 85 | 9.88 | 7.64 | 8.98 | 12.73 | 8.67 | hl2-8 12.73 timeout |    | - |
| 551 | 159749 | `1RB1LE_1RC0RB_1LD1RC_1LA1LE_1LF0LA_1LC---` | 85 | 9.46 | 7.57 | 9.71 | 8.6 | 10.39 | cas2-k32 10.39 timeout |    | - |
| 552 | 160156 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LA---` | 85 | 5958.49 | 12.5 | 12.7 | 12.05 | 8.55 | ind3-sel-k2-o0 5958.49 timeout |    | - |
| 553 | 160345 | `1RB0LE_0RC1RA_1RD0RF_0LE1LD_1RA1LC_---0RE` | 85 | 8.76 | 7.81 | 9.76 | 10.92 | 8.94 | hl2-8 10.92 timeout |    | - |
| 554 | 161169 | `1RB1RD_0RC0RD_0LD1LE_1LC0RB_1LF---_1LA0LE` | 85 | 8.79 | 7.64 | 9.01 | 10.12 | 10.04 | hl2-7 10.12 timeout |    | - |
| 555 | 162010 | `1RB1RF_1RC0RF_0RD0LC_1LE1RA_1LC---_0LD0RE` | 85 | 8.86 | 7.7 | 9.89 | 7.71 | 11.24 | cas2-k48 11.24 timeout |    | - |
| 556 | 162473 | `1RB0LC_1LA1RE_1LD1RE_1RE0LA_0RA1RF_0RB---` | 85 | 18.59 | 7.82 | 9.02 | 11.98 | 8.61 | ind3-sel-k9-o0 18.59 timeout |    | - |
| 557 | 162730 | `1RB1LA_1RC0LD_1LB0RE_0LA0LC_0RD1RF_0RB---` | 85 | 9.84 | 7.82 | 9.03 | 12.48 | 8.67 | hl2-7 12.48 timeout |    | - |
| 558 | 163183 | `1RB1LA_1LC1RD_1LA0LC_1RE0RB_1RF1RC_1RA---` | 85 | 9.45 | 7.68 | 9.79 | 8.4 | 10.77 | cas2-k32 10.77 timeout |    | - |
| 559 | 163594 | `1RB1LD_1RC0RB_1LA1RC_1LE0LA_1LF---_1LC---` | 85 | 9.48 | 7.7 | 9.88 | 8.37 | 10.96 | cas2-k32 10.96 timeout |    | - |
| 560 | 163738 | `1RB0LD_0RC0RF_1LD0RB_1LE---_0LA0LB_0LE0RA` | 85 | 8.75 | 7.73 | 9.02 | 11.85 | 9.84 | hl2-7 11.85 timeout |    | - |
| 561 | 164326 | `1RB0RB_0LC0RA_1LE1LD_0LE---_1LF0LC_1RA1LB` | 85 | 11.75 | 10.01 | 10.17 | 9.2 | 8.61 | ind3-sel-k14-o13 11.75 timeout |    | - |
| 562 | 164391 | `1RB1LD_1RC0LA_0RD1RB_1RE0RF_0LA1LE_---0RA` | 85 | 8.8 | 7.77 | 9.0 | 10.89 | 9.58 | hl2-8 10.89 timeout |    | - |
| 563 | 164766 | `1RB0LC_0RC1RF_1RD0RE_1LE0RA_0LA0LE_1LD---` | 85 | 9.86 | 7.67 | 9.0 | 12.45 | 8.62 | hl2-7 12.45 timeout |    | - |
| 564 | 164904 | `1RB0LA_1RC---_0LD1RD_0RB0RE_0RF0LD_1LF0LA` | 85 | 9.19 | 7.63 | 9.58 | 7.99 | 8.43 | fs-auto 9.58 timeout |    | - |
| 565 | 165234 | `1RB0LF_1LC1RA_0RE0RD_---1LE_1LF1RC_1LC1LA` | 85 | 15.16 | 12.61 | 12.61 | 11.81 | 8.57 | ind3-sel-k14-o0 15.16 timeout |    | - |
| 566 | 165799 | `1RB---_1RC0LE_1RD1RF_1LB0LB_0RD0LD_0RC0RA` | 85 | 9.84 | 7.71 | 9.0 | 12.29 | 8.76 | hl2-7 12.29 timeout |    | - |
| 567 | 166072 | `1RB0LD_0RC---_0LD0RF_1LE1LD_0LA0RD_0RB1RA` | 85 | 11.45 | 7.81 | 8.99 | 8.96 | 8.54 | ind3-sel-k12-o0 11.45 timeout |    | - |
| 568 | 166286 | `1RB1LB_1RC0RD_0LA1RE_0RF1LC_1LA0RB_---1LC` | 85 | 9.61 | 7.68 | 8.87 | 11.49 | 8.9 | hl2-8 11.49 timeout |    | - |
| 569 | 166535 | `1RB0RD_0RC1RE_1RD0LA_1LE1LC_1RF0LD_---0RA` | 85 | 9.74 | 7.83 | 9.0 | 13.02 | 8.75 | hl2-7 13.02 timeout |    | - |
| 570 | 166700 | `1RB1LC_1LA0RE_0LD---_1RE0LF_1RF0RD_1LD0LB` | 85 | 11.18 | 9.28 | 8.98 | 12.03 | 8.53 | hl2-7 12.03 timeout |    | - |
| 571 | 166820 | `1RB1RA_1RC1LB_1LD0RA_1LB0LE_1LF1LD_---0LD` | 85 | 11.46 | 9.89 | 10.13 | 9.85 | 8.55 | ind3-sel-k12-o6 11.46 timeout |    | - |
| 572 | 167030 | `1RB1RE_1RC0RF_1LD1RA_1LB1LD_1RC0RC_---0LD` | 85 | 9.39 | 7.67 | 9.69 | 7.89 | 8.39 | fs-auto 9.69 timeout |    | - |
| 573 | 167198 | `1RB1LC_1RC0LD_1LA0RB_1LB1LE_1RF0LA_---0RE` | 85 | 14.36 | 12.28 | 12.39 | 11.71 | 8.57 | ind3-sel-k6-o0 14.36 timeout |    | - |
| 574 | 168016 | `1RB1RA_1RC1LB_0LD0RA_1RF1LE_---1LF_1LC0LF` | 85 | 9.71 | 7.59 | 9.77 | 7.7 | 9.39 | fs-auto 9.77 timeout |    | - |
| 575 | 168729 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA1RF_0LD---` | 85 | 9.88 | 7.59 | 8.95 | 12.53 | 8.69 | hl2-8 12.53 timeout |    | - |
| 576 | 168752 | `1RB---_0RC1RC_1RD0LE_1RE0RB_1LF0RA_1LC1LF` | 85 | 8.74 | 7.7 | 8.97 | 11.38 | 9.72 | hl2-7 11.38 timeout |    | - |
| 577 | 168919 | `1RB0LD_1LC1RE_1LA1RC_1RA0LC_0RF---_0LD1RB` | 85 | 8.77 | 7.63 | 8.95 | 12.11 | 9.59 | hl2-7 12.11 timeout |    | - |
| 578 | 169745 | `1RB0LA_1LC1RF_---1LD_1RE0LA_1RA0RB_1RE0RF` | 85 | 9.77 | 7.65 | 8.95 | 8.96 | 8.55 | ind3-sel-k12-o0 9.77 timeout |    | - |
| 579 | 170561 | `1RB1LD_1LC0RC_0RF1RA_0LE1LA_1RC0LA_---0RB` | 85 | 8.9 | 7.63 | 8.96 | 11.49 | 9.62 | hl2-7 11.49 timeout |    | - |
| 580 | 170624 | `1RB0LC_0RC0RB_1LD0RE_0LE0LF_1LA0LB_0RA---` | 85 | 9.88 | 7.64 | 8.97 | 12.41 | 8.65 | hl2-9 12.41 timeout |    | - |
| 581 | 172044 | `1RB1RD_1RC1RB_1LD0RA_1RA0LE_1LF0LC_---1LE` | 85 | 13.25 | 7.77 | 9.02 | 11.62 | 8.57 | ind3-sel-k12-o11 13.25 timeout |    | - |
| 582 | 172498 | `1RB0RC_1LC0RD_0LD0LC_1RE0LA_0RA0RF_1RD---` | 85 | 9.87 | 7.56 | 8.98 | 12.45 | 8.69 | hl2-9 12.45 timeout |    | - |
| 583 | 172963 | `1RB1RD_1LC0LC_0RD0LB_1RF0LE_0RD---_0RA1RC` | 85 | 9.38 | 7.7 | 9.7 | 8.2 | 9.47 | fs-auto 9.7 timeout |    | - |
| 584 | 173393 | `1RB0RC_1LC0RB_1LD0LD_1RA1LE_---0LF_1LB1LF` | 85 | 8.74 | 7.62 | 8.83 | 10.69 | 9.59 | hl2-7 10.69 timeout |    | - |
| 585 | 173433 | `1RB0LE_1RC0LB_1RD0RC_1LA1RC_---1LF_1LB1LD` | 85 | 9.57 | 7.69 | 9.0 | 12.04 | 8.72 | hl2-7 12.04 timeout |    | - |
| 586 | 173562 | `1RB0LC_0RC0RF_1RD0RE_1LE0RA_0LA0LE_0LD---` | 85 | 9.86 | 7.62 | 8.72 | 12.41 | 8.66 | hl2-8 12.41 timeout |    | - |
| 587 | 173741 | `1RB1LD_0RC0LF_1LD1RE_0LA0RB_0RD1RB_0LD---` | 85 | 8.84 | 7.69 | 9.74 | 7.51 | 10.63 | cas2-k60 10.63 timeout |    | - |
| 588 | 173888 | `1RB0RD_1RC1LE_1LD---_1RF0LE_1LD1LE_1RA0RF` | 85 | 11.97 | 10.43 | 10.53 | 10.05 | 8.52 | ind3-sel-k12-o6 11.97 timeout |    | - |
| 589 | 174142 | `1RB0LC_1LC0RF_1LD1RC_1LA0RE_1LB1RD_---0RD` | 85 | 9.35 | 7.7 | 9.64 | 7.91 | 8.29 | fs-auto 9.64 timeout |    | - |
| 590 | 174393 | `1RB1LE_0RC---_1RD0LA_1RE0RB_0LA0LF_0LD1LF` | 85 | 10.52 | 7.74 | 9.0 | 12.36 | 8.71 | hl2-8 12.36 timeout |    | - |
| 591 | 174634 | `1RB1RC_1LC1LE_1RA1RD_0RF0RE_1LA0LB_---1RA` | 85 | 5769.5 | 12.39 | 12.69 | 12.05 | 8.6 | ind3-sel-k2-o0 5769.5 timeout |    | - |
| 592 | 175040 | `1RB1RD_1LC0RF_0LA0RA_1LE1RA_---1LB_0RA0LD` | 85 | 9.71 | 7.56 | 8.97 | 12.11 | 8.76 | hl2-9 12.11 timeout |    | - |
| 593 | 175438 | `1RB1RF_0RC1RD_1LC1LA_0LE1RE_1RA0RB_---0LC` | 85 | 9.23 | 7.62 | 9.6 | 7.96 | 8.39 | fs-auto 9.6 timeout |    | - |
| 594 | 175626 | `1RB1RE_1LC0RF_1LA0LD_1LE1LC_0RA0LC_1RA---` | 85 | 9.78 | 7.76 | 8.97 | 12.2 | 8.68 | hl2-8 12.2 timeout |    | - |
| 595 | 175628 | `1RB1RE_1LC1LB_1LE0LD_1LE1LC_0RF1RA_---1RA` | 85 | 850.1 | 12.12 | 12.61 | 12.11 | 8.54 | ind3-sel-k2-o0 850.1 timeout |    | - |
| 596 | 176107 | `1RB1LF_1LC0RD_---1LA_0LA0RE_1LA1RA_1LB0LD` | 85 | 9.84 | 7.71 | 9.0 | 12.67 | 8.58 | hl2-9 12.67 timeout |    | - |
| 597 | 176216 | `1RB1LD_0LC1RC_1RA1RD_1LE0RB_---1LF_0LC0LA` | 85 | 8.88 | 7.64 | 9.74 | 12.31 | 8.86 | hl2-7 12.31 timeout |    | - |
| 598 | 178401 | `1RB1RD_1LC0RE_1LD1LC_1RA0LB_0RD0RF_0RD---` | 85 | 8.74 | 7.69 | 9.76 | 11.06 | 8.78 | hl2-8 11.06 timeout |    | - |
| 599 | 179721 | `1RB1LD_0RC1RC_1RD0RE_0LA0LF_0RF---_1RA1LA` | 85 | 8.81 | 7.64 | 9.75 | 12.45 | 8.96 | hl2-7 12.45 timeout |    | - |
| 600 | 179725 | `1RB0RF_1RC0LD_1RD0RA_1LB1LE_0LB0RE_0RD---` | 85 | 8.9 | 7.73 | 9.74 | 11.86 | 8.85 | hl2-7 11.86 timeout |    | - |
| 601 | 180047 | `1RB1LD_0RC1LE_1RD0LA_1RE0RF_1LF0LC_---1LB` | 85 | 8.84 | 7.67 | 8.93 | 11.94 | 9.63 | hl2-8 11.94 timeout |    | - |
| 602 | 180268 | `1RB1LF_1RC0RA_0RD1RA_1RE1LA_0LA---_1RF0LD` | 85 | 9.75 | 7.76 | 8.83 | 11.9 | 8.72 | hl2-8 11.9 timeout |    | - |
| 603 | 180313 | `1RB0RA_1RC0LC_0LD1RF_1RA1LE_1LD0LB_0RE---` | 85 | 9.36 | 7.7 | 8.74 | 8.78 | 10.82 | cas2-k32 10.82 timeout |    | - |
| 604 | 180438 | `1RB0RE_0LC0RF_1LD1LC_1RA0LD_0RD1RE_---0LB` | 85 | 8.76 | 7.64 | 9.76 | 12.26 | 8.78 | hl2-7 12.26 timeout |    | - |
| 605 | 180739 | `1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD` | 85 | 9.36 | 7.79 | 9.64 | 7.98 | 8.5 | fs-auto 9.64 timeout |    | - |
| 606 | 181043 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA0RF_---0RC` | 85 | 10.94 | 7.83 | 9.14 | 10.93 | 8.69 | ind3-sel-k14-o0 10.94 timeout |    | - |
| 607 | 181063 | `1RB1RB_0LC0LD_0LE1LD_1LB0RE_1RA0RF_1RD---` | 85 | 8.71 | 7.61 | 9.75 | 11.54 | 8.65 | hl2-7 11.54 timeout |    | - |
| 608 | 181655 | `1RB1RA_1LC0RD_1LD1LB_1LE0LF_0RA---_0LB0LE` | 85 | 8.72 | 7.73 | 9.75 | 11.14 | 8.78 | hl2-7 11.14 timeout |    | - |

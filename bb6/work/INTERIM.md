# BB(6) holdout sweep: report (generated 2026-11-22 16:46:27 from `bb6/work/ledger.jsonl`)

* ledger rows (finished jobs): **5116**; wall CPU time summed over jobs: **2.0 h** (2 workers); machines: 608
* phases: S1=4508, T0=608
* job statuses: timeout=5116
* **flags (halts / rigorous non-halt statuses / errors): 0**

## Reach

Machines with at least one exact run: 608 / 608. Furthest exact step count per machine = max over every tool and every parameter set (no extrapolation; `-` = not yet run).

### 40 furthest

| line | db id | machine | furthest steps | tool/cfg | phase | class (T0 growth) | width | exp |
|---|---|---|---|---|---|---|---|---|
| 22 | 6741 | `1RB1LD_1RC0LE_1LA1RE_0LF1LA_1RB0RB_---0LB` | 6.364e+14 | msim/ms-k6-o3 | S1 | sqrt-like (~1/2) | 91287 | 0.4489 |
| 187 | 50378 | `1RB0RB_1LC1RA_1LF0LD_0LE1LD_1LA1LC_---1LA` | 5.472e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 104170 | 0.5455 |
| 99 | 25821 | `1RB0RB_1RC1RA_0LD1LC_0RA1LE_1LF0LC_---1LA` | 3.164e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 93518 | 0.494 |
| 75 | 21328 | `1RB---_1LC0RB_0LD0LC_1RE1RB_1RD1LF_1LA0LE` | 3.084e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 11239437 | 0.4999 |
| 7 | 2090 | `1RB1LE_0RC1RC_0RD0RB_1RE0RF_1LA0LE_---1RB` | 2.264e+14 | msim/ms-k4-o2 | S1 | sqrt-like (~1/2) | 10204512 | 0.4978 |
| 180 | 48788 | `1RB0LB_1LC0RE_1LA1LD_0LC---_0RB0RF_1RE1RB` | 1.924e+14 | msim/ms-k10-o5 | S1 | sqrt-like (~1/2) | 6991735 | 0.4995 |
| 36 | 9785 | `1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA` | 1.881e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 8308259 | 0.4993 |
| 56 | 15252 | `1RB0LF_1LC0LD_1RD1LB_---1RE_0RA1RE_1LA0LE` | 1.752e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 104303 | 0.5091 |
| 186 | 50372 | `1RB0LD_1LC0RA_1RA1LB_1LA1LE_1RF0LC_---0RE` | 1.511e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 6760393 | 0.4841 |
| 103 | 26350 | `1RB---_1RC1LE_0RD0RF_0RE0LA_1LF0LB_1LA1LD` | 1.490e+14 | msim/ms-k6-o3 | S1 | sqrt-like (~1/2) | 46505 | 0.5059 |
| 320 | 89542 | `1RB1LE_0LC0LB_1RD1LC_1RD1RA_1RF0LA_---1RE` | 1.337e+14 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 22149883 | 0.4792 |
| 148 | 38519 | `1RB1RF_1LC1RD_1LA1LC_1RA0RE_1RD1LA_---0LE` | 1.260e+14 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 120436 | 0.4932 |
| 179 | 48709 | `1RB0RE_1LC1LD_0RA0LD_1LB0LA_1RF1RA_---1LB` | 1.093e+14 | msim/ms-k10-o5 | S1 | sqrt-like (~1/2) | 7631516 | 0.4996 |
| 58 | 16113 | `1RB0LC_1RC1RF_1LD0RA_1LE0LD_1RC0LA_0LA---` | 8.159e+13 | msim/ms-k6-o3 | S1 | sqrt-like (~1/2) | 107978 | 0.4985 |
| 118 | 30875 | `1RB0LE_1LC0RD_0RA1LD_0LC1RA_1LF1LA_---1LA` | 6.851e+13 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 87694 | 0.4978 |
| 330 | 92633 | `1RB0LF_1RC0RA_1LD0RB_0LE0LC_0LA0LC_0LB---` | 6.022e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 15423096 | 0.4953 |
| 331 | 92948 | `1RB0RE_1RC---_0RD0RC_1LE1LF_1LD1RA_1RC0LF` | 5.603e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 14254119 | 0.5005 |
| 303 | 82614 | `1RB---_0RC0RB_1LD1LE_1LC1RF_1RB0LE_1RA0RD` | 5.473e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 14344232 | 0.5003 |
| 120 | 31371 | `1RB1LA_0LC0RC_1LE1RD_1RE1RC_1LF0LA_---1LE` | 5.351e+13 | msim/ms-k10-o5 | S1 | sqrt-like (~1/2) | 1396433 | 0.4977 |
| 412 | 116538 | `1RB1RE_1LC1LD_---1LA_1LB1LE_0RF0RA_1LD1RF` | 5.116e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 14259979 | 0.4988 |
| 476 | 134470 | `1RB0RF_1LC---_1LF1LD_1RE0LD_0RC0RE_1LC1RA` | 5.055e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 13950996 | 0.5003 |
| 552 | 160156 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LA---` | 4.696e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 13377542 | 0.4989 |
| 536 | 155226 | `1RB0LD_1RC1RA_1LD0RB_1LE1LA_1RF0RC_---1RE` | 4.679e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 9542464 | 0.5078 |
| 542 | 157319 | `1RB0RB_1LC1RA_0LE1LD_0RE1LF_---1LA_1LD0LC` | 4.509e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 9497062 | 0.4981 |
| 269 | 70977 | `1RB0LE_1RC0RF_0RD0RB_1RE0RC_1LA0LA_1RA---` | 4.489e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 18635443 | 0.5008 |
| 133 | 35069 | `1RB0LC_1LC0RE_1LD1LB_1LA1LD_1RF0RA_---1RE` | 4.092e+13 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 162781 | 0.5039 |
| 112 | 28830 | `1RB1LD_1RC0RA_1LA1RE_0LA0LB_0RB1RF_---1RD` | 4.052e+13 | msim/ms-k10-o5 | S1 | sqrt-like (~1/2) | 1952444 | 0.4683 |
| 104 | 26463 | `1RB0LD_1LC0RD_1LA0LC_1RE0LB_1RB1RF_0LD---` | 3.793e+13 | msim/ms-k6-o3 | S1 | sqrt-like (~1/2) | 103285 | 0.5416 |
| 591 | 174634 | `1RB1RC_1LC1LE_1RA1RD_0RF0RE_1LA0LB_---1RA` | 3.769e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 12145622 | 0.5006 |
| 421 | 121010 | `1RB0LA_0RC0RB_1LD1LA_1LC1RE_1RF0RD_1LC---` | 3.629e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 12042258 | 0.5005 |
| 419 | 119593 | `1RB0RF_1LC---_1RD0LC_0RE0RD_1LF1LC_1LE1RA` | 3.181e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 10887172 | 0.5006 |
| 535 | 154944 | `1RB0RA_1LC1RA_0LD1LD_0LE0LC_1LA0LF_---1LC` | 3.156e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 13434172 | 0.5004 |
| 234 | 65352 | `1RB1RF_1RC0LD_1LB1RA_1RE1LE_0RC0LB_0RB---` | 2.216e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 6687788 | 0.4977 |
| 154 | 40600 | `1RB1RF_1LC0LB_1RE0LD_1LB0RF_0RA0RC_1RE---` | 2.197e+13 | msim/ms-k12-o6 | S1 | sqrt-like (~1/2) | 4645196 | 0.4966 |
| 126 | 32883 | `1RB0RA_1LC0RE_0LD0LB_1LA1LF_1RA0LF_1LC---` | 2.153e+13 | msim/ms-k8-o4 | S1 | sqrt-like (~1/2) | 5394438 | 0.4981 |
| 565 | 165234 | `1RB0LF_1LC1RA_0RE0RD_---1LE_1LF1RC_1LC1LA` | 2.105e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 5093867 | 0.5066 |
| 595 | 175628 | `1RB1RE_1LC1LB_1LE0LD_1LE1LC_0RF1RA_---1RA` | 1.973e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 8171827 | 0.499 |
| 573 | 167198 | `1RB1LC_1RC0LD_1LA0RB_1LB1LE_1RF0LA_---0RE` | 1.912e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 5586005 | 0.5026 |
| 497 | 141950 | `1RB0LD_1RC1RF_1LA0RA_0LA0LE_1LD1LA_0RB---` | 1.896e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 6069249 | 0.4996 |
| 317 | 87254 | `1RB1RE_1LC0RA_1RD0LB_1LB1RC_1LF0RD_---0LE` | 1.695e+13 | fastsim/fs-auto | T0 | sqrt-like (~1/2) | 4460665 | 0.4987 |

### 25 least far (the hardest for every tool)

| line | db id | machine | furthest steps | tool/cfg | class |
|---|---|---|---|---|---|
| 352 | 98225 | `1RB1RF_1LC1RE_0LD0LC_1RD0RB_1RA0RB_1RE---` | 1.762e+09 | fastsim/fs-auto | log-width (counter) |
| 14 | 3919 | `1RB0LA_0RC---_1RD0LE_0LC0RE_1RF0RB_1LA1RD` | 1.862e+09 | fastsim/fs-auto | log-width (counter) |
| 119 | 31128 | `1RB0LC_0LA1RD_1LA0RE_1RE0RF_1LF---_1LB1RF` | 2.097e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 547 | 158007 | `1RB1LE_1RC0RD_1LD0RE_0LA0LC_1LC1RF_---0RA` | 2.248e+09 | fastsim/fs-auto | log-width (counter) |
| 527 | 152404 | `1RB0LD_1LC0RE_---1LD_1LE1LA_1RA0LF_1LC1RE` | 2.265e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 27 | 8646 | `1RB0RD_0LC1LD_1RA1LA_1RE1LB_---0RF_1RA1RF` | 2.282e+09 | fastsim/fs-auto | power 0.58-0.9 |
| 481 | 136824 | `1RB1RC_1LC0RE_1LD0LB_1RA1LC_1RA1RF_---1RD` | 2.315e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 420 | 120990 | `1RB0RC_1LC0RB_1RE1LD_0LB0LF_---0RA_1LB1LD` | 2.332e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 593 | 175438 | `1RB1RF_0RC1RD_1LC1LA_0LE1RE_1RA0RB_---0LC` | 2.366e+09 | fastsim/fs-auto | linear-like (>=0.9) |
| 441 | 126123 | `1RB0RB_1LC---_0LA1LD_1RE0LC_1RF1RE_1RA0RD` | 2.382e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 4 | 1125 | `1RB0RE_1RC0RE_1LD1RB_1LA0LA_1RF0LC_---0RC` | 2.382e+09 | fastsim/fs-auto | power 0.58-0.9 |
| 464 | 132148 | `1RB1RF_1LC---_1LE1RD_1RA0RC_0LF0LA_0LD0RB` | 2.483e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 386 | 108051 | `1RB0LF_1RC0LB_1RD1RB_1RE1RF_1LA---_0RC1LA` | 2.500e+09 | fastsim/fs-auto | log-width (counter) |
| 2 | 696 | `1RB1LB_1LC0RD_0LE1LA_0RF1RA_1LE0LA_---0RB` | 2.517e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 397 | 112382 | `1RB0RF_1RC0LE_1LD0LC_1RE0RD_1LB0RA_1RC---` | 2.584e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 422 | 121862 | `1RB0RE_1RC0RC_1LD---_0LB1LE_1RF0LD_1RA1RF` | 2.600e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 10 | 2968 | `1RB---_0RC1RD_1LD1LF_1LE0RB_1RF1LD_1LA0LC` | 2.600e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 382 | 106785 | `1RB1LD_1RC0RC_1LD0RE_0LB0LA_0RF1LA_---1RC` | 2.617e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 283 | 74982 | `1RB0RD_1LC0RA_1LF1LD_0RE0LC_---1LB_1RB1RC` | 2.634e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 226 | 61234 | `1RB0LE_1LC0RE_0RA0LD_1LA1LF_0LC0RA_0LE---` | 2.651e+09 | fastsim/fs-auto | log-width (counter) |
| 229 | 64598 | `1RB0LD_1RC0RD_1LA0RC_1RE1LB_1LF0LA_---0LE` | 2.668e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 517 | 149024 | `1RB1RD_1LC0RD_1RE0LD_0RE0LF_0LB0RA_0LC---` | 2.684e+09 | fastsim/fs-auto | log-width (counter) |
| 467 | 132695 | `1RB1RE_1LC1LA_1RA0LD_1LC0LE_0LF0RA_---1RC` | 2.684e+09 | fastsim/fs-auto | sqrt-like (~1/2) |
| 266 | 70273 | `1RB1LD_1RC0RB_1LA1LE_1LC0LA_1LF0RD_0LB---` | 2.684e+09 | fastsim/fs-auto | log-width (counter) |
| 24 | 7846 | `1RB0LA_1RC---_0LD1RD_0RA0RE_0RF1RC_1LF0LA` | 2.718e+09 | fastsim/fs-auto | power 0.58-0.9 |

### Distribution of furthest reach

| log10(steps) | machines |
|---|---|
| 9-10 | 394 |
| 10-11 | 80 |
| 11-12 | 72 |
| 12-13 | 15 |
| 13-14 | 34 |
| 14-15 | 13 |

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
| fastsim | 450 |
| hl | 109 |
| msim | 35 |
| cas | 14 |

## Parameters swept (every configuration actually run)

`frac` = median over machines of (steps reached by this config) / (furthest reach on that machine in any phase); `best` = machines where this config tied the furthest reach of all phases; times are the per-job wall limit.

| phase | tool | config | jobs | machines | wall limit s | median log10 steps | median frac of furthest | best on | errors | status counts |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | cas | cas-k12 | 188 | 188 | 1.0 | 8.76 | 0.00814 | 0 | 0 | {'timeout': 188} |
| S1 | cas | cas-k16 | 188 | 188 | 1.0 | 8.83 | 0.0115 | 1 | 0 | {'timeout': 188} |
| S1 | cas | cas-k24 | 188 | 188 | 1.0 | 8.93 | 0.0137 | 13 | 0 | {'timeout': 188} |
| S1 | cas | cas-k4 | 188 | 188 | 1.0 | 8.57 | 0.0048 | 0 | 0 | {'timeout': 188} |
| S1 | cas | cas-k8 | 188 | 188 | 1.0 | 8.63 | 0.00633 | 0 | 0 | {'timeout': 188} |
| S1 | cas | cas-lv3-6-9-p4 | 188 | 188 | 1.0 | 8.31 | 0.00307 | 0 | 0 | {'timeout': 188} |
| S1 | cas | cas-lv4-8-16-p4 | 188 | 188 | 1.0 | 8.39 | 0.00339 | 0 | 0 | {'timeout': 188} |
| S1 | cas | cas-lv6-12-24-p4 | 188 | 188 | 1.0 | 8.42 | 0.00353 | 0 | 0 | {'timeout': 188} |
| S1 | fastsim | fs-block | 188 | 188 | 1.0 | 7.79 | 0.00149 | 0 | 0 | {'timeout': 188} |
| S1 | fastsim | fs-flat2 | 188 | 188 | 1.0 | 8.46 | 0.00335 | 0 | 0 | {'timeout': 188} |
| S1 | fastsim | fs-flat4 | 188 | 188 | 1.0 | 8.73 | 0.0066 | 0 | 0 | {'timeout': 188} |
| S1 | fastsim | fs-flat8 | 188 | 188 | 1.0 | 9.03 | 0.0129 | 0 | 0 | {'timeout': 188} |
| S1 | hl | hl3 | 188 | 188 | 1.0 | 10.75 | 0.572 | 43 | 0 | {'timeout': 188} |
| S1 | hl | hl4 | 188 | 188 | 1.0 | 10.73 | 0.558 | 43 | 0 | {'timeout': 188} |
| S1 | hl | hl5 | 188 | 188 | 1.0 | 10.71 | 0.556 | 30 | 0 | {'timeout': 188} |
| S1 | hl | hl6 | 188 | 188 | 1.0 | 10.70 | 0.49 | 39 | 0 | {'timeout': 188} |
| S1 | msim | ms-k1-o0 | 188 | 188 | 1.0 | 7.83 | 0.000818 | 0 | 0 | {'timeout': 188} |
| S1 | msim | ms-k10-o5 | 187 | 187 | 1.0 | 8.87 | 0.0167 | 5 | 0 | {'timeout': 187} |
| S1 | msim | ms-k12-o6 | 187 | 187 | 1.0 | 9.02 | 0.0476 | 23 | 0 | {'timeout': 187} |
| S1 | msim | ms-k2-o0 | 188 | 188 | 1.0 | 8.18 | 0.00358 | 0 | 0 | {'timeout': 188} |
| S1 | msim | ms-k3-o1 | 188 | 188 | 1.0 | 8.34 | 0.00283 | 0 | 0 | {'timeout': 188} |
| S1 | msim | ms-k4-o2 | 188 | 188 | 1.0 | 8.50 | 0.00939 | 2 | 0 | {'timeout': 188} |
| S1 | msim | ms-k6-o3 | 187 | 187 | 1.0 | 8.66 | 0.0149 | 4 | 0 | {'timeout': 187} |
| S1 | msim | ms-k8-o4 | 187 | 187 | 1.0 | 8.79 | 0.0209 | 2 | 0 | {'timeout': 187} |
| T0 | fastsim | fs-auto | 608 | 608 | 4.0 | 9.57 | 1 | 450 | 0 | {'timeout': 608} |

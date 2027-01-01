# Session 15: rule prover with group blocks and exact/formula exponents, sweep X1_rulex

## Result
| | before | after |
|---|---|---|
| decided (of 389,503) | 107,618 | **108,749** |
| halting | 8,924 | **8,948** (+24) |
| non-halting | 98,694 | **99,801** (+1,107) |
| **remaining** | 281,885 | **280,754** |

One frozen setting over all 281,885 open machines: 1,131 decided (0.40%). 11.6 core-hours, 5.8 h wall on 2 cores
(cap 100 h): about 97 decisions per core-hour, 190 per wall hour. The previous sweep (M1) made 1,577 at about 7.6 per core-hour.
All 1,131 certificates pass `verify_rulex.py`.

## What is new in the engine (`tools/rulex/rulex.cpp`, successor to `rulep2.cpp`)
- **Group blocks.** A repeated run of blocks is folded into one symbol with its own exponent, and groups may nest.
- **Exact numbers** (`num.h`): 64-bit, then GMP, then a formula `(c0 + sum c*b^E)/den` with E itself possibly a formula.
  The old cap of 2^50 on exponents is gone.
- **Wider rules:** variables restricted to residue classes (`mn + step*x`) and geometric updates `e -> m*e + b`.
- **Closed-set prover with case splits** (`--cps`). Sound in tests, but it found nothing new in pilots, so it is off.

Frozen: `--ks=2,4,1,3 --ops=30000 --work=1500000 --blocks=200 --maxshapes=30000 --tms=8000 --nest=3`.

## What mattered (ablation)
The 1,131 decided ids re-run with one feature switched off:

| setting | still decided |
|---|---|
| full | 1,131 |
| `--fold=0` (no group blocks) | 39 |
| `--nest=0` (groups, not nested) | 1,008 |
| `--geo=0` (no geometric rules) | 1,112 |
| `--res=0` (no residue-class rules) | 1,117 |

This measures what the decided set needs, not what each feature would find in a differently tuned setting.

## Halts
24 new halting machines. Runtimes (steps before the undefined cell) in decimal tetration notation, all 24:

| id | machine | steps | digits of exact count |
|---|---|---|---|
| 52467 | `1RB3RA3LB4RB5RA3LB_2LA---3LA2RB3RA5LB` | 10↑↑6.76253 | not written out |
| 79392 | `1RB0RB4LB1RA2RA---_2LB3LA5RA4RA0LB4RA` | 10↑↑6.75102 | not written out |
| 100880 | `1RB3RA4LB1LA0LA0RA_2LA5LB5RB1LA---1RA` | 10↑↑6.37338 | not written out |
| 384510 | `1RB3RA4LA1LA0LA0RA_2LA5LB5RB1LA---1RA` | 10↑↑6.37338 | not written out |
| 292377 | `1RB3RB4LA3LA5LA---_2LA1RA2LB2RA1LB2RB` | 10↑↑4.98106 | not written out |
| 227285 | `1RB1RA2LB2RA1LB1LA_2LA3RB4LA5RB4RB---` | 10↑↑4.88450 | not written out |
| 145829 | `1RB3RA4LA1LA0LA0RA_2LA5LB5RB5LA---1RA` | 10↑↑4.45345 | not written out |
| 340362 | `1RB3RA3LB1LA2LA3LA_2LA3RA4RA4RB5LA---` | 10↑↑3.78110 | not written out |
| 386 | `1RB2RA2LB4LB4RA4LA_2LA5RB3LA3RB1RB---` | 10↑↑3.52771 | not written out |
| 24487 | `1RB3RA4LA1LA0LA0RA_2LA5LB5RB3LA---1RA` | 10↑↑3.45339 | not written out |
| 374248 | `1RB3RA4LA1LA0LA0RA_2LA5LB5RB3RA---1RA` | 10↑↑3.37348 | not written out |
| 388949 | `1RB3RA4LA1LA0LA0RA_2LA5LB5RB5RA---1RA` | 10↑↑3.37348 | not written out |
| 240361 | `1RB3RA4LA1LA5LB1RA_2LA5RB---3LB1RA0LA` | 10↑↑3.18593 | not written out |
| 386457 | `1RB3LA3RA2LB5LB---_2LA4RB5LB0LB0RB2RB` | 10↑↑3.15098 | not written out |
| 133517 | `1RB3LA3RA4RB5LB---_2LA4LB4RB1LB1RB0RA` | 10↑↑2.83231 | not written out |
| 383720 | `1RB3RA4LB5RA3LA4LB_2LA0RB---5LA1RB1LA` | 10↑↑2.83150 | not written out |
| 58246 | `1RB3LA3LB1RA3RB5RA_2LA5LB---4RA3LA0LA` | 10↑↑2.66661 | 43,751 |
| 384864 | `1RB3LA0RA1RA---1LA_2LA0RB4LB2LB5RB3RB` | 10↑↑2.51349 | 1,829 |
| 163513 | `1RB3LA3LB1RA3RB5RA_2LA5LB---4RA1RA0LA` | 10↑↑2.51047 | 1,736 |
| 252367 | `1RB3LA1LB2RA5LB---_2LA1RA3LB4RB3RB1LB` | 10↑↑2.27485 | 77 |
| 290122 | `1RB3LB0LB5LA1RA3RA_2LA5RA4LB3RB---0LB` | 10↑↑2.24939 | 60 |
| 1063 | `1RB2RA3LB0LB---3LA_2LA4RA1LB5RB5RB2LA` | 10↑↑2.19899 | 39 |
| 125374 | `1RB3LA0RB4LB1RA2RA_2LA1RA1LB4RB5LB---` | 10↑↑2.19138 | 36 |
| 149733 | `1RB3LA0RB1RA1RA2RA_2LA1RA1LB4RB5LB---` | 10↑↑2.19036 | 36 |

**Notation.** `10↑↑h` is extended to real `h` linearly, as in
[S. Ligocki's post](https://www.sligocki.com/2022/06/25/ext-up-notation.html): `10↑↑x = 10^x` for `0 <= x < 1`, and
`10^(10↑↑(x-1))` above. So `h(N) = log10 N` for `1 <= N < 10`, else `1 + h(log10 N)`. Example: id 145829 ends with a run about
`3^3^3^1453` long and runs `10↑↑4.45345` steps. At these sizes the step count and the number of symbols on the tape have the
same printed digits (not so below about `10↑↑4`). Equal figures (e.g. 384510 and 100880) differ further down than is printed.

**How computed.** `tools/rulex/steps_tetr.py` replays each certificate and keeps the leading term `c*b^X` of the step count,
with `c` an exact rational and `X` an integer or formula; a term is dropped only below 2^-300 of the total, so the printed five
decimals are not limited by the approximation. Checks: on the 8 machines with exact integer counts it agrees with `h` of the
integer (20 digits), also when exponents are forced into formula form (7 of them; the checker cannot order the formulas for
384864); the two ways of summing geometric rules give the same results. The other 16 have no independent second computation,
though each figure is consistent with the size of the largest run on that machine's final tape.

**Exact forms.** The final tape, as exact integers or formulas such as `(-12 + 48*2^18692268690725379462709786785192342)/3`
(id 240361), is in `sweeps/X1_rulex/halting_tapes.tsv`; exact step counts for the 8 smaller ones are in `decided.tsv`, where the
other 16 read `~10^^h`.

## Pilots and setting choice (`tests/X1_tuning/`)
- `ks=2,4,1,3` found 24 of the 26 machines found by any tried setting on a fresh sample of 6,000.
- Block sizes 5-12 and much larger budgets (`ops=150000`, `work=8e6`) added nothing.
- `ops` 40,000 to 20,000 kept the yield and halved the time.
- `foldmin=3` and block offsets lost decisions.

## Verification
- `verify_rulex.py` is a separate program that shares no code with the prover and does no search.
- Frozen setting on 8,924 known halters: no non-halting claim. On 60,000 random machines: 59,869 certificates, all accepted; 5,657
  non-runaway and 4,479 sampled runaway non-halting claims were simulated 3e6 steps without halting. On 2,000 proved non-halters: no halt claim.
- Step counts equal direct simulation on 9,424 random halters and the recorded counts of 45 known halters.
- Non-halting certificates moved onto halting machines, and halting ones relabelled: none accepted.
  835 of 11,480 single-number mutations were accepted; these were not checked one by one.
- A review by a separate agent found that forged certificates using floating-point numbers could pass. The checker now rejects them.
- One certificate (id 112992) first failed the checker's size limit on group length. The limit was raised from 2 to 40 million cells
  (a memory guard, not part of the proof rule), and it passed.
- The formula arithmetic matched plain big integers in randomised tests (`numtest.py`, `ftest.py`).

## Limitations
- Nothing is verified in Rocq or Lean, and prover and checker share an author.
- X1 halts have no second engine: they are far beyond direct or macro simulation.
- Most unfinished runs stopped at the operation limit (942k block-size runs) or the work limit (177k); the formula arithmetic
  gave up in under 300 runs.

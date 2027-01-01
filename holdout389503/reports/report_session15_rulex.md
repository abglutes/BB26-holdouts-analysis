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
24 new halting machines. Exact step counts (`steps_rulex.py`) are available for 8; the largest (id 58246) has 43,751 digits.
For the other 16 the count is not computed: their tapes end with runs whose lengths are only written as formulas, for example
`(-12 + 48*2^18692268690725379462709786785192342)/3` (id 240361). The longest chains are 5 powers high (ids 52467, 79392).
`sweeps/X1_rulex/halting_tapes.tsv` gives the large final exponents exactly; in `decided.tsv` their step field reads `formula`.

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

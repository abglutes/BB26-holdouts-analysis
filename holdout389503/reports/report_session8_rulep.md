# Session 8: recursive inductive rule prover, sweep R1_rulep

## Result
| | before | after |
|---|---|---|
| decided (of 389,503) | 91,158 | **102,541** |
| halting | 7,766 | **7,787** (+21) |
| non-halting | 83,392 | **94,754** (+11,362) |
| **remaining** | 298,345 | **286,962** |

One frozen setting over all 298,345 holdouts: **11,383 decided (3.82%)** in **2.5 h wall on 2 cores (5.0 core-h)**,
against a cap of 150 h. About 2,300 decisions per core-hour (P1 SIP: 16; L1 FAR: about 5,800 on an earlier, easier list).
All 11,383 certificates pass the independent exact checker. None of the 16 still-open earlier machines was decided.

## The attached decider
`tools/attached/inductive_all.py`: ~15 variants of run-length affine induction with separate checkers, in Python.
It needs SymPy, which could not be installed; the checkers were run with a small stand-in (`sympy_shim/`, not SymPy).
Block and box variants there had no checker. On 2,000 holdouts its default cascade decided 42 in 238 s.

## What was built
`tools/bbx/rulep.cpp` is a generalisation in C++ rather than a line-by-line translation.
* k-block macro machine, k = 1..12 (sparse transition table above 6).
* **Local rules**: top blocks of each side, exponent `e_i -> e_i + d_i`, proved by symbolic execution that may apply
  earlier rules, so nesting depth is not fixed.
* **Orthant closure**: a set `S(x)` containing a reached configuration with `S(x) ->+ S(f(x))`, `f(x) >= 0`.
* `verify_rulep.py`: separately written, Python integers only, replays; no search. `steps_rulep.py`: exact halting step
  counts by symbolic summation.
On the same 2,000 machines the frozen setting decided **81 (every one of the Python default's 42 plus 39)** in about
107 CPU-seconds: 1.9x the decisions at about 4x the decisions per CPU-second. The checker remains Python.

## Frozen setting
`--front=1 --ks=4,2,12,6,8,3 --ops=20000 --work=150000 --blocks=60`
(block sizes tried in that order; closure only with the head at a tape end; 20,000 top-level operations,
150,000 total work and 60 tape blocks per size). Budgets are operation counts, so results are reproducible;
the 10 s wall guard never fired. Mean 60 ms, median 57 ms, p99 121 ms, max 387 ms per machine.

## How it was chosen (pilots; details in `tests/R1_tuning/`)
| change | effect |
|---|---|
| discovering sub-rules inside proofs | worse (61 vs 68 of 2,000) and 3x slower; off |
| closure repair-and-retry loop | 64 vs 68; dropped |
| closure only at tape ends | 72 vs 68 and faster; adopted |
| alignment offsets, k <= 6 | added nothing |
| block sizes | k=4 does most of the work; 2, 6, 12, 8, 3 add to it |
| smaller budgets (ops 1e4, work 1e5) | 74 vs 81 |
| fresh 10,000 sample | 3.71%; k=1,5,7,9,10,11 add 8 more (+2%); ~15x budgets add ~10% |
The two "add more" options were left out: each would have cut decisions per hour sharply.

## Results in detail
* By block size: k=4 9,200; k=2 976; k=6 637; k=3 274; k=12 158; k=8 138.
* Why runs ended undecided (per block-size run, not per machine): top-level operation limit 1.21M, work limit 289k,
  too many blocks 210k, exponent overflow 15k, big-block time-out 217.
* **21 new halts**, 9.3e12 to 4.4e37 steps (all above the 2.2e9 floor). Step counts from `steps_rulep.py`.
  Older engines reach only the smallest: `bbx macro --k=4` reproduces 350896 (9,307,884,316,277 steps, cell B2),
  136716 (38,416,769,972,428, A2) and 385479 (106,702,432,443,369, A1) exactly. The other 18 rest on the
  certificate replay and the step counter only.
* Certificate transfer (`transfer_rulep.py`, idea from the attached file): **0 extra**.
* The 217 big-block time-outs were re-run with real halts reported: none is a halt.

## Verification
* 11,383 / 11,383 certificates OK.
* 7,766 known halters: 0 claimed non-halting.
* 20,000 random machines: 19,932 certificates OK; 4,595 H all halt, 15,337 N none halts within 3e5 steps;
  halting step counts match direct simulation (no rules involved there).
* Step counter with rules: 82 certificates, 5,888 rule applications, matched against direct tape state.
* Mutation test: see `tests/R1_tuning/README.md`.
* One prover bug was caught by the checker during development (repaired closure base not recorded) and fixed
  before the setting was frozen.

## Limitations
* No formal (Rocq/Lean) verification. Prover and checker share an author and the mathematical argument.
* The frozen binary's source is `tools/bbx/rulep.cpp`; it keeps unused options (`--refine`, `--depth`, `--sub`) from
  the pilots.

## Avenues for future sweeps, by evidence
**Measured**
1. *Long pass with rulep* on the leftovers: ~15x budgets and all block sizes gave 53 vs 48 on 1,135 fresh holdouts.
   Extrapolated: roughly 1,000 more machines for ~80 core-h (about 40 h wall).
2. *Cheap extra block sizes* k=1,5,7,9,10,11 at the R1 budget: +8 per 10,000, so ~200-250 machines for ~5 core-h.
3. Not worth repeating: more block offsets, a bigger exponent cap (0 of 3,000 overflow machines), closure repair,
   in-proof sub-rule discovery, certificate transfer from R1.

**Untested**
4. *Induction on a variable with different left and right shapes* (lemmas used recursively). Example seen:
   `(353)^n 33 5353 (5)^m` gains one unit per epoch while time grows ~2.7x, which additive same-shape rules cannot state.
5. *Shapes that grow per epoch* (binary-counter like, e.g. `(4)^16 1 (5)^15 ...`): needs repetition-of-block-group
   patterns, not fixed shapes.
6. *Certificate transfer applied to the L1 (81k FAR) and P1 certificates*: minutes of work.
7. From the attached file: `interior.py`'s residue partition with m chained phase proofs (only loosely covered here);
   its affine checkers as an unrelated second check; `FrontierSampler` for triage.
8. Several of the sampled leftovers look Collatz-like (piecewise maps with a drifting constant). These are unlikely to
   fall to any fixed-shape induction.

## Files
`sweeps/R1_rulep/` (decided.tsv, certificates.jsonl.gz, summary.json), `lists/decided_by_sweep/R1_rulep.tsv`,
`verification/R1_certificates_check.tsv.gz`, `verification/R1_halts_independent_macro.tsv`,
`tools/bbx/{rulep.cpp,verify_rulep.py,steps_rulep.py,transfer_rulep.py}`, `tools/run_scripts/{run_R1.sh,build_R1.py}`,
`tools/attached/`, `tests/R1_tuning/`.

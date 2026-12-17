# Session 9: iterated inductive rule prover, sweep R2_rulep2

## Result
| | before | after |
|---|---|---|
| decided (of 389,503) | 102,541 | **103,590** |
| halting | 7,787 | **7,809** (+22) |
| non-halting | 94,754 | **95,781** (+1,027) |
| **remaining** | 286,962 | **285,913** |

One frozen setting over all 286,962 holdouts left by R1: **1,049 decided (0.366%)**, 22 halting and 1,027 non-halting.
Cost: **37.2 core-hours, 18.8 h wall on 2 cores** (cap 100 h). All 1,049 certificates pass the independent exact checker
(`verify_rulep.py`, re-run on the stored `certificates.jsonl.gz`). None of the 16 still-open earlier machines (#1-#50 list) was decided.

This is the same decider family as R1 (local rules proved by symbolic execution + orthant closure), iterated: a faster engine
(`rulep2.cpp`), all 12 block sizes instead of 6, and about 5x/7x/2.5x the ops/work/block budgets. Because R1 already took everything
its own setting could decide, the same setting on this list decides nothing; every decision here comes from the wider search.

## Honest accounting: returns have fallen sharply
| sweep | machines decided | core-h | decisions per core-h |
|---|---|---|---|
| R1_rulep | 11,383 | 5.0 | ~2,300 |
| **R2_rulep2** | **1,049** | **37.2** | **~28** |
Mean 466 ms per machine (median 355, p99 1.7 s, max 6.0 s); no machine reached the 60 s wall guard, so the result depends only on
operation-count budgets and is reproducible. Decisions per chunk of 10,000 were steady (28-46), so the yield is a stable 0.37%,
not a few lucky regions.

## What was done
1. **Speed.** Profile of `rulep`: 40% of the time was the per-machine shape hash table. `rulep2.cpp` uses an open-addressing table with
   generation stamps and ring-buffer histories with reused storage: **2.35x faster, identical decisions and stop reasons** on 3,000 machines.
   A `--lags=L` option (rule discovery from visits up to L apart) was added; it stays off (no effect measurable at R1's budget).
2. **Setting choice** (details in `tests/R2_tuning/README.md`). On samples of the left-over list: the R1 setting decides 0 (as it must);
   `--lags`, `--hist`, `--gen`, larger `--maxrules` at that budget: 0; all 12 block sizes at R1's budget: 4 per 3,000;
   all 12 sizes at the larger budget: 37 per 10,000 (0.37%, 347 ms); a further 3x budget: 2 of 890 at 3.8x the cost, not adopted.
   Frozen: `--front=1 --ks=4,2,12,6,8,3,1,5,7,9,10,11 --ops=100000 --work=1500000 --blocks=150 --maxrules=400`.
3. **Sweep** in 29 chunks of 10,000 (seed 9), each chunk's certificates checked as it finished. Finished chunks were pushed to the repo
   hourly (`checkpoints/R2_rulep2/`, restore path in `run_R2.sh`). The session host shut down twice mid-run; the runner resumes from its
   appended output, so nothing was lost or recomputed differently.
4. **bighalt follow-up.** The prover cannot tell a real halt inside a block of size > 6 from giving up there, so 276 machines were left
   with a "bighalt" run. `rulep2b.cpp` separates the two; the 276 were re-run at the same setting: **1 real halt (id 341278, k=11,
   1,130,301,158,521 steps, halting cell A5)**, 275 still undecided. It is counted in R2_rulep2 as chunk 029.

## Results in detail
* Non-halting by block size of the proof: k=4 434, k=2 168, k=5 116, k=1 86, k=10 48, k=6 45, k=3 42, k=9 35, k=7 27, k=8 13, k=12 10, k=11 3.
  The six sizes R1 did not use (1,5,7,9,10,11) account for 315 of the 1,027; k=5 and k=1 are the largest. How much of the gain is the extra
  sizes and how much the larger budget was not separated cleanly (pilot: extra sizes alone 4 per 3,000, budget raise the rest).
* **22 new halts**, 3.7e12 to 1.7e38 steps, all above the 2.2e9 direct-simulation floor; every one has a single undefined transition.
  Exact step counts from `steps_rulep.py`. Three are reproduced by older, independent engines: 306637 (3,716,673,706,757 steps, B5) and
  5482 (120,167,712,072,962, B1) by `bbx macro --k=4`, 341278 (1,130,301,158,521, A5) by `bbx hash`. The other 19 rest on the certificate
  replay and the step counter only (the larger ones were beyond what the older engines finish in minutes, and memory-limited hash-life
  runs on them did not complete).
* Why runs ended undecided (per block-size run): ops limit 2.51M, work limit 452k, too many blocks 343k, exponent overflow (2^50) 131k.

## Verification
* 1,049 / 1,049 certificates pass `verify_rulep.py` (per chunk when produced; again on the stored file).
* Every decision is absent from the earlier decided list (build asserts this) and no machine is claimed both halting and non-halting.
* The checker is unchanged from session 8 (same mutation-test evidence, `tests/R1_tuning/`); the new engine only changes how certificates are found.

## Limitations
* No formal (Rocq/Lean) verification; prover and checker share an author and the mathematical argument. Non-halting certificates are
  trusted on the checker alone; 19 of 22 halting step counts on checker plus step counter alone.
* Wall time (18.8 h) includes two forced restarts and some concurrent cross-check jobs near the end, so per-machine times are slightly high.

## Next steps, by evidence
**Measured**
1. A further pass with this family at larger budgets is poor value: 3x budget showed no gain in the pilot (2/890) at 3.8x cost; at ~28
   decisions per core-hour R2 is already ~80x less productive than R1. Not recommended before new ideas below.
2. Not worth repeating: more `--lags`/`--hist`/`--gen`/`--maxrules` changes at these budgets (0 gain), more block offsets, closure repair, sub-rule discovery.

**Untested, most promising first**
3. *Big-exponent arithmetic* (128-bit or arbitrary precision): 131k block-size runs ended on the 2^50 exponent cap; those are exactly
   the machines with fast-growing counters where a halt or an exponential rule might appear. (Session 8 found 0 of 3,000 gained, but that was at the small budget.)
4. *Different left/right shapes and growing shapes* (session 8 items 4-5): the remaining leftovers are dominated by the ops and block limits,
   i.e. shapes that never recur exactly. A prover whose lemmas are parametrised by a block group repeated n times is the natural next engine.
5. *Certificate transfer* from the L1 (81k FAR) and P1 certificates to the leftovers: minutes of work, never run.
6. From the attached file: residue-partition proofs (`interior.py`) with chained phase lemmas; use its affine checkers as a second, unrelated check.
7. Several leftovers look Collatz-like; these are unlikely to fall to any fixed-shape induction.
8. **Reliability**: a Rocq/Lean-checked version of `verify_rulep.py` would turn ~96k machine-checked-by-one-program decisions into formal ones; independent engine
   reproduction of the 19 unconfirmed halts (long macro/hash runs with more RAM) is a cheap partial substitute.

## Files
`sweeps/R2_rulep2/` (decided.tsv, certificates.jsonl.gz, summary.json), `lists/decided_by_sweep/R2_rulep2.tsv`,
`verification/R2_certificates_check.tsv.gz`, `verification/R2_halts_independent_engines.tsv`,
`tools/bbx/{rulep2.cpp,rulep2b.cpp}` (checker `verify_rulep.py` and `steps_rulep.py` unchanged),
`tools/run_scripts/{run_R2.sh,watchdog_R2.sh,make_halts.py,build_R2.py}`, `tests/R2_tuning/`; per-machine outcome and time for all 286,962 machines in `sweeps/R2_rulep2/results_compact.tsv.gz`
(hourly per-chunk checkpoints used during the run were removed once the sweep was complete, as for earlier sweeps).

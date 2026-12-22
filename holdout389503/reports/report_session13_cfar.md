# Session 13: certificate-variation FAR sweep `C1_cfar` (2026-12-19 to 2026-12-22)

Status: **COMPLETE.** Sweep `C1_cfar` covered all 284,790 remaining machines with one frozen setting. **938 proved non-halting (0.329%)**; **283,852 remain**.
Cumulative: **105,651 decided** (7,809 H, 97,842 N) = 27.12% of 389,503.

## 1. Aim and rules
Design a generalised decider that takes the known FAR certificates (the DFAs of L1/L2/L3), varies them, and runs the variants against every remaining holdout looking for new proofs.
Rules from the user: iterate with pilots; **one single setting for the whole sweep, applied to all machines; all known certificates treated equally, no bias**; sweep budget <= 150 h with a floor of 2 decisions/hour, more decisions/hour preferred, longer sweeps fine if the rate does not drop much; once started the sweep must complete.

## 2. The decider (`tools/bbx/cfar.cpp`, `cfarlib.h`)
* **Pool.** `make_pool.py` takes all 82,532 L1/L2/L3 certificates, canonicalises each DFA (BFS relabelling from state 0) and **drops the mirror flag**, giving **55,480 distinct DFAs**. Every one is used; there is no ranking, filtering or ordering by certificate quality (equal treatment). Both tape frames (original and mirrored target) are tried for every variant, so the frame a certificate was found in is irrelevant.
* **Variants** (families, each applied to a hash-selected fraction of the pool; the hash depends only on the pool index and the family, never on the target machine or on certificate size/origin): `base` (the certificate unchanged = pure transfer); `perm` (random symbol permutation); `edge`, `edge2` (retarget 1 or 2 random DFA edges); `merge` (merge two states); `xsmall` (product with a random small pool DFA); tracker products with a tiny deterministic automaton `last` (last non-blank symbol read, 6 states), `max`, `first`, `lastpar`, `par2`, `mod3`, `sat3`; `sink0`/`sinkS` (redirect absorbing states).
* **Check.** `kverify` in `cfarlib.h` is a faster re-implementation of lfar's exact FAR closure (DFA reading the tape left of the head, NFA states (d,q)+HALT, least closure under TM predecessors, blank start must not reach HALT). 2.9x faster than `lfar.cpp::verify` (27 us -> 9.4 us per pair): predecessor lists precomputed per DFA, fixed-width bitsets, in-place saturation with an early blank-reachability exit after each left-rule. Cross-checked against the original verifier on 153,000 (machine, DFA, frame) pairs including 3,000 positives: **0 mismatches**.
* **Certificates.** A valid variant is written as an ordinary `verify_lfar.py` certificate (`type=cfar src=<pool source> mut=<variant> mirror= n= dfa=`; the DFA is expressed in the original machine's symbol labelling, so permutations need no special support in the checker). **All 938 sweep certificates are re-checked by the unchanged `verify_lfar.py`: 938/938 OK** (`verification/C1_certificates_python_check.tsv.gz`).

## 3. Pilots (all on random leftovers, results in `tests/C1_tuning/`)
| # | pilot | finding |
|---|---|---|
| bench | first transfer test, 20+800 leftovers | pure transfer of the pool proves ~1 in 400 leftovers; 28 us/pair at the time |
| train | 482 machines decided by R1/R2/P1/D5 (hard proxy), pure transfer | 0 proved; the machines the other deciders needed are not reachable by transfer |
| train1 | 400 L1-decided machines, own certificate excluded | 72% proved by some other certificate (median ~6 valid certificates per machine): L1 certificates transfer very well among *easy* machines, but this says little about leftovers |
| kernel | profiling | 1.8 saturation passes/pair on failures, 90% of time in the saturation loop; 2.9x speedup from the items above |
| **S1** | 3,000 leftovers, 10 families | 7 machines proved, **all by `base`**; mutations found no machine that `base` missed |
| S2 | same 482 hard-proxy machines, 10 families at full pool | 1 machine proved (id 23800), only by `last`; every other family 0 |
| **S3** | 5,000 fresh leftovers, base/last/sat3/xsmall/par2/edge at full pool | 25 machines: base 22; **`last` adds 3 unique**; sat3, xsmall, par2, edge add 0 |
| **S4** | 4,000 fresh leftovers, base/last/first/max/lastpar | 18 machines: base 10; `last` +6, `max` +2 more; first, lastpar 0 |
| subsample | analysis of S3+S4 hit counts | 43 machines in 9,000; a machine typically has several valid certificates (median 7), so a random fraction f of the pool keeps about 57% (f=0.1), 69% (0.2), 77% (0.3), 87% (0.5) of them |
| **V1** | end-to-end validation of the frozen binary, 2,000 shuffled leftovers | 5 proved (0.25%), 5/5 verified, 1.39 CPU-s/machine |

Setting choice: families `base`, `last`, `max` (the only ones with unique yield) at fraction f=0.5 each. Pilot arithmetic: full pool f=1 would cost ~2x more CPU for ~+13% machines (marginal ~3-4 decisions/hour, still above the floor but halving the average rate); f=0.3 would be ~1.7x cheaper for ~-12%. f=0.5 was the balanced choice.
Projection at freeze: 0.25-0.4% yield, 1.4 CPU-s/machine -> ~55 h wall, 700-1,100 decisions, 13-20 per hour.

## 4. The single setting (frozen 2026-12-19 20:45 GMT, never changed)
`cfar --variants=base:0.5,last:0.5,max:0.5 --seed=1 --maxn=500`, pool = all 55,480 certificates, both frames, order `base` then `last` then `max`, the first valid variant decides, all 284,790 remaining machines in a shuffled order (`random.Random(20261219)`), 2 worker processes. See `sweeps/C1_cfar/SETTING.txt`; reproduce with `make_pool.py` + `run_C1.sh`.
Known limitation (documented, not corrected mid-sweep): tracker products are skipped for pool DFAs with more than 83 states (product > 500 states, kernel limit 511): 3.9% of the pool (2,141 DFAs) participate only as `base`. This is a size rule applied identically to every machine; the earlier pilots used a cap of 300 (skipping 12%).

## 5. Results
* **284,790 covered, 938 N (0.329%), 0 H**; 118.5 CPU-h = **7.9 decisions per core-hour, ~16 per wall hour on 2 cores**; ~59.5 h of wall compute (budget 150 h; floor 2/h). Pilot projections were 0.25-0.4%, so the realised 0.33% sat inside the band; the full-pool-pilot extrapolation (0.38%) was ~15% optimistic.
* By family (first valid variant): `base` 663, `last` 209 (+31.5% on top of `base`), `max` 66 -> **+41% machines over pure transfer**, for 3x the pair work.
* Mirror frame: 523 of 938 proofs used the mirrored frame, 415 the original.
* DFA sizes of the proofs: 7-277 states (median 23, p90 64).
* Source certificates: 923 from L1, 14 from L2, 1 from L3 (the pool is 98.6% L1 by count, so no origin is favoured); 461 distinct pool DFAs account for the 938 machines (about 2 machines per useful certificate).
* Yield was flat over the run (165, 168, 171, 177, 168 per 50,000 machines): the leftovers are not getting harder in the shuffled order, as expected.
* Cost: solved machines cost 0.24 s on average (early exit), unsolved ones 1.5 s (the full pool scan); the unsolved machines are where the 118.5 core-h goes.
* The sandbox was restarted twice (after 47,238 and 274,189 machines) and the watchdog resumed from the saved result files with the same setting and no lost or duplicated ids (verified: 284,790 distinct ids = the frozen order). The second host was ~2.2x slower per machine (3.0 s vs 1.4 s), which stretched the final 10,000 machines; the setting was not touched.

## 6. Soundness
1. All 938 certificates pass the independent, unchanged `verify_lfar.py` (separate Python implementation): 938/938 OK.
2. Coverage and ids: 284,790 distinct result ids = the frozen order; none of the 938 was already decided (asserted by `build_C1.py` before appending to the cumulative list).
3. Kernel equivalence: 153,000 pairs, 0 mismatches against the lfar verifier.
4. Known halters: the identical setting run on 1,000 random known halting machines (ids from the ledger, 0-based) claimed **0** non-halting proofs (`tests/C1_tuning/halters/`): 1,000/1,000 consistent.
Not done: mutation tests of the checker beyond session 10, formal verification.

## 7. Lessons
* **Transfer is the mechanism.** Plain reuse of the pool decides 70% of what the sweep decided. Edits, merges, permutations, parity/mod/saturating counters and products with random small DFAs all re-found machines `base` had already found and added nothing unique in 9,000+ pilot machines.
* **What did add machines:** products with a tiny "last symbol" or "max symbol" tracker: a certificate that is nearly right is often repaired by remembering one extra symbol of history. Larger trackers are out of reach for the current kernel (product size) and are the obvious next axis.
* **Leftovers are the hard residue.** 72% of L1-decided machines have another valid certificate, but only 0.33% of the leftovers do. Pilots on already-decided machines overstate yields by orders of magnitude; always pilot on true leftovers.
* **Valid certificates are plentiful per machine** (median several), so random subsampling the pool loses little: f=0.5 kept ~87% of the machines for half the cost. That makes sweeps cheap to scale down, and the marginal value of f=1 is modest.
* **Similarity matters.** For 923 proofs with an L1 source, the proved machine differs from the source machine in a median of 7 of 12 transition cells (random pairs: 10), and 23% differ in at most 3 cells (random pairs: ~0%). The source tag stored is only the first of a pool entry's sources, so these are upper bounds on similarity. A search ordered by machine similarity would reach most of these proofs with a small fraction of the pair tests; it would break the equal-treatment rule of this sweep, so it was not used, but it is the main speed lever for a follow-up.
* **Equal treatment has a cost in time, not in correctness:** every machine paid for the full 28k-DFA-per-family scan (1.5 s) although essentially all of the effort (>99.9%) goes to the 99.7% that stay undecided.
* Harness caution (again): sandbox shutdowns kill background jobs; restart-safe output (flush per result, skip finished ids) and a watchdog made this a non-event. Host speed can change after a restart by 2x; budget with margin.

## 8. Next steps (ordered by evidence)
1. **Second generation:** the 938 sweep proofs use 481 distinct DFAs, 150 of which are new (not in the original pool; mostly tracker products). Pilot (not part of the sweep, nothing counted): these 150 DFAs with `base`/`last`/`max` at full fraction against 30,000 random remaining machines proved **3** more (0.010%, all by `max`, 3/3 verified OK, 0.27 core-h, ~11 decisions/core-h), i.e. roughly 28 more over the 283,852 remaining for ~2.6 core-h. These 3 are NOT in the decided list; run them as a deliberate follow-up sweep with its own frozen setting (`tests/C1_tuning/gen2/`).
2. **Similarity-ordered transfer** (nearest source machines first, early stop) for a large speed-up, as a deliberately different setting.
3. Richer trackers (last two symbols, last symbol x parity) with a product-aware sparse kernel; extend the size cap beyond 83-state certificates.
4. Full pool f=1 on the same families (+~13% machines for ~2x cost) if hours are free.

## 9. Files
`sweeps/C1_cfar/` (SETTING.txt, certificates, decided, ids_covered, results_compact, summary.json), `verification/C1_certificates_python_check.tsv.gz`, `lists/decided_by_sweep/C1_cfar.tsv`, `tests/C1_tuning/` (pilot logs/hits, cross-check and profiling code), `tools/bbx/{cfar.cpp,cfarlib.h,farcore.h,cfar_pilot.cpp,cfar_bench.cpp,make_pool.py,build_C1.py,run_C1.sh}`.

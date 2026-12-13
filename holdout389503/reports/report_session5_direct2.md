# Session 5 — optimised direct simulator `d2` and the D5 direct sweep

Status: **COMPLETE.** Sweep `D5_direct_2p2e9` covered all 382,516 machines left after H1; 2,248 decided (787 halts, 1,461 cyclers); the other 380,268 were
simulated directly and exactly for at least **2,200,000,512 steps** each. Results are folded into `lists/`, `STATUS.json`, `sweeps/D5_direct_2p2e9/` (section 5).

## 1. The engine (`tools/bbx/direct2.h`, `d2.cpp`)
Purely direct: no macro, no hashlife, no skipping. One transition = one step.
* 4-byte table entry per (state,symbol); both neighbours of the head are loaded before the next-symbol select, so the loop-carried
  chain is table-load -> cmov -> index (not load -> add -> tape-load).
* K machines ("lanes") are interleaved with no per-step checks, B=1024 steps per batch; this hides latency and is throughput-bound.
* Undefined transitions are absorbing "trap rows" with a live-counter, so the halt step count and the undefined cell are exact
  (reported at the next batch boundary). Step convention unchanged: `steps` = transitions before the undefined cell.
* Proofs run only at batch boundaries: Brent-style whole-tape snapshots at doubling times; cycler (same state, head, tape) and
  translated cycler (same state, head moved by D, tape equal after shifting by D beyond the sound head-excursion bound, so the right/left
  half-tape argument applies). A compare-credit budget caps proof overhead (<2% measured). Detection is only at boundaries, so it is a
  completeness limit, never a soundness one: every N is a proof; details (type, period, shift, t1, t2, excursion) are in the info column.
* Multiple-undefined-transition machines are simulated normally; halts are flagged `nu=` and noted (not enumerated) in the multi-undefined file.

## 2. Speed (2-vCPU Xeon @2.3 GHz, no network)
| engine/config | time for 40 machines x 1e8 steps | Msteps/s per thread |
|---|---|---|
| existing `bbx direct` (no detectors) | 18.9 s | 212 |
| `bbx direct` tcyc+bcyc | 21.2 s | 189 |
| d2 K=1 | 11.9 s | 336 |
| d2 K=3 | 5.5 s | 727 |
| d2 K=5/6 (best) | 3.9-4.1 s | ~975 |
| d2 K=5, detectors on, 3e9 pilot | | 958 |
Findings: lane count saturates at 5-6 (K=4 was slower: the compiler turned it into ymm shuffles; build with `-fno-tree-slp-vectorize -fno-tree-vectorize`);
batch 1024-16384 is flat (256 is 20% worse); the alternative kernel that re-reads the new cell is no better. Two threads scale linearly (2.1 s each for 20 machines).
The sweep runs at ~**9.6e8 steps/s/thread = ~1.9e9 steps/s total**, i.e. about 4.5x the old direct engine, and consistent with "x e^8".

## 3. Validation
* 12,000 random 2x6 machines (0%, 2%, 4% undefined cells) vs the old `bbx direct` and under ASAN+UBSAN: 780 halts identical in step count and undefined cell;
  every old N reproduced; d2 finds extra N (detects in more cases); 0 contradictions. All 11,156 d2 N-proofs were independently re-verified by a
  Python replay (`tools/bbx/verify_N_proofs.py`: replays to t1, t2, checks state/shift/shifted-tape equality and keeps running 3 periods): 0 failures.
* 1,387 known holdout halts with <=3.2e9 steps from `lists/decided_cumulative.tsv` re-simulated: **1,384 exact matches** (steps and undefined cell). The 3 others
  needed >2^26 tape cells (hit the old tape cap, `reason=tape`, undecided not wrong); the cap was raised to 2^28 and they are covered by the sweep configuration.
  1.05e12 steps simulated in this check at 0.94e9 steps/s per thread.

## 4. Pilot / parameter tuning (2,000 random undecided machines, cap 3e9, `sweeps/D5_direct_2p2e9/pilot_2000_3e9.tsv`)
* 4 halts + 6 non-halts (all translated cyclers, none plain) = **0.5% decided**; 1,990 reach 3e9 undecided; 3.12 s mean per machine.
* Decision times (steps): N 5.4e8, H 5.9e8, N 6.4e8, H 1.29e9, H 1.31e9, N 1.70e9, N 2.148e9 x3, H 2.30e9. Three N appear just after the 2^31 snapshot (period ~1e6),
  so the snapshot doubling schedule matters: caps just below a power of two waste the proof window.
* Cost vs yield (extrapolated to 382,516; the sample has only 10 events, so +-30%): cap 1.4e9 -> ~960 decisions, ~155 core-h (~77 h on 2 cores); cap 2.2e9 -> ~1,500-1,700 decisions, ~240 core-h (~120 h on 2 cores);
  cap 3e9 -> ~1,900 decisions, ~330 core-h. Decisions per core-hour are flat (~6.4 vs ~5.8), so the cap was set to **2.2e9 (2.3 s/machine, inside the 0.1-4 s range)**.
  This is ~60% over the 75 h preferred budget at 2 cores; rate per hour is not hurt, and since machines are processed independently a partial run is still a uniform-cap sweep over the processed fraction.
* Honest expectation: far fewer decisions than the "lots at e^8-2e9" hoped for: holdouts are those the macro/hashlife sweeps already could not decide, and the direct engine
  only adds machines that halt/cycle in 5e8-2.3e9 without macro structure (~0.1% halts, ~0.3% translated cyclers per pilot).

### 4b. Threshold fit (added after the pilot; why 2.2e9 and not 1.4e9 / 3e9)
* **Halt-time shape.** The ~7,000 halts decided by all earlier sweeps are smooth across the range (per half-octave: 5.4e8: 182, 7.6e8: 140, 1.07e9: 119, 1.5e9: 102, 2.15e9: 106, 3.0e9: 122, 4.3e9: 101),
  so there is no structure at 2.2e9 and no reason to expect a halt cluster there. Scaling that shape to the 4 pilot halts (MLE ~1.2 residual halts per known halt, i.e. ~770 +-50% halts hidden in
  5e8-3e9) gives a halt-only yield beyond 2.2e9 of ~14 halts per extra 1e8 steps for ~11 core-h, i.e. **~1.3 halts per core-hour**, against ~7 decisions per core-hour for the sweep as a whole.
* **Marginal yield from the pilot (decisions per core-hour of extra cap):** 1.0->1.4e9: 4.5; 1.4->1.8e9: 2.3; 1.8->2.2e9: 6.8 (the three translated cyclers detected right after the 2^31 snapshot, period ~1e6);
  2.2->3.0e9: 1.1. Cumulative: 1.4e9: 6.2/core-h, **2.2e9: 7.1**, 2.4e9: 7.2, 3.0e9: 5.8.
* **Why the cluster just under 2.2e9.** Non-halt detection is aligned to the doubling snapshot schedule: a cycle already running at snapshot time 2^k is proven at about 2^k + period. Three pilot cyclers
  entered their cycle before 2^31 = 2.147e9 and were proven at 2.1485e9 (period ~1.0e6), so the cap must sit just above 2^31 plus the largest period wanted (2.2e9 allows period <= 5e7).
  Raising the cap to 2.3-2.4e9 would add the 2.30e9 halt seen in the pilot but costs 8-9% more for ~1 decision per 1e3-sample; it is below the sweep average, so 2.2e9 is kept.
* Caveat: 10 events only (decision counts +-30%); the marginal rates above 2.2e9 are consistent between the pilot (1.1) and the independent halt-shape fit (1.3), which is the main evidence the knee is real.

### 4c. Preperiod data for (translated) cyclers (`sweeps/D5_direct_2p2e9/cyclers_preperiod.tsv`)
The sweep's own proof gives the cycle only at snapshot times (`t1` = a power of two, `period` = a multiple of the true period), so `tools/bbx/d2pre.cpp` post-processes every N:
replay to `t1`; find the **minimal period** (divisors of the detected period, one-period relation with the exact head excursion); then bisect the **earliest t0 <= t1** at which that relation holds = **preperiod**
(proof-certified: the relation at t0 is itself a non-halting proof by the same half-tape induction). Columns: id, type, period_min, shift_min, preperiod, detected_at_step, period_detected, excursion_width, verified.
Check: 400/400 small random cases matched a brute-force Python search (minimal period, preperiod exact, preperiod-1 fails); on the 6 pilot cyclers the detected periods were 500-600x the true periods
(e.g. true period 2054, shift -16, preperiod 1.26e9, detected at 2.1485e9 after the 2^31 snapshot). Cost ~13 s per cycler (~1.5% of the sweep); done incrementally at each checkpoint.

### 4d. Running it (watchdog)
`tools/run_scripts/watchdog_D5.sh` restarts the sweep if it dies (resume skips finished ids) and every 60 min runs `checkpoint_push_D5.sh` (refresh ledger/multi-undefined note, preperiods, compact checkpoint, git push).

## 5. Final results of the D5 sweep (2026-12-08 to 2026-12-13)
Input: the 382,516 machines undecided after H1. Config: `d2 --steps=2.2e9 --lanes=5 --tape=2^28`, 2 workers (2 vCPU), 236.3 core-hours of compute (average 2.224 s per machine, inside the 0.1-4 s budget;
about 118 h of 2-core compute, 127 h elapsed including container restarts and idle gaps). Every machine finished normally; no machine ended on the tape cap.

| outcome | machines |
|---|---|
| halts (exact step count + undefined cell) | **787** (7 of them are halts of machines with two undefined transitions, see below) |
| right-translating cyclers | **873** |
| left-translating cyclers | **587** |
| plain (non-translating) cycler | **1** |
| decided total | **2,248** (0.588%; 9.5 decisions per core-hour) |
| undecided, `reason=steps` (reached the cap) | **380,268** (min steps reached 2,200,000,512) |

Cumulative state of the 389,503 list after this sweep: **9,235 decided** (7,766 halting, 1,469 non-halting), **380,268 remaining**.

**Halts.** Steps range from 3.06e8 to 2,195,171,455 (median 1.23e9). Decades: 1e8: 289, 1e9: 498. Half-octave histogram (2^k to 2^(k+0.5)): 2^28: 3, 2^28.5: 53, 2^29: 92, 2^29.5: 173, 2^30: 215, 2^30.5: 229,
2^31: 22 (2^31 = 2.147e9 up to the cap). 53 halts lie in [1.8e9, 2.0e9) and 62 in [2.0e9, 2.2e9): no pile-up at the cap and a smooth density, as the threshold fit in 4b assumed.
**7 halts of machines with two undefined transitions** (ids 95337, 107745, 192623 and 4 more) are noted, not enumerated, in `lists/multi_undefined_halts_NOT_enumerated.tsv` (82 in total now).
Largest tape extent of any halting run: 1.1e7 cells.
**Verification of all 787 halts:** re-run with the independent old engine `bbx direct` (steps=2.3e9, tape 2^28): 787/787 identical step count and undefined cell (`verification/D5_halts_bbx_direct.results.tsv`).

**Cyclers (`sweeps/D5_direct_2p2e9/cyclers_preperiod.tsv`: id, type, minimal period, minimal shift, preperiod, detected-at step, detected period, excursion width, machine).**
* Detection snapshot (the doubling time t1 at which the proof was found): 2^27: 76, 2^28: 92, 2^29: 154, 2^30: 174, **2^31: 965** (66%). Cyclers with a preperiod above 2^30 = 1.07e9 can only be seen at the 2^31 snapshot, which is why the cap sits just above 2^31 + period.
* Minimal period: min 2, 10th percentile 1,442, median 2,054, 90th percentile 49,980, max 25,532,256 (123 with period <= 1000, 32 above 1e6). Shift per period: |shift| = 16 for 1,028 cyclers (651 right, 377 left); the others mostly 8, 9, 10, 12, 320 etc.
* Preperiod (steps before the cycle starts): min 6.8e7, 10th percentile 1.98e8, median 1.263e9, 90th percentile 1.2637e9, max 2.079e9. At least 40% of them (everything between the median and the 90th percentile) have a preperiod within 0.04% of 1.263e9, one dominant family.
* d2pre certified the relation at the preperiod for all 1,461 (`verified=1`). **All 1,461 proofs were then replayed by an independent plain C++ checker** (`tools/bbx/verify_N_proofs_c.cpp`: naive interpreter, replays t1 and t2 steps,
  checks state, head shift, tape equality beyond the excursion bound, and 3 more periods without an undefined transition): **1,461/1,461 OK** (`verification/D5_cyclers_replay_cpp.results.tsv`).

**Against the pilot fit.** The pilot (2,000 machines, 0.5% decided) predicted about 1,500-1,900 decisions in about 120 h. Actual: 2,248 decisions in 118 compute-hours. Halts match the prediction (4/2000 -> about 765 expected, 787 found);
translated cyclers were above it (6/2000 -> about 1,150 expected, 1,461 found).

Totals simulated by the sweep: 8.40e14 exact steps (8.366e14 on the undecided machines, 2.41e12 on cyclers, 9.8e11 on halts).

## 6. Resume / reproduce
Checkpoints were removed on completion. To redo: `tools/bbx/setup.sh`, then `python3 tools/bbx/sweep.py run --name D5_direct_2p2e9 --engine d2 --args "--steps=2.2e9 --lanes=5 --tape=2^28" --input ids:FILE --skip-decided --workers 2`
(ids file = `lists/current_holdout_ids.txt.gz` plus the 2,248 D5 decisions, or the pre-D5 undecided list). Fold-in script: `tools/run_scripts/build_D5.py` (adapted from `build_H1.py`); live checkpoint + watchdog: `tools/run_scripts/checkpoint_push_D5.sh`, `watchdog_D5.sh`.
Further decisions beyond 2.2e9 cost about 1.1-1.3 decisions per core-hour (marginal rate in 4b), versus 9.5 on average here.

## 7. Steps all machines have been simulated past
**Every one of the 380,268 remaining holdouts has now been simulated directly (no macro, no hashlife, no skipping) and exactly for at least 2,200,000,512 transitions without halting and without being proved a cycler.**
That is the uniform floor after this sweep (the cap is checked at 1024-step batch boundaries, hence the 512 overshoot). The remaining machines had their step total each recorded as `reason=steps`, and their summed direct simulation is 8.37e14 steps.
Earlier macro/hash-life sweeps recorded their own reach per machine, often much larger in equivalent steps, but not as a uniform floor.

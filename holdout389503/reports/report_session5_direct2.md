# Session 5 — optimised direct simulator `d2` and the D5 direct sweep

Status: **tooling, validation and pilot complete; full sweep D5_direct_2p2e9 launched and in progress** (see "Status / how to resume").
The final numbers (decisions, "steps all machines have been simulated past") are filled in at the end; what is known now is below.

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

## 5. Status / how to resume
Sweep `D5_direct_2p2e9` (input: 382,516 undecided ids, `--steps=2.2e9 --lanes=5 --tape=2^28`, 2 workers). Checkpoints in `checkpoints/D5_direct_2p2e9/` (restore with `tools/bbx/setup.sh`, resume with the
same `sweep.py run --name D5_direct_2p2e9 --engine d2 --args "--steps=2.2e9 --lanes=5 --tape=2^28" --input ids:undecided.ids --skip-decided --workers 2`; `tools/run_scripts/checkpoint_push_D5.sh` saves+pushes).
A container pause killed the pilot once; the engine is restartable per machine so no results are lost.
**Final decided counts, translated-cycler detail and the "steps all machines were simulated past" figure are pending sweep completion.**

## 6. Steps all machines have been simulated past (what can be stated now)
Every machine that finishes the D5 sweep undecided has been run **directly, exactly, for >= 2.2e9 steps** (unless it ended with `reason=tape`, listed separately in the final summary). So the sweep's
floor is 2.2e9 transitions for all remaining holdouts; this will be restated from the finished results. Earlier macro/hash sweeps recorded their own (much larger) reach per machine but not as a uniform floor.

# Hash-life sweep H1 (session 4, started 2026-12-04)

Status: **COMPLETE** (2026-12-04 01:05 to 2026-12-06 22:42 UTC, 69.6 h wall time, budget 100 h).

## Starting point
389,503 machines, 5,939 decided (5,934 H, 5 N) by the macro sweeps, **383,564 undecided**: every one of these
had already timed out in at least one long-cap macro sweep (G1/G2 k=6 at 1-2.5 s, F1/F2/F5).

## Engine work (before testing)
* The hash-life engine (`tools/bbx/hashlife.h`, engine `hash`) existed but had only been run as small tests.
* Container rewrite: `std::unordered_map` replaced by flat open-addressing tables allocated once per worker and reused
  (generation stamps). This removed a time-cap overshoot of ~40% (a 3 s cap took 4.1-4.2 s, mostly tearing down
  millions of map entries) and roughly doubled the speed. The top-level loop set (`std::set`, ~9% of time) moved to
  the same table type (+8%).
* On timeout the engine now reports its reach (steps completed at root level, a lower bound) instead of 0, plus progress
  snapshots at 250/500/1000/2000 ms.
* Validation: 300 known halts (steps <= 1e11) + 40 random known halts: every machine decided agrees exactly with the
  recorded step count and undefined cell (206 + 104 + 3 decisions, 0 mismatches; also 0 differences to the old engine).

## Tests (not counted as sweeps; data in `tests/H1_tuning/`)
All test machines are random draws from the 383,564 undecided machines, so every decision is new.
A run that finishes at t ms would finish identically under any cap >= t, so one long-cap run gives the whole
yield-vs-cap curve (`curve.py`).

**Leaf size (pilot, 5 s cap):** base 2 (320 machines) and base 4 (200) found the same halts; base 4 has a much worse
low tail of reach (p10 of log10(reach_b4/reach_b2) = -2.5); base 3 tracked base 2 but slower; base 1 hit the
memory cap far more often (8 of 23) with nothing extra. **Chosen: base 2.**

**Main test T1: 4,000 machines, base 2, 3 s cap** (pooled with the 333-machine pilot, n = 4,333):

| cap | decided | % | decisions / core-h | full list on 2 cores | expected decisions |
|---|---|---|---|---|---|
| 0.5 s | 4 | 0.092 % | 6.7 | 26.6 h | ~354 |
| 1.0 s | 9 | 0.208 % | 7.5 | 53.2 h | ~797 |
| 1.25 s | 15 | 0.346 % | **10.0** | 66.5 h | ~1,328 |
| 1.5 s | 15 | 0.346 % | 8.3 | 79.7 h | ~1,328 |
| 2.0 s | 15 | 0.346 % | 6.2 | 106 h | ~1,328 |
| 3.0 s | 16 | 0.369 % | 4.4 | 159 h | ~1,416 |

All decisions were halts (no non-halt proofs). Halts found: 7.05e8 to 1.86e13 steps. Two kinds: wide tapes
(root level 15-19, halts at 1e9-1e11 steps that the macro engine missed) and narrow counters (level 5-7, e.g. id
292523: 1.0e13 steps in 0.21 s on a 64-cell tape; id 72734: 1.9e13 steps in 1.0 s).

**Reach and new reach vs macro (T2: same 1,000 machines, macro k=6 off=0 at the same 3 s cap, the G-sweep setting):**
* reach (log10 steps) hash: p10 8.0 / median 11.0 / p90 13.3; macro: p10 9.1 / median 9.4 / p90 15.0.
* hash reaches further than macro on 52.2% of machines (>=10x on 41.7%, >=1000x on 13.8%); macro is >=10x ahead on 38.4%.
  The engines are complementary: hash wins on counters / repeated structure, macro on long uniform sweeps.
* decisions: hash 3 (290563, 367031, 13789), macro at 3 s 3 (290563, 158712, 13515). Only 290563 is common
  (hash 0.57 s, macro 2.1 s). 2 of 3 hash decisions are beyond macro reach at 3 s.
* Tape extent (G1 group = extent >= 1000 after 1e6 steps) is only a weak predictor for hash: 0.8% vs 0.44% (8 halts);
  snapshot features showed no clean discriminator, so no two-stage scheme was used.

## Choice
Efficiency peaks at 1.25 s (all sample halts found within 2 s are found by 1.25 s). Two sample halts sit at 1.10 s and
1.23 s and the host CPU changed during the tests (container restart), so **1.3 s** was chosen for margin:
expected ~69 h on 2 cores (budget 100 h), ~1,300 decisions, ~9.6 decisions/core-h.

**H1_hl2_1300:** `hash --base=2 --nodes=8e6 --tms=1300`, all 383,564 undecided machines in random order
(`shuf` seed 2026), 2 workers, started 2026-12-04 01:05 UTC.

## Result: sweep H1_hl2_1300 (complete, all 383,564 machines)
* **1,048 machines decided: 1,045 halts + 3 non-halts** (0.273%), all new: every one had already beaten all macro sweeps.
  138.6 core-h CPU (avg 1,301 ms per machine), **7.6 decisions/core-h** (G1 23.5, G2 5.5, F5 15.4, F2 23.8 on their own subsets).
  Undecided: 382,516 (382,304 timed out, 212 hit `maxlev`, see below).
* The test predicted ~0.35% / ~9.6 dec/core-h from 15 halts in 4,333 machines; the full list gave 0.27% (inside the test's
  roughly 0.2-0.6% range). The curve flattened later than hoped: yield was steady through the sweep (0.28% at 10%, 0.27% at 100%).
* **Non-halts (3):** ids 209743, 233026 and 385972, all `type=runaway` (head enters an all-blank half-tape and leaves it from the far
  side in the same state, so it repeats forever). Same argument as the macro blank-runaway proofs.
* **New totals: 6,987 decided of 389,503 (1.79%): 6,979 halts + 8 non-halts. 382,516 remain** (`lists/current_holdout_list.txt.gz`).
  Halts with 2+ undefined transitions: 75 (+14), noted in `lists/multi_undefined_halts_NOT_enumerated.tsv`, not enumerated.

**Halt sizes (steps before the undefined cell), by order of magnitude:**

| 1e8 | 1e9 | 1e10 | 1e11 | 1e12 | 1e13 | 1e14 | 1e15 | 1e16 | 1e18-19 | 1e20-24 | 1e27-31 | 1e37 | >= 2^128 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 94 | 398 | 257 | 98 | 80 | 55 | 19 | 16 | 3 | 6 | 8 | 6 | 1 | 4 |

The earlier sweeps already had 125 halts above 1e15 steps, the largest 5.5e15 (id 144342). Here **28 halts exceed 1e16 (beyond anything decided before), and four need more than 2^128 steps**
(ids 263956 >= 2^154, 80050 >= 2^196, 346901 >= 2^151, 304335 >= 2^196; the step count overflows 128 bits, the halt itself is exact).
Largest exact: id 248044, 13,217,963,366,968,316,728,395,243,521,625,608,058 steps (1.3e37). Undefined cell of the halts: B5 266, A5 240, B4 120, A2 88, A4 80, B1 79 (rest lower).
Median halt 1.3e10 steps, found in 0.6 s of CPU; median over all decisions 0.6 s, none slower than 1.37 s.

**Undecided with `reason=maxlev` (212 machines):** the tape root passed 2^200 cells within the cap, i.e. the head keeps escaping outward in
a regular way. Not proofs. Direct simulation with translated/bounded cycler detection (3e8 steps, 4096 window) closed none. These are
the natural first candidates for a non-halting (translated-cycler / spaceship) argument; ids in `sweeps/H1_hl2_1300/maxlev_ids.txt`.

## Verification (all 1,048 decisions re-run, `verification/V_H1_*`)
| re-run | confirmed | note |
|---|---|---|
| hash base 3, 8 s | 902 | different leaf size = different tree and memo structure |
| hash base 4, 8 s | 771 | |
| macro k=6 off=2, 3 s | 227 | independent engine, different block/offset (only reaches the shorter halts) |
| macro k=4 off=0, 3 s | 141 | |
| hash base 3 (2e7 nodes, 40 s) / base 1 / base 0 | 12 / 15 / 19 | on the machines the first re-runs could not finish |
| direct simulation (plain stepping) | 12 | all halts up to 7e10 steps |
| macro k=6 off=3 / k=5 off=1, 30 s | 0 / 0 | on the last 17 |

Each confirmation compares status, exact step count (or log2 within 1.5 for the four 128-bit overflows) and undefined cell.
**1,031 of 1,048 are independently confirmed (767 by two or more configurations); 0 contradictions.** All three non-halts and all four >2^128
halts are confirmed.
**17 halts have no independent confirmation** (they only appear in the H1 run): 77896, 92564, 95546, 119086, 127042, 163377, 166895, 172444, 196201, 199524, 211731, 254822, 255762, 301062, 347086, 360544, 378308.
Their step counts are 4.7e11-4.5e15; several are near-twins of each other (five at 2,639,630,082,598-604; four at 1,125,899,910,011,288; two at
4,503,599,639,996,169), which fits the earlier observation of machine families but is not a confirmation. Other leaf sizes ran into node/top-loop caps and macro
timed out. Treat these 17 as single-run results (`lists/decided_cumulative.tsv` says so in the verification column).
Caveat: all hash runs share one implementation (different leaf size and tree shape, not different code). Direct simulation and the macro engine are separate code.

## Pointers
* Re-run or extend: `tools/bbx/setup.sh`, then `tools/run_scripts/queue_H1.sh` / `poll_H1.sh` (watchdog); fold into the repo with `tools/run_scripts/build_H1.py`.
* Raw per-machine outcome of H1 including the reach reached at timeout and the stop reason: `sweeps/H1_hl2_1300/results_compact.tsv.gz`.
* Reboots: the container restarted at least twice (once during the tests, once at 03:10 UTC on 2026-12-04); the driver resumes and no result was lost or double-counted (no `reason=stop` lines in the final files).

## Suggestions
1. The remaining 382,516 are unreachable by cheap caps in both macro (<= 2.5 s) and hash (1.3 s); the yield per core-h (about 7.6 for hash, below 6 for macro k=6 at 1 s) is flat, so I would expect a further full pass at the same cost to find fewer
   than the 1,048 (both engines' easy tails are taken). A longer hash cap (3 s) adds little (test: 15 to 16 decisions in 4,333).
2. Use the engine differences: the hash engine reaches >=10x further than macro on 42% of machines and macro on 38%. A combined machine ranking (hash reach at timeout from `results_compact.tsv.gz`, macro reach) may pick the machines worth a long single run.
3. The 212 `maxlev` machines for a non-halting proof; the 17 unconfirmed halts for a second implementation or a longer direct run (each >4.7e11 steps, so hours of direct simulation per machine at 2e8 steps/s).

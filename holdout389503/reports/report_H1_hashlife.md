# Hash-life sweep H1 (session 4, started 2026-12-04)

Status: **IN PROGRESS** (full-list sweep running; this file will be completed with the results).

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

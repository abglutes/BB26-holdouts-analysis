# Audit of the block-macro sweeps (S, F, G; sessions 1-3b), 2026-12-22

> Superseded on 2026-12-26: F1-G were restated as fixed-cap stages (`report_restatement.md`). The sweeps discussed below now live in `sweeps/history/`, and the G1 gap noted at the end is closed.

Question: were these sweeps disjointed, out of order or only partly completed? The answer below is as of the audit; the gap it found was then filled by G3 (last section).

## Answer
- **Out of order and piecemeal: yes.** S1-S5 were early and band runs. F2 ran before F1. F2b and S3b are later completions of F2 and S3. G was split by tape extent with two different caps.
- **Gaps at k=3, k=4 or k=6 up to 600 ms: none found.** Every current leftover is in the recorded coverage of k=3 (400 ms), of k=4 (>= 300 ms) and of k=6 (600 ms).
- **Long k=6 (off=0): not a single-setting sweep.** G1 (2.5 s) covered 100,567 machines and G2 (1 s) covered 285,059. Of the 283,852 current leftovers, 96,347 ran at 2.5 s and 187,505 only at 1 s.
- **All 5,939 block-macro decisions reproduce** (5,934 halts with the same step count and undefined cell, 5 non-halts).

## Coverage by sweep, in run order
"Still open" = undecided by earlier sweeps when it started.

| sweep | covered | still open at start | of those, not covered |
|---|---|---|---|
| S1 | 5,431 | 389,503 | 384,072 (stopped early) |
| S2 | 36,580 | 389,484 | 352,904 (band) |
| S3 | 867 | 388,319 | 387,452 (stopped early) |
| S4 | 67,119 | 388,315 | 321,196 (band) |
| S5 | 12,000 | 387,716 | 375,716 (sample) |
| F2 | 351,436 | 387,475 | 36,039 (excluded: already run) |
| F1 | 386,804 | 386,806 | 2 (decided in tuning) |
| F5 | 386,620 | 386,622 | 2 (decided in tuning) |
| G1 | 100,567 | 385,628 | 285,061 (extent split) |
| G2 | 285,059 | 384,001 | 98,942 (extent split) |
| F2b | 35,566 | 383,566 | completes F2 |
| S3b | 8,307 | 383,566 | completes S3 |

## Limits of the old sweeps
- **Caps were CPU time.** How far a machine got depends on the host, so "300 ms" or "2.5 s" is not a reproducible reach. (F1 mostly stopped on its iteration cap instead.)
- **Coverage rests on `ids_covered.txt.gz`.** Raw per-machine rows for undecided machines were not kept, so how far each one actually ran cannot be rechecked.
- **Only grid offset 0** was swept.

## Re-run of every block-macro decision
`verification/A1_macro_rerun.tsv.gz`. The 3,297 decisions of the k=6 sweeps (F5, S5, G1, G2) were re-run at k=6 off=0 with `tools/audit/fastmacro.cpp`, a faster rewrite of the same algorithm. The other 2,642 were run the same way (2,570 reproduced, a different block size from the original), and the 72 left over with `bbx` macro k=4 off=1 (61), hash-life (4) and macro k=4 off=2,3 (7). No disagreements.

This also reproduces id 21105 directly (hash-life), which until now was confirmed only through its twin.

## A reproducible replacement for the G1 cap
G1's halts needed at most 206,921,747 macro iterations (median 8.6e7; G2's maximum was 1.0e8). A cap of **2.2e8 iterations** therefore reaches every halt G1 or G2 found, on any host, at about 1.3 s per machine with `fastmacro`.



Coverage table: `python3 -I tools/audit/coverage_audit.py`.

## G3: the completion sweep (2026-12-23/24, complete)
- **Setting:** k=6 off=0, 2.2e8 iterations, on the 187,505 leftovers that only had G2's 1 s; shuffled (seed 20261222) and run as 38 chunks.
- **Result:** **235 new halts**, no non-halting proofs. 283,852 -> **283,617** remain.
- **Sizes:** 2.2e9 to 7.97e15 steps before the undefined cell (median 7.0e11). 197 needed more than G2's 1.0e8 iterations.
- **Verification:** all 235 reproduced with the same steps and cell, 234 at k=6 off=2 and one (id 366925, the longest) at k=6 off=3 after off=2, off=4, k=4 and hash-life did not reach it.
- **One** of the 235 is a machine with 2+ undefined transitions (noted, not enumerated).
- **Still not uniform:** the other 96,347 leftovers rest on G1's 2.5 s timer. Running this setting on them would take about 20 h here.
- **Data:** `sweeps/G3_k6_2p2e8/`, `verification/G3_halts_macro_k6o2.tsv.gz`. Scripts: `tools/run_scripts/{drive_G3.sh,run_G3_chunk.sh,build_G3.py}`.

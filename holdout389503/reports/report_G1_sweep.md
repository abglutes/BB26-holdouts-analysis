# BB(2,6) holdout list: sweep G1 report (2026-11-30 to 2026-12-01)

## Result
- Starting holdout list: 389,503 machines. Already decided before this task: 3,877 (3,873 H + 4 N). Undecided at start: 385,626.
- Sweep G1_k6_2500 (macro machine, k=6 cells/block, grid offset 0, 2.5 s CPU cap per machine, up to 2e10 macro iterations) was run to completion over 100,567 undecided machines (those whose tape extent after 1e6 steps is >= 1000).
- G1 decided 1,627 machines: 1,626 halts and 1 non-halt (a runaway proof). 98,940 remain undecided (98,519 timed out, 421 hit the run limit). Decision rate 1.62%; cost 69.2 core-hours (249,013 core-s).
- New holdout list: 383,999 machines (389,503 - 5,504 decided). The 285,059 undecided machines with extent < 1000 were NOT swept (see below).
- Halt step counts: 297 at ~1e8, 72 at 1e9, 32 at 1e10, 30 at 1e11, 23 at 1e12, 300 at 1e13, 747 at 1e14, 125 at 1e15. Steps are counted up to the undefined cell.
- 18 of the G1 halts are machines with 2 or more undefined transitions. They are noted in the cumulative multi-undefined list but not enumerated, as before.

## Verification
- All 1,627 G1 decisions were re-run with an independent configuration (macro k=6, offset 2). 1,625 agreed on status, step count and undefined cell. 1 non-halt (id 382555) agreed on status; its step count differs by 2 only because the proof fires at a different point. 1 halt (id 356111) did not finish at offset 2 in 12 s, but it finished at k=6 offset 4 with the identical step count (710957670501091) and cell A4.
- A k=3 offset 0 cross-check was started but stopped early. It agreed on every machine it finished (173 of 173) but was too slow to cover the list.

## Testing and tuning (small subsets, 600-1,200 machines each)
- Tested block size k = 4, 5, 6, 7, 8, grid offsets 0-5, several per-machine time caps, and multi-offset runs.
- A single long run at offset 0 with k=6 beat several short runs at different offsets. Heavy-tailed halting times (median ~2e12 steps, up to 2e14) mean halts need long macro runs.
- The 1e6-step tape extent is the best predictor of decidability: about 3% decided at extent >= 1000, about 0.5% at 100-999, and almost nothing below 100.
- Returns per CPU second flatten after about 2 s per machine; 2.5 s was chosen to fit the time budget. No new tool was needed.

## Coverage shortfall (important)
The request was to sweep all undecided machines in about 50 hours. A 2 s-per-machine sweep of all 385,626 would need about 214 core-hours, which is far over budget. A cheap sweep (0.6 s or less) would only repeat the earlier F5 sweep. I therefore chose the highest-yield stratum (extent >= 1000, 26% of undecided machines). The lower-extent machines (extent < 1000) were not swept in this task. The G1 sweep used 69 core-hours of CPU in total.

## Files
1. 1_holdout_list_389503.txt: original list (line n = machine id n-1, 0-based).
2. 2_new_holdout_list.txt (machines) and 2b_new_holdout_ids.txt (0-based ids): the 383,999 remaining.
3. 3_decided_by_{F1,F2,F5,G1}_full_sweep.tsv: machines decided by each full-list sweep (184, 669, 994, 1,627). 3_decided_earlier_sessions_non_sweep.tsv holds the 2,030 decided earlier by band/targeted runs.
4. 4_all_decided_cumulative.tsv: all 5,504 decided machines.
Nothing from this task was written to the project.

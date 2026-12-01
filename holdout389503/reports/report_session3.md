# BB(2,6) holdout sweeps — session 3 final report (full-list sweeps only)

List: 389,503 machines (2-state, 6-symbol; undefined transition `---` = halt). Step counts = transitions executed before the undefined cell (+1 for the "halt transition counted" convention). Only sweeps that ran to completion over their full input are reported; tests/tuning runs are not.

## 1. Completed full-list sweeps

| Sweep | Engine / settings | Input | Halts | Non-halts | Decided | Decided % | CPU (core-h) | Decisions / core-h |
|---|---|---|---|---|---|---|---|---|
| S0 | direct, 1e6 steps, translated + bounded cycler detection | all 389,503 | 0 | 0 | 0 | 0 | 0.79 | 0 |
| F2 | macro k=4 off=0, 3e7 iters, 300 ms/machine | 351,436 | 668 | 1 | 669 | 0.190 % | 28.1 | 23.8 |
| F1 | macro k=3 off=0, 2e7 iters, 400 ms/machine | 386,804 (all undecided at the time) | 184 | 0 | 184 | 0.048 % | 29.4 | 6.3 |
| F5 | macro k=6 off=0, 2e8 iters, 600 ms/machine | 386,620 (all undecided at the time) | 994 | 0 | 994 | 0.257 % | 64.4 | 15.4 |

* F2 covers S4's earlier setting (k=4, 180 ms) as a strict subset, so S4 was not rerun. S2/S3 used the same k=4/300 ms setting on subsets that F2 excluded (F2 = everything not already decided or already run with that config).
* Hash-life and the Python inductive engine were run only as small tests (they decided nothing the macro engine did not), so they are not swept and not counted.
* Every sweep was checked for machines interrupted by a kill (`reason=stop`): none are left in the final files.

## 2. Totals after all sweeps
* **3,877 decided of 389,503 (0.995 %)**: 3,873 halts + 4 non-halts (all 4 are blank-runaway proofs).
* **385,626 machines remain undecided (99.0 %).**
* Previously decided (sessions 1–2, partly partial passes whose halts stand): 2,030 (2,027 H, 3 N). New this session: 1,847 (1,846 halts + 1 non-halt, id 211173, from F2).
* Contributions by pass: S1 19, tune 2, S2 1,165, S3 4, S4 599, S5 241, F2 669, F1 184, F5 994.
* CPU recorded: 133 core-hours (budget doubled to 240).
* Halts of machines with ≥2 undefined transitions: **43** (42 with 2 undefined cells, 1 with 3), noted in `multi_undefined_halts_NOT_enumerated.tsv`, not enumerated.

## 3. Verification (all 3,877 decided machines)
* 2,030 from earlier sessions: re-verified in session 2 with a second configuration (V2–V5, hash-life where needed).
* 1,847 new this session, re-run with a different block size/offset and compared on status, exact step count and undefined cell:
  * V6 macro k=6 off=3: 1,777 re-decided; 1,776 agree exactly (the one "difference" is non-halt id 211173, both prove non-halting; only the step count at proof time differs by 1, which is not meaningful).
  * V8 macro k=2 off=0: 53 more confirmed, V9 macro k=4 off=0: 14 more confirmed, all identical.
  * ids 35577, 160925, 249269: confirmed by macro k=6 off=2 and off=4 (identical steps and cells).
  * **Result: 1,847 / 1,847 new decisions confirmed, 0 contradictions.**
* Caveat 1: id 21105 (halt at 328,730,329,785 steps) can only be reached by the k=4 off=0 configuration in reasonable time. Its twin 131717 (same step count, differs in one unused transition) is confirmed by hash-life and macro k=6 off=3. 21105 itself has no independent block-size confirmation.
* Caveat 2: all verification uses the same macro-machine implementation with different block size and grid offset. Block layout changes the algorithm path completely, but it is not a separate implementation. The implementation was cross-checked earlier against direct simulation on 6,000 random machines (1,670 halts, identical steps and cells) and on the BB(2,4) champion.

## 4. Analysis
**Yield is tiny and flat.** The earlier passes (roughly 9 core-hours) decided 2,030 machines (the easy tail). The three full sweeps, 122 core-hours, added 1,847 more (15 per core-hour on average). The pool left is hard for this method: only about 1 in 100 machines halts within what the macro machines can reach.

**Which setting works.** k=4 at 300 ms was the best value (23.8 decisions/core-h). k=3 was the worst (6.3): it hit its iteration cap on 385,818 of 386,620 machines before it ran out of time, so the extra time was never used. k=6 at 600 ms was time-bound on essentially every machine (385,606 timed out) and found the most halts (994) but for twice the cost per machine. More time at k=6 would find more; fewer iterations at k=3 does not.

**Halt times are heavy-tailed.** Decided halts: median 2.0e12 steps, 77 % between 1e11 and 1e14, range 1.3e8 to 2.1e14 (max id 173712, 211,106,224,146,019 steps). By order of magnitude (10^k): 8: 419, 9: 215, 10: 242, 11: 651, 12: 1,446, 13: 868, 14: 32. The cutoff at 1e14 is the macro machine's reach at this time limit rather than a natural boundary. The 10^13 bucket dominates F5 (472 of its 994), which is the part k=4 could not reach.

**Near-duplicate machines.** Several decisions share nearly identical step counts (for example 211,106,173,814,285 / 211,106,157,037,009 / 211,106,224,146,019, and 7,491,297,350,626 vs 7,492,834,397,258, plus the 21105/131717 twin). These look like families of machines differing by tiny rule changes in unused cells, which is why decisions arrive in clumps.

**Undefined cell.** B5 (969) and A5 (849) account for 47 % of halts; symbol 5 is the usual halting read. A1 is rarest (78).

**Non-halt proofs.** Only 4 runaway proofs total across 389,503 machines and no cyclers, which fits the list being the residue after cycler/bouncer-style deciders had already been applied. The remaining 385,626 are consistent with counter/Collatz-like behaviour that block macro simulation can run but not close. Earlier tests also showed the Python inductive engine never closed a proof on real holdouts, and hash-life was no better than macro.

**Predicting decidability.** Tape extent after 1e6 steps predicted halting well in tests (extent < 1000 gave 0 decisions in 1,100 samples; ≥ 1000 gave about 1–3 %). Use it to rank machines for any further run.

## 5. Suggested next steps
1. Rank the 385,626 remaining by tape extent and run k=4/k=6 only on the high-extent portion with a longer time limit (1–5 s) rather than sweeping everything again; expect ~1–3 % there.
2. Add a multi-level inductive rule engine in C++ (the Python one is too slow to sweep) aimed at the counter-like machines that macro simulation cannot finish.
3. Verify the 43 multi-undefined halts separately if they need to be enumerated later (deliberately not done here).

## 6. Files
* `decided_all.tsv` — all 3,877 decided machines with sweep, undefined cell and verification column.
* `decided_halts_verified.tsv` — the 3,873 halts only.
* `multi_undefined_halts_NOT_enumerated.tsv` — 43 multi-undefined halts, noted not enumerated.
* Sweeps live in `/home/claude/runs/sweeps/<name>/` (restartable via `sweep.py run --name <name>`), ledger `/home/claude/runs/ledger.tsv`.

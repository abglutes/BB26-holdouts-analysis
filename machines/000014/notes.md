# Holdout #14 — `1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB`  **HALTS**

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Resolved 2026-10-28: the machine HALTS. At step 4,192,172,638 state B reads a 4 at cell 714 and the table has no rule there. The catalogue's earlier horizon was 1e9 steps (3e9 in the zoology run), so the halt lay about 1.4x beyond the longest run. Three independent engines agree on step, state, symbol, head position and extents: fastsim (accelerated), fastsim --naive (one cell per step) and a separate C simulator (embedded in machines/000014/proof/check.py); a pure-Python simulator agrees with the C one for the first 2e6 steps. Final tape width 57,617 (-56,737..+879), 56,737 left records, 879 right records, width exponent 0.489. Halting event: the symbol 4 is written only by B2 (4RB). B2 followed by B1 (5LB) steps back onto the freshly written 4: that needs state B to read a 2 with a 1 immediately to its right. Over the 4.19e9 steps B read 2 about 465 million times with right neighbour 3 (232,428,166), 5 (232,905,040), 2 (67,205) or 0 (7,724) and never 1 or 4 until the final occurrence. In the last two steps B reads a 2 at cell 714 (written one step earlier; the cell held 0 since step 4,178,013,791), writes 4 and moves right onto a 1 at cell 715 that had been on the tape since step 4,178,013,744 (14.2 million steps before the halt); B1 writes 5 and moves left back onto the new 4: halt. No law, return map or reason for the timing was found; the halt is an observation, and the proof is the run itself.

### Proven claims
- HALTS: deterministic run from the blank tape reaches state B reading 4 (halt cell B4) after exactly 4,192,172,638 steps (final head 714, extents -56,737..+879). A halt observed by exact simulation is a complete proof. Reproduced by fastsim, fastsim --naive, an independent C simulator and (first 2e6 steps) a pure-Python simulator. See proof.md and check.py.

### Computed claims
- fastsim (6 s) and fastsim --naive (27 s): status=halt steps=4192172638 halt_read=B4, state B, cur 4, pos 714, min -56737, max 879, left_records 56737, right_records 879, width_exponent 0.489; usage tables identical to the C simulator (A0 349,203,566; A1 815,413,232; A2 466,182,653; A3 233,025,871; A4 465,383,533; A5 77,356; B0 349,203,565; B1 232,982,405; B2 465,408,136; B3 582,387,281; B5 232,905,040; B4 not executed).
- B2 reads by right neighbour 0..5 over the whole run: 7,724 / 1 / 67,205 / 232,428,166 / 0 / 232,905,040 (the single '1' is the halting occurrence); by left neighbour 0..5: 232,434,555 / 116,417,961 / 116,486,539 / 0 / 69,081 / 0.
- Last steps (cell=symbol@step last written): at step 4,192,172,636 state B stands on cell 714 holding 2 (written at step 635) with cell 715 = 1 (written at step 4,178,013,744, 14.2M steps earlier); step 637: B2 writes 4 at 714, moves right; step 638: B1 (5LB) writes 5 at 715, moves left; B reads the 4 at 714: halt. Window 706..722 at the halt = 2 4 4 1 4 0 4 1 4 5 | 1 1 3 3 3 0 2; the last right record (cell 879) was at step 4,125,410,793.
- Symbol 4: single writer B2; up to 8,503 live 4s at once, lifetimes to 1e9 (symlife.c); symbol-4 lifetimes cannot be bounded, so no local safety structure existed.
- Earlier project evidence: no halt in 1e8 (halting check) / 1e9 (analysis) / 3e9 (zoology) steps; FAR ladders (k<=6 and k<=9, 500 abstractions) fail, consistent with the machine halting.

### Open claims
- No law for the left gaps X_k or the right word was ever found, so the timing of the halt (4.19e9) is unexplained and unpredicted; the halt was found by a plain horizon extension, not by theory.
- Not machine-checked (Rocq/Lean): the proof is the simulation itself, which three independent engines reproduce.

### Next steps
- None needed for the decision: #14 is decided (halting).
- Optional: explain why the context 'B reads 2 with a 1 on its right' first occurs at 4.19e9 (compare right-word evolution over the last 1e8 steps with --records and --at --dense); a halting machine with no law is a calibration case for the other lawless machines #9, #21, #25, #7.
- Optional: BB(2,6) halt-time bookkeeping: record 4,192,172,638 steps as this machine's halting time in any list of long-running halters.

### Horizon log
<!-- /BB:OBSERVATIONS -->

Halt cell: **B4** (state B reading 4). Table: A0=1RB A1=3LA A2=1RA A3=1LA A4=0LA A5=0LA; B0=2LA B1=5LB B2=4RB B3=2RB B4=--- B5=0RB.
Source: line 14 of the holdout list.
Status: **PROVEN HALTING** (new, 2026-10-28; the first halting machine in the catalogue). Evidence: **proven** — the halt is observed by exact simulation, which is a complete proof; reproduced by four independent programs.
Found by: a plain horizon extension (fastsim, 4.2e9 steps, 6 s) during a p(halt) review of all catalogued machines (`docs/history/PHALT_RANKING_2026-10-28.md`). Checker: `machines/000014/proof/check.py` (0 failures, ~20 s without fastsim, ~50 s with `--fastsim PATH --with-naive`). Proof note: `machines/000014/proof/proof.md`.

## Result
* **Halt at step 4,192,172,638**, state B reads a 4 at cell 714. Head 714; tape extent -56,737..+879 (width 57,617); 56,737 left records; 879 right records; width exponent 0.489.
* Agreement: fastsim (6 s), `fastsim --naive` (27 s), a separate one-cell-per-step C simulator (symlife.c, then the simulator embedded in the checker; ~18 s), and for the first 2e6 steps a pure-Python simulator. Same step, state, symbol, head and extents; identical usage tables (fastsim vs C).
* Earlier evidence in the project: no halt in 1e8 / 1e9 (analysis) / 3e9 (zoology run) steps; two FAR ladders (k<=6, k<=9; 500 abstractions) failed (as they must for a halting machine); zoology "Collatz-like (cryptid candidate)", difficulty 8.0, P(resolve) 0.08. The halt lay 1.4x beyond the longest earlier run.

## The halting event (read from the table and the run)
* 4 is written only by **B2 = 4RB**. B4 is the only halt, so halting = "B arrives on a cell holding 4".
* After B2 writes a 4 and moves right, state B reads the right neighbour x: x=0 -> B0 (2LA, leaves B), x=1 -> **B1 = 5LB (moves left, stays in B, lands back on the new 4 -> halt)**, x=2 -> B2 again, x=3 -> B3 (2RB), x=5 -> B5 (0RB). x=4 is never present. So **#14 halts exactly the first time state B reads a 2 with a 1 directly to its right.**
* Measured over the whole run (naive C engine): B2 reads by right neighbour 0..5 = 7,724 / **1** / 67,205 / 232,428,166 / 0 / 232,905,040. The single '1' is the halting occurrence. By left neighbour 0..5 = 232,434,555 / 116,417,961 / 116,486,539 / 0 / 69,081 / 0.
* Last steps: at step 4,192,172,636 B stands on cell 714 holding a 2 (written one step earlier; the cell had held 0 since step 4,178,013,791), cell 715 holds a 1 that has been there since step 4,178,013,744 (14.2 M steps earlier). Step 637: B2 writes 4 at 714, moves right. Step 638: B1 writes 5 at 715, moves left onto the 4. Halt. Window 706..722 at the halt: `2 4 4 1 4 0 4 1 4 5 | 1 1 3 3 3 0 2`; the last right record (cell 879) was at step 4,125,410,793.
* Symbol-4 lifetime (symlife): up to 8,503 4s live at once, lifetimes to ~1e9; i.e. the halt symbol is abundant and long-lived, so there was never a local invariant ("every 4 is consumed at once") like in #33. This is the class of machine where p(halt) was underestimated.

## What was NOT found
* No law for left gaps X_k (odd, mean ~10.4k, heavy tails), no return map, no explanation of why the context `B reads 2, 1 on its right` first occurs at 4.19e9 and not earlier. The halt is an observation; nothing predicted it.
* Not machine-checked (Rocq/Lean). The proof is a finite run that anybody can repeat in seconds.

## Consequences for the catalogue
* Counts: 36 machines = 1 proven halting (#14) + 6 proven non-halting (proof-drafts: #17, #24, #26, #28, #29, #33) + 29 undecided.
* The same horizon sweep (fastsim, 200 s cap each, 2026-10-28) found no further halt: see the horizon updates in `machines.json` and `PHALT_RANKING_2026-10-28.md`. Lesson recorded in `PIPELINE.md`: a lawless machine checked to only a few x 1e9 steps is not safe; extend the horizon first (fastsim reaches 1e11-1e13 on bouncers in minutes).

## Next steps
1. None needed for the decision.
2. Optional: replay #14 with `--records` / `--at --dense` over the last 1e8 steps and test whether the right-word signature before the halt shows up in #9, #7, #21, #25.

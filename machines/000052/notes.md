# Holdout #52 — `1RB3LB3RB2LB5RA---_2LA4RB1LB0RB3RA3LA`  **HALTS**

Halt cell **A5** (A reads 5). Table: A0=1RB A1=3LB A2=3RB A3=2LB A4=5RA A5=---; B0=2LA B1=4RB B2=1LB B3=0RB B4=3RA B5=3LA. List line 52 = file line 55.
Status **proven-halting**, evidence **proven** (halt observed by exact simulation, four engines). Session 2026-11-12. Checker `proof/check.py` (14 checks), argument `proof/proof.md`.

## Result
* Halt at step **592,874,169**: state A reads a 5 at cell 5. Extents -32..37,378. Agreement: fastsim (1.4 s), fastsim --naive, an embedded C simulator, and pure Python for the first 2e6 steps.
* Triage run (`make machine N=52`) found it directly at 5.93e8 steps; the project's usual 1e9 horizon would also have caught it. The 5 was written 4.37e8 steps earlier (step 155,881,164) and the head came back for it.
* Left edge frozen at -32 from step 155,880,972 (left records -1..-32 at steps 3, 4, 25, 30, 31, 140, ..., 14,326,701, 155,880,966..972, ratios 6-11, no law); right records 37,378.
* Usage: 11 of 12 transitions used, A5 (halt) never; B2 and B1 each ~9.2e7, B3/A4/A3/B5 ~6.8e7.

## Not found
No law for the halting time; the machine is a calibration case for lawless frozen-left bouncers (cf. #14).

## Next
None needed for the decision. Optional: replay the last 4.4e8 steps with `--records`/`--at --dense` to see how the right bouncer sends the head back to cell 6.

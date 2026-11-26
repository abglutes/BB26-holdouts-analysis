# bb6/ -- the BB(6) (6-state, 2-symbol) holdout sweep

List: `BB6_holdouts_608.txt` (608 lines, `DBID MACHINE`; "line" in all outputs = 1-based line number in this file, "db id" = first column).
Machine format is the project's: `1RB1RF_1LC1LB_1RD1LD_1RE0RA_---0LB_0LF0RC` (`---` = undefined cell = halt). Two machines (lines 416, 559) have two undefined cells.
Step-count convention (inherited from fastsim): `steps` = number of transitions executed before the head reads an undefined cell (the halting read itself is not counted).

## Layout
| path | what |
|---|---|
| `tools/fastsim.c` | fastsim (project engine, block + flat) **plus** `--ckpt FILE [--save-every S]` atomic checkpoint/resume (new). Otherwise identical to `tools/fastsim/fastsim.c`. |
| `tools/hl.c cas.c msim.c tmcommon.h symlife.c` | HashLife, Cascade, macro simulator, symbol-lifetime tracker: unchanged copies of the project tools (they were already general in states/symbols; validated for 6x2, see below). |
| `tools/validate6.py` | exactness validation (fastsim vs naive, checkpoint==uninterrupted, hl/cas/msim vs naive). |
| `tools/sweep.py` | the restartable sweep driver (phases T0, S1, S2, DEEP, LIFE). |
| `tools/report6.py` | builds `results/*.csv`, `results/summary.json` and the markdown report from the ledger. |
| `work/ledger.jsonl` | append-only ledger: one line per finished job. `work/FLAGS.jsonl`: halts / rigorous non-halt statuses / errors. |
| `ckpt/` | fastsim checkpoint files of DEEP jobs (not committed). |
| `results/` | generated tables. |

## Build
```
cd bb6/tools
gcc -O3 -march=native -o fastsim fastsim.c -lm
for t in hl cas msim; do gcc -O3 -march=native -o $t $t.c; done
gcc -O2 -o symlife symlife.c
```

## Run / resume (the same command resumes)
```
python3 sweep.py plan                       # jobs per phase, done, estimated CPU hours
python3 sweep.py run --phase T0,S1,S2 --workers 2          # screens + refinement
python3 sweep.py run --phase DEEP --deep-secs 600          # per machine best config, 600 s more each (fastsim jobs resume from ckpt/)
python3 sweep.py run --phase LIFE                          # symbol lifetime statistics
python3 sweep.py status ; python3 sweep.py flags
python3 report6.py --md ../results/REPORT.md
```
Restart safety: a job id is a pure function of (phase, line, config); finished ids are never re-run; a killed job is re-run; a torn last ledger line is ignored.
DEEP fastsim jobs save the full simulator state every 120 s (`--ckpt`), so a re-run continues from the last save and adds `--deep-secs` more seconds
(fastsim's checkpoint stores the accumulated seconds; the other tools -- hl, cas, msim -- have no state file and restart from step 0).
Re-running DEEP with a larger `--deep-secs` creates new job ids and continues each machine further.

## Validation done before any sweep (see `docs/BB6_SWEEP_REPORT.md`)
* fastsim vs `--naive`: all 608 holdouts + 60 random 6x2 machines x 9 engine/parameter configs at 2e6 steps, comparing status, steps, state, pos, min, max, width, every usage count, 30+30 records and the dense tape: 0 mismatches.
* checkpoint/resume: 10 holdouts to 1e9 steps with forced kills every 0.03 s (hundreds of restarts) equal the uninterrupted run in all those fields.
* hl (leaf 3/5/6), cas (k 4/12/28, multi-level, asymmetric), msim (k 1/3/6/10, with and without chain steps) vs the naive stepper: 192 machines at 3e5 steps and 21 holdouts at 3e7, 0 mismatches.
Simulation is never a proof except a confirmed `halt` and the rigorous `nonhalt_translated_cycler` / `nonhalt_window_cycle` statuses.

## Sweep 2 (2026-11-23..25): new tools
`tools/ind.c` (macro simulator + inductive rule prover `--prove sel|aggr` + `--reblock`), `tools/hl2.c` (leaf up to 9), `tools/cas2.c` (128-bit windows, k up to ~60),
`tools/sweep2.py` (phases N1, N2, D150; ledger `work/ledger2.jsonl`, same restart semantics), `tools/report2.py`, `tools/indcheck.py`, `tools/indlines.py`, `tools/fix2.py`, `tools/fix3.py`.
Build: `gcc -O3 -march=native -o ind ind.c -lm; gcc -O3 -march=native -o hl2 hl2.c; gcc -O3 -march=native -o cas2 cas2.c`.
Run: `python3 sweep2.py run --phase N1,N2,D150 --workers 2 --deep-secs 150` (rerunning resumes). Verify: `python3 validate6.py accel --new --n 2e5 --fuzz 30 --holdouts --stride 40`, `python3 indcheck.py fuzz 40 3e5 "--k 5 --off 2 --prove aggr"`.
Results: `results2/`, report `../docs/BB6_SWEEP2_REPORT.md`.


## Sweep 3 (uncapped ind3, pw, ctl, brd)
Build: `gcc -O3 -march=native -include string.h -I. -o ind3 ind3.c /usr/lib/x86_64-linux-gnu/libgmp.so.10 -lm; gcc -O3 -march=native -o pw pw.c ...; gcc -O3 -march=native -o ctl ctl.c; gcc -O3 -march=native -o brd brd.c` (pw: see its header; ind3 needs libgmp.so.10, headers via gmpmini.h).
Run: `python3 sweep3.py run --phase G1,G2,L --workers 2 --long-tools 1 --deep-secs 300` (restartable, ledger `work/ledger3.jsonl`); report: `python3 report3.py` -> `../docs/BB6_SWEEP3_REPORT.md`, `results3/machines3.csv`.

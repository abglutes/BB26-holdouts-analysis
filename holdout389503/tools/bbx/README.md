# bbx — BB(2,6) holdout accelerator suite

Source: `/home/claude/bbx` · runs/results: `/home/claude/runs` · list: `/home/claude/data/2x6_holdouts_389503.txt` (0-based line = machine id)

## Quick start from a fresh clone (session 4)
```
bash holdout389503/tools/bbx/setup.sh /home/claude      # builds bbx (direct+macro+hash), list, ledger, undecided.ids, restores checkpoints/
cd /home/claude/runs
python3 /home/claude/bbx/sweep.py run --name NAME --engine hash --args "--base=2 --nodes=8e6 --tms=1300" --input ids:undecided.ids --skip-decided
python3 /home/claude/bbx/sweep.py checkpoint --name NAME --out <repo>/holdout389503/checkpoints/NAME   # compact resumable copy for the repo
```
Paths can be overridden with `BBX_RUNS`, `BBX_LIST`, `BBX_DIR`. Build by hand: `g++ -O3 -march=native -DHAVE_MACRO -DHAVE_HASH -o bbx bbx.cpp`.
Background jobs can be killed and the machine can restart: re-running the same `sweep.py run --name` resumes (only ids with no result in any `p*.tsv` are run; drop `reason=stop` lines before the final summary). `run_scripts/poll_H1.sh` is the watchdog used for H1.

## Engines (all emit TSV: `id status steps cpu_ms info $`; status H = reached undefined transition, N = proved non-halting, U = undecided)
| engine | file | what it does | key params |
|---|---|---|---|
| `direct` | direct.h | optimised direct sim; translated-cycler (record-based, window W) and bounded-cycler (Brent snapshots + Zobrist) proofs | steps, tcyc, win, bcyc, tape, ms |
| `macro` | macro.h | k-cell block macro machine, grid offset, RLE tape, lazy memoised block transitions, chain steps (whole runs in one move), blank-runaway and in-block-loop proofs; u128 counts (reports `reason=big` on overflow) | k (list), off (list), ms (iterations), steps, memo, memopol, runs, tms |
| `hash` | hashlife.h | hash-consed binary tape tree, memoised (node, entry side, state) → (node, exit, state, steps); root doubling; node-loop, top-loop and runaway proofs. Session 4: flat reusable hash tables (≈2× faster, no time-cap overshoot), reach reported on timeout, progress snapshots `cp250/cp500/cp1000/cp2000=level:log10(reach):nodes` in info. Old version kept as `hashlife_v1_unordered_map.h` | base (leaf level, 2 recommended), nodes (memory cap, 8e6 ≈ 1.7 GB/worker), memo (=nodes), loopcap, maxlev, tms |
| `lfar` | lfar.cpp | non-halting only: learns a DFA from the machine's first steps (Myhill-Nerode / k-tails merging) and verifies it by exact FAR closure; certificate (DFA) in info, re-checked by `verify_lfar.py` | levels=W:h[:mode[:period[:cap]]],..., steps, levels2, steps2 (second stage for narrow-tape machines), nmax, fill |
| `ind` (python, ind.py) | ind.py | exact-bignum RLE macro engine + path-constrained symbolic rule learning, multi-level (rules used inside later symbolic runs, symbolic repeat counts, residue classes), closed-form K-fold application (pure translations: Newton sums; affine monotone rules: matrix power + binary search), non-halting proof from never-failing rules | k, off, iters, tms, maxbits, lvl, maxsym, maxattempt, rules |
| `sweep.py` | driver | restartable sweeps, ledger, summaries, multi-undefined halt notes, CPU budget | run/summary/status |

Step convention: `steps` = transitions executed before the undefined cell is hit (add 1 for the "halt transition counted" convention).

## Validation done
* 6000 random machines: macro k=1..6 (offsets 0..3) and hash base 0/2/3 agree with direct sim on all 1670 halts (step count AND undefined cell); no H/N contradictions.
* BB(2,4) champion (padded to 2x6): all engines (direct, macro k=2,3, hash, ind k=1,2,3 incl. rule firings) give 3,932,963 (=3,932,964 incl. halt transition).
* Halt of holdout 13250 confirmed by macro k=2,3,4(off1),5 independently.

* Session 4 hash rewrite: identical results to the v1 engine and to the recorded step counts/cells on 300 known halts (206 + 104 decided, 0 mismatches); sanity on 40 more (3 decided, 0 mismatches).

## Restart
`python3 sweep.py run --name <existing name> ...` resumes (workers skip finished ids). Ledger: `runs/ledger.tsv`.

## Session 13: cfar (certificate-variation FAR)
`cfar.cpp` + `cfarlib.h` (+ `farcore.h`, a verbatim copy of lfar's verify used as the reference in cross-checks) take every distinct known FAR certificate (`make_pool.py` builds the canonical, mirror-free, deduplicated pool from the L1/L2/L3 certificate files; 55,480 DFAs), vary it (families: `base`, `perm`, `edge`, `edge2`, `merge`, tracker products `last`/`max`/`first`/`par2`/`mod3`/`sat3`/`lastpar`/..., `xsmall`, `sink0`/`sinkS`) and test the variant against each target machine in both tape frames with an exact FAR closure (`kverify`, 1.9-2.9x faster than lfar's verify, cross-checked on 153,000 pairs with 0 mismatches). Output rows are `verify_lfar.py`-compatible (`type=cfar ... mirror= n= dfa=`; the DFA is written in the original machine's symbol frame). `cfar_pilot` measures per-family pair-level yield; `build_C1.py` folds a finished sweep into the repo; `run_C1.sh` is the frozen sweep driver. Frozen sweep setting and results: `sweeps/C1_cfar/`, report `reports/report_session13_cfar.md`.

## Session 14: fmc (block macro with translated-cycler detection)
`fmc.cpp` (finder), `verify_tcyc.cpp` (independent checker of `t1 t2 D` certificates), `verify_halts.py` (second run of
every halt with `bbx macro`), `drive_M1.sh` / `run_M1.sh` (resumable driver), `build_M1.py` (fold-in).
Build: `g++ -O3 -std=c++20 -march=native -DLANES=4 -o fmc fmc.cpp`.
Run: `fmc --list=F --ids=F --out=F --k=8 --off=0 --cap=3.5e8 --det=0.75 --win=4096 [--part=p --nparts=n]`.

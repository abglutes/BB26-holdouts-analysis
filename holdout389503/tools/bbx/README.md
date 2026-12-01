# bbx — BB(2,6) holdout accelerator suite

Source: `/home/claude/bbx` · runs/results: `/home/claude/runs` · list: `/home/claude/data/2x6_holdouts_389503.txt` (0-based line = machine id)

## Engines (all emit TSV: `id status steps cpu_ms info $`; status H = reached undefined transition, N = proved non-halting, U = undecided)
| engine | file | what it does | key params |
|---|---|---|---|
| `direct` | direct.h | optimised direct sim; translated-cycler (record-based, window W) and bounded-cycler (Brent snapshots + Zobrist) proofs | steps, tcyc, win, bcyc, tape, ms |
| `macro` | macro.h | k-cell block macro machine, grid offset, RLE tape, lazy memoised block transitions, chain steps (whole runs in one move), blank-runaway and in-block-loop proofs; u128 counts (reports `reason=big` on overflow) | k (list), off (list), ms (iterations), steps, memo, memopol, runs, tms |
| `hash` | hashlife.h | hash-consed binary tape tree, memoised (node, entry side, state) → (node, exit, state, steps); root doubling; node-loop and runaway proofs | base (leaf level), nodes, memo, loopcap, maxlev, tms |
| `ind` (python, ind.py) | ind.py | exact-bignum RLE macro engine + path-constrained symbolic rule learning, multi-level (rules used inside later symbolic runs, symbolic repeat counts, residue classes), closed-form K-fold application (pure translations: Newton sums; affine monotone rules: matrix power + binary search), non-halting proof from never-failing rules | k, off, iters, tms, maxbits, lvl, maxsym, maxattempt, rules |
| `sweep.py` | driver | restartable sweeps, ledger, summaries, multi-undefined halt notes, CPU budget | run/summary/status |

Step convention: `steps` = transitions executed before the undefined cell is hit (add 1 for the "halt transition counted" convention).

## Validation done
* 6000 random machines: macro k=1..6 (offsets 0..3) and hash base 0/2/3 agree with direct sim on all 1670 halts (step count AND undefined cell); no H/N contradictions.
* BB(2,4) champion (padded to 2x6): all engines (direct, macro k=2,3, hash, ind k=1,2,3 incl. rule firings) give 3,932,963 (=3,932,964 incl. halt transition).
* Halt of holdout 13250 confirmed by macro k=2,3,4(off1),5 independently.

## Restart
`python3 sweep.py run --name <existing name> ...` resumes (workers skip finished ids). Ledger: `runs/ledger.tsv`.

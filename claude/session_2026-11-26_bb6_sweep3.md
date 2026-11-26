# Session 2026-11-26: BB(6) sweep 3
Request: rebuild inductive/macro/prover without arbitrary caps, new accelerator type, narrow-class tools, long deep run, per-machine report.
Built (bb6/tools): ind3.c (uncapped GMP macro/inductive prover with schema cache), pw.c (periodic-word transducer accelerator; exact vs fastsim), ctl.c (closed tape-language prover; sound on 600 random machines), brd.c (backward-reasoning window prover; 0 unsound over 500 random machines), sweep3.py, report3.py.
Runs: G1 49,375 jobs (82 configs x 608), G2 2,432 jobs (6 s on top 4), L 608 x 300 s on best tool, L2 12 hl2 OOM re-runs. Total 52,427 jobs.
Result: no halts, no proofs. 23 machines past 1e38; 20 past 10^1000; furthest about 10^123,782 (line 303, dbid 82614) via ind3 epoch jumps. ctl/brd prove nothing. hl2 best on irregular bouncers, ind3 best on x3/2 counter machines.
Per-machine table: docs/BB6_SWEEP3_REPORT.md, results3/machines3.csv. Branch bb6-sweep-2026-11-22.
Caveats: only 1 tool x 300 s per machine in the deep run (compute-limited, 2 cores); hl2 memory-limited.

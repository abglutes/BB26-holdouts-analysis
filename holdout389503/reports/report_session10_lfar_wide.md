# Session 10: optimised learned-FAR sweep `L2_lfar_wide` (2026-12-18)

Status: **COMPLETE.** Sweep `L2_lfar_wide` covered all 285,913 machines left after R2. **1,060 proved non-halting (0.371%)**; **284,853 remain**.
Cumulative: **104,650 decided** (7,809 H, 96,841 N) = 26.87% of 389,503.

## 1. Aim
Re-run the learned-FAR decider (`tools/bbx/lfar.cpp`, unchanged source) over the leftovers with a re-tuned setting, optimised for decisions per hour,
accepting a yield far below L1's 21.4%. Budget: <= 100 h wall; used ~4.7 h wall (9.2 core-h on 2 cores) for the sweep plus ~2 h of pilots.

## 2. What was tried (pilots on random leftovers, not counted as sweeps; `tests/L2_tuning/`)
P1000 = 1,000 random leftovers (seed 2027), P4000 = 4,000 other random leftovers (seed 31337). The L1 setting decides 0/1000 by construction.
| setting | sample | N | ms/machine | dec/core-h |
|---|---|---|---|---|
| L1 setting | P1000 | 0 | 112 | 0 |
| fill=self,zero; mode 2; W 48-64 h 6-20 with nmax 500; k-tails with 1e5 steps | P1000 | 0 | 4-163 | 0 |
| L1 levels with 3e6 / 3e7 steps | P1000 | 1 / 2 | 52 / 369 | 70 / 20 |
| W=64 h6,12 (+W=100 h8), 2e6 steps | P1000 | 6 | 192 | 113 |
| W=128 h6,12, 3e6 steps (same 6 ids as W=64) | P1000 | 6 | 302 | 71 |
| W=48 h6,12, 1e6 steps | P4000 | 16 (0.40%) | 57 | 252 |
| W=64 h6,12, 1e6 steps | P4000 | 16 | 73 | 196 |
| W=64 h6 only, 2e6 steps | P4000 | 15 | 110 | 122 |
| W=80 h6,12, 1e6 steps | P4000 | 17 | 93 | 165 |
| W=64 h6,12,3,9, 2e6 steps | P4000 | 21 (0.53%) | 206 | 91 |
| the same + 3 k-tails levels + 6e6-step stage 2 | P4000 | 24 (0.60%) | 650 | 37 |
| **frozen: 48:6,48:12,64:6,64:3,64:9, 1e6 steps** | P4000 | 18 (0.45%) | 124 | 131 |
| same levels, 2e6 steps | P4000 | 21 (0.53%) | 227 | 83 |
Reading: the whole gain comes from **wider sampling windows (W >= 48; L1 stopped sampling at W <= 36 for its main levels)**, which lets the learner
see configurations of machines whose tape grows past 36 cells. Longer samples, k-tails, fill variants and mode 2 add ~nothing. Going from 1e6 to 2e6
steps bought +3/4000 for 1.8x cost (marginal ~10 dec/core-h), so the cheaper sample was frozen. Wide runs also hit memory limits at steps >= 1e7 (hash table 2*steps).

## 3. The single setting used
`lfar --levels=48:6,48:12,64:6,64:3,64:9 --steps=1e6 --nmax=300 --fill=sink` (no stage 2), `run_L2.sh`, input shuffled with seed 10.

## 4. Results
* 285,913 covered, **1,060 N, 0 H**, 115.8 ms mean (median 6.5 ms, p99 0.9 s), 9.2 core-h, **115 decisions/core-h (~230 per wall hour on 2 cores)**, ~4.7 h wall.
* Yield tracked the pilot (0.371% full vs 0.40-0.45% pilots): the pilots were slightly optimistic.
* By level: 48:6 719; 48:12 193; 64:9 130; 64:3 18; **64:6 0** (redundant after 48:6; drop it next time).
* DFA sizes 13-297 states (median 68, p90 169), much larger than L1's (median 18): these are machines whose behaviour needs big automata.
* Compared with the 21.4% of L1 at 133 ms: here 0.37% at 116 ms, i.e. ~58x lower yield for the same time per machine, as expected for the left-over tail.

## 5. Soundness
1. Known halters (all 7,809): 0 claimed non-halting (`tests/L2_tuning/sound_halters.tsv.gz`).
2. All 1,060 certificates re-checked by `tools/bbx/verify_lfar.py` (separate implementation): 1,060 OK (`verification/L2_certificates_python_check.tsv.gz`).
3. 20,000 random machines (`gen_random_tms.py 2027 20000 0.08`): 16,991 claimed N, **0 halted** in 2e6 direct steps (`bbx direct`); 3,005 halted while sampling.
4. Mutation: 200/200 original certificates accepted; 0/1,200 certificates transplanted onto other machines accepted; 9/200 single-transition mutations of a DFA were still accepted by the checker (plausibly a different valid DFA, expected for certificates with sink-like states).
Not done: formal (Rocq/Lean) verification, independent author. Prover and checker share an author and the same argument.

## 6. Lessons
* The leftovers of a learner are not exhausted by *its* tuning knobs but by its *sampling window*: the cheapest big-win knob was W (36 -> 48/64), not depth h, steps, fills or modes.
* Check which levels actually decide (64:6 decided 0) and order/cut levels by marginal yield per ms; the cost of a setting is dominated by levels that fail on every undecided machine.
* Pilot sizes of 1,000 give rates +-0.2%; use 4,000+ and expect the full yield ~15% below the best pilot.
* Memory: `sample()` allocates a 2*steps hash table per worker; steps >= 1e7 with 2 workers triggered the OOM killer. Keep steps <= 6e6 or run one worker.
* Per-machine cost is very skewed (median 6 ms, mean 116 ms): a per-machine wall guard could cut cost with little yield loss (not tried).

## 7. Next steps for possible future sweeps (ordered by evidence)
1. **L3 with W 80-128 only on machines where the sample ended on the width cap**, and drop 64:6: W=80 gave 17 vs W=64's 16 on P4000 at 93 vs 73 ms, so expect only a small gain (a few extra decisions per 4,000) at higher cost per machine; untested at scale.
2. **Two-sided / bidirectional DFAs or a DFA on each side** (current FAR reads one side from the far end); the failing machines are those with big, structured configurations on both sides of the head.
3. **Counter-aware automata (weighted/Presburger-style)** for the 284,853 leftovers, including the ones that still need > 297 states; nmax 300 was never the binding limit in pilots (nmax 500-800 gave no gain), so the limit is the automaton family, not its size.
4. **Certificate transfer**: try each of the 82k L1/L2 DFAs on structurally similar leftovers (same transition skeleton up to symbol/state renaming).
5. Items 1-9 of the open list in `sweeps_389503` / `README.md` (big-exponent arithmetic in `rulep2`, growing-shape lemmas, formal verification) remain open and have higher upside per hour than further lfar tuning.
6. Do not re-run lfar with fill modes, mode 2, k-tails or larger steps: measured ~0.

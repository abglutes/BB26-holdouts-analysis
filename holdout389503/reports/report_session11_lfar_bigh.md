# Session 11: iterated learned-FAR sweep `L3_lfar_bigh` (2026-12-18)

Status: **COMPLETE.** Sweep `L3_lfar_bigh` covered all 284,853 machines left after L2. **63 proved non-halting (0.022%)**; **284,790 remain**.
Cumulative: **104,713 decided** (7,809 H, 96,904 N) = 26.88% of 389,503.

## 1. Aim
Re-run the learned-FAR decider (`tools/bbx/lfar.cpp`, unchanged source) on the L2 leftovers with a re-tuned setting, optimised for decisions per hour.
Rule set by the user: run pilots first; if projected yield < 5 decisions/hour, report issues and do not run the full list. L2 had given >100/hour, so scope for a further pass was expected.

## 2. Pilots (random leftovers of L2; `tests/L3_tuning/`)
P4000 = 4,000 random leftovers (seed 1218); P12000 = a further 12,000 (same shuffle). The L2 setting decides 0 on any leftover by construction (control).
| setting | sample | N | ms/machine | dec/core-h |
|---|---|---|---|---|
| L2 setting (48:6,48:12,64:6,64:3,64:9) | P4000 | 0 | 144 | 0 |
| period 2,3,4,6 (W 48/64, h 6) | P4000 | 0 | 139 | 0 |
| W 96/128, h 6/12 | P4000 | 0 | 209 | 0 |
| **h 18/24 at W 48/64** | P4000 | 1 | 269 | 3.4 |
| cap on configurations 300/1000/3000 | P4000 | 0 | 43 | 0 |
| 1e5 steps | P4000 | 0 | 17 | 0 |
| h 18/24/18, nmax 800 | P4000 | 1 | 199 | 4.5 |
| **W=48 h=18 only, nmax 300** | P12000 | 4 (0.033%) | 76 | 15.9 |
Reading: the L2 leftovers are exhausted along width, period, caps and sample length. The only knob that decided anything was a **longer tail history (h>=18)**, and W=48 h=18 alone was the cheapest. Projected: 15.9/core-h pilot, minus the expected ~15% optimism -> ~13, above the 5/hour floor, so the full sweep was run.

## 3. The single setting used
`lfar --levels=48:18 --steps=1e6 --nmax=300 --fill=sink`, `run_L3.sh`, input shuffled with seed 11.

## 4. Results
* 284,853 covered, **63 N, 0 H**, 67 ms mean, 5.30 core-h, **11.9 decisions/core-h (~24 per wall hour on 2 cores)**, ~2.7 h compute (the sweep was interrupted twice by session shutdowns and resumed via `run_L3.sh`; results are restart-safe).
* Pilot 15.9 vs full 11.9 per core-h: pilots were ~25% optimistic (small-sample noise; 4 hits).
* DFA sizes 55-287 states (median 137, p90 234): large automata, close to nmax 300 (a few machines may need more; nmax 800 gave 1/4000 in the pilot, same as nmax 300).
* Yield dropped from 0.371% (L2) to 0.022% (L3), about 17x lower; per core-hour about 10x lower (115 -> 11.9).

## 5. Soundness
1. Known halters (all 7,809, ids 0-based): 0 claimed non-halting (`tests/L3_tuning/sound_halters.tsv.gz`). A first attempt with off-by-one ids gave 939 "N"; that was a harness indexing error (neighbouring machines), confirmed by checking ledger ids against the list.
2. All 63 certificates re-checked by `tools/bbx/verify_lfar.py` (separate implementation): 63/63 OK (`verification/L3_certificates_python_check.tsv.gz`).
3. 20,000 random machines (`gen_random_tms.py 2027 20000 0.08`): 16,987 claimed N, 3,005 halted while sampling, 8 undecided. The 16,987 claimed-N machines were run directly for 2e6 steps: **0 halted** (13,486 proved by cycle detection, 3,501 still running).
Not done: formal verification or independent author; mutation tests of certificates (done in session 10; unchanged checker).

## 6. Lessons
* After L1 (small automata) and L2 (wide windows), learned FAR is nearly exhausted on this list: 63 in 285k.
* Cost per decision rose ~10x; a further lfar pass is not worthwhile unless the automaton family changes.
* Harness caution: ledger ids are 0-based; do not subtract 1.
* Long sweeps in this environment can be killed at session shutdown; `sweep.py` resumes cleanly, so poll and relaunch.

## 7. Next steps (ordered by evidence)
1. Stop tuning lfar knobs (period, W 96+, caps, short samples, nmax: all measured 0 here).
2. Bidirectional / two-sided DFAs, and counter-aware (weighted) automata for the large-automaton leftovers.
3. Certificate transfer of the ~82k L1/L2/L3 DFAs to structurally similar leftovers.
4. Open items in the main README (big-exponent arithmetic in rulep2, growing-shape lemmas, formal verification) have higher upside per hour.

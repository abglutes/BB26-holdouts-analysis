# Session 6 — learned-FAR decider `lfar` and the L1 full-list sweep (2026-12-13)

Status: **COMPLETE.** Sweep `L1_lfar` covered all 380,268 machines left after D5. **81,409 proved non-halting (21.4%)**; **298,859 remain**.
Cumulative state of the 389,503 list: **90,644 decided** (7,766 halting, 82,878 non-halting).

## 1. Aim
Decide the three machines that the earlier per-machine work had proved (proof-draft) and that were still on the live list:
| earlier # | id | halt cell | L1 result |
|---|---|---|---|
| 17 | 61951 | B3 | **decided** (13-state DFA) |
| 43 | 61961 | B5 | **decided** (14-state DFA) |
| 38 | 61958 | B1 | **not decided** |

#38 is a quadratic bouncer whose block lengths are linearly related (a+i+j=2k). The learned DFA grows without bound with the look-ahead
(7 -> 85 / 201 states for h=1..9), and run-length-modulo automata also fail. It needs a symbolic/inductive prover, not a finite automaton.

## 2. Method (`tools/bbx/lfar.cpp`)
FAR (finite automata reduction): pick a DFA that reads the tape on one side of the head from the far end; saturate the NFA over
(DFA state, head state) + HALT that is closed under TM predecessors; if the blank start configuration is rejected, the machine never halts.
Enumerating DFAs is hopeless beyond about 5 states with 6 symbols. `lfar` instead **learns** the DFA from the machine's own run:
* sample the distinct configurations of the first steps (both mirror directions are tried);
* mode 0 (Myhill-Nerode): two prefixes are merged iff they occur with the same set of completions of length <= h (configurations of width <= W);
* mode 1 (k-tails): merged iff followed by the same sets of next h cells (head and state marked);
* transitions never observed go to an absorbing sink state;
* verify exactly. Learning is only a heuristic; soundness rests entirely on the verification.

## 3. The single setting used
`--levels=16:6,28:12,22:9,36:14,16:2:1:1:20000,24:4:1:1:30000,40:2:1:1:30000,60:3:1:1:60000,32:8:1:1:30000,80:4:1:1:60000 --steps=1e5 --levels2=22:9,28:12,36:14 --steps2=1.5e6 --nmax=200 --fill=sink`
Levels are `W:h:mode:period:cap`, tried in order until one verifies. The second stage (longer sample) runs only for narrow-tape machines
(first sample ended on the step cap). Every machine got the same arguments.

## 4. Tuning (random samples of the live list, not counted as sweeps; `tests/L1_tuning/`)
* Levels 16:6,28:12 alone: 366/2000 (18.3%) at 13 ms. Deeper mode-0 levels saturate quickly (+0.25-0.5%).
* k-tails (mode 1) adds about 1.5% of the leftovers. Period-mod-p state splitting (tested p=2..6) added nothing measurable.
* nmax 500 and 3e6-step samples add under 1% at several times the cost.
* Frozen setting: 408/2000 (20.4%) at 121 ms. Full list: 21.4% at 133 ms, 14.0 core-h, 7.1 h wall on 2 cores.

## 5. Soundness checks
1. **Known halters:** all 7,766 halting machines of the list, same setting: 0 claimed non-halting.
2. **Every certificate** (81,409 of 81,409) re-checked by `tools/bbx/verify_lfar.py`, a separate implementation in Python: 0 failures.
   (`verification/L1_certificates_python_check.tsv.gz`)
3. **Replay:** 1,000 random certificates, 320,000 configurations actually reached: none accepted by the certified NFA (`tests/L1_tuning/prop.py`).
4. **Random machines:** 200,000 random 2x6 machines (8% undefined cells), shorter levels: 168,998 claimed non-halting,
   none halted in 200,000 steps of `bbx direct` (seed 2026, `gen_random_tms.py 2026 200000 0.08`).
Not done: formal (Rocq/Lean) verification of the checker; independent review by another person. The two implementations share an author
and the same mathematical argument, so a flaw in the argument itself would pass both; checks 1, 3 and 4 are the guard against that.

## 6. Results
* By level: 16:6 61,315; 28:12 12,265; 22:9 2,546; 16:2 k-tails 1,903; 36:14 1,512; 24:4 k-tails 570; 60:3 k-tails 476;
  40:2 k-tails 430; 80:4 k-tails 381; 32:8 k-tails 11. (Attribution = first level that verified.)
* DFA states: min 5, median 18, 90th percentile 47, max 201.
* Other machines from the earlier 1-57 set that were decided: **#11, #12, #23** (ids 61947, 61948, 61955; earlier "verified-law", undecided).
  Still undecided from that set on the live list: #1, 2, 6, 9, 13, 16, 19, 21, 22, 31, 35, 38, 39, 41, 45, 46, 50.

## 7. Files and reproduction
`sweeps/L1_lfar/`: `decided.tsv`, `certificates.tsv.gz` (id, mirror, DFA), `results_compact.tsv.gz`, `ids_covered.txt.gz`, `summary.json`.
Reproduce: `bash tools/bbx/setup.sh /home/claude`, then `bash tools/run_scripts/run_L1.sh` on the pre-L1 undecided ids
(`ids_covered.txt.gz`); fold in with `tools/run_scripts/build_L1.py RUNS LIST holdout389503`.

## 8. Next ideas (not run)
* The machines remaining have had only D5-era direct simulation plus this; a symbolic/inductive prover is the route for #38 and similar.
* Better learners on the 298,859 leftovers: two-sided or weighted (counter) automata, state-merging guided by failed verifications.

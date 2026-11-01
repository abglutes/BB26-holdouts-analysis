# Cross-check against an independent ChatGPT analysis of #1-#21 (2026-10-11)

Sources compared: `BB26_zoology_difficulty_repository_1_to_21.md/.xlsx` and `BB26_holdouts_analysis_through_21_2.xlsx` (ChatGPT) versus this repo.

## Verified facts
- All 21 machine strings and halt cells agree.
- #20 and #21 transition-usage counts and visited ranges at 1e9 steps agree exactly with this repo's C simulator.
- #11 `T(n+2)=3T(n)+14n+4` (27 checks) and #12 `T(n+2)=2T(n)+11n+6` (42 checks) reproduce on this simulator with no mismatches.
- #20 `T(n)=4^(n-1)+6-n` with tape `1 (40)^(n-2) 11 0`: correct, and `C_n -> C_(n+1)` takes exactly `3*4^(n-1)-1` steps for n=3..14 (`machines/000020/tools/check_frontier_map.py`).

## My mistakes / omissions (fixed)
1. **#20: I missed the simple right-frontier family** and analysed only the left records Q(N). Both are now in meta/notes; difficulty re-scored 4.6 -> 3.7.
2. **Difficulty #2 and #6 were too optimistic** (4.4 -> 5.5 and 5.3). I let "exact laws found" lower the score although #2 has a regime change (fuel exhausted at ~1.6e13 steps, after which the prefix is consumed differently) and #6 still has empirical recurrences (Y_m, Z_m, e_m).
3. **#7 and #9 labelled Collatz-like with only "tentative" confidence** was an over-reach on thin evidence; confidence is now "speculative".
4. #17 is marked `proven-nonhalting` while its evidence tag is `proof-draft`: the proof is a paper proof plus mechanical checks of its lemmas, not Rocq-checked. Treat it as "proof written, not formally verified".

## ChatGPT's mistakes / weak points
- **#20 predecessor count**: lists five B5-predecessor contexts including "B3-right-5"; B3 is `4RA` and enters A, so there are four (A0, A3, A5 right into B; B4 left into B).
- **#3**: claims `T(n+4)=16T(n)+855`. The exactly verified left-edge law here is `T(n)=(16^n-1140n+2304)/20` (n>=2), whose 16-fold difference is `855n-1785`, i.e. linear, not constant. The constant form is not reproduced on any event series I tried.
- **Zoology labels contradict its own width data**: #5 (width 37 at 1e9, Fibonacci-type times) and #17 (width 52) are log-width counters, not bouncers; #18 (width ~28,000 at 1e9) is polynomial (a bouncer), not "embedded in a counter".
- "All predecessor contexts absent in the run" is **tautological** for a non-halting run (a present context would have halted), so it is not evidence. The informative quantity is the distribution of neighbour symbols (e.g. #18 A3 sees only 2 or 4 on its right).
- The 0-100 grades have no calibration, ranges or probabilities; the "Why this grade" text is a template shared by many machines; #5's "proved L_n -> R_n" is acknowledged as not re-derived.
- It has no FAR/closed-language search, no verified return maps beyond frontier formulas, and nothing proved (#17 is listed as undecided).

## Rankings
Spearman rank correlation between the two difficulty orderings (n=21): about 0.6. Agreement: #11, #12, #16, #14, #19 close. Largest disagreements (my rank - theirs, 1 = easiest): #17 -8 (I proved it), #10 -7.5, #4 -7.5, #2 -6, #15 +12, #18 +10, #21 +7, #7 +5.5, #13 +5.
- ChatGPT scores #15 and #18 as easier: its target is only a safety invariant (A3 has a blank/2-or-4 neighbour), and a guarded 3-step macro already exists. I scored them harder because FAR fails and #15 has an unexplained bounded quasi-periodic residue (the invariant is not local, so it is not a one-step induction). Neither of us has a proof, so this is open.
- I score #4, #10 easier because exact laws are verified to 1e13+ steps; it scores them 79 and 69 because it had only 2e9-step evidence.

## Pipeline comparison
- This repo: reproducible code (C simulators, run-to-record tool, return-map checkers, FAR ladder, counter/grammar learners), runs to 1e10-7e10 steps, exact laws verified by a separate program, per-machine meta/notes with claims split into proven/computed/open, difficulty with five components, ranges and P(resolve), one written proof (#17).
- ChatGPT: lighter simulation (1e9) but careful bookkeeping: exact transition tables, halt-predecessor enumeration, symbol-writer/marker provenance, an audit sheet that withdrew #14's false proof and a clear evidence ladder; it noticed #20's clean frontier before me.
- Deeper analysis: this repo. More careful on a few single observations and conservative labelling: ChatGPT. Both agree nothing except possibly #17 is proved.

## Added after this comparison
- `src/halfctx.c` / `build/halfctx`: for each machine, the transitions entering the halt state and the histogram of neighbour symbols each sees; output for #1-#21 at 2e8 steps in `docs/HALT_CONTEXTS_2e8.txt`.
- Reanalysis goals: (a) automate detection of regular first-arrival frontier languages and fit T(n) (the thing I missed on #20); (b) track symbol writers/lifetimes (marker provenance) per machine; (c) re-run difficulty after proofs of the C_n maps; (d) re-test #15/#18 safety invariants as candidate inductive closures.

# Session 7: shape-invariant prover sweep P1_sip

## Aim
Decide, by one single-setting decider sweep over the whole current holdout list (298,859 machines), the machine
that was proved in earlier per-machine work, was still in the 389,503 list, and had not been decided by any earlier sweep.
Of the three earlier "proved" machines, #17 (id 61951) and #43 (id 61961) had already been decided by L1 (learned FAR).
Only **#38 (id 61958, `1RB3RA4LB4LA0RB3LA_2LA---3LB5RB3RB2LA`)** remained. It is a cubic bouncer (period 6) and non-regular,
so L1's DFA method cannot decide it. A new decider was needed.

## Method: SIP (`tools/bbx/sip.py`)
- Macro-step semantics (one transition, then whole self-loop block passes accelerated). A self-loop on blank forever counts as a runaway (non-halting).
- A *shape* = (state, head symbol, run-length block symbol sequences left/right). A *cut state* = shape + polytope of block counts (all >= 1 plus linear rows).
- Heuristic learning: sample 60,000 macro-steps, take shapes recurring >= 12 times at direction reversals as cut shapes, cluster samples into phases (greedy decision tree on quasi-invariant linear forms), learn per-cluster polytopes from stable template bounds (single, pair and triple forms), then widen by a fixpoint loop (<= 2 relaxations, else drop); unmatched images get a catch-all state.
- Proof = closure: blank start reaches a cut state; every symbolic path from every cut state reaches a cut state whose rows contain the image, or runs off on blank; no feasible path reaches an undefined (halting) transition. Soundness depends only on this closure check, not on the heuristics.
- Single setting (`SETTING` in sip.py): s0=12000 macro-steps with <= 100 distinct turn shapes, nmacro=60000, R=12, 12 s CPU limit per machine (`--tlimit 12`).

## Independent exact checker (`tools/bbx/verify_sip.py`)
Written separately: Fraction arithmetic, own exact simplex, own executor. Checks (A) micro-step simulation from blank reaches a cut state, (B) closure by exact entailment, runaway certificates by micro-simulation, plus a replay property test (random lattice points per cut state must reach a cut state without halting; time-bounded, an extra test only).
Mutation tests: dropping rows/states or applying a certificate to another machine is rejected.

## Tuning and soundness tests (`tests/P1_tuning/`)
- All 7,766 known halters: 0 claimed non-halting.
- 4,000 random machines: 2,851 claimed N; 2,536 runaways and 315 real certificates all pass the exact check; direct simulation of all 2,851 for 2e6 steps: 0 halts.
- Candidate sample (300) yielded 2%; random undecided sample ~0.17%.
- Raising the S0 shape threshold to 400 gave no extra decisions, so 100 was kept.

## Sweep
- 298,859 machines (all undecided after L1), shuffled seed 7, 2 workers, started 2026-12-14 23:10, finished 2026-12-15 15:16 UTC (~16 h wall, 31.9 core-h; mean 384 ms, median 33 ms, p99 7.4 s, max 12.0 s per machine).
- Yield per fifth of input order: 113, 102, 109, 103, 87 (roughly constant, ~32 proofs/h), so the extended time allowance (150 h) was not needed; the sweep stayed far under the 40 h limit.
- **514 machines proved non-halting (0.17%)**, all certificates passed `verify_sip` (exact) and replay; cut states min/median/max 4/22/153.
- Undecided reasons: s0-many-shapes 127,840; too_many_blocks 123,584; halt-reachable 27,152; path_too_long 6,233; fragmented 5,262; wide-shape 4,618; too_many_states 2,190; timeout 1,343; too_many_leaves 122; no-recurring-shape 1.

## Result for the target
- **#38 (id 61958) is decided non-halting by P1_sip**: certificate with 115 cut states from 33 shapes, orbit entering at step 223, exact check OK (4.5 s in sweep).
- #17 and #43: already decided by L1. No other earlier machines were newly decided (#1, 2, 6, 9, 13, 16, 19, 21, 22, 31, 35, 39, 41, 45, 46, 50 remain live; #11, 12, 23 were L1).
- New totals: 91,158 decided (7,766 halting, 83,392 non-halting); 298,345 remaining.

## Limitations
- No formal (Rocq/Lean) verification; the checker shares an author and the same mathematical argument as the prover.
- LP entailment is over the reals (sound, possibly incomplete).
- Replay is bounded testing, not part of the proof; for a few certificates (e.g. id 276851) it was time-capped.
- The decider is heuristic with low yield; most failures are blow-up in block count or halt-reachable over-approximation.

## Ideas
Better phase clustering and relational (counter-pair) invariants, allowing non-polytope cut regions for halt-reachable cases, handling machines with many shapes via coarser macro-states.

## Files
`sweeps/P1_sip/` (decided.tsv, certificates.jsonl.gz, summary.json), `verification/P1_certificates_exact_check.tsv.gz`, `lists/decided_by_sweep/P1_sip.tsv`, `tools/run_scripts/{run_P1.sh,build_P1.py}`.

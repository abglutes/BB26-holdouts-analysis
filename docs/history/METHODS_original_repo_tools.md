# Methods of the original repository tools (not in this repo)

Moved out of `docs/METHODS.md` in cleanup stage 4. These describe tools of the earlier repository (`bb26/analyze.py`, `src/sim.c`, FAR search, frontier maps, lemma engine). Their role is now played by `tools/fastsim`, `bb stage triage|zoo` and the proof checkers; FAR-style search is a planned decider (see `docs/EXTEND.md`).

## The automatic battery (`bb26/analyze.py`)

1. **Simulation** (`src/sim.c`): checkpoints at each doubling of the step count (extents), first 20,000 left/right records, transition counts.
2. **Growth class:** least-squares fit of log(width) vs log(t) on the second half of the checkpoints.
   * exponent < 0.12 and width linear in log2 t → logarithmic;
   * ~1/3, ~1/2, ~1 → cube-root, square-root, linear;
   * unchanged extent over the last checkpoints → bounded, **unless** record times are geometric (exponential counters change width only every factor ~16 in time).
3. **Record laws:** geometric growth of record times; integer-ratio recurrences `T(n+lag) = r·T(n) + (quasi)polynomial` for lag 1–3; exact quasi-polynomials of degree ≤ 6 and period ≤ 30; rational fits per residue class.
4. **Snapshots:** compressed tape at selected records (Python re-simulation, at most 3e6 steps).

Everything is an observation. A detected law means "exact on this data", not "holds forever".

## FAR certificate search (tool not in this repo; planned as a decider, see docs/DECIDERS.md)
k-gram window DFAs (dead sink makes them total) for the left/right half-tapes; the abstract closure is explored and, if it never contains a halting cell, the machine never halts. `far.verify_certificate` re-checks independently. Result files: `analysis/far.json` (failure log) or `analysis/far_certificate.json`. Failure is common (#3, #5): invariants needing counters are not window properties. Never use window-pruned variants (unsound).

## Frontier maps and the lemma engine (added 2026-10-12; `bb26/` tools are not in this repo)
`bb26/fmap.py` re-runs the machine from each fitted frontier tape to the next new extreme (build/runto) and chains the identified families: a finite verification of C_n -> C_(n+1) with exact step counts. `bb26/induct.py` + `bb26/lemma.py` prove parametric one-pass lemmas symbolically (traversal rules, exponent lower bounds, parity splits, wall symbol); see docs/PIPELINE.md stage 7. (Spec example was in the original repository.)


# Methods and how to read the results

## Status and evidence

| evidence | meaning |
|---|---|
| none | scaffolded only |
| empirical | patterns seen in simulation only |
| verified-law | an exact law (e.g. a closed form for record times) matched direct simulation over a stated range |
| validated-simulation | an accelerated simulator reproduced a full direct run **exactly** at many checkpoints, then was extended |
| proof-draft | a formal proof exists but has not been machine-checked |
| proven | machine-checked or fully rigorous proof |

A machine is only `proven-nonhalting` / `proven-halting` with evidence `proof-draft` or `proven` and a non-empty `claims.proven`.
`proof-draft` is allowed with status `undecided` to record that a proof is *in progress*.

## Terms

* **Record (left/right):** the head reaches a tape cell further out than ever before.
* **Bouncer:** the head sweeps back and forth over a growing region; time grows like (width)^2.
* **Counter:** part of the tape evolves like an odometer; growth of the width is then logarithmic (exponential counters) or a slow power (sqrt-sized counters).
* **Return map:** the map from the configuration at one left record to the next; often piecewise affine.
* **Collapsed simulation:** delete the middle of a long uniform block and charge its cost analytically; trustworthy only if validated exactly against the full run and shown independent of the block length kept.
* **Quasi-polynomial (degree d, period p):** for each residue class mod p the sequence is a polynomial of degree d in n. Detected by `Δ_p^(d+1) = 0` and then fitted per residue class with rational arithmetic.
* **FAR (finite automaton reduction):** a proof method: a finite abstraction of the tape closed under the machine's steps that never contains a halting configuration.

## The automatic battery (`bb26/analyze.py`)

1. **Simulation** (`src/sim.c`): checkpoints at each doubling of the step count (extents), first 20,000 left/right records, transition counts.
2. **Growth class:** least-squares fit of log(width) vs log(t) on the second half of the checkpoints.
   * exponent < 0.12 and width linear in log2 t → logarithmic;
   * ~1/3, ~1/2, ~1 → cube-root, square-root, linear;
   * unchanged extent over the last checkpoints → bounded, **unless** record times are geometric (exponential counters change width only every factor ~16 in time).
3. **Record laws:** geometric growth of record times; integer-ratio recurrences `T(n+lag) = r·T(n) + (quasi)polynomial` for lag 1–3; exact quasi-polynomials of degree ≤ 6 and period ≤ 30; rational fits per residue class.
4. **Snapshots:** compressed tape at selected records (Python re-simulation, at most 3e6 steps).

Everything is an observation. A detected law means "exact on this data", not "holds forever".

## Limits to remember

* Record detection uses the first 20,000 records per side; extremely fast-growing machines may need `--records`.
* The growth classifier needs ≥ 5 checkpoints at t ≥ 1000.
* Hand analyses live in `machines/NNNNNN/proof/check.py`; they are not part of the portable toolkit.

## FAR certificate search (tool not in this repo; planned as a decider, see docs/DECIDERS.md)
k-gram window DFAs (dead sink makes them total) for the left/right half-tapes; the abstract closure is explored and, if it never contains a halting cell, the machine never halts. `far.verify_certificate` re-checks independently. Result files: `analysis/far.json` (failure log) or `analysis/far_certificate.json`. Failure is common (#3, #5): invariants needing counters are not window properties. Never use window-pruned variants (unsound).

## Frontier maps and the lemma engine (added 2026-10-12; `bb26/` tools are not in this repo)
`bb26/fmap.py` re-runs the machine from each fitted frontier tape to the next new extreme (build/runto) and chains the identified families: a finite verification of C_n -> C_(n+1) with exact step counts. `bb26/induct.py` + `bb26/lemma.py` prove parametric one-pass lemmas symbolically (traversal rules, exponent lower bounds, parity splits, wall symbol); see docs/PIPELINE.md stage 7. (Spec example was in the original repository.)

## Zoology labels are measurements (added 2026-10-25)
A zoology label is an observation at a finite horizon. It is backed by `bb/zoo/features.py` (side exponents, record-law fit, usage) and `bb/zoo/regularity.py` (exact quasi-polynomial test of record times); `bb/zoo/classify.py` stores the fine family and caveats. A fitted exponent is not an asymptotic law (#28), exponent does not separate regular from chaotic machines (#24/#26/#29 vs #1/#22), and a failed test with few records is "n/a", not "none". Labels never change a status or evidence level.

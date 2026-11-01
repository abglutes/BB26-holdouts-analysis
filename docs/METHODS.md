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
* **FAR (finite automaton reduction):** a proof method: a finite abstraction of the tape closed under the machine's steps that never contains a halting configuration (not implemented here; see `docs/EXTEND.md`).

## What the automatic stages measure

`bb stage triage N` (fastsim, exact) records status, final extents, checkpoints at each doubling of the step count, the first records per side and transition usage. `bb stage zoo N` adds, from the same run (`bb/zoo/features.py`, `bb/zoo/regularity.py`):

1. **Side exponents:** fitted exponent of the left and right extent against steps (frozen/log < 0.15, cube-root 0.28-0.40, sqrt 0.42-0.58), plus the exponent of the total width.
2. **Record laws:** geometric or polynomial growth of record times per side, and an exact quasi-polynomial test (degree <= 4, period <= 24, integer finite differences after a burn-in).
3. **Fine family:** a mechanical label (`bb/zoo/classify.py`) with explicit manual overrides and caveat flags.

Everything is an observation. A detected law means "exact on this data", not "holds forever".

## Limits to remember

* Record detection uses a bounded number of records per side (`bb/zoo`: 2,000 by default); extremely fast-growing machines may need more.
* The growth classifier needs ≥ 5 checkpoints at t ≥ 1000.
* Hand analyses live in `machines/NNNNNN/proof/check.py`; they are not part of the portable toolkit.

## Zoology labels are measurements (added 2026-10-25)
A zoology label is an observation at a finite horizon. It is backed by `bb/zoo/features.py` (side exponents, record-law fit, usage) and `bb/zoo/regularity.py` (exact quasi-polynomial test of record times); `bb/zoo/classify.py` stores the fine family and caveats. A fitted exponent is not an asymptotic law (#28), exponent does not separate regular from chaotic machines (#24/#26/#29 vs #1/#22), and a failed test with few records is "n/a", not "none". Labels never change a status or evidence level.

Tool material of the earlier repository (FAR search, frontier maps, lemma engine): `docs/history/METHODS_original_repo_tools.md`.

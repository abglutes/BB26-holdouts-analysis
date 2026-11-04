# Difficulty model (estimated, 1–10)

**These are my subjective estimates**, not measurements. They exist to prioritise work and to be
argued with. The score is computed from five component scores stored in each machine record of `machines/NNNNNN/meta.json`
(so you can change a component and regenerate with `make publish`):

| component | weight | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|---|
| `d_abstraction` | 0.5 | FAR/CTL certificate exists | FAR fails (k≤6) | FAR also fails k≤9 with large closure | – | – |
| `d_hierarchy` | 1.0 | one pass | – | two modes / levels | three | four nested levels |
| `d_law` | 1.0 | proof exists | full macro-rule validated | exact record law only | partial law, bounded unexplained residue | no law |
| `d_arithmetic` | 1.0 | none | tag mod k / parity | two-parameter pump, Fibonacci/Pell recurrence | 2-adic, ruler, popcount, nested overflow | quasi-periodic residue |
| `d_chaos` | 1.5 | none | – | irregular but bounded | chaotic tail | chaotic piecewise-affine return map |

`score = 1 + 9 × Σ(weight × component) / 20`. The range is ±0.8 (±1.5 if chaos ≥ 3, ±0.4 if a proof exists).
`P(resolve)` is a monotone map of the score (≈0.95 at 2.5, 0.65 at 4.5, 0.30 at 6.5, 0.04 at 8.5) = my probability that
this repository's technique (pass / pump lemmas + an invariant on a counter) settles the machine with a few more
sessions. Effort bands: ≤3.5 about 1 session; ≤4.5 2–4; ≤5.5 4–8; ≤6.5 8–20; ≤7.5 20+; above that no known route.

## p_halt conventions (comparable across sessions)

`p_halt` = my probability that the machine halts. It is a judgement, not a measurement; the rule below only makes sessions consistent. It is built from the 38 values in the
catalogue (2026-11-04), so it describes how those were set, not truth. Start from the base for the evidence level, then apply multipliers and round to 2 significant digits.

| evidence of the current record | base p_halt | observed range in the catalogue |
|---|---|---|
| empirical / only simulation, no exact law | 0.010 | 0.008-0.04 (long-lived halt symbol, short horizon: top of range) |
| validated-simulation (fastsim == naive) | 0.012 | 0.012-0.022 |
| verified-law (exact record law checked on a range) | 0.005 | 0.0018-0.011 |
| verified-law + macro rule on a grid + conditional theorem (only the induction missing) | 0.0025 | 0.001-0.003 (#36, #37, #35, #32, #34) |
| proof-draft non-halting | 0.0005 | 0.0003-0.0008 |
| proven | 0 or 1 | |

Multipliers: conditional theorem whose hypothesis is a verified rule on a grid (halt cell exactly at an invariant violation, e.g. #36 even v) **x0.5**; out-of-sample predictions of the law confirmed
(record times predicted then matched) **x0.7**; exact closed form of the record times **x0.8**; halt symbol long-lived and abundant on the tape (symlife) **x1.5**; horizon below 1e10 steps **x2**
(#14 halted at 4.2e9 with an unremarkable law); chaotic or unknown return map (`d_chaos` >= 3) **x1.5**; frozen side or bounded halt-symbol lifetime **x0.7**. Example #37: 0.0025 x 0.5 (conditional) x 0.8 (closed form) = 0.001. Record the reason with `bb cat phalt N P`.

## Calibration evidence

Read from the bbchallenge wiki (checked 2026-10-11); I could not verify them independently.

* **BB(5), Skelet's 43 holdouts.** Resolved in 2024 (BB(5)=47,176,870). The wiki says Skelet #1 and #15/#26 were "one of the last holdouts" and
  needed individual Coq proofs. #1 is a translated cycler with period 8,468,569,863 and start step ≈5.4×10^51.
  #15 ≡ #26 are *shift overflow counters*; the "trickiest part was making `reset_invariant(m)` strong enough".
  The arXiv paper on Skelet #17 says it "eluded all known attempts at classification" (Gray-code state, counting increments, one overflow rule).
  → anchors for levels 5 (shift-overflow counters), 6 (Skelet #17-type), 7 (Skelet #1-type).
  Note: *our* #17 is a plain binary counter with a mod-3 tag and is far easier than Skelet #17; the index coincidence means nothing.
* **BB(2,5)** (38 informal holdouts, Oct 2026). Remaining: Hydra, Bonus Cryptid, "shift overflow (mixed digits)" counters, "bouncer + chaotic counter",
  chaotic, 1D-CA-like, "spaghetti", one possibly fractal machine. The wiki states that solving BB(2,5) needs a Collatz-like problem.
  22 non-halting/halting proofs came from AI agents in Lean, "to be independently verified". → anchors for levels 8–10 and for AI-assisted feasibility at levels ≤5.
* **BB(6)** (778 holdouts up to equivalence, 7 Oct 2026, from 1,458,704 in May 2023). Cryptids: Antihydra and relatives ("probviously non-halting"),
  "probviously halting" families, undetermined, and "potential cryptids" (chaotic, unconnected to a known problem). Leading cryptids need
  Collatz-level-2 inductive rules. → anchors for levels 8–10.
* **BB(2,6) pipeline.** ~24B enumerated → 2.278B holdouts → ~22M (99.02%) → 20.36M → ~907K (95.5%, FAR/CTL variants) → ~867K (10.6%, Enumerate-type deciders).
  The shrinking return of each stage suggests the 870,085-machine list is mostly machines a *new family decider* (counter / bouncer / shift-overflow)
  would clear, plus a hard tail. BB(6)'s fall from 1.46M to 778 is the model for that process.
* **Other BB variants.** The wiki credits Claude Opus 4.6 with proving non-halting for the 140 remaining BBf(21) holdouts and reducing BBf(22/23).
  This is evidence that counter-style machines (levels ≤5) are within reach of machine-assisted proof. It says little about levels ≥8.
* **Outside BB.** Generalised Collatz problems (Conway/FRACTRAN) are undecidable in general and no technique settles individual affine-branching maps;
  that is why chaotic return maps sit at 8–10. Counter-machine reachability becomes undecidable with two counters, which is why nesting depth (`d_hierarchy`) is
  scored separately.

## Caveats

* The first 18 machines of the list (consecutive indices) contain 5 of score ≥ 7 (28%). A random sample of the 870,085 would probably look easier;
  we do not know how the list is ordered.
* Components are set by hand from my notes; two assessors will differ by about a point.
* "Resolve" means a proof sketch plus mechanical checks, not a machine-checked proof, unless stated.

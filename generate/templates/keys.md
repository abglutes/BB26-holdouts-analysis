## Zoology key

* **Cycler** — Periodic behaviour, possibly translated. (Decided by standard deciders; none are holdouts.)
* **Bouncer** — Head sweeps between two ends that move out at polynomial rate, rewriting a periodic or nested-periodic tape (simple, nested, or driven by a counter).
* **Counter** — Tape encodes a number in some base or mixed radix that is incremented over and over; running time exponential in tape length.
* **Collatz-like (cryptid candidate)** — Behaviour governed by an apparently chaotic piecewise-affine map; no proof of halting or non-halting is known (cf. Antihydra and the BB(5) Skelet cryptids).
* **Sporadic / unclassified** — Does not yet fit any known family cleanly; kept separate until a law is found.

## Zoology, fine families (v3.3; measured with fastsim at 3e9 steps, see docs/history/ZOOLOGY_FINDINGS.md)

The coarse label above is kept for continuity. Each machine also carries a fine, wiki-aligned family plus the measurements behind it. Labels are observations at a finite horizon, never proofs (#28 is a proven tower whose width exponent is 0.5 to 1e13 steps).

* **C1** — Counter, single radix (frozen side)
* **C2** — Counter, linear-recurrence record times (Fibonacci/Pell/Narayana-type)
* **C3** — Counter, nested or multi-mode
* **BC** — Bounce-counter (one sqrt-moving side, one counter/log side)
* **B2** — Two-sided bouncer with periodic zones
* **CU** — Cubic-time bouncer with closed parameter cycle
* **IR** — Irregular / chaotic (potential cryptid)

Family names follow the Busy Beaver wiki's zoology as paraphrased in the findings report (the wiki page itself could not be fetched; verify). 'bell', SOC, SOBC and sync families are not assigned to any machine yet.

## Difficulty key (estimated score 1-10; see ../docs/DIFFICULTY.md for the model and calibration)

* **1** — Decider-level: a parameter change of FAR / CTL / bouncer or cycler deciders should settle it.
* **2** — Single-lemma counter or bouncer: one pass lemma and an induction (hours of work).
* **3** — Counter with two modes or a small tag invariant: a short paper proof (like #17).
* **4** — Multi-level counter with exact laws but no macro-rule yet; the lemmas look routine.
* **5** — Shift-overflow counters with reset phases, or nested bouncers; needs a strong invariant (Skelet #26/#15/#33 class).
* **6** — Hierarchical structure with two parameters, 2-adic or ruler-like gaps (Skelet #17 class: eluded classification for years).
* **7** — Quasi-periodic or unexplained bounded residue; a new idea is needed before lemmas are possible (Skelet #1 class).
* **8** — Chaotic bouncer / history word; plausibly a new cryptid ('potential cryptid' in BB(6) terms).
* **9** — Collatz-like piecewise-affine map, reduced to an open number-theoretic problem (Antihydra / Hydra class).
* **10** — Collatz-like where halting itself is plausible; resolution would answer an open conjecture.

Score = 1 + 9 × weighted sum of five components (0-4): Abstraction resistance (w 0.5); Hierarchy depth (w 1.0); Law gap (w 1.0); Arithmetic content (w 1.0); Chaos (w 1.5).


## Evidence levels

* **none** — scaffolded only
* **empirical** — patterns seen in simulation only
* **verified-law** — an exact law checked against direct simulation over a range
* **validated-simulation** — an accelerated simulator validated exactly against the full run, then extended
* **proof-draft** — a formal proof exists but has not been machine-checked
* **proven** — machine-checked or fully rigorous proof


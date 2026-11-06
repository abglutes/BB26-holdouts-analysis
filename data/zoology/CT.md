## What it is
A counter whose **tape tail reads as an exact number**. `bb stage decode` dumps the tape at record times, strips the constant run, reads the tail as a number in several encodings and fits exact rationals: `v' = a v + c`, power plus offset, second-order recurrences. For #36 this prints `9*3^j - 4` immediately; #37 is a frozen-right self-similar engine `F(n) -> F(n+2)` in `46 * 2^(n/2) - 22` steps.

## How the zoo recognises it
* Frozen/log width, few records on one side.
* The decode stage finds a closed form for the record tapes, but the *record times* may not have one (carry-dependent: #36's times depend on the binary digits of `3^j`).
* An invariant such as parity is the proof obligation: for #36 an even `v` halts on B4 at step `n+3`.

## What a proof looks like
Tick/carry lemmas on the constant block and the numeric tail, proved by induction with sub-calls on `n-2`, followed by the invariant the grid exposes. Pass lemmas by macro-jump skeleton (the skeleton must be constant in the parameter; a skeleton that *grows* means a sub-lemma is missing).

## Caveats
CT is a refinement the project added for engines that were decoded exactly; it overlaps C1/C3 and the choice is curated, not mechanical.

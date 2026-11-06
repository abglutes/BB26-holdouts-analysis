## What it is
A **cubic bouncer with a closed parameter cycle**: width grows like `t^(1/3)` and the head returns to a left-arrival configuration `L(a,i,j)` whose parameters follow a closed cycle of phase maps. Record times are *exact quasi-polynomials* (degree 3, small period) on both sides, thousands of records long.

## How the zoo recognises it
* Cuberoot on both sides, exponent 0.33.
* The exact quasi-polynomial record test **passes** on both sides. This is the test that separates CU from the cubic-but-irregular IR machines (#1, #22), which share exponent and sweep dominance with it.

## What a proof looks like
A closed parameter-cycle proof, done for #24, #26, #29 and #38: setup lemma, pivot or round automaton, parity invariant, negative tests. #38 is the template for the newest style: a round lemma `X(s,m,r,t) -> X(s+1,m-1,r-2,t+2)` with a *constant* explicit skeleton, preludes for the low-r cases, and a lemma engine checked against the naive stepper on a wide off-orbit grid.

## Caveats
All CU proofs are *proof-drafts*: sweep inductions are argued and grid-checked, not formalised in Rocq or Lean, and none has had an independent review.

# Holdout #52 — halting proof

Machine: `1RB3LB3RB2LB5RA---_2LA4RB1LB0RB3RA3LA` (A0=1RB A1=3LB A2=3RB A3=2LB A4=5RA A5=---; B0=2LA B1=4RB B2=1LB B3=0RB B4=3RA B5=3LA).

## Theorem
Started on the blank tape in state A, the machine halts: after exactly **592,874,169** steps state A reads a 5 and A5 has no transition.

## Proof
The machine is deterministic and the tape is initially blank, so its trajectory is one sequence of configurations. Simulating it step by step for 592,874,169 steps reaches (state A, head at cell 5, scanned symbol 5), for which the table has no rule. A finite computation that exhibits the halt is a complete proof; no lemma or induction is involved. It is reproduced by four programs that share no code:

| Engine | Result |
|---|---|
| fastsim (accelerated block-chain engine) | status=halt steps=592874169 halt_read=A5, pos 5, min -32, max 37378 |
| fastsim --naive (one cell per step) | identical |
| independent C simulator (embedded in `check.py`) | identical, and the usage table equals fastsim's (all 11 used transitions) |
| pure-Python simulator | first 2e6 steps only: agrees with the C simulator's state (state, head, extents, scanned symbol) |

`python3 check.py --fastsim ../../../tools/fastsim/fastsim --with-naive` runs all of this (14 checks).

## The halting event (explanatory, not part of the proof)
* 5 is written only by **A4 = 5RA**. The only halting transition is A5, so halting = "A arrives on a cell holding 5".
* The halting 5 sits on cell 5. It was written at step 155,881,164, which is 436,993,005 steps before the halt, and never read in between. At step 155,880,972 the left edge froze at -32 (the 32nd and last left record); the cells -3..4 hold 4s written at steps 155,881,122..159.
* After step 155,881,164 the head spends 4.37e8 steps in the right region (a bouncer of width up to 37,378), returns to cell 6 in state B reading a 5; B5 (3LA) writes a 3 there and moves left, so A stands on the 5 at cell 5 and has no rule. No law for that return time was found.
* A5 is never executed before the halt; each of the other 11 transitions is used.

## Not established
* Why the return happens at 592,874,169 and not earlier or never: the right region has no law found. The halt is an observation.
* Not machine-checked (Rocq/Lean); a finite run anyone can repeat in seconds.

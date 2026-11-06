## What it is
A **bounce-counter**: one edge moves out like `sqrt t` (a bouncer sweeping a growing block) while the other edge is a slow, logarithmic counter. The bouncer's sweeps consume the counter's output, so the two mechanisms must be proved together.

## How the zoo recognises it
* One side measures *sqrt*, the other *frozen/log*; total width exponent near 0.5.
* Few records on the slow side (#2 and #13 have 6 left records at 3e9 steps).
* Sometimes a pure-block counter law: #33's blocks, #35's exact pass law `F(a,b) -> F(a+2^b-1, b+2)`.

## What a proof looks like
Prove the counter's first-arrival law first, then the sweep lemma that consumes it inside one level, and close with a joint invariant (an "A never onto 5" style condition for #35). Look for a **tower** of levels before trusting the sqrt exponent.

## Caveats
**#28 is the warning.** It is a proven tower counter that looks like a sqrt bouncer in any feasible run (width exponent 0.499 at 1e13 steps, two left records). Any BC label with fewer than about ten records on the slow side is flagged on its machine page for exactly this reason.

# #36 `1RB4RB3RA0LA5LA0RB_2LB2LA3LA1LA---4RA` — binary 3^j engine (verified-law)

Halt cell B4. Checker: `check.py` (~2.2k checks). Notation `W(v)`: v written LSB-first, bit 1 = `22`, bit 0 = `00`; `F(n,v) = [A:0] 5^n W(v)`.

## Rule
**R.** For n ≥ 1 and v odd: `F(n,v) -> F(n+2, v + 2·3^(floor(n/2)))` (head returns to a new left extreme two cells further left, in A on a blank). Naive grid: n = 2..12 with all odd v < 2^11..2^6, n = 1,3,5,7 with all odd v < 128, random v up to 40 bits for n ≤ 16. Step counts depend on the carry pattern of v (base 82/274/842 for n = 2/4/6, v = 1).
**Negative (the invariant).** v even (including 0) halts at step n+3 by reading **B4** (n ≥ 2): the halt cell is exactly the parity violation. v odd is preserved by R.
**Orbit.** At t = 80 the tape is `F(4,5)`. By R, even left record −2j has tape `5^(2j) W(3^j − 4)` — the machine writes 3^j − 4 in binary (checked to j = 17, t = 2.1e9, against fastsim). Record times are ≈ 3^j·c with fluctuations from the binary digits of 3^j, so there is no closed record-time formula.
**Conditional theorem.** If R holds for all n ≥ 1, v odd, then from F(4,5) the orbit stays in the family forever (v_j odd, n even), never reads B4, and 3^j − 4 is the content of the tape at left record −2j.

## Observed mechanism (not proved)
The `5^n` block acts as a ternary counter of floor(n/2) digits: the first W cell cycles 2 → 3 → 1 → 2 and the passes add 2 per tick for 3^(n/2) ticks. No sub-lemma (tick, carry into W) was abstracted.

## Not established
R for all n and v (inner counter + binary adder), hence non-halting. Pure-conditional reduction only; difficulty is the hierarchy depth, not the arithmetic.

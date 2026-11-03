# Holdout #36 — `1RB4RB3RA0LA5LA0RB_2LB2LA3LA1LA---4RA`

Halt cell **B4**. Table: A0=1RB A1=4RB A2=3RA A3=0LA A4=5LA A5=0RB; B0=2LB B1=2LA B2=3LA B3=1LA B4=--- B5=4RA. List line 36 = file line 39.
Status **UNDECIDED**, evidence **verified-law**. Session 2026-11-03 via GitHub clone. Checker: `proof/check.py`.

## Observations
* fastsim == naive at 2e7. No halt to 1.47e11 steps. Width 110, exponent 0.055 (log); left records 41, right 68 (right records come in adjacent pairs).
* The scaffold's zoology label (sqrt bouncer, periodic zones) was a stale placeholder; the real class is a **binary-3^j counter**: `5^(2j)` then `W(3^j-4)` (LSB-first, bit 1=`22`, 0=`00`), left record time ratio 3.
* Macro rule R: `F(n,v) -> F(n+2, v+2*3^(floor(n/2)))` for v odd (grid, exhaustive small, random large). Even v halts at step n+3 on B4.
* Mechanism: `5^n` is a ternary counter whose ticks add 2 to W; the first W cell cycles 2->3->1->2 each tick.
* Record times have no closed form (fluctuate with the binary digits of 3^j) -- cryptid-style flavour, but R is uniform so a proof is plausible.

## Not established
R for all (n, v): needs a tick lemma for the ternary block and a carry lemma for `W+2` (odd v). Next: macro-jump skeleton as in #37 pass lemma (find the constant skeleton + sub-calls for n-2); then the parity invariant gives non-halting.

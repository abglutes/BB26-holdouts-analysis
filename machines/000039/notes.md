# Holdout #39 — `1RB3LA---4RA5LA4LA_2LA1RB4RB2LB4RB0RA`

Halt cell **A2** (A reads 2). Table: A0=1RB A1=3LA A2=--- A3=4RA A4=5LA A5=4LA; B0=2LA B1=1RB B2=4RB B3=2LB B4=4RB B5=0RA. List line 39 = file line 42.
Status **UNDECIDED**, evidence validated-simulation. Session 2026-11-05.

## Observations
* fastsim == naive at 2e7. No halt to 1e11 steps (rung 1e12 timed out at 5.2e10). Width 3.2e5 at 1e11, exponent 0.50; left/right records 159,754/159,755 (every 2 cells each side).
* Left record times 52,126,234,366,528,722,948,1206,1496,1812,2180,... Second differences are irregular (values -8..28; the most common 8, 6, 2, 4, 18, 0, -2, -4 each ~60-80 of 3000), so no quasi-polynomial law (zoo d<=4, p<=24 finds none on either side). Right records have the same second-difference statistics.
* Tails at left records are words over {3,5} (+2): `5333552`, `53355553552`, `533553333533552`, `5335533555353553552`, ... length 4k-1 at record -2k; they begin `5 33 55 33 55 ...` and end `...3553552`. The decode stage finds no common numeric reading. All records are head A with a run `3^1`.
* symlife (2e9 steps): halt symbol 2 written 60,008,507 times, erased 60,008,505, max live 2; 99.96% of lifetimes <=2 steps, max lifetime 177,198. A2 never read.

## Not established
Any law for the record times or the tail word. Next: hand-decode the {3,5} tail word as a substitution system, build the turning-point trace; a sqrt-both-sides irregular machine like #27/#31 is expected to stay at validated-simulation.

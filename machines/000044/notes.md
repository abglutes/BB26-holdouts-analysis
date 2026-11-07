# Holdout #44 — `1RB0LB4RA0RB5RA2LA_2LA3LA3RA2RB1RB---`

Halt cell **B5** (B reads 5; 5 is written only by A4=5RA). Table: A0=1RB A1=0LB A2=4RA A3=0RB A4=5RA A5=2LA; B0=2LA B1=3LA B2=3RA B3=2RB B4=1RB B5=---. List line 44 = file line 47.
Status **UNDECIDED**, evidence validated-simulation. Session 2026-11-07.

## Observations
* fastsim == naive at 2e7. No halt to 2.465e11 steps (horizon ladder 1e9..1e12, last rung timed out at 280 s): width 496,472, left/right records 20/496,451, exponent 0.500. B5 unread.
* Shape: `wall | 4^L <head> 2^R`. The hot loop is A1/A2/B0/B4 (1.9e10 uses each at 7.8e10 steps; the other 7 transitions ~7e4). Right-to-left pass over 4s writes 2s (A1=0LB, B4=1RB, B0=2LA: 3 steps/cell); left-to-right pass over 2s writes 4s (A2=4RA, 1 step/cell): the block is flipped at each bounce.
* Bounce table (naive, 8e6 steps, 1412 bounces; detect extremes with hysteresis 6): the right maximum of bounce j is **exactly 2j+5** for every j checked (first maxima at t=39,75,107,153,213,269,339,...). The time between maxima is 4*pos + c(wall) with a wall-dependent constant c.
* Left turning positions: 1 on odd bounces and a ruler on even ones; histogram of the minima over 1412 bounces 1:697, -1:357, -2:178, -3:89, -4:43, -5:22, -6:12, ... (halving, a binary counter).
* Wall at the left turning points (first 70 bounces): `1 b1 b2 b3 1 3 ...` with b in {4,5}: rows 4-19 are a 3-bit counter (444,445,454,455,544,...) incremented every 2 bounces; when it overflows (bounce 20) the wall is rebuilt as `1 3 1 3 4 4 0 0` and a new counter runs (bounces 21-40), then `1 4 4 4 4 4 4 0` (bounce 41), ... Left edge changes at bounces 1, 20, 41, 169, 424, 442, 445 (min cell -4,-6,-7,-9,-10,-11,-12): irregular, so the extension rule is not a plain counter carry.
* Zoo/decode: right side sqrt irregular (no quasi-polynomial, d<=4 p<=24), 20 left records with irregular times (62, 2080, 7693, 118028, 728556, ...); decode finds no common number reading (tails use 5+ symbols).
* symlife (2e9): halt-cell symbol 5 written 11,022 times, max live 12, max lifetime 6.1e8 (1436 >1e6, none >1e9), lifetime histogram halves per octave (ruler-like).

## What a halt would need
B reads 5 only after a right move onto a cell holding 5, e.g. B4=1RB or B3=2RB with a 5 immediately to the right. In the wall the pairs `4 5` occur (`1 4 4 5 1 3`), so the proof obligation is that the right-moving B never sits on a 4 left of a 5.

## Not established
Wall increment/extension rule, bounce lemma with wall-dependent steps, the halting-context invariant. Next: first-arrival table of the wall at the left turning points; fit its update; then the pass lemma.

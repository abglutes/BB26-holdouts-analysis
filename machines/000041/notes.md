# Holdout #41 — `1RB3LA5RA---4LB0LA_2LA1RA4RB2RB2LB4RB`

Halt cell **A3** (A reads 3). Table: A0=1RB A1=3LA A2=5RA A3=--- A4=4LB A5=0LA; B0=2LA B1=1RA B2=4RB B3=2RB B4=2LB B5=4RB. List line 41 = file line 44.
Status **UNDECIDED**, evidence **verified-law**. Session 2026-11-07. Checker `proof/check.py` checks the laws below (it is not a proof).

## Observations
* fastsim == naive at 2e7. No halt to 1e12 steps (240 s ladder): width 842,481, left/right records 65,535 / 776,945, exponent ~0.5 both sides. A3 unread.
* **Left record times are exact.** With t_k the first arrival at cell -k: t_k - t_(k-1) = 4k-1 for odd k, and 4k + c(v2(k)) for even k, c(1..11) = 11, 329, 18829, 213547, 481603, 2449235, 5519771, 27998163, 63031449, 141892265, 1617051423 (all 3000 left records, t up to 3e10; large jumps exactly at k multiples of 2^v). So the left edge is a binary ruler-function counter; the c(v) are the cost of a level-v carry and are themselves not yet explained (ratios alternate ~2.25 / ~5).
* Left record tapes: `[A:0] (3 00)^a 3 0^N 3 2 ...` e.g. -4@378 `3 00 3 0^15 3 2`, -8@19320 `(3 00)^3 3 0^123 3 2`, -10@19406 `(3 00)^4 3 000 3 2 0^117 3 2` (decode stage finds no common reading).
* **Right side:** gap sequence of right records = arithmetic runs 21,33,45,... (+12) ended by break values 59,83,119,173,233,259,383,569,...; run lengths on the main chain 7,11,17,26,40,61,92,139,210,316,475,714,1072,1609 satisfy L'=floor(3L/2)+1 (checked by hand to 1609 on a 6000-record run; check.py verifies only the first four). A 3/2 map is Collatz-like: this is why a pass-lemma proof by the usual bouncer route is not expected to close.
* symlife (2e9): halt symbol 3 written 1,049,599 times, max live 1034, max lifetime 3.0e8; 31 lifetimes >1e6: a long-lived abundant halt symbol gives no cheap lifetime bound.

## Not established
Nothing proven. Left gap law not derived from the table; right break values and the full 3/2 chain not machine-checked; no first-arrival family tabulated.
Next: (1) tabulate first-arrival configs of the left records at level v=1,2,3 and derive c(v); (2) first-arrival family at right records and the run-length map.

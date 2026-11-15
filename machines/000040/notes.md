# Holdout #40 — `1RB0LB---1LB1LA2RA_2LA4RB3RB1RA5RA5LB`

Halt cell **A2** (A reads 2). Table: A0=1RB A1=0LB A2=--- A3=1LB A4=1LA A5=2RA; B0=2LA B1=4RB B2=3RB B3=1RA B4=5RA B5=5LB. List line 40 = file line 43.
Status **UNDECIDED**, evidence validated-simulation. Session 2026-11-05.

## Observations
* fastsim == naive at 2e7. No halt to 1e12 steps (200 s): width 1.0e6, left/right records 45/999,986 (left log, right sqrt, exponent 0.50). A2 unread.
* Left records come in pairs of adjacent cells: -8,-9 at 138,139; -10,-11 at 558,559; -12,-13 at 944,945; -14,-15 at 3436,3437; -16,-17 at 4770,4771; -18,-19 at 40522; -20 at 77030; -22 at 390448; -24 at 551914; -26 at 6.61e6; -28 at 1.42e7; -30 at 7.45e7. Alternating gaps: ratio ~1.0x then 1.4-1.9x, with a larger jump (x4-x8) every second pair: nested counter structure, not a quasi-polynomial.
* Left record tails (head B, run 5^1 or 1^3 on top): `2111111122`, `121112111111111111111122`, `22112111111...2` lengths 10,24,29,60,69,205,280,632,749,2582,3774,8648. In the decode stage the readings `2=1` MSB-first give 3, 259, 515, 4456451, 419430403, 510032657799708675 = 0x3, 0x103, 0x203, 0x440003, 0x19000003 (hex-sparse: binary words with a 0x3 tail) and LSB 770=0x302, 769=0x301, 12582946=0xC00322: suggests a binary-like counter with 3-bit fields; not decoded.
* symlife (2e9): halt symbol 2 written 226,976 times, max live 17, max lifetime 6.8e8 (418 lifetimes >1e6): long-lived halt symbol, so no cheap lifetime bound (x1.5 in p_halt).
* Tooling: `bb/fit.py` raised OverflowError on the last (8648-cell) tail; fixed (ratios of huge ints now inf).

## Not established
Left return map, any family. Next: first-arrival table of the left records (they come in pairs -2k,-2k-1), then decode the hex-sparse tails.

## 2026-11-15 maxrun
fastsim 400 s run to 3.11e17 steps (was 1e12, x3e5; 100 s: 1.97e16): no halt, width 5.577e8 = sqrt(t) (exponent 0.5), 65 left records (59 at 1.97e16): left side log-sparse, right edge a clean sqrt sweep. No law derived; horizon only.

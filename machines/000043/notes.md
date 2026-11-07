# Holdout #43 — `1RB5RB4LA4LB3RB0RB_2LB2LA3RA1LA3LB---`

Halt cell **B5** (B reads 5). Table: A0=1RB A1=5RB A2=4LA A3=4LB A4=3RB A5=0RB; B0=2LB B1=2LA B2=3RA B3=1LA B4=3LB B5=---. List line 43 = file line 46.
Status **PROVEN NON-HALTING (proof-draft)**. Session 2026-11-07. Checker `proof/check.py` (4,212 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 2.35e10 steps (60 s): width 61, left/right records 45/15, width exponent 0.06 (log counter).
* Left record tapes are `[A:0] 2 (41)^a E` with E in {2, 44, 3} in the order (a=2m,2), (2m,44), (2m+1,3), (2m+2,2). Record times t(-(3m+1)) = 24*4^m - 23m - 21 (exact, found by differencing against 3*2^(2m+3)); the decode stage sees only the repeated `41` and the end word (no number to fit).
* The mechanism shows up when one lists every visit to cell 0 in state A: the cell pair (c0,c1) cycles (0,2)(1,1)(5,2)(0,1)(1,2)(5,1) and every second visit flips bits in cells 3,5,7,... (symbols 1<->2) as a binary increment with ripple carry: a binary counter with a 6-phase clock.
* symlife not run (proof closes it); halt symbol 5 only ever sits on cell 0 of the counter.

## Result
Increment with carry j costs 4j+6 steps, idle 2. Overflow (end word E at the right) gives the next left record: E=2 -> (a,44) in 4a+5 steps, E=44 -> (a+1,3) in 4a+7, E=4 -> (a+1,2) in 4a+7, E=3 -> continue with E=4 in 4a+4. The overflow hits clock phase (2^a-1) mod 3: phase 0 (arrival in A) along the orbit, phase 2 gives an arrival in B, phase 4 reads B5. Run totals 12*4^m-7, 12*4^m-5, 48*4^m-11. Details in proof/proof.md.

## Lessons
* Listing every return of the head to the leftmost counter cell (state A) reveals the counter at once; the family/macro-rule grid (`grid`) alone only gave the three exact step formulas. The off-orbit grid entries that arrive in B or halt are exactly the invariant violations.
* A mod-3 clock against a power of two (2^a mod 3) is the phase invariant; check it for BOTH parities of a.

## Not established
Rocq/Lean formalisation, independent review, FAR ladder.

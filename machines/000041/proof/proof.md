# #41 `1RB3LA5RA---4LB0LA_2LA1RA4RB2RB2LB4RB`: laws found, NO proof

This file only states what `check.py` verifies. It does not prove non-halting.
* Left record times (first arrival at -k): t_k - t_(k-1) = 4k-1 (k odd), 4k + c(v2(k)) (k even), c = 11, 329, 18829, 213547, 481603, 2449235, 5519771, 27998163, 63031449, 141892265, 1617051423 for v2 = 1..11. Verified on all 3000 left records (t <= 3e10) against fastsim.
* Right record gaps: +12 arithmetic runs from 21; first main-chain run lengths 7, 11, 17, 26, 40 satisfy L' = floor(3L/2)+1 (further lengths 61 ... 1609 observed in notes.md).
Missing for a proof: the left first-arrival family and the macro rule per 2-adic level (which would explain c(v)), the right first-arrival family, the 3/2 run-length map, and the reduction showing A3 is never read.

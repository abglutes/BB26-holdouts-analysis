# Holdout #50 — law only (no proof)

Machine `1RB3LA4RA0LB2LA3RA_2LA2LA5RA4LB0LA---`, halt cell B5.
**Law checked (fastsim, 3000 left records, t to ~5e10):** third differences of the left record times are 12 except a transient (indices 0..5) and triples (2^k+16, 16, -(2^k+8)) at index 2^(k-1)+k-4, k>=4.
**Halting reduction (table):** 5 is written only by B2 (5RA); B is entered only from A0, A3, B3; B reads 5 = halt. In 6e6 naive steps B2 never has a 3 on its right and B3 never a 5 on its left.
**Missing:** every macro rule; so no step beyond the observation is proved.

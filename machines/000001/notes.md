# Machine #1 — `1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
At nearly every new left-edge record the tape is 3^x 4^e 5^y with the head on a fresh blank in state A. The return map (x,e,y)->(x',e',y') is piecewise affine with period-4 residue structure (x' ~ 9x/4); total length grows a few cells per return while each return costs ~T^2 steps, giving cubic time. Halting configurations of the map lie on arithmetic lines in the (x,y) plane, and the real orbit has so far avoided them for unexplained reasons.

### Proven claims

### Computed claims
- No halt in 3e10 real steps (tape width 7,404; 2,440 left records).
- Return map (x,e,y)->next left record verified against the real run for the first returns.
- Halting configs of the return map for 1<=x,y<=120, e in {0,1} (162 total) lie on: family A (x odd, x-2y = 2e-1), family B (x = 8y+8e), plus sparse points (1,0,0) (5,0,1) (6,0,0) (24,0,1) (25,0,0) (59,0,2) (85,0,1) (85,0,3) (86,0,0) (111,0,4) and e=1 analogues.
- No linear modular invariant a*x+b*y+c*e mod M (M<=30) separates the real orbit from the halting configs.

### Open claims
- Why the orbit avoids the halting lines is unexplained.
- Heuristic: halting lines hold O(1) configs per fixed T, so per-return hit chance ~c/T; summed over returns T~6n this grows like ln n, so a halt cannot be ruled out.
- The state-B left-record family is not folded into the return map.

### Next steps
- Fold the early state-B left-record family into the return map.
- Derive the exact piecewise-affine return map symbolically.
- Iterate the return map fast (C) to ~1e7 returns and test whether the orbit can meet the halting lines.
- A proof either way would need a Collatz-style argument.

### Horizon log
- 2026-10-28 · 10000000000000.0 steps · Run to 1e13 steps (333x), 17,102 left records, B1 unread. Return map: x' = 9x/4 + 4 on the x=0 mod 4 branch (expanding, folded), x+y grows by 1-4 per record. CORRECTION to v1: the 'avoidance of halting lines' is not evidence by itself: a random-orbit model predicts ~0.5-1 line hits up to n=17k, so zero hits is expected; v1's statement that it predicted several was wrong. New decisive test: 250 random synthetic starts (x+y=130): 54 halt, all before step 1e7; the 196 survivors then show 0 halts from 1e7 to 1e10 although a constant per-e-fold hazard (0.13) would predict ~50. So random tapes either halt early or never: the dynamics has a forward-invariant non-halting domain that the real orbit lives in. No modular obstruction found (moduli <200).
<!-- /BB:OBSERVATIONS -->

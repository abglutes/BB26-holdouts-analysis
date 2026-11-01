# Machine #22 — `1RB3RB---5RA4LA5RB_2LA0RA4RB4RB3LB3RB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
No halt in 3e8 steps (width 1,573 at 3e8; 1,092 at 1e8); FAR fails (84 abstractions, k<=6, all reach A2); no frontier family found. B3/B4 account for 99.6% of reads. All 351 regular left records (of 355 up to 1e8 steps) have the tape 0 2 3^a 4^b 2 with the head in A on the left blank; a = 1 mod 3 in 348 of 351 (the 3 exceptions are the reset records, see below); b >= 2 except at the resets b=0 at left records n=2, 60 (a=172) and 100 (a=298), where the next record is the B-type tape 0 3^3 4^a 2 followed by 0 2 3^3 4^a 2, i.e. (a,0) -> (3,a): the two block lengths swap. Between resets a+b is about 3.07*n (n = left record index) but a+b-3n wanders in [-30,+51], and a mod 9 is 1, 4 or 7 (190/86/72 of 348). Left record times grow like t_n ~ n^3.1 (cubic). The return map F(a,b) (tools/left_map.py, grid in data/) is piecewise affine with da,db changing by multiples of 3 and slopes depending on b mod ~9 and on whether b is larger or smaller than a; synthetic tapes with b=1 reach the halt cell A2 (b=1 never occurs in the run). Right records have tape 0 5^x [3] 4^y 0. No exact law for F or for the orbit of (a,b) was found, and no proof.

### Proven claims

### Computed claims
- No halt in 3e8 steps (C simulator).
- FAR ladder: 84 abstractions, all reach the halt cell A2.
- 351 of 355 left records up to 1e8 steps have the tape 0 2 3^a 4^b 2 (data/left_records_1e8.txt); a = 1 mod 3 except at resets.
- Return map F(a,b) tabulated for 1<=a<=40, 0<=b<=40 with build/runto (data/left_map_grid_40x40.txt); b=1 reaches A2 from the synthetic tape.
- Reset events (a,0)->(3,a) at left records 60 (a=172) and 100 (a=298).

### Open claims
- No exact formula for F(a,b); no proof of its piecewise-affine form for all a,b.
- Orbit of (a,b) not explained; chaotic (Collatz-like) behaviour not excluded.
- No invariant excluding the halt cell A2 (synthetic b=1 tapes halt).

### Next steps
- Derive F(a,b) exactly: fit the piecewise-affine pieces in (a mod 9, b mod 9, a<b or a>b) from tools/left_map.py and verify them with build/runto on a wide grid.
- Test whether the orbit of (a,b) is eventually described by a simple billiard/interval-exchange rule or is Collatz-like; look at the reset events (n=60, 100, ...) and predict the next one.
- Show b=1 (the halting synthetic context) is never produced by F from the orbit.

### Horizon log
- 2026-10-28 · 10000000000000.0 steps · Run to 1e13 steps (33x), 17,121 left records, A2 unread. Closure evidence: every left record is `0 2 3^a 4^b 2` except 9 (resets); a = 1 mod 3 at all 17,112 standard records (a mod 9 in {1,4,7}); b=1 never occurs although b=2 recurs; resets (a,0)->(3,a) at records 1, 59, 99, 867 and none since. Of 1,500 random synthetic (a=1 mod 3, b in 2..300) tapes 75% halt, but all 373 images of the survivors survive (expected ~25% if independent) and all 6 real reset values survive (65% of synthetic reset tapes halt). The non-halting set looks forward-closed, #29-style; no proof and no invariant formula found. a+b-3n stays in [-214,106].
<!-- /BB:OBSERVATIONS -->

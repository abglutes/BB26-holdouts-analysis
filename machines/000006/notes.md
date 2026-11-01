# Machine #6 — `1RB3RA4LB---2RA4LA_2LA4RB5RB4LB2LB1RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
The head sweeps back and forth; the left edge grows ~sqrt(t) (left records come in pairs, with pair-gaps rising by 48 per sweep within a phase), while the right edge grows only like sqrt(log t): right-record gaps form rows (row m has m gaps) [a_m, G_1..G_(m-2), Y_m]. The stable gaps are exactly G_j = 147*2^(2j-1) - 112*2^j + 45 (115, 773, 3853, 17069, ...; 105 of 105 stable gaps match to 1.2e11 steps); a_m ~ 2a_(m-1) - c with period-4 c in {1,11}; Y_m = G_(m-1)+Z_m with Z_(m+4)=16 Z_m+e_m, e_(m+4)=e_m+delta (empirical). Halt cell A3 never read in 1.2e11 steps.

### Proven claims

### Computed claims
- No halt and A3 never read in 1.2e11 steps (C simulator); tape width 213k at the end.
- Right records (136 events up to row 16): every stable gap G_j (105 gaps, j up to 13) equals 147*2^(2j-1)-112*2^j+45 exactly (tools/check_rows.py).
- Row starts a_m (m=3..15): 35,61,121,231,451,901,1801,3591,7171,14341,28681,57351,114691 obey a_m=2a_(m-1)-c_m, c_m=1 for m=0,1 mod 4 and 11 for m=2,3 mod 4 (m>=5).
- Row ends Y_m=G_(m-1)+Z_m with Z_m=-6,264,540,-100,-214,4840,9736,-1776,-3570,78716,157532,-28652,-57326 (m=3..15); Z_(m+4)-16Z_m shifts by +660 / -60 per 4 rows (only 2 points per class).
- Left records: gaps alternate 1 and an arithmetic sequence (+48) within phases, first 20000 records.
- bb frontier (auto): left families 0 2^(2n-80) 4^(-n+94) 2 are transient windows (the 4-exponent decreases), degree-2 polynomial times, not an eternal law.

### Open claims
- Nothing proven; all laws empirical.
- Y_m, a_m closed forms rest on very few points per residue class.
- No proof that A never reads 3; k-gram FAR (kL,kR<=8) fails: halting reachable in all 49 abstract closures.

### Next steps
- Derive and prove the sweep rule (arithmetic left gaps, +48 per sweep) and the carry rule that produces G_j, Y_m by induction.
- Find the exact Y_m, a_m closed forms (period-4 corrections) and test out-of-sample: predicted Z_16 = 1,261,392 (Y_16 ~ 7.9e10+, beyond the 1.2e11 run).
- Build a collapsed/macro simulator to reach rows 20+, then formalise in Rocq.

### Horizon log
- 2026-10-28 · 174000000000.0 steps · Run to 1.74e11 (1.5x), A3 unread. Halt symbol 3 is rare and long-lived (8 writes in 2e9 steps, lifetimes up to 4.1e8).
<!-- /BB:OBSERVATIONS -->

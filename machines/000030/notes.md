# Holdout #30: `1RB3LA4RA1RB5LA0LA_2LA5RB4RB3RA---0LB`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
No halt to 5.16e10 steps; B4 (halt cell) never read; width exponent ~0.06. Left records n=1..47 (to 1.41e11 steps) at t_n=34F_n+22F_{n-1}-9n-22; right records E_m=t_m+3m at cell 2m (cell 2m+1 at E_m+1, m<=40). At left records the tape is the family F(k)=0 3^k (23)^(k-3) 2 0232 (head on fresh blank, state A), and F(k)->F(k+1) takes exactly 34F_{k-1}+22F_{k-2}-9 steps (checked from synthetic tapes k=3..33). Negative test: 0 3^k (23)^j 2 0232 halts for every j!=k-3 (k=3..8, j=0..13), so the real orbit sits on a razor edge. Halting reduction: 4 is written only by one transition and B reads a 4 only in three ways, none observed. No closed macro-rule system or inductive proof of the inner cascade.

### Proven claims

### Computed claims
- fastsim equals naive engine at 2e8 steps; no halt to 5.16e10 steps; B4 never read.
- Left records t_n=34F_n+22F_{n-1}-9n-22 exact for n=1..47 (to 1.41e11 steps).
- Right records E_m=t_m+3m at cell 2m and E_m+1 at 2m+1, m<=40.
- Tape at left records is F(k)=0 3^k (23)^(k-3) 2 0232 for k=3..44.
- Rule F(k)->F(k+1) in 34F_{k-1}+22F_{k-2}-9 steps verified from synthetic tapes k=3..33 (check.py).
- Negative test: 0 3^k (23)^j 2 0232 halts for all j!=k-3 (k=3..8, j=0..13 within 3e6 steps).

### Open claims
- No inductive proof of F(k)->F(k+1) for all k; intermediate configs are irregular words over {1,3,4}.
- No proof that B never reads 4.
- FAR ladder not run.

### Next steps
- Derive macro-rules for the inner cascade (turn counts 18,30,50,82,...) from F(k) and prove F(k)->F(k+1) by induction.
- Prove the balance invariant j=k-3 is preserved (the negative test shows any other j halts).
- Prove B never reads 4, then formalise (skeleton as #17/#24).

### Horizon log
- 2026-10-28 · 148000000000.0 steps · Run to 1.48e11, B4 unread. Halt symbol 4 bounded: 89M writes in 1e9 steps, max lifetime 216, max 36 live.
<!-- /BB:OBSERVATIONS -->

Status: **undecided**. Evidence: **verified-law** (exact laws checked by fastsim; no proof). Difficulty 4.4/10. Halt cell **B4**.

## Pipeline summary
1. **Triage.** fastsim (project engine) equals `--naive` at 2e8 steps. No halt to 5.16e10 steps. B4 never read. Width exponent ~0.06, so a log-width counter.
2. **Records.** Left records (position -n) at `t_n = 34F_n + 22F_{n-1} - 9n - 22`, n=1..47 (to 1.41e11 steps; first values 3,16,41,88,169,306). Right records at cell 2m at `E_m = t_m + 3m`, cell 2m+1 at `E_m+1` (m<=40). F is Fibonacci (F1=F2=1). Growth ~ phi^n, width ~ 2 log_phi t.
3. **Tape family.** At left records the tape is `F(k) = 0 3^k (23)^(k-3) 2 0232`, head on the fresh blank in state A (k=3..44).
4. **Return rule.** From a synthetic tape F(k), the next left record has tape F(k+1) after exactly `34F_{k-1}+22F_{k-2}-9` steps (k=3..33 checked).
5. **Razor edge.** `0 3^k (23)^j 2 0232` halts for every j != k-3 (k=3..8, j=0..13). Only j=k-3 survives, so a proof needs a balance invariant.
6. **Halting reduction.** B4 is read only if a 4 is written (single writer transition) and then met by B in one of three ways; none occurs in the run. Not excluded in general.

## Not achieved
No closed macro-rule system for the inner cascade (turns per cycle 18, 30, 50, 82, ...); intermediate configs are irregular words over {1,3,4} on the left with right words 3232... and 0235.... No inductive proof. FAR ladder not run. xlsx/catalogue regeneration needs `catalogue.py add meta/000030.json`.

## Next steps
Derive the cascade macro-rules, prove F(k)->F(k+1) and preservation of j=k-3, then prove B never reads 4. Compare with #5 and #16 (Fibonacci/Pell-type).

Checker: `machines/000030/proof/check.py`.

## Zoology update (v3.3, 2026-10-25)
- **#30**: fine family **C2** (Counter, linear-recurrence record times (Fibonacci/Pell/Narayana-type)); coarse label Counter. Measured at 3e9 steps: width exp 0.064 (L frozen/log, R frozen/log); records L exp / R exp; 11 transitions used, top-2 share 0.40; halt cell read: no (budget 3e+09 steps). Records: left: too few records; right: no quasi-polynomial (d<=4,p<=24).
  - Log width on both sides; left records 38, right 77 at 3e9 steps, too few for the quasi-polynomial test (n/a); the right side fits no quasi-polynomial in 77 records, as expected for Fibonacci growth. Family C2 together with #5 and #16: prove the shared mechanism once.
  - Proof direction (family): Prove the return rule F(k)->F(k+1) by sweep lemmas, then a balance invariant on the free parameter (razor edge); linear recurrence is then an induction.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

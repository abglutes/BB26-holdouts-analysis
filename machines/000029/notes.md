# Holdout #29 — analysis report (2026-10-19)

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
From step 5 on, every new left record (head in A on a fresh blank at -k) has the tape 0 1^a 4 5^b, with (a,b) = (floor(3(k-1)/2)+1, floor(k/2)) and time t_k=(k+1)^3-3. A superround is a setup (C(a,b) -> pivot P(a+1,0,5^b) in a+6 steps), a+1 pivot rounds P(j,m,E) -> P(j-1,m',E') of time 2m+3 or 2m+7 (A1=3R over 1^m, an end-word transient, A3=1L back), and a final rule P(0,m,2 5^c) -> C(m+1,c) in 2m+2 steps. The end word E is an automaton over {5^c, 0 5^c, '', 4 5^c, 2 5^c} (five rules). For b>=1, a>b, a-b odd the composite is C(a,b) -> C((a+3b+3)/2,(a-b+1)/2) with a'-b'=2b+1 odd and a'>b', so the domain is closed; superround times are 12n^2+18n+7 (C(3n-1,n)) and 12n^2+30n+19 (C(3n+1,n)), which sum to (2n+2)^3-(2n+1)^3 and (2n+3)^3-(2n+2)^3. a-b even gives the end word 4 5^c at j=0, a garbage tape that halts after m+1 steps (B reads 2), so the parity invariant is essential; the orbit never leaves the domain, so B2 is never read. Right records: t_R(k) = k^3+k^2/2+2k-4 (k even), k^3+(k^2-1)/2+3k-3 (k odd), verified on 4000 records. fastsim: no halt to 1e12 steps, width 19,999, exponent 0.333, B2 usage 0.

### Proven claims
- Never halts (proof-draft): setup lemma, five pivot-round rules and two final rules with exact step counts compose to C(a,b) -> C((a+3b+3)/2,(a-b+1)/2) for all a>b, a-b odd, b>=1 (and C(1,0) -> C(2,1)); the domain is closed; the orbit is entered at C(1,0) after 5 steps by direct simulation; B is entered only via A0/A4 onto 5, 0 or 3 and never reads a 2 on the orbit. See proof.md and check.py. Script-checked only: not Rocq-verified, not independently reviewed.

### Computed claims
- fastsim vs naive engine: identical steps, tape extent, usage counts and record counts at 2e8 steps; fastsim alone to 1e12 steps (15.5 s): no halt, B2 never read, width 19,999, exponent 0.333.
- check.py: setup 1066, round rules 8060, final rules 480, superround 1066 grid points (a-b even gives garbage that halts after m+1 steps; a<b off-orbit), family n<200 with exact superround times, domain closure, left record formula k<3000, macro orbit = naive tape at 157 left arrivals to 4.0e6 steps, fastsim --at --dense equals the macro tape at k=10..9999 (t up to 999,999,999,997), 4000 left and 4000 right records match; 0 failures.
- Left record k at t_k=(k+1)^3-3 (9999 records to 1e12 steps); right records t_R(k)=k^3+k^2/2+2k-4 (k even), k^3+(k^2-1)/2+3k-3 (k odd), 4000 verified.

### Open claims
- Not formalised in Rocq/Lean and not independently reviewed.
- The sweep inductions (A1=3R over 1^m, A3=1L over 3^k) and the five end-word transients are one-line table lemmas argued by hand and regression-checked on grids; not machine-checked symbolically.
- FAR ladder and frontier tools were not run (bb toolchain unavailable).

### Next steps
- Feed the pivot rules (five end words), the setup lemma and the final rule to the lemma engine (original-repo tool `lemma` 29 ...) for symbolic sweep proofs replacing the grid regression.
- Formalise the closed superround map and the a-b odd invariant in Rocq (skeleton as for #24/#26/#28).
- Run FAR and original-repo tool `frontier` 29 (bb toolchain unavailable) and have the paper proof independently reviewed.

### Horizon log
<!-- /BB:OBSERVATIONS -->

Machine `1RB3RA4LA1LA5LB0LA_2LA1RB---2LA1LB5LA` (line 29 of the list), halt cell B2. Result: **proven-nonhalting, proof-draft** (paper proof from two sweep lemmas + a closed macro system, script-checked; not Rocq-verified). Class: *cubic-time bouncer with one sweep level*; left record k at t_k = (k+1)^3 − 3.

## Pipeline run (PIPELINE.md v3.2)
- **Stage 1.** fastsim rebuilt from the project `fastsim.c`. Accelerated and `--naive` engines agree exactly at 2e8 steps (steps, position, extremes, usage, record counts; width 1168, B2 usage 0). fastsim alone to 1e12 steps (15.5 s): no halt, translated-cycler detector silent, width 19,999, exponent 0.333, left and right records 9,999 each.
- **Stage 2 (FAR), 4 (frontier/writers), 5 (fmap), 7 (`bb lemma`):** not run (bb toolchain unavailable).
- **Stage 3.** Usage at 1e12: A0 25,000,001; A1 499,900,005,000; A2 25,004,999; A3 499,875,010,000; A4 24,995,000; A5 24,990,001; B0 9,999; B1 74,990,001; B3 24,995,000; B4 9,998; B5 24,990,001; **B2 0** (halt cell). The machine halts iff B ever reads a 2. Left record k is at t_k = (k+1)^3 − 3, position −k (exact for all 9,999 records). Right record k at t_R(k) = k^3 + k^2/2 + 2k − 4 (k even), k^3 + (k^2−1)/2 + 3k − 3 (k odd) (4,000 verified).
- **Stage 6 (macro rules).** Left arrivals (head in A on a fresh blank at −k) are `0 1^a 4 5^b` =: C(a,b), (a,b) = (floor(3(k−1)/2)+1, floor(k/2)). Entry: blank tape → C(1,0) after 5 steps. A *superround* C(a,b) → next left arrival is: setup (a+6 steps) to the pivot P(a+1,0,5^b) (E='2' if b=0); a+1 pivot rounds P(j,m,E)→P(j−1,m',E'); final rule at j=0.
  - Pivot P(j,m,E) = `1^j 3 1^m E`, head right of the lone 3, state A. Round = A1=3R over 1^m, an end-word transient, A3=1L back. Round time is independent of j. E-automaton: `5^c` → m+1, E=`0 5^{c−1}` (2m+3); `0 5^c` → m+2, E=`0 5^{c−1}` (2m+7); `''` → m+2, E=`4` (2m+7); `4 5^c` → m, E=`2 5^{c+1}` (2m+3); `2 5^c` → m+1, E=`4 5^c` (2m+3).
  - Final: P(0,m,2 5^c) → C(m+1,c) in 2m+2 steps; P(0,m,4 5^c) → garbage `1^m 2 5^{c+1}`, which halts after m+1 more steps.
  - Closed form (b≥1, a>b, a−b odd): C(a,b) → C((a+3b+3)/2, (a−b+1)/2); then a'−b' = 2b+1 is odd and a'>b', so the domain D is closed. Orbit C(1,0)→C(2,1)→C(4,1)→C(5,2)→… Superround times 12n²+18n+7 (C(3n−1,n)), 12n²+30n+19 (C(3n+1,n)) sum to (2n+2)³−(2n+1)³ and (2n+3)³−(2n+2)³, giving t_k.
- **Stage 8 (proof).** B is entered only by A0=1RB onto 5/0 or A4=5LB onto a 3; on the orbit it never reads 2. a−b even leads to the garbage word and halts, so the parity invariant is essential. See `proof/proof.md`, `proof/check.py`.

## Checker (ALL CHECKS PASSED)
Setup 1,066 grid points; round rules 8,060 (5 families); final rules 480; superround 1,066 (a−b even halts, a<b off orbit); family n<200 with exact times; domain closure; left-record formula k<3000; macro orbit = naive tape at 157 left arrivals to 4.0e6 steps; fastsim `--at --dense` equals the macro tape at k = 10, 100, 1000, 3000, 6000, 9999 (t up to 999,999,999,997); 4,000 left and 4,000 right records match.

## Difficulty
Components A1 H2 L0 R1 C0 → 2.6 (range 2.2–3.0). Zoology Bouncer (cubic-time, one sweep level), analogue #24/#26.

## Lessons for the pipeline
- Setup lemma + pivot decomposition: a superround whose inner loop is a *sweep over a counter written in the pivot* is best treated as a rounds automaton over a finite end-word alphabet.
- Off-domain parameter families (a−b even, a<b) are exactly the halting/garbage contexts; test them as negative checks.
- The project `machines/NNNNNN/meta.json` lacked #28 and the xlsx had only 23 machines; both rebuilt in this session.

## What is not done
Rocq/Lean formalisation and independent review; FAR/frontier/lemma tools; symbolic proof of the sweep lemmas (grid-checked only). Next machine: #30.

## Files

## Zoology update (v3.3, 2026-10-25)
- **#29**: fine family **CU** (Cubic-time bouncer with closed parameter cycle); coarse label Bouncer. Measured at 3e9 steps: width exp 0.334 (L cuberoot, R cuberoot); records L poly / R poly; 11 transitions used, top-2 share 1.00; halt cell read: no (budget 3e+09 steps). Records: left: EXACT quasi-polynomial deg 3 period 1 over 1441 records; right: EXACT quasi-polynomial deg 3 period 2 over 1442 records.
  - Exactly quasi-polynomial record times (degree 3, periods 1 left / 2 right), 1,441 records per side. Top-1 transition share 0.9984.
  - Proof direction (family): Closed parameter-cycle proof (done for 24, 26, 29): setup lemma, pivot/rounds automaton, parity invariant, negative tests.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

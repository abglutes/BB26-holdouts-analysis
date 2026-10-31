# Holdout #26 — analysis report (2026-10-17)

Machine `1RB3LB5LB4LA1LB1RB_2LA4RA3RB2LB2RA---` (line 26 of the list), halt cell B5. Result: **non-halting proof-draft** (`holdout26_PROOF.md`, `holdout26_proof_check.py`). Not Rocq-verified.

## Pipeline run (PIPELINE.md v3)
- **Stage 1.** fastsim was rebuilt from the project `fastsim.c` (byte-identical, 873 lines) and matched the built-in naive engine and an independent small C naive simulator on this machine (steps, pos, extremes, record counts, usage). No halt to 1·10¹³ steps; B5 never read; not a translated cycler. Width exponent 0.334; one-sided record structure (270 left / 202 right records in the first 3·10⁶ steps).
- **Stage 2 (FAR ladder), Stage 4 (frontier/writers), Stage 5, Stage 7 (`bb lemma`):** not run — the `bb` toolchain is not available in this session. The right-edge family found in Stage 6 is the frontier family; the extra worksheets for #26 are empty.
- **Stage 3.** Records, snapshots (`--at ... --dense`) at record times; right-record tapes are all of the form `2^a 1 3^b [B:0]` with an optional tail `2 1`.
- **Stage 6 (macro-rule table).** Four rules from the abstract configurations X(a,b) = `2^a 1 3^b [B:0]` and Y(a,b) = X with tail `2 1`, with exact step counts fitted by exact rational least squares and re-checked on grids (naive, b ≤ 45; fastsim, b ≤ 150; random large): see the proof note. The negative direction was tested: X(a,b) with b ≡ 1 (mod 3) and no tail **halts** (R1, exact step formula), and the rules fail outside their a-domain. The orbit X(a,6a) → X(a+1,6a+2) → Y(a,6a+4) → X(a+1,6a+6) closes with cost 28a²+96a+51 per cycle and enters at step 52 (`2 1 3^6`).

## Results
- Right-edge events (all right records after the first three): τ(a), τ(a)+14a²+40a+13, τ(a)+28a²+84a+32 with τ(a) = 52 + (14/3)(a−1)a(2a−1) + 48a(a−1) + 51(a−1); width 7a+1 at τ(a), time ≈ (28/3)a³, width ≈ 3.3·t^(1/3).
- Left side: extreme −4a at τ(a); the two R0/R2 excursions of cycle a each add two left cells, at exact offsets 4a²+5a+b−4 (+1) into the rule. Predicted left-record times match all 270 recorded left records.
- fastsim at step τ(9000) = 6,806,754,069,001 returns exactly the predicted tape `2^9000 1 3^54000` (head at the right edge in B, min −36000, max 27001); likewise at τ(1000).
- All checks in `holdout26_proof_check.py` pass (≈ 4,900 rule instances, algebra to a = 200,000, naive orbit check to 88,174 steps).

## What is not done
- The sweep induction behind R0/R2/RY/R1 is argued and grid-checked, not formalised; a symbolic proof (bb lemma engine) or a Rocq formalisation would make the result `proven`. Not independently reviewed.
- FAR/frontier tools not run.

## Files
New: `holdout26_PROOF.md`, `holdout26_proof_check.py`, `HOLDOUT_26_ANALYSIS.md`, `bb26_catalogue/meta/000026.json`. Updated: `bb26_catalogue/data/machines.json` and the generated `CATALOGUE.md`, `bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx`; `FILES.md`, `00_README_INDEX.md`, `PIPELINE.md` (lessons from #26), `bb26_catalogue/README.md`.

## Zoology update (v3.3, 2026-10-25)
- **#26**: fine family **CU** (Cubic-time bouncer with closed parameter cycle); coarse label Bouncer. Measured at 3e9 steps: width exp 0.335 (L cuberoot, R cuberoot); records L poly / R poly; 11 transitions used, top-2 share 1.00; halt cell read: no (budget 3e+09 steps). Records: left: EXACT quasi-polynomial deg 3 period 4 over 2000 records; right: EXACT quasi-polynomial deg 3 period 3 over 2000 records.
  - Exactly quasi-polynomial record times (degree 3, periods 4 left / 3 right), 2,000 records per side. Top-1 transition share 0.9966.
  - Proof direction (family): Closed parameter-cycle proof (done for 24, 26, 29): setup lemma, pivot/rounds automaton, parity invariant, negative tests.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

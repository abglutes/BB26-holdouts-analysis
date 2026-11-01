# Holdout #26 — analysis report (2026-10-17)

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
From step 52 on, every right-edge arrival (head in B on a fresh blank) has the tape 2^a 1 3^b with an optional tail 2 1, and the orbit is X(a,6a) -> X(a+1,6a+2) -> Y(a,6a+4) -> X(a+1,6a+6) (Y = X plus tail 2 1). Exact rules: R0 (b = 0 mod 3) X(a,b) -> X(b/3+1-a, 2b/3+2a+2) in 13+20b/3-2a^2+4ab/3+2b^2/9 steps; R2 (b = 2 mod 3) X(a,b) -> Y((b+1)/3-a, (2b+2)/3+2a) in 77/9-8a/3+52b/9-2a^2+4ab/3+2b^2/9 steps; RY: Y(a,b) -> X(a+1,b+2) in 2b+11 steps; and the halting context R1: X(a,b) with b = 1 mod 3 and no tail halts (B reads 5) in 86/9-4a/3+56b/9-2a^2+4ab/3+2b^2/9 steps. The cycle costs 28a^2+96a+51 steps (R0 14a^2+40a+13, R2 14a^2+44a+19, RY 12a+19) and never enters the halting residue/tail context, so B5 is never read. Cycle a starts at tau(a) = 52+(14/3)(a-1)a(2a-1)+48a(a-1)+51(a-1); right records are exactly the three events per cycle (right extreme 3a+1 at tau(a)), the left extreme is -4a at tau(a) with new left cells at tau(a)+4a^2+11a-4 and tau(a)+18a^2+59a+20 (each a pair), width 7a+1 ~ 3.3 t^(1/3).

### Proven claims
- Never halts (proof-draft): four macro rules R0, R2, RY (and the halting rule R1 for the excluded context b = 1 mod 3 without tail) with exact step counts carry every right-edge configuration of the orbit X(a,6a) -> X(a+1,6a+2) -> Y(a,6a+4) -> X(a+1,6a+6) to the next, for all a >= 1 (algebra checked for a <= 200,000 and by hand); the orbit is entered at X(1,6) at step 52 by direct simulation and never enters the halting context, so B never reads 5. See proof.md and check.py. Script-checked only: not Rocq-verified; the sweep induction (2 states, run lemma) is argued and grid-checked exhaustively to b = 150, randomly to b ~ 30,000.

### Computed claims
- fastsim vs naive engine (and an independent small C simulator): identical steps, tape, usage counts and record counts at 2e8 steps; no halt to 1e13 steps; B5 never read; width exponent 0.334.
- check.py: R0 135, R2 119, R1 119, RY 473 naive rule instances (b<=45, exact tapes and steps), 5 negative checks outside the domain, 4,141 fastsim runs (b<=150 all a in the domain + 40 random cycle states a<=3000), 0 failures; cycle algebra for a<=200,000; direct naive simulation confirms the orbit tapes at all predicted event times for a<20 (to step 88,174).
- Closed forms match fastsim: all 202 right records and all 270 left records of the first 3e6 steps; exact tape 2^a 1 3^(6a) at tau(a) for a=1000 (step 9.37e9) and a=9000 (step 6.807e12, min -36000, max 27001).
- Negative direction: X(a,b) with b = 1 mod 3 and no tail halts (R1, exact step formula, all a in the domain); R0/R2 formulas fail for a above floor(b/3)+1, so the residue/tail invariant and the domain are essential.

### Open claims
- Not formalised in Rocq/Lean and not independently reviewed.
- The run-sweep induction behind each rule is argued and checked on grids, not proved symbolically; the T formulas were fitted (exact rational least squares) and then verified, not derived.
- FAR ladder and frontier tools were not run (bb toolchain unavailable).

### Next steps
- Feed R0, R2, RY (and the negative rule R1) to the lemma engine (original-repo tool `lemma` 26 ...) for symbolic proofs of the sweep inductions, replacing the b<=150 grid evidence.
- Formalise the rule closure and the residue invariant in Rocq (skeleton as for #17 / #24 / 77045).
- Run the FAR ladder and original-repo tool `frontier` 26 (not available in the authoring session) and have the paper proof independently reviewed.

### Horizon log
<!-- /BB:OBSERVATIONS -->

Machine `1RB3LB5LB4LA1LB1RB_2LA4RA3RB2LB2RA---` (line 26 of the list), halt cell B5. Result: **non-halting proof-draft** (`proof/proof.md`, `proof/check.py`). Not Rocq-verified.

## Pipeline run (PIPELINE.md v3)
- **Stage 1.** fastsim was rebuilt from the project `fastsim.c` (byte-identical, 873 lines) and matched the built-in naive engine and an independent small C naive simulator on this machine (steps, pos, extremes, record counts, usage). No halt to 1·10¹³ steps; B5 never read; not a translated cycler. Width exponent 0.334; one-sided record structure (270 left / 202 right records in the first 3·10⁶ steps).
- **Stage 2 (FAR ladder), Stage 4 (frontier/writers), Stage 5, Stage 7 (`bb lemma`):** not run — the `bb` toolchain is not available in this session. The right-edge family found in Stage 6 is the frontier family; the extra worksheets for #26 are empty.
- **Stage 3.** Records, snapshots (`--at ... --dense`) at record times; right-record tapes are all of the form `2^a 1 3^b [B:0]` with an optional tail `2 1`.
- **Stage 6 (macro-rule table).** Four rules from the abstract configurations X(a,b) = `2^a 1 3^b [B:0]` and Y(a,b) = X with tail `2 1`, with exact step counts fitted by exact rational least squares and re-checked on grids (naive, b ≤ 45; fastsim, b ≤ 150; random large): see the proof note. The negative direction was tested: X(a,b) with b ≡ 1 (mod 3) and no tail **halts** (R1, exact step formula), and the rules fail outside their a-domain. The orbit X(a,6a) → X(a+1,6a+2) → Y(a,6a+4) → X(a+1,6a+6) closes with cost 28a²+96a+51 per cycle and enters at step 52 (`2 1 3^6`).

## Results
- Right-edge events (all right records after the first three): τ(a), τ(a)+14a²+40a+13, τ(a)+28a²+84a+32 with τ(a) = 52 + (14/3)(a−1)a(2a−1) + 48a(a−1) + 51(a−1); width 7a+1 at τ(a), time ≈ (28/3)a³, width ≈ 3.3·t^(1/3).
- Left side: extreme −4a at τ(a); the two R0/R2 excursions of cycle a each add two left cells, at exact offsets 4a²+5a+b−4 (+1) into the rule. Predicted left-record times match all 270 recorded left records.
- fastsim at step τ(9000) = 6,806,754,069,001 returns exactly the predicted tape `2^9000 1 3^54000` (head at the right edge in B, min −36000, max 27001); likewise at τ(1000).
- All checks in `proof/check.py` pass (≈ 4,900 rule instances, algebra to a = 200,000, naive orbit check to 88,174 steps).

## What is not done
- The sweep induction behind R0/R2/RY/R1 is argued and grid-checked, not formalised; a symbolic proof (bb lemma engine) or a Rocq formalisation would make the result `proven`. Not independently reviewed.
- FAR/frontier tools not run.

## Files

## Zoology update (v3.3, 2026-10-25)
- **#26**: fine family **CU** (Cubic-time bouncer with closed parameter cycle); coarse label Bouncer. Measured at 3e9 steps: width exp 0.335 (L cuberoot, R cuberoot); records L poly / R poly; 11 transitions used, top-2 share 1.00; halt cell read: no (budget 3e+09 steps). Records: left: EXACT quasi-polynomial deg 3 period 4 over 2000 records; right: EXACT quasi-polynomial deg 3 period 3 over 2000 records.
  - Exactly quasi-polynomial record times (degree 3, periods 4 left / 3 right), 2,000 records per side. Top-1 transition share 0.9966.
  - Proof direction (family): Closed parameter-cycle proof (done for 24, 26, 29): setup lemma, pivot/rounds automaton, parity invariant, negative tests.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

# Holdout #28 — analysis report (2026-10-18)

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
From step 44 on every right-edge arrival is X(P,p,q,r) = P 5^p 1 5^q 2^r [B:0] (r odd, P in {1,3}) or Z(P,m) = P 5^m 3 [A:0]. Exact rules: R1 (q>=1) X(P,p,q,r)->X(P,p,q-1,r+2) in 4r+5 steps; R2 (q=0,p>=1) -> X(P,p-1,r+1,1) in 4r+7; ALPHA (P=1,p=q=0) -> Z(3,r+1) in 4r+7; BETA (P=3,p=q=0) -> Z(1,r+2) in 4r+9; GAMMA Z(P,m)->X(P,m-1,2,1) in 10. A round E(P,p,r)->E(P,p-1,2r+3) costs 4r^2+17r+16 (r+3 doubles), a level E(P,p,r)->E(P,0,2^p(r+3)-3); levels reload p=s (P=1) or s+1 (P=3): s_0=5, s_1=253, s_{n+1}=2^(s_n+3)-3 (P=1) or 2^(s_n+4)-3 (P=3), a tower. Level boundary times W_0=44, W_1=85672, W_{n+1}=W_n+36+c_n+S(p_n). Only BETA moves the left edge (by 1): left records -1@5, -2@86436 = W_1+3*253+5. The system is closed (r odd, P in {1,3}) and no rule reads B5, so the machine never halts. fastsim: no halt to 1e13 steps, width 3,114,239 (exponent 0.499 ~ sqrt(t) within levels).

### Proven claims
- Never halts (proof-draft): five exact macro rules R1, R2, ALPHA, BETA, GAMMA (sweep lemmas S-A2,S-B1,S-B2,S-B3,S-A1,S-A3,S-45 read off the table) with exact step counts carry every X(P,p,q,r), r odd, P in {1,3}, to the next configuration of the same form; the orbit is entered at X(1,0,0,5) at step 44 by direct simulation; no rule reads B5. See proof.md and check.py. Script-checked only: not Rocq-verified, not independently reviewed.

### Computed claims
- fastsim vs naive engine: identical steps, tape extent, usage counts and record counts at 2e8 steps; fastsim alone to 1e13 steps: no halt, B5 never read, width 3,114,239, exponent 0.499.
- check.py: R1 2,160, R2 300, ALPHA 30, BETA 30, GAMMA 158 naive rule instances (exact tapes and step counts), 39 negative checks, left-edge check on 698 configs, closure on 2,038 configs, level algebra on a grid, macro orbit = naive tape at 1,877 boundaries to 3.0e6 steps, fastsim --at --dense equals the macro tape at 12 boundaries from 1e8 to 3.4e10 steps; 0 failures.
- Level times: W_1 = 85672 and left record -2 at W_1+3*253+5 = 86436 match fastsim exactly; S(5)=85565 matches the round sum.

### Open claims
- Not formalised in Rocq/Lean and not independently reviewed.
- The sweep inductions are one-line table lemmas argued by hand and regression-checked on grids; not machine-checked symbolically.
- FAR ladder and frontier tools were not run (bb toolchain unavailable). Closed forms of every individual right-record time were not derived (only level boundary times).

### Next steps
- Feed R1, R2, ALPHA/BETA, GAMMA to the lemma engine (original-repo tool `lemma` 28 ...) for symbolic sweep proofs replacing the grid regression.
- Formalise the closed macro system and the parity invariant in Rocq (skeleton as for #17/#24/#26).
- Run FAR and original-repo tool `frontier` 28 (bb toolchain unavailable) and have the paper proof independently reviewed.

### Horizon log
<!-- /BB:OBSERVATIONS -->

Machine `1RB3RA1LA4LA5RB1RB_2LA2RB3LB2RB5RA---` (line 28 of the list), halt cell B5. Result: **proven-nonhalting, proof-draft** (paper proof from sweep lemmas + closed macro system, script-checked; not Rocq-verified). Class: *nested doubling counter with tower-type levels* (looks like a sqrt-width bouncer in any feasible simulation).

## Pipeline run (PIPELINE.md v3.1)
- **Stage 1.** fastsim rebuilt from the project `fastsim.c` (root and `fastsim/` copies are byte-identical). Accelerated and `--naive` engines agree exactly at 2e8 steps (steps, position, extremes, usage, record counts). fastsim alone to 1e13 steps (1.4 s): no halt, B5 never read, translated-cycler detector silent, width 3,114,239 (exponent 0.499; width ~ sqrt(t)).
- **Stage 2 (FAR), 4 (frontier/writers), 5 (fmap), 7 (`bb lemma`):** not run (bb toolchain unavailable).
- **Stage 3.** Left side almost frozen: left records -1@5 and -2@86436 only. Right records at 1,8,9,18,27,44,71,72,81,90,107,134,... Right-record tapes are `P 5^p 1 5^q 2^r` (or the short `P 5^m 3` with head in A).
- **Stage 6 (macro rules).** First-arrival configurations X(P,p,q,r) = `P 5^p 1 5^q 2^r [B:0]`, r odd, P in {1,3}; five exact rules with exact step counts: R1 (q>=1) -> X(P,p,q-1,r+2) [4r+5]; R2 (q=0,p>=1) -> X(P,p-1,r+1,1) [4r+7]; ALPHA (P=1,p=q=0) -> `3 5^{r+1} 3 [A]` [4r+7]; BETA (P=3,p=q=0) -> `1 5^{r+2} 3 [A]` [4r+9]; GAMMA `P 5^m 3 [A] -> X(P,m-1,2,1)` [10]. Entry at step 44: X(1,0,0,5).
- **Stage 8 (proof).** Parity invariant (r odd, P in {1,3}) closes the system; no rule reads B5. See `proof/proof.md`, `proof/check.py` (ALL CHECKS PASSED: grids of all rules vs naive, negatives, closure, level algebra, macro orbit = naive tape at 1,877 boundaries to 3e6 steps, fastsim snapshots at 12 boundaries 1e8..3.4e10).

## Structure
A *round* E(P,p,r) = X(P,p,0,r) -> R2 -> r+1 R1s -> E(P,p-1,2r+3) doubles r+3 and costs 4r^2+17r+16. A level runs p rounds: E(P,p,r) -> E(P,0,2^p(r+3)-3). Then ALPHA/BETA + GAMMA + two R1s reload the counter with p = s (P=1) or s+1 (P=3), giving s_0=5, s_1=253, s_{n+1}=2^{s_n+3}-3 / 2^{s_n+4}-3 — a tower. Level boundary times W_0=44, W_1=85672, W_{n+1}=W_n+36+c_n+S(p_n). Only BETA (every second level) moves the left edge, by one cell (-2 at 86436 = W_1+3*253+5). Usage at 1e13: B5 = 0; A2 ≈ B1 ≈ 2.5e12; A1 = A3 = 4,194,764; A5 = 3,114,230.

## What is not done
Rocq/Lean formalisation and independent review; FAR/frontier/lemma tools; closed forms of every right-record time beyond the level structure. Next machine: #29.

## Files

## Zoology update (v3.3, 2026-10-25)
- **#28**: fine family **BC** (Bounce-counter (one sqrt-moving side, one counter/log side)); coarse label Counter. Measured at 3e9 steps: width exp 0.487 (L frozen/log, R sqrt); records L too few records / R poly; 11 transitions used, top-2 share 0.50; halt cell read: no (budget 3e+09 steps). Records: left: too few records; right: no quasi-polynomial (d<=4,p<=24).
  - WARNING: the measured width exponent is 0.487-0.499 (right side sqrt), but the proof shows a tower of doubling levels; only 2 left records exist up to 1e13 steps. Treat finite-horizon exponents as observations only. Family BC (bounce-counter), coarse label Counter.
  - Flag: finite-horizon exponent 0.5 on the right is NOT the asymptotic law: proven tower of levels
  - Proof direction (family): Joint invariant: prove the counter side first-arrival law, then the bouncer sweep lemmas inside one level; look for a tower/level structure before trusting the sqrt exponent.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

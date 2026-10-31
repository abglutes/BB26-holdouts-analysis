# Holdouts #24 and #25 — analysis report (2026-10-16)

- #24 `1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA` (halt cell A2) — **non-halting proof-draft** (see `holdout24_PROOF.md`).
- #25 `1RB3RB5LB3LA5LA---_2LA2RB0LA4RA1RB4LB` (halt cell A5) — **empirical only**.

## Tooling
- fastsim (source re-typed from the project text and compiled; project `fastsim.c` NOT modified — diff it against the project copy before relying on it) matched a naive engine exactly (steps, pos, extremes, width, record counts, all usage counts) on both machines at 2e8 steps.
- No halt: #24 to 5.275e12 steps, #25 to 8.10e10 steps (90 s each). Neither is a translated cycler (fastsim would have reported it).
- #24: width exponent 0.333, ~10 blocks; #25: exponent 0.499, 23k blocks at 8.1e10.

## #24 results
Right-edge family `Pre 5^a 1 (32)^k 3 [B:0]`, cycle (1,2j,2j+1) → (3,2j+1,2j+1) → (532,2j,2j+2) → (1,2j+2,2j+3); gaps 24j²+44j+25 / 24j²+52j+33 / 24j²+76j+61; edge time t(j) = 72+12j(j−1)(2j−1)+134j(j−1)+263j (matches fastsim exactly at 1.9e11 steps). Macro rules R1–R5 with exact step counts and the parity invariant are in `holdout24_PROOF.md`; checker `holdout24_proof_check.py`.
Level: proof-draft (not Rocq-verified; sweep induction argued, grid-checked up to 30–40 periods).

## #25 results (empirical)
- Right-record tapes end `(121)^j 1 4 2 2 2 1 4 1 0` (periodic zone growing one triple per two records) after an irregular word; left-record tapes `... 0 4 (324)^k 3 0 5553`. Left extent ≈ 2× right extent.
- Early right records: 1,8,27,58,105,166,243,330,457,564,709,848,1057,1228,1461,1700,2019,2182,2457,2670; left: 5,18,39,44,83,88,139,200,205,288,293,380,407,412,621,626,777,918,923,980,... (no law fitted).
- A5 never read (usage A5 = 0 at 8.1e10). Nothing proved; no FAR or frontier tool run (bb toolchain not available in this session).
- Suggested next: turning-point trace to find the family at records and the update rule of the irregular word.

## Deliverables and what they replace
See `00_README_INDEX.md` (table "which files replace which"): PIPELINE.md v3, FILES.md and 00_README_INDEX.md replace their predecessors; CATALOGUE_24_25_ADDENDUM.md, BB26_catalogue_rows_24_25.csv, holdout24_PROOF.md, holdout24_proof_check.py, tmsim.py are new. CATALOGUE.md, the xlsx and the html were NOT regenerated (the repo's `./bb report` is not available here).

## Zoology update (v3.3, 2026-10-25)
- **#24**: fine family **CU** (Cubic-time bouncer with closed parameter cycle); coarse label Bouncer. Measured at 3e9 steps: width exp 0.333 (L cuberoot, R cuberoot); records L poly / R poly; 11 transitions used, top-2 share 0.50; halt cell read: no (budget 3e+09 steps). Records: left: EXACT quasi-polynomial deg 3 period 3 over 1500 records; right: EXACT quasi-polynomial deg 3 period 3 over 1499 records.
  - Exactly quasi-polynomial record times (degree 3, period 3) on both sides: the signature that made the macro-rule proof possible. Unlike #26/#29 the usage is spread (top-1 share 0.50), so the usage share is not a predictor.
  - Proof direction (family): Closed parameter-cycle proof (done for 24, 26, 29): setup lemma, pivot/rounds automaton, parity invariant, negative tests.
- **#25**: fine family **B2** (Two-sided bouncer with periodic zones); coarse label Bouncer. Measured at 3e9 steps: width exp 0.498 (L sqrt, R sqrt); records L poly / R poly; 11 transitions used, top-2 share 0.36; halt cell read: no (budget 3e+09 steps). Records: left: no quasi-polynomial (d<=4,p<=24); right: no quasi-polynomial (d<=4,p<=24).
  - Records at 3e9 steps: no quasi-polynomial law on either side (2,000 records each). Same family and same measured fingerprint as #27, #18, #15: do not look for a polynomial in the record times; look for the update map of the irregular middle word.
  - Proof direction (family): Macro-rule table with periodic-zone parameters; the obstacle is the irregular word: first fit its update map (turning-point trace across consecutive records).
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

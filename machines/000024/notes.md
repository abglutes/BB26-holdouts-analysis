# Holdouts #24 and #25 — analysis report (2026-10-16)

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
At every new right edge the tape is Pre 5^a 1 (32)^k 3 with the head in B on the fresh blank, with (Pre,a,k) = (1,2j,2j+1) -> (3,2j+1,2j+1) -> (532,2j,2j+2) -> (1,2j+2,2j+3). Between edges the head bounces: a left sweep turns (32)^k into (41)^k, the right sweep turns it back, one 5 is added on the left and one 2 on the right per bounce (4k+3 steps); when (32)^k is used up a long left sweep rewrites 5^A 3 into (14)^m and changes the left word (1 -> 3 -> 532 -> 1), then a second loop (4m+5 steps per bounce) consumes the 2s. The gaps between edges are 24j^2+44j+25, 24j^2+52j+33, 24j^2+76j+61 and the edge times t(j) = 72 + 12j(j-1)(2j-1) + 134j(j-1) + 263j, so width ~ t^(1/3). Seven macro rules with exact step counts and a parity invariant (parity of A = a+k+2 is fixed by the left word) close the family; state A therefore never reads 2.

### Proven claims
- Never halts (proof-draft): seven macro rules R1-R5 (R3 in three left-word variants) with exact step counts carry every right-edge configuration of the family R(1,2j,2j+1) -> R(3,2j+1,2j+1) -> R(532,2j,2j+2) -> R(1,2j+2,2j+3) to the next, for all j (algebra checked for j<=100000 and by hand); the family is entered at step 72; no rule instance reads the halt cell A2. See proof.md and check.py. Script-checked only: not Rocq-verified, the sweep induction (2 states, run lemma) is argued and grid-checked up to 30-40 periods.

### Computed claims
- fastsim vs naive engine: identical steps, tape, usage counts and record counts at 2e8 steps; no halt to 5.275e12 steps (90 s run); state A never reads 2 (A2 usage 0).
- check.py: R1 2520, R2 84, R3 3x140, R4 2604, R5 651 rule instances with exact step counts, 0 failures; family closure for j=1..100000; direct naive simulation confirms the composed orbit through step 2025 (n=4..13).
- Closed form t(j) = 72 + 12j(j-1)(2j-1) + 134j(j-1) + 263j matches fastsim exactly at j=2000 (right record 6004 at step 192,392,282,072; record 6005 at 192,488,434,133).
- Rule R3 applied in the wrong parity context halts (e.g. Z(3,3,b)); the family stays on the safe parity forever, so the parity invariant is essential.

### Open claims
- Not formalised in Rocq/Lean and not independently reviewed.
- The run-sweep induction behind each rule is argued (2 states, eventually periodic after at most 2 periods) and checked on grids, not proved symbolically.

### Next steps
- Feed rules R1-R5 to the lemma engine (original-repo tool `lemma` 24 ...) for symbolic proofs of the run inductions, replacing the 30-40 period grid checks.
- Formalise the rule closure and the parity invariant in Rocq (skeleton as for #17 / 77045).
- Have the paper proof independently reviewed.

### Horizon log
<!-- /BB:OBSERVATIONS -->

- #24 `1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA` (halt cell A2) — **non-halting proof-draft** (see `proof/proof.md`).
- #25 `1RB3RB5LB3LA5LA---_2LA2RB0LA4RA1RB4LB` (halt cell A5) — **empirical only**.

## Tooling
- fastsim (source re-typed from the project text and compiled; project `fastsim.c` NOT modified — diff it against the project copy before relying on it) matched a naive engine exactly (steps, pos, extremes, width, record counts, all usage counts) on both machines at 2e8 steps.
- No halt: #24 to 5.275e12 steps, #25 to 8.10e10 steps (90 s each). Neither is a translated cycler (fastsim would have reported it).
- #24: width exponent 0.333, ~10 blocks; #25: exponent 0.499, 23k blocks at 8.1e10.

## #24 results
Right-edge family `Pre 5^a 1 (32)^k 3 [B:0]`, cycle (1,2j,2j+1) → (3,2j+1,2j+1) → (532,2j,2j+2) → (1,2j+2,2j+3); gaps 24j²+44j+25 / 24j²+52j+33 / 24j²+76j+61; edge time t(j) = 72+12j(j−1)(2j−1)+134j(j−1)+263j (matches fastsim exactly at 1.9e11 steps). Macro rules R1–R5 with exact step counts and the parity invariant are in `proof/proof.md`; checker `proof/check.py`.
Level: proof-draft (not Rocq-verified; sweep induction argued, grid-checked up to 30–40 periods).

## #25 results (empirical)
- Right-record tapes end `(121)^j 1 4 2 2 2 1 4 1 0` (periodic zone growing one triple per two records) after an irregular word; left-record tapes `... 0 4 (324)^k 3 0 5553`. Left extent ≈ 2× right extent.
- Early right records: 1,8,27,58,105,166,243,330,457,564,709,848,1057,1228,1461,1700,2019,2182,2457,2670; left: 5,18,39,44,83,88,139,200,205,288,293,380,407,412,621,626,777,918,923,980,... (no law fitted).
- A5 never read (usage A5 = 0 at 8.1e10). Nothing proved; no FAR or frontier tool run (bb toolchain not available in this session).
- Suggested next: turning-point trace to find the family at records and the update rule of the irregular word.

## Deliverables and what they replace

## Zoology update (v3.3, 2026-10-25)
- **#24**: fine family **CU** (Cubic-time bouncer with closed parameter cycle); coarse label Bouncer. Measured at 3e9 steps: width exp 0.333 (L cuberoot, R cuberoot); records L poly / R poly; 11 transitions used, top-2 share 0.50; halt cell read: no (budget 3e+09 steps). Records: left: EXACT quasi-polynomial deg 3 period 3 over 1500 records; right: EXACT quasi-polynomial deg 3 period 3 over 1499 records.
  - Exactly quasi-polynomial record times (degree 3, period 3) on both sides: the signature that made the macro-rule proof possible. Unlike #26/#29 the usage is spread (top-1 share 0.50), so the usage share is not a predictor.
  - Proof direction (family): Closed parameter-cycle proof (done for 24, 26, 29): setup lemma, pivot/rounds automaton, parity invariant, negative tests.
- **#25**: fine family **B2** (Two-sided bouncer with periodic zones); coarse label Bouncer. Measured at 3e9 steps: width exp 0.498 (L sqrt, R sqrt); records L poly / R poly; 11 transitions used, top-2 share 0.36; halt cell read: no (budget 3e+09 steps). Records: left: no quasi-polynomial (d<=4,p<=24); right: no quasi-polynomial (d<=4,p<=24).
  - Records at 3e9 steps: no quasi-polynomial law on either side (2,000 records each). Same family and same measured fingerprint as #27, #18, #15: do not look for a polynomial in the record times; look for the update map of the irregular middle word.
  - Proof direction (family): Macro-rule table with periodic-zone parameters; the obstacle is the irregular word: first fit its update map (turning-point trace across consecutive records).
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

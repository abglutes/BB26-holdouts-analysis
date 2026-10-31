# Holdout #32 — what is established about `1RB2LA1LA4LB2RB---_2LA5LA3RB5RB3RA4LA`

Status: **verified-law**, not a proof. This file records a *conditional reduction*: the machine never halts **if** the three macro-rules of section 2 hold for every m >= 0. The rules are exact for m = 0..13 (checked by `holdout32_proof_check.py`) and along the whole orbit to 1.83e10 steps, but the inner sweeps that produce the 3^m factor are **not** proved (section 5).

Transitions: A0=1RB A1=2LA A2=1LA A3=4LB A4=2RB A5=HALT; B0=2LA B1=5LA B2=3RB B3=5RB B4=3RA B5=4LA. The machine halts iff state A reads a 5. A 5 is written only by B1 (5LA) and B3 (5RB).

## 1. Notation
Configurations are written as the visited tape (blank outside), head on the last (rightmost) cell, state B, on a blank cell that is then rewritten (the head has just made a new right record). With a(m) = `133 (23)^m`:
- A(m) = a(m) `0`  B(m) = a(m) `3320`  C(m) = a(m) `33230`.
The tape only grows to the left of the string by blanks that are never revisited as new content, so the string is the complete configuration.

## 2. Macro-rules (first-arrival, exact for all tested m; all intermediate steps are non-halting)
- **R1.** A(m) -> B(m) in 24·3^m + 7 steps.
- **R2.** B(m) -> C(m+1) in 72·3^m + 5 steps.
- **R3.** C(m+1) -> A(m+4) in 324·3^m − 15 steps.
Composite **A(m) -> A(m+4) in 420·3^m − 3 steps**. Each step ends at the first arrival of the head at a new rightmost cell, i.e. these are exactly the right-record configurations.

## 3. Entry and orbit
From the blank tape the head reaches A(0) = `1330` at step 6 (record r=2). Hence the orbit visits A(4j), B(4j), C(4j+1), A(4j+4), ... and
- t(A(4j)) = (21·81^j − 21)/4 + 6 − 3j = (21·81^j − 12j + 3)/4,
- t(B(4j)) = t(A(4j)) + 24·81^j + 7, t(C(4j+1)) = t(B(4j)) + 72·81^j + 5.
Right record r (cell r) is at A(4j) for r = 3j+2, B(4j) for r = 3j+3, C(4j+1) for r = 3j+4. Equivalent recurrence for the A-records: T_{j+1} = 81·T_j + 240j + 177 (r=5+3j). Verified against fastsim for every right record r = 2..17 (t = 6, 37, 114, 423, ..., 18,305,618,091).

## 4. Consequences (conditional on section 2)
- Never halts: the orbit never leaves {A(m), B(m), C(m)}, and each rule is a non-halting run.
- Growth: width of A(m) is 2m+4 cells with m = 4j and t ~ (21/4)·81^j, so width ~ 2·log_3 t (logarithmic; fastsim width exponent 0.05 at 2e10). Records alternate ratios ~4.2, ~5.6, ~3.46 with product 81 = 3^4 per three records.
- Prediction (not simulated): A(24) at t = (21·81^6 − 69)/4 ≈ 1.48e12.

## 5. What is missing (the gap)
The 3^m in R1-R3 comes from a nested counter acting on (23)^m: in a trace of A(3) (`fastsim`/naive turn points) the head keeps sweeping the window, the visited tape fills with 4s ("1 5 4444…4 2"), and prefix digits `1 a b` cycle through {3,5,2} with a period of 160 steps at m=3 per prefix increment. Neighbouring prefixes also obey rules of the same shape: `153 (23)^m 0` -> `133 (23)^(m+1) 0` in 6·3^m+3 steps; `123 (23)^m 0` -> `133 (23)^(m+1) 0` in 18·3^m − 1 steps; `1332 (23)^m 0` is a different family. `135…`/`155…` prefixes halt (A5), so the rules are not robust to arbitrary prefixes: a proof needs an invariant that the prefix digits stay in an allowed set. No sweep lemma (analogue of S1/S3 in #29) has been found that yields a self-similar recursion m -> m−1; no Rocq/Lean.

## 6. Checks (`holdout32_proof_check.py --fastsim PATH [--mmax 13] [--big]`)
R1/R2/R3 at m = 0..13 (exact tape string, head, state, step), R1 first-arrival via `--records`, start -> A(0), all right-record times r=2..14 (r=17 with `--big`, 1.1e2 s), A5 unused in 3e9 steps, closed-form difference identity for j<50. 0 failures.

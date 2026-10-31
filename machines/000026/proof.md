# Holdout #26 — non-halting proof (proof-draft, mechanically checked)

Machine: `1RB3LB5LB4LA1LB1RB_2LA4RA3RB2LB2RA---` (line 26 of the list; halt cell **B5**: state B reading 5).
Transitions: A0:1RB A1:3LB A2:5LB A3:4LA A4:1LB A5:1RB; B0:2LA B1:4RA B2:3RB B3:2LB B4:2RA B5:HALT.
Evidence level: **proof-draft** — same standard as #17 and #24 (macro rules with exact step counts, a parameter grid, an argued sweep induction, closed cycle algebra, closed-form times checked against exact simulation to 6.8·10¹² steps). Not Rocq-verified. Checker: `holdout26_proof_check.py` (self-contained; optional fastsim cross-check).

## Notation
Tape = the whole written region (everything else blank 0); head in state B on the blank cell just right of the region ("right edge").
- X(a,b) = 2^a 1 3^b [B:0]
- Y(a,b) = 2^a 1 3^b 2 1 [B:0]   (the same with the tail `2 1` on the right)
Every rule below starts at a right-edge configuration and ends at the **first** step at which the head reaches a never-visited right cell, so consecutive applications partition time.

## Macro rules (T = exact number of steps)
| rule | from | to | T | domain |
|---|---|---|---|---|
| R0 | X(a,b), b ≡ 0 (mod 3) | X(b/3+1−a, 2b/3+2a+2) | 13 + 20b/3 − 2a² + 4ab/3 + 2b²/9 | 1 ≤ a ≤ ⌊b/3⌋+1 |
| R2 | X(a,b), b ≡ 2 (mod 3) | Y((b+1)/3−a, (2b+2)/3+2a) | 77/9 − 8a/3 + 52b/9 − 2a² + 4ab/3 + 2b²/9 | 1 ≤ a ≤ ⌊b/3⌋+1 |
| RY | Y(a,b) (any b) | X(a+1, b+2) | 2b + 11 | a ≥ 1, b ≥ 1 |
| R1 | X(a,b), b ≡ 1 (mod 3) | **HALT** (B reads 5) | 86/9 − 4a/3 + 56b/9 − 2a² + 4ab/3 + 2b²/9 | 1 ≤ a ≤ ⌊b/3⌋+1 |

All T values are integers on their residue class. Left-end growth inside a rule (exact fit, 204 cases each): R0 and R2 each push the left end two cells further, the first new left cell appearing at step 4a²+5a+b−4 of the rule (the second one step later); RY never moves the left end.
What the rules do (turning-point trace): the head makes about b/3 round trips; each trip converts three cells of the 3-run into 2s on the way back while the 1 and the 2-run on the left absorb the carry; the residue of b mod 3 decides how the last partial trip ends — leaving a tail `2 1` on the right (b ≡ 2), nothing (b ≡ 0), or running into the halt cell (b ≡ 1, no tail).

**Negative direction (why an invariant is needed).** R1 is a genuine halting context: from X(a,b) with b ≡ 1 mod 3 the machine halts, for all a in the domain (checked, formula above). The tail `2 1` turns that same residue into the harmless rule RY (b ≡ 1 with tail: RY holds for all a). Outside the domain (a > ⌊b/3⌋+1) the R0/R2 formulas are false (checked), so the domain bound is real; the orbit stays inside it.

## Orbit
X(a,6a) —R0→ X(a+1, 6a+2) —R2→ Y(a, 6a+4) —RY→ X(a+1, 6a+6) = X(a', 6a').
- R0 from (a,6a): a'' = 2a+1−a = a+1, b'' = 4a+2a+2 = 6a+2 ✓.  R2 from (a+1, 6a+2): a'' = (6a+3)/3−(a+1) = a, b'' = (12a+6)/3+2(a+1) = 6a+4 ✓.  RY from (a,6a+4): X(a+1, 6a+6) ✓.
- Residues along the cycle: 6a ≡ 0, 6a+2 ≡ 2 (mod 3), the Y-step always carries the tail; the halting context (b ≡ 1, no tail) is never entered. Domain conditions: a ≤ 2a, a+1 ≤ 2a+1 hold for all a ≥ 1.
- Step costs: R0 = 14a²+40a+13, R2 = 14a²+44a+19, RY = 12a+19, total **28a²+96a+51** per cycle.
- **Entry:** from the blank tape the machine is in X(1,6) = `2 1 3^6 [B:0]` after exactly 52 steps (direct simulation).
- Start time of cycle a: τ(a) = 52 + (14/3)(a−1)a(2a−1) + 48a(a−1) + 51(a−1) (τ(6) = 3287, τ(1000) = 9,367,341,001, τ(9000) = 6,806,754,069,001).
- Right-edge events of cycle a at τ(a), τ(a)+14a²+40a+13, τ(a)+28a²+84a+32 and τ(a+1). Every right record after the first three (steps 1, 14, 33) is one of these events: 202 right records in 3·10⁶ steps = 3 + 199 events, 0 exceptions; right extreme 3a+1 at τ(a), +1 per event.
- Left side: left extreme −4a at τ(a); new left minima −(4a+1), −(4a+2) at τ(a)+4a²+11a−4 (+1) and −(4a+3), −(4a+4) at τ(a)+18a²+59a+20 (+1). Matches all 270 left records of the first 3·10⁶ steps (including −1@3, −2@4, −3@21, −4@22 before the entry).
- Width at τ(a) is 7a+1 cells, time ~ (28/3)a³, so width ≈ 3.3·t^(1/3) (fitted exponent 0.334).

## Theorem (non-halting)
After step 52 the right-edge configurations of the run are exactly X(a,6a), a = 1,2,…, followed in each cycle by X(a+1,6a+2) and Y(a,6a+4). Each is mapped to the next by one of R0, R2, RY (domains satisfied, no halting step inside; R1 is never applicable). By induction on a the run never reaches B5, so **#26 never halts**. The entry configuration X(1,6) is reached by direct simulation, so no unreachable-context assumption is used.

## What was checked mechanically (`holdout26_proof_check.py`, all pass)
- Naive exact simulation: R0 135, R2 119, R1 119, RY 473 rule instances (b ≤ 45, every a in the domain; RY with a ≤ 11), exact tape and step count; 5 negative checks outside the domain.
- fastsim (exact accelerated simulator, validated against the naive engine) on b ≤ 150, all a in the domain, plus 40 random large cycle states (a ≤ 3000, b up to 18,004): 4,141 runs, 0 mismatches; a session script additionally tested random b up to 30,000 (30 trials × R0/R2/RY, 0 mismatches; not in the repository).
- Cycle algebra and cost polynomials for a ≤ 200,000 (exact rationals); τ(a) closed form for a ≤ 5,000.
- Direct naive simulation of the orbit through step 88,174: tapes X(a,6a), X(a+1,6a+2), Y(a,6a+4) at all predicted event times, a < 20; the left-record law for a < 19.
- fastsim at τ(9000) = 6.8·10¹² steps gives exactly the tape 2^9000 1 3^54000 with the head in B at the right edge, min −36000, max 27001.

## What remains / caveats
- The sweep induction behind each rule (a head sweeping over a run u^n, 2 states, behaviour eventually periodic after ≤ 2 periods) is argued and grid-checked, not formalised; the grid reaches b = 150 exhaustively and b ≈ 3·10⁴ randomly. A symbolic proof with the `bb lemma` engine (not available in this session) or a Rocq proof would upgrade the status to proven.
- No FAR ladder or frontier tools were run (the bb toolchain is not in this session). Not independently reviewed.
- The formulas for T are exact on the checked grid; they are fitted (exact rational least squares) and then checked, not derived symbolically.

# Holdout #37 — `1RB4RB0RB1LA3RB0LB_2LB3RA2LB1LA5LA---`

Halt cell **B5**. Table: A0=1RB A1=4RB A2=0RB A3=1LA A4=3RB A5=0LB; B0=2LB B1=3RA B2=2LB B3=1LA B4=5LA B5=---. List line 37 = file line 40.
Status **UNDECIDED**, evidence **verified-law**. Session 2026-11-03 via GitHub clone (`make setup`, `make machine N=37`). Checker: `proof/check.py`.

## Observations
* fastsim == naive at 2e7. No halt to 8.54e10 steps (horizon run 280 s). Width 59 at 1.6e10; exponent 0.06 (log). Left records 56, right records **2** (right edge frozen at cell 2).
* Every even left record is `[A:0] 1^n 2 2`. Record times `t(n) = 46·2^(n/2) − 11n − 44` exact for n = 2..50.
* `F(n) -> F(n+2)` in `T(n)=46·2^(n/2)-22` steps (even n), `62·2^((n-1)/2)-22` (odd n); structure: phase 1 (`16·2^(n/2)-11` steps), three passes of the leftmost cell (1 -> 4 -> 3), one closing step.
* Pass lemma has an induction with constant skeleton (see proof.md). Phase 1 is the missing piece.
* Halt reading: B5 needs a 5 written by B4 (`5LA`); 5 is written by B4 and erased by A5 (each used ~2.5e8 times in 1.6e10 steps) so 5 is transient; B5 is never read.

## Not established
Phase-1 lemma, closure for all n, B5-never-read as a proof. Next: abstract phase 1 (the explicit prefix 119/247/503 steps for n=6/8/10 is again self-similar: ~2x per +2) with macro jumps for F itself at shifted positions; then Pass + phase 1 + invariant gives a proof-draft.

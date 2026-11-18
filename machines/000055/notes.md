# Holdout #55 — `1RB3LA4LB2RB1RA---_2LA4LA5LA4RA1RB0LA`

Halt cell **A5** (A reads 5). Table: A0=1RB A1=3LA A2=4LB A3=2RB A4=1RA A5=---; B0=2LA B1=4LA B2=5LA B3=4RA B4=1RB B5=0LA. List line 55 = file line 58.
Status **undecided**, evidence **verified-law**. Session 2026-11-17. Checker `proof/check.py` (13 checks), argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 2.79e10 (fastsim triage), 2.39e11 (cascade `cas --k 6`, exact, 200 s). Width 64 at 2.8e10: log-width counter, records L/R 31/32.
* Left records (every one a head arrival in A on a fresh blank) have the tape `[A:0] 3^(2n-1)` followed by a `2` iff n is even: t = 3, 12, 37, 92, 213, 460, 965, 1980, ... ; decode stage: run 3^(4j+3), tail 1 symbol (2), time ratio -> 4 per 2 records.
* Round X(m,e) -> X(m+2,e'): steps 2^((m+7)/2) - 9 (+2 for tail 2): the per-round time doubles; t_{n+1} = t_n + 2^(n+3) - 9 + 2[n even] (n >= 2).
* Rule R holds for odd m for BOTH tails. Even m: output ends in a 5 or leaves the family; exactly (m=0 mod 4, tail 2) and (m=2 mod 4, tail empty) [and (1, empty)] HALT in the next round.
* Inner pass V(k,e): config `c [B]4 4 3^k e` (right of e blank), first exit to the left of that cell: state A, steps A*2^(k//2)+B, left suffix 3^(k+dx) + short tail; a finite table for k mod 4 x e in 0..5. Tail 5 with odd k HALTS (A reads the 5 after the sweep over 4 2 4 2 ...): that is the only way to halt.
* Macro-jump reduction (macro_run with V for j<k): total steps and tape equal the table for k=8..40, but the explicit skeleton GROWS linearly (35, 34, 38, ...): V(k) = glue + sum over V(j), j = k-2, k-4, ... (one sub-call per level), NOT a doubling. Missing: a staircase lemma over the levels.

## Result (verified-law)
R exact on 26 configurations (m = 3..27 odd, both tails); V table exact for k = 4..31 and 6 tails; closed-form records equal naive (14 records) and fastsim (28 records, snapshots n=20, 28).

## Not established
V and R for all k, m. Conditional theorem: R for all odd m >= 3 => never halts (m stays odd, tail in {'',2}). FAR/WFAR not run.

## Next
Staircase lemma for V (sum over levels), then R by induction; Rocq.

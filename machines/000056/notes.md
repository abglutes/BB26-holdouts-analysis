# Holdout #56 — `1RB3RB4LB2RA---5LA_2LA2RA3RB5RB3LB3LB`  **HALTS**

Halt cell **A4** (A reads 4). Table: A0=1RB A1=3RB A2=4LB A3=2RA A4=--- A5=5LA; B0=2LA B1=2RA B2=3RB B3=5RB B4=3LB B5=3LB. List line 56 = file line 59.
Status **proven-halting**, evidence **proven**. Session 2026-11-17. Checker `proof/check.py` (12 checks), argument `proof/proof.md`.

## What happened
* Triage: fastsim == naive at 2e7; no halt to 1e11 (width 13915, exponent 0.336, records L/R 4748/9166, no quasi-polynomial law, decode: no common reading).
* `accel.py probe`: msim won (3.3e12 steps in 8 s). A 150 s msim run reported **halt at 59,637,215,168,695 steps**, state A reading 4, final tape `2 4 5^117146 2` (width 117,149).
* Confirmation: (1) fastsim from the blank tape in 3 segments (2e13, 2e13, 1.96e13 steps; each restarted from its own `--dense` dump through `--tape/--head/--state`, the restart mechanism round-trip tested at 1e9) -> status=halt at exactly 59,637,215,168,695, A reads 4, same tape; (2) msim with (k,off) = (4,2),(3,1),(5,2),(2,1),(6,3): same step and tape; (3) independent naive C simulator: blank -> 5e9 equals fastsim (state, head, extents, tape hash); from the 6-run snapshot at step 59,636,715,168,695 (embedded in `proof/check.py`) it halts in exactly 5e8 more steps with the same tape.
* The tape 5e8 steps before the halt is only 6 runs: `2^1081 3 5^17522 3^96377 5^2163 2` (head B). The halt event: A reads 4 at the left end of `2 4 5^N 2`; 4 is written only by A2=4LB.

## Not established
A single one-cell-per-step run of 6e13 steps (~15 h) was not made; the chain above replaces it. No law for the records (not needed). Why the halt context first occurs at 6e13 was not analysed.

## Lesson
The triage horizon 1e11 was 600x too short; the accelerator probe (msim) reaches 3e12 steps in 8 s on cube-root bouncers: always run `accel.py probe` + a 150 s run on every new bouncer before analysing structure.

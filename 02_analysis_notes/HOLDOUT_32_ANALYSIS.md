# Holdout #32: `1RB2LA1LA4LB2RB---_2LA5LA3RB5RB3RA4LA`

Status: **undecided**. Evidence: **verified-law** (exact observations by fastsim plus an exact macro law; no proof). Difficulty 3.5/10 (A1 H3 L1 R1 C0). Halt cell **A5** (list line 32; halts iff A reads a 5).

## Pipeline summary
1. **Triage.** fastsim (project engine) equals `--naive` at 2e8 steps (identical state, head, extent, record counts). No halt to 2.2e10 steps (60 s); A5 never read (usage list has no A5). Width 44 cells at 2.2e10, width exponent 0.05: logarithmic width. Usage is almost exactly 1:1:3:1:1:1:3:1:1:1 over A1,A2,A3,A4,B2,B3,B4,B5 (A3, B4 three times the rest).
2. **FAR / frontier maps.** Not run: the `bb` toolchain is not in the project.
3. **Records.** Right records r=1..17 at 1, 6, 37, 114, 423, 2374, 8211, 34440, 191911, 664308, 2790057, 15544648, 53808405, 225995274, 1259116585, 4358480502, 18305618091; ratios cycle ~4.2, ~5.6, ~3.46 with product 81 = 3^4 per 3 records. Left records -1..-26 occur a few dozen steps before the matching right record (the head sweeps the whole tape in ~40 steps).
4. **Right-record tape family.** At every right record the head is on the right edge in state B on a fresh blank and the tape is `133 (23)^m` followed by `0`, `3320` or `33230` (r mod 3 = 2, 0, 1), m = 4j, 4j, 4j+1.
5. **Macro law (exact, m = 0..13, first arrival, from synthetic tapes with generic m).** With A(m)=`133(23)^m 0`, B(m)=`133(23)^m 3320`, C(m)=`133(23)^m 33230`: A(m) -> B(m) in 24*3^m+7; B(m) -> C(m+1) in 72*3^m+5; C(m+1) -> A(m+4) in 324*3^m-15; composite A(m) -> A(m+4) in 420*3^m-3. Start -> A(0) in 6 steps. Hence A(4j) at t=(21*81^j-12j+3)/4 and t_{r+3}=81 t_r+240j+177, matching all 17 right records.
6. **Prefix variants / negative tests.** `153(23)^m 0` -> `133(23)^(m+1) 0` in 6*3^m+3, `123(23)^m 0` -> same in 18*3^m-1 (m<=3); prefixes `135`, `155` halt at A5 after 1, 11, 45, 151 steps (m=0..3): the rules are not robust, an invariant on the prefix digits is needed.
7. **Halting reduction.** A5 is read only by A, and 5 is written only by B1 (5LA) and B3 (5RB). Not excluded in general; excluded only along the tested orbit.

## Not achieved
The inner mechanism of the 3^m factor (middle of the tape fills with 4s, prefix `1ab` cycles, period 160 steps at m=3) is not turned into sweep lemmas, so R1-R3 are verified, not proved. No proof that A5 is never read. Conditional result: if R1-R3 hold for all m, the machine never halts (see `03_proofs/holdout32_PROOF.md`).

## Next steps
Sweep lemmas / induction on m for the (23)^m region; a prefix-digit invariant; test A(24) at t~1.48e12 with a faster engine.

Checker: `03_proofs/holdout32_proof_check.py` (73 checks at --mmax 13, 0 failures; `--big` adds r=14..17 to 1.83e10).

## Zoology update (v3.3, 2026-10-25)
- **#32**: fine family **C3** (Counter, nested or multi-mode); coarse label Counter. Measured at 3e9 steps: width exp 0.053 (L frozen/log, R frozen/log); records L exp / R exp; 11 transitions used, top-2 share 0.50; halt cell read: no (budget 3e+09 steps). Records: left: too few records; right: too few records.
  - Log width, 24 left / 15 right records at 3e9 steps (test n/a). Family C3; negative tests for neighbouring prefixes (135, 155 halt) belong to the same razor-edge pattern as #30.
  - Proof direction (family): Two-level induction: inner counter lemma, outer wall/overflow lemma, parity or tag invariant closing the domain.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

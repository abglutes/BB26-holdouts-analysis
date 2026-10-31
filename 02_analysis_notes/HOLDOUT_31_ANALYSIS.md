# Holdout #31: `1RB3RA3LA4LA5LA1RA_2LB1LA---3LA5RB0LA`

Status: **undecided**. Evidence: **verified-law** (exact observations by fastsim; no proof). Difficulty 6.8/10 (A2 H3 L3 R3 C2). Halt cell **B2** (list line 31).

## Pipeline summary
1. **Triage.** fastsim (project engine) equals `--naive` at 2e6, 2e7, 2e8 steps. No halt to 9.68e10 steps; B2 never read. Width exponent ~0.49 (sqrt type): the right frontier moves ~sqrt(t), the left side grows like log t.
2. **Left records** (position -n), n=1..39: 3, 10, 39, 70, 103, 200, 317, 432, 573, 876, 1341, 1988, 2953, 4170, 5939, 8814, 13625, 22086, 35773, 63022, 116959, 217372, 423139, 841934, 1708819, 3563692, 7496627, 15830448, 33551313, 71545044, 152714809, 326275178, 697956415, 1495560306, 3208358575, 6883493088, 14772718357, 31715195434, 68104544125. Ratios t_{n+1}/t_n -> rho^2 = 2.148, where rho = 1.46557 solves x^3 = x^2 + 1 (Narayana's cows). Exact rational fits of linear recurrences (order <= 13, with constant, n, n^2, parity terms) all fail: negative result.
3. **Left-record tape.** `0 (455)^k <irregular skeleton> 5^g (54)^h [3]` with (n-2)//3 <= k <= n//3, head at -n, no 2 on the tape (checked n=8..33). The skeleton is a word over {4,5} whose run lengths (4-runs, 5-runs, alternating-region length: 216, 312, 463, 673, 979, 1431, 2098, 3068, 4489, 6571, 9631, 14117, 20674, 30297, 44402, 65079 ...) form one sequence s(n), shifted by one index per record, with s(n+1) - s(n) - s(n-2) in [-16, 3] (Narayana-like but with an irregular O(10) correction, so no exact recurrence).
4. **Right records.** Cell m is first reached with the head on a fresh blank (state A, then B at the next cell); records come in pairs (m at E, m+1 at E+1). Right-record times are irregular (1, 24, 25, 90, 145, 146, 225, 280, 281, ...). The tape never contains a 2 at the records.
5. **Rotor-router picture.** A on cells 1,3,4,5 cycles the symbol 1->3->4->5->1 and exits R,L,L,R, so the bulk behaves like a 1D rotor walk (phase = visits mod 4). B is the boundary/carry state: B0 -> 2 L B (fresh cell), B4 -> 5 R B, B5 -> 0 L A (erase), B1/B3 -> A moving left. Visit counts (odometer) form a tent with slope 4 on the right and ~11/3 on the left; `5 4 -> 3 1` turns (45)^j into (31)^j. This is a description, not a proved invariant.
6. **Halting reduction.** 2 is written only by B0 and B2 is the only halt. B reads a 2 only if B is entered moving right (transitions A0 or B4) onto a 2, i.e. A on a 0 left of a 2, or B on a 4 left of a 2. The run never does this. Not excluded in general.

## Not achieved
No closed tape family and no return rule (the skeleton changes irregularly each cycle), no macro-rule table (exponentially many sweeps per cycle), no proof. FAR ladder not run. The 43-record background run (`-n 2e12`) did not finish in the sandbox.

## Next steps
Prove the rotor-router/odometer description; find a renormalisation T_n -> T_{n+1} explaining the O(10) correction; prove B never reads 2.

Checker: `03_proofs/holdout31_proof_check.py`.

## Zoology update (v3.3, 2026-10-25)
- **#31**: fine family **BC** (Bounce-counter (one sqrt-moving side, one counter/log side)); coarse label Counter. Measured at 3e9 steps: width exp 0.497 (L frozen/log, R sqrt); records L exp / R poly; 11 transitions used, top-2 share 0.50; halt cell read: no (budget 3e+09 steps). Records: left: too few records; right: no quasi-polynomial (d<=4,p<=24).
  - Sqrt right side, log left side (34 left records); no quasi-polynomial law on the right. Family BC; the odometer (visit-count) description is the target, not the record times.
  - Proof direction (family): Joint invariant: prove the counter side first-arrival law, then the bouncer sweep lemmas inside one level; look for a tower/level structure before trusting the sqrt exponent.
See `ZOOLOGY_FINDINGS.md` and `PROOF_DIRECTIONS.md`.

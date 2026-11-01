# Holdout #34 — `1RB3RA4LB5LA1RB3RB_2LA---5RB3LB1LA4RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
From t=47 the head is in A on a blank before 5^5 3 4 = P(5) and the orbit runs P(5)->P(9)->P(13)... Exact pass law (m=1..25 checked on synthetic tapes, naive m<=15): odd m: P(m)->P(m+4) in 28*2^m-17 steps; even m: P(m)->P(m+1) in 3.5*2^m-3 (never on the orbit). Arrival times t_n=(896*16^n-191)/15-17n (t_0=47, t_1=926, t_7=16,034,544,440), t_{n+1}=16t_n+255n+174. Inside a pass the left word over {1,3,4} runs through a binary-counter-like cycle; T(m+1)=2T(m)+17. fastsim --at --dense gives the exact tape P(5+4n) at t_n for n=1,3,5,6,7. B1 never read to 4.3e10 steps; usage A0=15 A2=15 B0=16 B2=1 in 2e8 steps. Not proved: the pass lemma for all m (internal counter) hence closure and the no-B1 invariant.

### Proven claims

### Computed claims
- fastsim equals naive at 2e8 steps; no halt to 4.3e10 steps (60 s); B1 never read; width exponent 0.05.
- Pass law P(m)->P(m+4) in 28*2^m-17 steps (odd m) verified naive m<=15 and fastsim synthetic m<=25; even m: P(m)->P(m+1) in 3.5*2^m-3.
- Orbit enters P(5) at t=47; arrival times t_n=(896*16^n-191)/15-17n, t_{n+1}=16t_n+255n+174; exact tape P(5+4n) in state A at t_n for n=1,3,5,6,7 (t to 1.6e10) via fastsim --at --dense.
- check.py (full, 5 s): 0 failures.
- Usage 2e8 steps: A1=28,571,438 A3=57,142,832 A4=14,285,723 A5=28,571,406 B3=28,571,412 B4=14,285,715 B5=28,571,427; A0=15 A2=15 B0=16 B2=1 B1=0.

### Open claims
- Pass lemma not proved for all m: internal counter not abstracted, so no proof that the orbit stays in the family or that B never reads 1.
- Not formalised; FAR ladder and frontier tools not run.

### Next steps
- Derive the sub-pass family inside a pass (left word over {1,3,4}, right shapes 4555534/1551334/45551334/15555534) and prove P(m)->P(m+4) by induction using T(m+1)=2T(m)+17.
- Prove B never reads 1 inside a pass (B entered via A0/A2/A4/A5 only onto non-1 cells).
- Rocq formalisation; FAR ladder and bb frontier not run.

### Horizon log
- 2026-10-28 · 130000000000.0 steps · t_8 = 256,552,712,999 confirmed exactly: left record 11 occurs at that step and the tape is P(37) = `[A:0] 5^37 3 4` (law (896*16^n-191)/15-17n predicted it before simulation). Run to 1.3e11 separately, B1 unread; halt symbol 1 long-lived.
<!-- /BB:OBSERVATIONS -->

Halt cell: **B1** (state B reading 1). Table: A0=1RB A1=3RA A2=4LB A3=5LA A4=1RB A5=3RB; B0=2LA B1=--- B2=5RB B3=3LB B4=1LA B5=4RA.
Status: **UNDECIDED**. Evidence: **verified-law** (exact pass law + exact orbit tapes to 1.6e10 steps; not a full inductive proof).
Pipeline v3.2, fastsim (not rebuilt). Checker: `machines/000034/proof/check.py` (0 failures). Proof note: `machines/000034/proof/proof.md`.

## Stage 1 – validate and triage
* fastsim equals `--naive` at 2e8 steps (steps, tape, usage identical). No halt to 4.3e10 steps (60 s wall limit); B1 never read.
* Width ~ log t (exponent 0.05–0.06; width 35 at 3e9). Left edge -9, right 25 at 3e9 steps. Zoo features (zoo_features.py, 3e9): frozen/log on both sides.
* Usage at 2e8: A1=28,571,438 A3=57,142,832 A4=14,285,723 A5=28,571,406 B3=28,571,412 B4=14,285,715 B5=28,571,427; rare: A0=15 A2=15 B0=16 B2=1; B1=0. So A3=2*A4, A1=A5=B3=B5=2*B4: the machine spends almost all steps in a hierarchical sweep and only a handful of steps in the 'event' transitions A0, A2, B0, B2.

## Stage 3/6 – the exact law
Let P(m) = state A on a blank, followed by `5^m 3 4` (tape `0 5^m 3 4`, head on the 0).
* **Pass law (odd m):** P(m) -> P(m+4) at the first arrival left of the blank, in **28·2^m − 17** steps (m=1..25 checked).
* **Even m:** P(m) -> P(m+1) in 3.5·2^m − 3 steps (m=1..25 checked; never occurs on the orbit).
* **Orbit:** from blank, the head is in state A on the blank before `5^5 3 4` at t=47 (= P(5)); then P(5)->P(9)->P(13)->... (m = 1 mod 4 forever, so m is always odd).
* **Arrival times:** the n-th arrival t_n (at P(5+4n)) satisfies t_{n+1} = 16 t_n + 255 n + 174 with closed form **t_n = (896·16^n − 191)/15 − 17 n** (t_0=47, t_1=926, t_3=244,604, t_7=16,034,544,440). This is the sum of the pass times 28·2^(5+4i)−17. fastsim --at --dense gives state A, head on the new blank and exact tape 5^(5+4n) 3 4 at n=1,3,5,6,7 (t up to 1.6e10).
* Width: P(m) has m+3 non-blank cells and costs ~2^m, so width ~ log2 t exactly as measured; the 'left record' is one cell per pass, i.e. -(n+3) ish at t_n.
* Inside a pass (turning-point trace, m=5,7): the head sweeps between the left edge and the 3 4 at the right; the leftmost cells carry a word over {1,3,4} (e.g. m=7, cells 0..5: 14343, 143431, 143143, 143111, 143133, 143331, 114343, ... 333333) that cycles like a binary counter (digits 1 / 3, with 4 as the marker), and the right region cycles through the shapes 4555534 / 1551334 / 45551334 / 15555534. The pass for m+1 costs 2T(m)+17 (T(m)=28·2^m−17 -> T(m+1)=2T(m)+17), the signature of a doubling. First-arrival times at cell k are linear (k for k<=m+3, then +3, ... ) and the first arrival at -1 is T(m) (checked m=1..13).

## What is and is not established
* Established by computation: all of the above; exact; naive for m<=15, fastsim on synthetic tapes m<=25 and on the real orbit to 1.6e10.
* **Not proved:** the pass lemma for all odd m (the internal counter), hence closure of the orbit in the family and B1 never read for all time.
* Halting reduction (from the table): B1 is read only if B is entered with a 1 under the head. B is entered by A0 (1R), A2 (4L), A4 (1R), A5 (3R) and stays in B via B2 (5R), B3 (3L) (B4=1LA, B5=4RA, B0=2LA return to A). Observed: in the passes checked B never reads 1.

## Next steps
1. Define the abstract counter configurations inside a pass (left word over {1,3,4}, right-region shape, the 5-run of length j) and prove the pass lemma by induction on m via the doubling T(m+1)=2T(m)+17 (a sub-pass lemma Q(j) with Q(j+1) = two copies of Q(j) + 17 steps).
2. Show no sub-pass reads B1 (needs the invariant on the left word).
3. Rocq / independent review; FAR ladder not run.

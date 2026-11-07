# Proof: #43 `1RB5RB4LA4LB3RB0RB_2LB2LA3RA1LA3LB---` never halts

Halt cell B5. Table: A0=1RB A1=5RB A2=4LA A3=4LB A4=3RB A5=0RB; B0=2LB B1=2LA B2=3RA B3=1LA B4=3LB B5=---.
Checker: `proof/check.py` (4,212 checks, 0 failures, 45 left records vs fastsim up to t=2.3e10).
Status: proof-draft (paper induction + mechanical re-check of every lemma against the naive stepper; no Rocq/Lean).

## 1. Shape of the tape: a binary counter with a 6-phase clock
Configuration `K(phi, N, a, E)`: head in **A** on cell 0; tape (cells 0,1,2,...)

    c0 c1 | 4 b1 | 4 b2 | ... | 4 ba | E        blank beyond

* `(c0,c1) = Q[phi]`, `Q = (0,2) (1,1) (5,2) (0,1) (1,2) (5,1)`, phi mod 6 (the *clock*);
* b_k in {1,2} are the bits of N, b1 least significant, symbol 2 = bit 1, symbol 1 = bit 0, `0 <= N < 2^a`;
* the end word E is one of `2, 3, 4, 44` (cells 2a+2 (and 2a+3)).
The head is in A on cell 0 at every return. B reads only odd cells (c1, bits) on the way right, and A reads the even cells (c0, the 4s, E).

## 2. Lemmas (each is a one-line transition table run, induction on the carry length)
**R1 idle (phi odd).** A reads c0 in {1,0,5} (phi=1,3,5 gives c0=1,0,5): `A1=5RB, A0=1RB, A5=0RB`; B reads c1=1: `B1=2LA`; A is back on cell 0 with c1=2 and the new c0. Result `Q[phi] -> Q[phi+1]` (1,1)->(5,2), (0,1)->(1,2), (5,1)->(0,2), **2 steps**, bits and E untouched.

**R2 increment with carry j (phi even, N has j trailing 1-bits, j < a).** Tape `c0 2 (4 2)^j 4 1 w E` (c1=2).
* *Right sweep.* A on cell 0 writes the new c0' (A0->1, A5->0, A1->5) and moves R (state B). Now B reads 2 (`B2=3RA`), A reads 4 (`A4=3RB`), B reads 2 ... : by induction over the pairs `2 4`, B and A alternate, every 2 and 4 becomes 3, until B reads the first bit 1 on cell 2j+3: `B1=2LA` (this is the increment: 1 -> 2) and the head turns, in A, onto the 3 on cell 2j+2.
* *Left sweep.* A on a 3: `A3=4LB`; B on a 3: `B3=1LA`; alternating, again by induction, they rewrite the 3s as `4` (even cells) and `1` (odd cells), i.e. `(4 1)^j` and c1:=1; the last move is `B3=1LA` on cell 1 (c1 := 1) onto cell 0, in A, on c0'.
Net: `c0 2 (4 2)^j 4 1 w E  ->  c0' 1 (4 1)^j 4 2 w E`, i.e. phi -> phi+1 (the new pair is Q[phi+1] since c0'(0,5,1) = 1,0,5 and c1=1), N -> N+1, in **4j+6 steps** (2j+3 steps to the right, 2j+3 back).

**R3 overflow (phi even, all bits 2, j = a).** The right sweep has made every cell 1..2a+1 a 3, and now **A reads E on cell 2a+2**:
* `E=3`: `A3=4LB` writes 4 (E becomes 4), the left sweep is the normal one (B on 3, A on 3, ...). Result `K(phi+1, 0, a, 4)`, **4a+4 steps**. (Works for every even phi.)
* `E=4`: `A4=3RB` writes 3, B on the blank: `B0=2LB`, B on 3: `B3=1LA`, then the left sweep with the parity shifted by one (A now on the odd cells writes 4, B on the even cells writes 1). It ends with the head moving left of cell 0: B on cell 0 reads c0' (= 1, 0, 5 for phi = 0, 2, 4):
  `B1=2LA` (phi=0): arrival in **A** on a new blank cell, tape `0 2 (4 1)^(a+1) 2`, **4a+7 steps**;
  `B0=2LB` (phi=2): the same tape but arrival in **B** (off-orbit);
  `B5` (phi=4): **HALT**.
* `E=2`: `A2=4LA`, then A on the 3 of bit a (`A3=4LB`) and the shifted left sweep: arrival `0 2 (4 1)^a 4 4` (A/B/HALT for phi 0/2/4), **4a+5 steps**.
* `E=44`: `A4=3RB` on the first 4, `B4=3LB` on the second, then `B3=1LA` and the shifted left sweep: arrival `0 2 (4 1)^(a+1) 3` (A/B/HALT for phi 0/2/4), **4a+7 steps**.
The only HALT in the whole table is **B5, which is read exactly in the overflow R3 at phi=4 with E in {2,4,44}**: 5 is written only by `A1=5RB` on cell 0 (c0 = 5 for phi=2,5 and during the sweep of phi=4), and B reads cell 0 only at the end of a shifted left sweep.

The checker verifies R1-R3 against the naive stepper for every (phi, N, E) with a <= 6 (3,800 instances), carry paths of every length up to a=15, and audits that B reads 5 exactly in the HALT instances.

## 3. A whole counter run
The clock alternates increment, idle, increment, ... starting at phi=0 (phi = 0,2,4 are the increments, indices 0,1,2). A run from N=0 performs increments number 1..2^a, the last one being the overflow; `2^(a-1-j)` of them have carry j. Steps up to the first arrival:

    sum_j 2^(a-1-j)(4j+6) + 2(2^a - 1) + (overflow)  =  12*2^a - 12 + (overflow cost)

* E=2: `12*2^a - 7`; E=44: `12*2^a - 5`.
* E=3 (first overflow continues with E=4, clock advances, one idle move, then a second full run with E=4 ending in the arrival): `24*2^a - 11`.
The k-th increment is performed at phase index (k-1) mod 3, so the overflow increment of a run is at index `(2^a - 1) mod 3` of the run's start phase.

## 4. The invariant (this is the whole obstruction)
The arrival is always `A` on a blank cell with the new family word `0 2 (41)^a' E'`, i.e. `K` with phi=0 at the next level. Hence every run starts at phase 0 and:
* **a even**: `2^a = 1 (mod 3)`, so the overflow increment is at index 0: arrival in A. (E=2 -> F(a,44), E=44 -> F(a+1,3).)
* **a odd, E=3**: first overflow at index `2^a-1 = 1 (mod 3)` (E=3 continues at any phase); the second run starts at index 2 (clock: overflow inc, idle) and its overflow is at index `(2+2^a-1) mod 3 = 0`: arrival in A with E=4: F(a+1,2).
So the family `F(a,E) = [A:0] 2 (4 1)^a E` (head in A on the blank cell left of the first 2) has the invariant **I: (a even, E in {2,44}) or (a odd, E=3)** and the three rules

    F(2m,2)   -> F(2m,44)    in 12*4^m - 7 steps
    F(2m,44)  -> F(2m+1,3)   in 12*4^m - 5 steps
    F(2m+1,3) -> F(2m+2,2)   in 48*4^m - 11 steps

are exactly R1-R3 composed; I is preserved. Off-invariant members (a odd with E in {2,44}: overflow at index 1 -> arrival in B; a even with E=3: second overflow at index 1 -> arrival in B; the phase-4 overflow -> HALT on B5) exist, are verified by the checker, and are never reached.

## 5. Theorem
From the blank tape the machine reaches `F(0,2)` (`0 2 2`, A at -1) at step 3 (checked). Applying the three rules forever, it never reads B5: the halt cell is read only by an overflow at phase 4, which the invariant excludes. The head never leaves `[cell 0 .. right end]` between arrivals, so the left records are exactly the arrivals:

    t(-(3m+1)) = 24*4^m - 23m - 21,   t(-(3m+2)) = t(-(3m+1)) + 12*4^m - 7,   t(-(3m+3)) = t(-(3m+2)) + 12*4^m - 5,
    (and t(-(3m+4)) - t(-(3m+3)) = 48*4^m - 11)

The tape width at record k is about (7/3)k = Theta(log t): a log-width counter (4x time per 3 left records, right edge moves once per 3 records).

## What is machine-checked / not
Checked: engine == naive (R1-R3, all phases and end words, a <= 6 exhaustive, a up to 15 sparse + random), halt audit, closed forms to m=200, naive F-rules to a=14, phase invariant to a=400, 45 left records vs fastsim. Not done: Rocq/Lean formalisation, independent review. The two sweeps are inductions on the number of bit pairs whose step is the explicit table run above.

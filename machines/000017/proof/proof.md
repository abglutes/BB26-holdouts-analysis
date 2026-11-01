# Holdout #17 never halts — paper proof

Machine `1RB3RA4LA0RB5RB4LB_2LA1RB4LA---5RB2LA`, halt cell **B3** (state B reading 3).
Transitions: A0=1RB A1=3RA A2=4LA A3=0RB A4=5RB A5=4LB ; B0=2LA B1=1RB B2=4LA B3=HALT B4=5RB B5=2LA.
Tape cells left of the word and right of it are 0. Notation: cell 0 is the tag cell.

## 1. Words
* bit b: `4` = 1, `2` = 0. For m≥1, n∈[0,2^m): bits b1..bm are n written least-significant first.
* **Mode-1 word** W1(p,m,n) = p b1 4 b2 4 … 4 bm, tag p ∈ {1,3,0}. (length 2m, cells 0..2m−1)
* **Mode-2 word** W2(m,n) = 1 4 b1 4 b2 … 4 bm. (length 2m+1)
* A **visit** is: head on cell 0, state A, tape W1(p,m,n), all other cells 0.
* nxt(1)=3, nxt(3)=0, nxt(0)=1; idx(1)=0, idx(3)=1, idx(0)=2.
* c(n) = number of trailing 1-bits of n.

## 2. Two pass lemmas (induction on j / i, one period each)
**P1 (rightward pass).** In state B on `4^j 2` (head on the first 4), after j+1 steps the cells are `5^j 4`, the head is on the last 5, state A. *Proof:* B4=5RB j times, then B2=4LA. ∎

**P2 (return).** In state A on the last cell of a block `5^k` (cell 0 immediately left of it holds the tag, anything not 5):
* k=2i: after 2i steps the block is `(2 4)^i` and the head is on the tag cell, state A.
* k=2i+1: after 2i+1 steps the block is `(4 2)^i 4`, head on the tag cell, state B.

*Proof.* Induction on i. A5=4LB writes 4, moves left in B; B5=2LA writes 2, moves left in A. So two steps turn the last two 5s into `2 4` and leave A on the next 5 (or on the tag cell when none remain). For odd k a final single A5=4LB writes 4 and leaves B on the tag cell. ∎

## 3. Mode-1 increment — R1
Let n<2^m−1, c=c(n) (so a 0-bit b_{c+1} exists inside the word). Cells 1..2c are `4` (b1 s1 … bc sc), cell 2c+1 is `2`.
* p=1: A1=3RA, then c=0: A2=4LA (cell 1 becomes 4) → head on tag 3, state A: **2 steps**. c≥1: A4=5RB on b1, B4×(2c−1) on cells 2..2c, then B2=4LA on b_{c+1} (writes 4); now P2 even (k=2c) returns.
* p=3: A3=0RB, then B4×2c, B2 (writes 4), P2 even. p=0: A0=1RB, same.

Step count: c=0: 2 steps. c≥1, p=1: 1 (A1) + 1 (A4) + (2c−1) (B4) + 1 (B2) + 2c (return) = 4c+2; p=3 or 0: 1 + 2c (B4) + 1 (B2) + 2c (return) = 4c+2. Result: **4c+2 steps**, bits b1..bc cleared to 2, b_{c+1} set to 4, separators 4, tag nxt(p), head on tag in state A: W1(nxt p, m, n+1). B3 is never read (only A1,A2,A3,A0,A4,B4,B2,A5,B5 occur).

## 4. Overflow with p=3 — R2
n=2^m−1, W1(3,m,n)=3 4^{2m−1}. A3=0RB; B4×(2m−1); B0=2LA at the blank cell 2m; P2 odd on cells 1..2m−1 (k=2m−1) returns to the tag cell (now 0) in state B; B0=2LA writes 2 on the tag cell, moves to the blank cell −1 in A; A0=1RB writes 1; B2=4LA on the old tag cell (writes 4) moves back to cell −1 in A. Result: visit W1(1,m+1,1) (the new bits (4,2,…,2), tag cell at −1). **4m+3 steps**; B3 not read.

## 5. Overflow with p=0 — R3 (a second counter)
**R3a.** W1(0,m,2^m−1)=0 4^{2m−1}: A0=1RB, B4×(2m−1), B0=2LA at blank cell 2m, P2 odd (k=2m−1) → head on tag cell (=1) in state **B**, cells 1..2m = `(4 2)^m`: this is W2(m,0).

**R3b (mode-2 increment).** From B on the tag cell of W2(m,n), n<2^m−1, c=c(n): B1=1RB, B4×(2c+1) (cells 1..2c+1 are s b1 s … bc s, all 4), B2=4LA on b_{c+1}=2 (writes 4), P2 odd (k=2c+1) → head on tag, state B, W2(m,n+1). **4c+4 steps.**

**R3c.** From W2(m,2^m−1)=1 4^{2m}: B1, B4×2m, B0=2LA at blank cell 2m+1, P2 even (k=2m) → head on tag cell in state A, tape `1 (2 4)^m 2` = W1(1,m+1,0). **4m+2 steps.**
B3 is never read in R3a–c (only B1,B4,B2,B0,A0,A5,B5).
Hence W1(0,m,2^m−1) ⇒ W1(1,m+1,0) (the measured total is 2^{m+3}+4m−6 steps; not needed for the proof).

## 6. The halting situation
For p=1 and n=2^m−1: A1=3RA writes 3 on the tag cell, A4=5RB, B4 over the rest, B0=2LA at the blank, then the return P2 leaves the head in state B on the tag cell, which holds **3**: B3 = HALT (the script confirms this for m=1..11). This is the only way the machine can halt; it requires an overflow visit with tag 1.

## 7. Invariant that excludes it
Start: step 2 is the visit (p,m,n)=(1,1,0) (A0=1RB, B0=2LA).
**Claim.** Every visit satisfies idx(p) ≡ n − [m even] (mod 3).
* Start: idx(1)=0, n=0, m odd ✓.
* R1: p→nxt(p) adds 1 to idx, n→n+1 ✓.
* R2: (3,m,2^m−1) with m odd → (1,m+1,1), m+1 even: need idx(1)=0 ≡ 1−1 ✓. R2 applies only if p=3, and idx(3)=1 ≡ 2^m−1 (m odd: 2^m≡2, so 2^m−1≡1) ✓.
* R3: (0,m,2^m−1), m even → (1,m+1,0), m+1 odd: idx(1)=0 ≡ 0 ✓; and idx(0)=2 ≡ (2^m−1)−1 = 2^m−2 ≡ 2 (m even: 2^m≡1) ✓.
At an overflow (n=2^m−1) the claim forces idx(p) ≡ 2^m−1−[m even]: for m odd this is 1, so p=3; for m even this is 2, so p=0. **Never p=1.** So case §6 never occurs.

## 8. Conclusion
By induction every visit is followed by another visit, by one of R1, R2, R3, none of which reads B3. The run is infinite. ∎

*Machine checks (not part of the proof, support it):* `verify_counter.py` checks P1, P2 (j,i<300), R1, R2, R3a–c for every n and every tag for m≤11, shows p=1 overflow halts, and replays 3.1 million predicted visits against the real run for 3·10^7 steps (blocks up to m=21). Not formalised in Rocq; not independently reviewed.

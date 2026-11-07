# Proof: #42 `1RB4RB2LA1LA5RB3RB_2LB3RA3LA2LA------` never halts

Halt cells B4, B5. Table: A0=1RB A1=4RB A2=2LA A3=1LA A4=5RB A5=3RB; B0=2LB B1=3RA B2=3LA B3=2LA B4=--- B5=---.
Checker: `proof/check.py` (961 checks, 0 failures, includes 37 left records vs fastsim up to t=1.4e10).

## Notation
A *block* is `1^m e` with end symbol e in {2 (U), 3 (V)}, on cells 1..m+1; cell 0 is the *digit cell*.
`BX(m,e)`: head in B on cell 1, runs until it first moves onto cell 0 (then in state A); `AX(k,e)` likewise with the head entering in A.
b(m)/a(m) = number of steps (the last step is the move onto cell 0). The head never visits cells right of the block (the end cell is only left via `B2/B3 -> L` or `A2/A3 -> L`).

## Lemmas (all by induction on the block length)
Base (m=0, block = end cell only): B on 2 writes 3, B on 3 writes 2, A on 2 writes 2: one step each, head moves left in A.
* **B-entry, m>=1.** B reads 1: writes 3, R, state A, on the rest `1^(m-1) e`; after `AX(m-1,e)` returns, A reads the 3 on cell 1: writes 1, L. So `b(m) = 2 + a(m-1)` and the end symbol is that of `AX(m-1,e)`.
* **A-entry, k>=1.** The first block cell is a 3-state digit: A reads 1 -> 4,R,B; B-pass over the rest `1^(k-1) e`; A reads 4 -> 5,R,B; B-pass; A reads 5 -> 3,R,B; B-pass; A reads 3 -> 1,L. So `a(k) = 4 + 3 b(k-1)` with three consecutive B-passes over `1^(k-1) e`.
* **End symbol rule.** `BX(m,2) = 2 if m odd, 3 if m even` (m=0: 2->3), `BX(m,3)=2` for m even. So when the rest has odd length a pass leaves it unchanged; when it has even length it toggles U<->V. Hence `AX(k,2)` ends U for k even, V for k odd (3 passes = toggle odd times when k-1 even), and `AX(k,3)` ends U for k odd.
* **Reachable closure** (induction on m, each entry calls only smaller ones): BU(m) all m; BV(m) m even; AU(k) all k; AV(k) k odd. BU(m) calls AU(m-1); BV(m), m even>=2, calls AV(m-1) with m-1 odd; AU(k) calls three B-passes on `1^(k-1)2` (k-1 odd: BU,BU,BU; k-1 even: BU,BV,BU, all with even length for V); AV(k), k odd, calls BV,BU,BV with even length. Closed.
* **Closed form.** `b(m) = 2 + 4 + 3 b(m-2) = 6 + 3 b(m-2)`, b(0)=1, b(1)=3, so `b(2j) = 4*3^j - 3`, `b(2j+1) = 6*3^j - 3`.
* **B never reads 4 or 5.** B only ever reads cell 1 of a block (symbol 1) or the end cell (2 or 3): B is entered right after A moves R off a digit cell, and sub-blocks are restored before A reads their digit cells again. The only cells holding 4/5 are digit cells being cycled, read by A only. The halt cells B4/B5 are therefore unreachable inside the closure.
* **Negative direction** (why the closure is exactly this): `AV(k)` with k even and `BV(m)` with m odd >=3 halt on B4/B5 (naive, checker section 2), i.e. the end-symbol parity invariant is what keeps the machine alive.

## Top level
Let `C(n) = [A:0] 1^n 2` (head in A on a blank cell, block U_n to its right, blank beyond). The digit cell cycles 0 -> 1 -> 4 -> 5 -> 3 -> 1 (A, then four B-passes over `1^n 2`, then A reads 3 and moves left): five steps of its own plus four passes.
Four passes over U_n return U_n (n odd: each pass fixes U; n even: U,V,U,V,U). The result is `[A:0] 1^(n+1) 2 = C(n+1)` (cell 0 is now the 1) after
**S(n) = 4 b(n) + 5 = 16*3^j - 7 (n=2j), 24*3^j - 7 (n=2j+1)** steps.

## Theorem
From the blank tape the machine reaches C(1) at step 5 (checked) and then C(n) -> C(n+1) for every n: it never halts (B4, B5 never read; the head never goes beyond the block on the right). The first arrival at cell -n is at `t(C(n)) = 5 + sum_{k=1}^{n-1} S(k)` (= 5, 22, 63, 128, 265, 474, ...), the tape there is `0 1^n 2`, and the width is `n+2 ~ log_3 t`.
This is a complete argument, not a fit: every lemma is an induction whose step is the explicit table run above, mechanically re-checked against the naive stepper for all (state, end symbol) types up to m=18 and C(n) up to n=17.

## What is machine-checked / not
Checked: engine==naive for all four entry types (m<=18), both-parity residues, negative cases m<=20, closed forms to j=200, C(n)->C(n+1) n<=17, left records -1..-37 vs fastsim (t up to 1.4e10). Not done: Rocq/Lean formalisation, independent review. The paper induction above is short enough to formalise directly.

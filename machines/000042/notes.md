# Holdout #42 — `1RB4RB2LA1LA5RB3RB_2LB3RA3LA2LA------`

Halt cells **B4, B5**. Table: A0=1RB A1=4RB A2=2LA A3=1LA A4=5RB A5=3RB; B0=2LB B1=3RA B2=3LA B3=2LA B4=--- B5=---. List line 42 = file line 45.
Status **PROVEN NON-HALTING (proof-draft)**. Session 2026-11-07. Checker `proof/check.py`, argument `proof/proof.md`.

## Observations
* fastsim == naive at 2e7. No halt to 2.07e10 steps (60 s): width 39, left/right records 37/1, width ~ log t. Left records -k at t = 5, 22, 63, 128, 265, 474, 899, 1540, ... (ratio 3 per two cells; t_{k+2}=3 t_k + 28k' + c, exact).
* Even left records are `[A:0] 1^(2j) 2`; odd ones `[A:0] 1^(2j+1) 2`: decode (single-symbol readings) is constant, the data is the run length. No number to fit; the structure is the recursion on blocks.
* symlife (2e9): symbol 4 written 2.1e8 times, max live 17, max lifetime 1.7e8, none >1e9.

## Result
Left edge family C(n)=[A:0]1^n 2 -> C(n+1) in S(n)=16*3^j-7 (n=2j), 24*3^j-7 (n=2j+1). Digit cell cycles 0,1,4,5,3 (four passes of B over the block). Passes are an exact mutual recursion on blocks 1^m 2 / 1^m 3 (b(m)=6+3b(m-2)). The invariant (end symbol parity) is violated only in cases never reached (AV even, BV odd halt on B4/B5); B never reads 4/5. Orbit: C(1) at t=5. Full proof in proof/proof.md.

## Lessons
* The lemma table had to be probed with a boundary that exits at the digit cell: using `bound=cell 0` let the head run onto the blank and gave garbage (a bound at the digit cell, `bound=1`, is right).
* A recursion engine over (state, end symbol, m) needs `lru_cache`: it is exponential otherwise (3 calls per two levels).

## Not established
Rocq/Lean formalisation, independent review, FAR ladder.

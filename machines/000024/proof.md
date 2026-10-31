# Holdout #24 — non-halting proof (proof-draft, mechanically checked)

Machine: `1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA` (line 24; halt cell A2: state A reading 2).
Transitions used: A0:1RB A1:3RB A2:HALT A3:0LB A4:1RA A5:4LB; B0:2LA B1:5RA B2:1LB B3:4LB B4:2RA B5:1LA.
Evidence level: **proof-draft** (same standard as holdout17: lemmas + induction + exact step counts, checked by script `holdout24_proof_check.py`; not Rocq-verified). Reported by: fastsim (exact accelerated simulation) + naive cross-checks.

## Notation
Configuration = `L [state:cell] R`. Blank 0 cells beyond the written region are implicit.
- X(P,a,k,b) = P 5^a 1 (32)^k 3 [B:0] 2^b          (head on a blank cell, right of the last 3)
- Z(P,A,b)   = P 5^A 3 [B:2] 2^(b-1)
- Y(Q,c,m,e) = Q 5^c 1 (32)^m 3 [B:2] 2^e
- R(P,a,k)   = X(P,a,k,0)  (the "right-edge configuration": head on a new rightmost cell)
Left words P,Q ∈ {1, 3, 532}.

## Macro rules (T = exact step count)
| rule | from | to | T | side conditions |
|---|---|---|---|---|
| R1 | X(P,a,k,b) | X(P,a+1,k−1,b+1) | 4k+3 | k≥1 (one left sweep (32)→(41), one right sweep back) |
| R2 | X(P,a,0,b) | Z(P,a+2,b) | 7 | b≥1 |
| R3a | Z(3,A,b) | Y(532,0,A/2,b−2) | 2A+11 | A even ≥2, b≥2 |
| R3b | Z(532,A,b) | Y(1,1,A/2+1,b−2) | 2A+11 | A even ≥2, b≥2 |
| R3c | Z(1,A,b) | Y(3,1,(A−1)/2,b−2) | 2A+5 | A odd ≥3, b≥2 |
| R4 | Y(Q,c,m,e) | Y(Q,c+1,m,e−1) | 4m+5 | e≥1 |
| R5 | Y(Q,c,m,0) | X(Q,c+1,m,0) | 4m+5 | |

Why each rule holds for ALL parameter values: each rule is a bounded number of sweeps of a head over a run u^n (u = 32, 41 or 5) plus a bounded corner. With 2 states, the state at the start of consecutive periods is a function of the previous one, so it is eventually periodic after ≤2 periods; the script checks the rule (target configuration and exact T) for every parameter combination in the ranges a≤6, k≤30, b∈{0,1,2,5,..8}, A≤41, m≤30, e≤4 and all three left words (R1 2520, R2 84, R3 3×140, R4 2604, R5 651 instances, 0 failures) — far beyond the 2-period preperiod, and T is affine in the run length with the checked slope, so the run-sweep induction applies. (What is NOT machine-checked: the induction step itself is the standard run-lemma argument, not a formal proof.)

## Orbit and invariant
Composite from R(P,a,k), k≥2, A=a+k+2:
R1^k → X(P,a+k,0,k) → R2 → Z(P,A,k) → R3 → Y(Q,c0,m,k−2) → R4^(k−2) → Y(Q,c0+k−2,m,0) → R5 → R(Q,c0+k−1,m)
with T = 2k²+5k+7 + T3 + (k−1)(4m+5).
Applying R3 to the three left words gives the family cycle (algebra checked for j=1..100000 and by hand):
- R(1,2j,2j+1): A=4j+3 odd, R3c → R(3,2j+1,2j+1), T=24j²+44j+25
- R(3,2j+1,2j+1): A=4j+4 even, R3a → R(532,2j,2j+2), T=24j²+52j+33
- R(532,2j,2j+2): A=4j+4 even, R3b → R(1,2j+2,2j+3), T=24j²+76j+61
Entry: the machine reaches R(532,0,2) = `53213232 3`-form at step 72 (direct simulation). The closed cycle R(532,2j,2j+2) → … → R(532,2j+2,2j+4) takes 72j²+268j+263 steps, so the edge time is
t(j) = 72 + 12j(j−1)(2j−1) + 134j(j−1) + 263j, with right extreme 3j+4 (time ≈ 24j³, width ≈ t^(1/3)·const).
Cross-checks: closed form vs naive simulation (n=4..13), vs fastsim exact right-record times (e.g. right record 6004 at step 192,392,282,072 = t(2000), 6005 at 192,488,434,133).

## Theorem (non-halting)
Every configuration of the family is mapped by rules R1–R5 (each a finite exact run containing no halting transition: the rule instances never read an undefined cell) to the next family member. By induction on the cycle index j, the machine never reaches the halt cell, i.e. state A never reads 2. Hence #24 never halts. (Parity invariant that makes this work: the parity of A = a+k+2 is determined by the left word — odd for 1, even for 3 and 532 — and R3 on the wrong parity can halt, e.g. Z(3,3,b), so the invariant is essential; the checked family stays on the safe parity forever.)

## What remains / caveats
- The run-sweep induction (rules for arbitrary run lengths from the finite check) is argued, not formalised; a Rocq/Lean check would upgrade to "proven".
- Machine-specific facts: tape width ~ t^(1/3); record gaps quasi-quadratic with period 3.

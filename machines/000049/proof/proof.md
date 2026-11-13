# Holdout #49 — law and conditional argument (NOT a complete proof)

Machine `1RB3LA0LB4RA1RA0LA_2LA3RB1LB3RB5LA---`, halt cell B5. F(m) = [A:0] 3^m 2.

**Rules (grid, naive stepper):** odd m: F(m) -> F(m+2) in (2^(m+5)-6m-7)/3 steps (m<=15). Even m>=2: the run from F(m) halts in B reading 5 on cell m+1 after (2^(m+5)-3m+1)/3 steps (m<=16).
**Orbit:** F(1) at step 3, so m = 1, 3, 5, ...: left record -n is F(2n-1) at t_n = (4^(n+2)-18n^2+15n-34)/9 (exact integers n<3000; naive n<=11; fastsim n<=16).
**Conditional theorem:** if the odd-m rule holds for every odd m, the machine never halts (the orbit never meets an even m, the only halting inputs found).
**Missing:** the proof of the rule for all m. On 2026-11-10 it was written as a paper proof by increment rules of the counter (valid for all k, prefix never read) with phase (2^(m+1)-2) mod 3; that text was in files never pushed and is not reproduced here.

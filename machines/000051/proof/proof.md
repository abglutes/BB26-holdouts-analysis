# Holdout #51 — law and conditional argument (NOT a complete proof)

Machine `1RB2LA1RA4RA5LA3LB_1LA5RA3RA1RB1RA---`, halt cell B5. G(a,b) = [A:0] 2^a 5 2^b 1.
**Rules (grid, naive stepper):** odd a: G(a,b) -> G(a+2, b+(2^a+1)/3) in ((2^(a+1)+8)/3)b + (4^a+38*2^a+9a+28)/9 steps (a<=11); even a: halts in B on the 5 at cell a+1 after ((2^(a+1)-2)/3)b + (4^a+28*2^a-29)/9 steps (a<=12).
**Orbit:** G(1,2) at step 14; record -n is G(2n-3,b_n); all 13 fastsim left records equal the rule (t_13 = 868,771,883,755).
**Conditional theorem:** if the odd-a rule holds for all odd a, a stays odd along the orbit and the machine never halts.
**Missing:** the inner base-4 counter rules, hence the rule for all a.

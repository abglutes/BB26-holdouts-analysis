# Holdout #30: what is and is not proved

**No proof of non-halting.** This note records the verified structure only.

Verified (fastsim, exact integers; `holdout30_proof_check.py`):
* L: left record n at `34F_n+22F_{n-1}-9n-22`.
* R: right record 2m at `t_m+3m`, cell 2m+1 one step later.
* Family: `F(k)=0 3^k (23)^(k-3) 2 0232` at left records; `F(k)->F(k+1)` in `34F_{k-1}+22F_{k-2}-9` steps (synthetic starts, k=3..33; the checker default runs k<=16).
* Negative: every `0 3^k (23)^j 2 0232`, j!=k-3, halts.

A proof would need: (1) macro-rules for the inner cascade, giving the rule for all k by induction; (2) closure of the family under it (the balance j=k-3 is exactly the closure condition); (3) B never reads 4 inside any rule. (1) is missing, so the machine stays undecided.

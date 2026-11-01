# Machine #20 — `1RB3LA0LA0RB1RA2RB_2LA5LA4LA4RA0LB---`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
No halt in 1e9 steps; FAR fails (k<=6 and k<=9). The right-frontier configurations C_n = 1 (40)^(n-2) 11 0 (head in B on the blank) satisfy C_n->C_(n+1) in exactly 3*4^(n-1)-1 steps (verified n=3..14), giving T(n)=4^(n-1)+6-n; I initially missed this simpler family and worked only with the left records. The left-record configurations Q(N) satisfy an exact return map Q(N)->Q(N+2) in 3*2^(N+1)-3 steps, verified for every odd N<=31 (tools/check_return_map.py). Q(N) reduces to a block lemma 3^m 2 -> 3^(m+1) 2 in 3*2^(m+1)-5 steps (state B, m odd); parity variants (B even m: 3^(m-1) 0 2 in 3*2^m-1; A even m: 3^m 0 2 in 3*2^m-3; A odd m: 3^(m-1) 2 in 3*2^m-1) form a mutually recursive family. Some contexts (suffix sigma=12) do reach the halt, so a proof needs an exclusion/reachability argument. An experimental symbolic inductive prover (bb26/macro.py) was started but is untested and proves nothing yet.

### Proven claims

### Computed claims
- No halt in 1e9 steps.
- FAR ladders k<=6 and k<=9 fail (all HALT-REACHABLE).
- Return map Q(N)->Q(N+2) in 3*2^(N+1)-3 steps verified for all odd N<=31.
- Right-frontier family (first noticed by an independent ChatGPT analysis, then re-verified here): at first arrival at +n the tape is 1 (40)^(n-2) 11 0 with head in B on the blank, T(n)=4^(n-1)+6-n (n=1..15 in the 1e9 run), and C_n->C_(n+1) takes exactly 3*4^(n-1)-1 steps for n=3..14 (tools/check_frontier_map.py).
- Block-lemma table for wall symbol 9 with the four parity variants listed in the summary.
- bb frontier (auto) rediscovers both families: right 1 (40)^(n-2) 110 with T(n)=4T(n-1)-22+3n (= 4^(n-1)+6-n), left 0 3^(2n-1) 2 (= Q(N), N=2n-1) with T(n)=4T(n-1)-18+9n.

### Open claims
- Frontier map C_n->C_(n+1) and block lemmas not proved for all n,m (the frontier map is the simplest induction target; it must be proved through the hierarchical block lemmas).
- Exclusion of halting suffix contexts not proved.
- bb26/macro.py is untested.

### Next steps
- Prove the block-lemma family L(s,sigma,m) by mutual induction on m (peel the 4 0 insertion), base cases by simulation.
- Characterise the contexts sigma that reach B5 (e.g. sigma=12) and show Q(N) never presents them.
- Debug and wire bb26/macro.py to the lemma table to check the induction steps mechanically.

### Horizon log
- 2026-10-28 · 39000000000.0 steps · Run to 3.9e10, B5 unread. Halt symbol 5: 27.8M writes, every one lives exactly 2 steps.
<!-- /BB:OBSERVATIONS -->

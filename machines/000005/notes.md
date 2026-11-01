# Machine #5 — `1RB3LA4LA0RA2RB2LA_2LA---2LB1RA5RB2RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Both edges grow by one cell per record. At the n-th left record the head is in state A on a fresh blank at -n with tape 0·3^n·4^(n-1). Record times obey the second-order recurrence T(n+2)=T(n+1)+T(n)+(linear) and have the exact closed form T(n)=10F(n)+14F(n+1)-9n-12 (F Fibonacci), verified at all 39 records to 3e9 steps. Within a cycle the sub-configurations A> 0 3^j 4^(j+1) 2^(n-1-j) recur with n-independent gaps 11,21,35,59,97,... (g(j+2)=g(j+1)+g(j)+3). The halt cell B1 is never read.

### Proven claims

### Computed claims
- Left-record times T(n)=10F(n)+14F(n+1)-9n-12 and positions -n match all 39 left records (3..~2e9 steps) with exact integer arithmetic.
- Left-record tape is 0 3^n 4^(n-1) (checked up to n=20 directly).
- Sub-configuration chain A> 0 3^j 4^(j+1) 2^(n-1-j): gaps 11,21,35,59,97,159,259,421 and final times 23,37,61,99,161,261,423,685,... identical for every n=4..20 (script m5c).
- B1 (halt cell) never read in 3e10 steps; B0 used 44 times only.
- Run-length accelerated simulator matches the C simulator exactly (records, extent, usage).
- bb frontier (auto): right family 1^2 0^(n-1) 2 5^(n-2) 0 and left family 0 3^n 4^(n-1); arrival times T(n)=T(n-1)+T(n-2)+linear (Fibonacci type), exact on 34/35 terms. Agrees with ChatGPT's independent recurrence t_n=2t_(n-1)-t_(n-3)+9 (same characteristic polynomial); a log-width counter, not a bouncer.

### Open claims
- No inductive proof of the chain or of the closed form for T(n).
- No proof that B never reads 1.
- Closed forms for gaps g_j and f(n) are conjectural beyond the verified range (n<=20 for the chain).

### Next steps
- Prove the sub-configuration chain (gaps g_j, final times f(n)) by induction on j, then T(n) follows from T(n+1)=T(n)+t1(n)+sum g_j+f(n).
- Prove B never reads 1 inside the chain (needs the 3^j 4^(j+1) 2^m structure); then formalise in Rocq.
- A k-gram FAR certificate does not exist (see notes); try FAR with counting/phase states or a proof by the macro-rule above.

### Horizon log
- 2026-10-28 · 143000000000.0 steps · Run to 1.43e11 (5x), B1 unread, 47 left and right records. Halt symbol 1 long-lived (lifetimes to 3e8).
<!-- /BB:OBSERVATIONS -->

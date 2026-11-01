# Machine #19 — `1RB3RB4LB0RB1RA---_2LA5LB3LA2RB3LB4RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Tape stays tiny (-23..42 at 7e10 steps). Each right-edge record is a configuration P 2^n 0 (P a word of <=5 cells, head on the blank, state B). The return map to the next record is exact: it depends only on (P, n mod 4) and takes 2^((n+k)/2)+c steps. From record 4 the orbit is periodic in P with period 13 records while n grows by 20 per period (time exponent +10): 1(5) 3240(5) 02410(5) 0240(7) 12413(7) 1243(9) 121(11) 3243(11) 323(13) 3(17) 0(19) 0(21) 3(23) -> 1(25). Inside one return: a conversion pass turns 2^n into (34)^(n/2), an inner binary counter (tag cycling 1,3,0; bits stored as pairs) counts to all-ones, then a sweep turns 3s back to 2s. The law predicted records 36-42 (up to 6.7e10 steps) before they were simulated; all matched. The F-law is verified for all 13 cycle states and all n up to 47 (tools/check_return_map.py); it is not proved for all n. No halt in 7e10 steps; FAR fails (k<=9, 298 abstractions).

### Proven claims

### Computed claims
- No halt in 1e8 steps (halting check) nor 7e10 steps (C simulator); A5 never read.
- FAR ladders: k<=6 (72) and k<=9 (226 abstractions), all HALT-REACHABLE.
- Return map F(P,n): exact 13-state cycle with n += 20 per period; time law 2^((n+k)/2)+c; verified for every cycle state and all n up to 47 by tools/check_return_map.py (C checker src/rmap.c).
- Records 36-42 predicted from the law before simulation, all exact (data/records_7e10.txt).
- Symbol tracker: symbol 5 has the single writer B1 (11 writes in 5e8 steps), lifetimes 3..5 (4 or 6 transitions in the earlier counting), at most 1 live cell.

### Open claims
- No proof: F-law not proved for all n; the conversion, counter and overflow lemmas are only verified for n <= 47.
- Reachability invariant (which prefixes can occur) not proved; some synthetic prefixes do halt.

### Next steps
- Prove the conversion pass lemma, the inner counter increment lemma (start value v0(P), tag cycle 1,3,0) and the overflow lemma giving P' from (tag, m mod 2), then close the 13-cycle with an invariant on n mod 4 (as in #17).
- Check which synthetic prefixes halt (3240 with n=1 does) to see exactly which reachability invariant the proof needs.
- Reuse the peel-lemma checker idea (simulate one period with an unreadable context) to make the pass lemmas mechanical.

### Horizon log
- 2026-10-28 · 40000000000.0 steps · Run to 4.0e10, A5 unread. Halt symbol 5 is written only 11 times in 1e9 steps, lifetime <= 6: almost never present.
<!-- /BB:OBSERVATIONS -->

# Machine #23 — `1RB5RA3RB2RB0LB---_2LB0RA3LB4RB3LA5RA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
The left edge is frozen at cell 0 (width 31 at 1e8 steps); no halt in 5e6 steps checked cell by cell and 1e8 steps by the C simulator; FAR fails (72 abstractions). From step 35 every visit of the head to cell 1 in state B has the counting form Cnt(c)=0 5 3 c1 3 c2 ... 3 ck with digits ci in {0,2,3} (46,989 of 46,993 visits in the first 4e5 steps; the other 4 are before step 35). Lemma INC (verified for all 9,832 words with k<=8): if c1..c_{j-1}=3 and c_j in {0,2} then the next visit is Cnt with c1..c_{j-1}:=0 and c_j:=2 (from 0) or 3 (from 2), after exactly 4j steps. Lemma OVF (verified for k<=12): from Cnt(3^k) the next visit is Cnt(0^k,2) after exactly 4*3^k+4k steps; this overflow is itself a counter: the tape becomes 0 5 p 4^(m-1) T (p in {2,3}, T a tail of digits) with the 4-block shrinking by 2 and T gaining a digit, then T is counted up with p toggling at each step (cost 4j+4m per increment) (data/overflow_events_k4.txt, k5). The replay of the real run matches INC/OVF on 322,858 consecutive visits. Halting reduction (rigorous, from the table): symbol 5 stays on cell 1 and cell 0 stays blank after step 35, so A5 is reached iff state B reads a 4 on cell 2; in 5e6 steps B reads only a 2 there (531,437 times). No proof: the general statement of the overflow lemma (the nested 'p 4^a T' family) and the invariant 'B on cell 2 reads 2' are not proved for all k.

### Proven claims
- Lemma INC for all m >= 2 (0 5 (33)^m 3 c -> 0 5 (30)^m 3 c+ in 4m+4 steps, c in {0,2}) proved symbolically by the block engine bb26/induct.py (spec proofs/lemma_inc.toml, original-repo tool `lemma` 23 ...); the engine is new and not machine-checked in Rocq. This is a lemma only; the machine remains undecided.

### Computed claims
- No halt in 1e8 steps (C simulator) and 5e6 steps checked cell by cell (tools/check_halt_reduction.py).
- FAR ladder: 72 abstractions, all reach A5.
- INC lemma exhaustively verified for all words c in {0,2,3}^k, k<=8, including exact step counts 4j (tools/check_counter_lemmas.py).
- OVF lemma: Cnt(3^k) -> Cnt(0^k,2) in exactly 4*3^k+4k steps for k=1..12.
- Replay of the real run: 322,858 consecutive visits to (cell 1, B) in 3e6 steps follow INC/OVF (4 early mismatches before step 35).
- Halting reduction from the transition table: A5 is reached iff B reads a 4 on cell 2; observed: B reads only 2 there.

### Open claims
- INC for m<2 and OVF are verified on finite ranges only; OVF is not proved for all k.
- The nested p 4^a T family of the overflow is described by data, not by a proved lemma.
- No invariant proving that B never reads a 4 on cell 2.

### Next steps
- INC is now proved symbolically (m>=2); extend the engine/spec to the level-2 lemmas (mixed p 4^a T family, needs a parity split of the 4-block length and a reachability invariant: the synthetic tape with p=3 and an even-length 4-block reaches the halt cell).
- Find the exact invariant for the mixed configurations p 4^(m-1) T (m, p, T) of the overflow: the sequence in data/overflow_events_k*.txt shows (m, p, T) evolving as one mixed-radix counter; state it with the cost 4j+4m per increment and prove it by induction on m.
- Show that B arriving on cell 2 always reads 2 (the only way to halt is B reading 4 there).

### Horizon log
- 2026-10-28 · 854000000000.0 steps · Run to 8.54e11 steps (8500x the old 1e8): no halt, A5 unread, left edge frozen at 0, width 49. Symbol 5 is written exactly once (the permanent 5 on cell 1), consistent with the rigorous halting reduction.
<!-- /BB:OBSERVATIONS -->

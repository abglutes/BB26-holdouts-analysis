# Machine #17 — `1RB3RA4LA0RB5RB4LB_2LA1RB4LA---5RB2LA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
Tape at each left-end visit is a tag cell p in {1,3,0} then a bit word p b1 4 b2 4 ... bm (4=1, 2=0, LSB first). Each visit increments n in 4c+2 steps (c trailing ones) and cycles the tag 1->3->0->1. At overflow with tag 3 the word grows to m+1 bits in 4m+3 steps (new n=1); at overflow with tag 0 a second counter (mode 2, 4c+4 per increment) counts the shifted word through all 2^m values and produces the m+1-bit word with n=0. The only halting path is an overflow with tag 1 (B reads the 3 just written on the tag cell). Invariant idx(p) = n - [m even] mod 3 shows overflow only occurs with tag 3 (m odd) or tag 0 (m even). Paper proof in proofs/PROOF.md; verified mechanically by proofs/verify_counter.py (all lemmas for m<=11, 3.1M visits vs the real run, 3e7 steps). FAR failed (k<=9) because the counter needs unbounded counting.

### Proven claims
- Never halts: two-mode binary counter; see proofs/PROOF.md (paper proof) and proofs/verify_counter.py (mechanical checks). Not machine-checked in Rocq.

### Computed claims
- No halt in 1e8 steps (halting check) nor 1e9 steps.
- FAR ladders k<=6 (72) and k<=9 (162 abstractions): all fail, every closure reaches B3.
- verify_counter.py: P1,P2 (j,i<300), R1, R2, R3a-c exhaustive for m<=11; p=1 overflow halts; 3.1M predicted visits equal the real run over 3e7 steps (m up to 21).
- bb frontier (auto): right family 0 5^(4n/3-5/3) 0 every third record, T(n)=4T(n-3)-40+21n; left family 0 (24)^(2n-1) 2, T(n)=4T(n-1)-42+51n (consistent with the binary-counter structure proved in proofs/PROOF.md).

### Open claims
- The proof is on paper; not formalised in Rocq and not independently reviewed.
- Step count of the tag-0 overflow (2^{m+3}+4m-6) is empirical; not needed for the proof.

### Next steps
- Formalise the lemmas P1, P2, R1, R2, R3 and the tag invariant in Rocq.
- Have the paper proof independently reviewed (earlier reviewers found holes in other drafts).
- Reuse the pass-lemma style (5-block return in pairs) on other counter holdouts, e.g. #16.

### Horizon log
<!-- /BB:OBSERVATIONS -->

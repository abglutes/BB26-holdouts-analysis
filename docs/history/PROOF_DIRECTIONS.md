# Proof directions for the analysed machines (2026-10-25)

Companion to `ZOOLOGY_FINDINGS.md`. Ordered by expected value = (chance a proof-draft is reachable in one session) x (what it unlocks). Difficulty scores are the catalogue's; "family" is the new fine label (C1 single-radix counter, C2 linear-recurrence counter, C3 nested counter, BC bounce-counter, B2 two-sided bouncer, CU cubic closed-cycle bouncer, IR irregular). Nothing below is a result; each item says what to try and how to know it worked.

## A. Best next targets

1. **#4 (BC, difficulty 4.4): macro-rule table for the left side.** Left record times are exactly a degree-4, period-9 quasi-polynomial over 265 records (new test). Do what worked for #24: turning-point trace at consecutive left records, find the left-arrival family, fit exact step counts per rule, check on a grid and against fastsim `--at --dense`. The right edge (about 1.135 sqrt(k) counter side) is then a driven boundary: the open question is whether the counter side obeys its own exact first-arrival law. Success criterion: a closed rule table whose orbit reproduces all 265 left records.
2. **#10, #11, #12 and #77045 (C1, difficulty 3.5-3.9, frozen-left single radix).** They have exact record laws (base 4, 3, 2 and base-3 with a reflecting wall). Use the wiki counter template: first-arrival macro rules for the digit increment and a wall lemma, with the tag/parity invariant that closes the domain. #11 and #12 have L1 (full law known). Do these as a batch: one reusable lemma shape (increment with carry, wall) and a parametrised checker in the style of `holdout32_proof_check.py`.
3. **#32 (C3, 3.5) and #20 (C3, 3.7).** #32: exact three-rule law A(m)->B(m)->C(m+1)->A(m+4) already verified for m <= 13; missing are sweep lemmas for the `(23)^m` region and a prefix invariant (prefixes 135 and 155 halt, so the invariant is essential: this is the same razor-edge feature as #30 and #26). #20: law gap 0, so only the self-similar block lemmas with the wall symbol remain. Negative tests first: enumerate neighbouring parameter values and confirm exactly which halt.
4. **#3 (C1, 4.4):** closed form T(n) = (16^n - 1140n + 2304)/20 is known; a proof is a base-16 digit-pair recursion. Likely a long but routine macro-rule table; do after the batch in item 2 so the digit-pair lemmas can be copied.
5. **Fibonacci-type group #5, #16, #30 (C2, 3.9-4.4).** Treat as one family. #30's razor edge (the tape `0 3^k (23)^j 2 0232` halts for every j != k-3) shows the required invariant is a balance between two parameters; prove the return rule F(k)->F(k+1) from sweep lemmas, then preservation of j = k-3, then the Fibonacci recurrence follows by induction. Prove the easiest of the three (#5, difficulty 3.9) and port.
6. **Make the five proof-drafts proven (#17, #24, #26, #28, #29).** The remaining gap named in each PROOF file is that sweep inductions are argued and grid-checked, not formalised. Highest-value work for credibility: a symbolic induction (the `bb lemma` engine or a Rocq/Lean formalisation of one sweep lemma, starting with #29, which has only two sweep lemmas and a closed two-parameter map). Independent review of the macro tables is cheap and valuable.

## B. Medium-term (law known on one side only, or hierarchy deeper)

7. **#2 and #13 (BC): decide first whether they are towers.** Run to 1e13 steps and count left records (6 at 3e9 steps for both, versus 2 at 1e13 for the proven tower #28). If new records appear, look for the second level with the #28 recipe (rounds E(P,p,r), level map E -> E(2^p(r+3)-3)). If not, treat as bouncer plus slow counter and attempt the pass lemma. #13 also has a 2-adic (ruler) correction 2*v2(k): include v2 in the invariant.
8. **#6 and #8 (BC):** counter-driven edge (#6 right edge ~ sqrt(2 log_4 t), base-4 hierarchy) and a log-width counter driving a quadratic bouncer (#8). Prove the counter's first-arrival law first (it is a C1/C2-style statement), then the sweep lemma that consumes it.
9. **#23 and #19 (C3):** #23 has a second-level overflow cost 4*3^k + 4k; #19 has a 13-state prefix transducer around an inner mod-3 counter. For #19 prove the inner counter as #17 (proof-draft) and then the transducer as a finite-state wrapper (a certificate of the form "image of the language under the transducer").
10. **#31 (BC, 6.8):** rotor-router description. The useful target is the odometer lemma (visit counts form a tent), not the record times. A proof of the odometer shape would give both frontier laws.
11. **#21 (C3, 7.1):** exact doubling skeleton for right records plus an unexplained bounded residue (`c*2^floor(n/2) + d_n`). First find the law of d_n (is it periodic? 2-adic?). Compare with the shift-overflow family in the BB(5) paper.

## C. Law missing

12. **#15, #18, #25, #27 (B2):** two-sided sqrt width, periodic zones, irregular middle word. Fit the update map of the middle word from consecutive records (the missing step noted for #25 and #27). The new quasi-polynomial test fails on all four, so do not look for a polynomial in the record times; look for the zone hierarchy (lengths of the periodic zones follow simple rules, the irregular word is the unknown).
13. **Per-machine reduction of halting (any machine):** for each, list who writes the halt-predecessor symbol and who reads it (#27: only B2 writes 5, only A5 consumes it). A proof that the writer/reader pair never meets on the orbit is a smaller, checkable statement than a full law, and is often the shape of the final proof step.

## D. Do not aim for a proof; collect evidence

14. **#1, #22 (IR, cubic, difficulty 7.5-7.8) and #7, #9, #14 (IR, sqrt).** Aim: exact return map, then iterate it to 1e7 or more returns in C and test whether halting lines of the map are ever hit. For #22 first try the closed-parameter-cycle template of #26/#29: if the two-parameter map has an invariant domain (as parity gave for #29), it is not chaotic and reaches difficulty 3-4; if not, record that explicitly. Longitudinal analysis, the technique the BB(6) community used on chaotic machines, was not retrievable in this session; look it up before designing tools.

## Cross-cutting tools worth building

* **Finned-style / WFAR certificate search** for the C1 and C2 counters: a mechanical attempt before hand-written macro rules (the project has FAR only; WFAR and the Finned-style parametrised language are named in the BB(5) paper). A hit would settle a machine without a macro table; a miss costs hours of compute, not days of analysis.
* **Exact recurrence fitter** for record times of log-width machines (rational least squares with constant, n and parity terms; already done ad hoc for #5, #16, #30, #31).
* **Negative-test generator**: given a configuration family X(a,b), enumerate neighbouring parameters and report which halt (the "razor edge"). It has produced the invariant in #26, #29, #30 and #32.
* **Zone-structure feature** (period and length of each periodic zone in snapshots at record times) to split B2 from IR automatically.

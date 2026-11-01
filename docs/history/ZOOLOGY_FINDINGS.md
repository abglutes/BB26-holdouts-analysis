# Zoology of the BB(2,6) holdouts: findings and what they change (2026-10-25)

Standalone report for the project "BB(2,6) holdout investigations". It covers machines #1-#32 and line 77045 of the holdout list (33 machines). Everything numeric below was produced in this session with the project's `fastsim`; every label is an observation at a finite horizon unless a proof file says otherwise. **Nothing here proves a machine halts or does not halt.**

## 0. Summary

1. The catalogue's coarse zoology (Bouncer / Counter / Collatz-like / Sporadic) is kept, and a second, finer, wiki-aligned label is added to every machine: seven families (section 4). The fine label is backed by recorded measurements (`zoo_features.py`), not by impression.
2. **Width exponent alone does not separate regular from chaotic machines.** The proven cubic bouncers (#24, #26, #29) and the chaotic-looking #1 and #22 have the same exponent (0.33), and #1, #22, #26, #29 also share the same extreme transition usage (one transition carries more than 99.8% of the steps; #24 does not). A new test, *exact quasi-polynomial record times*, does separate them: it succeeds on #24, #26, #29 (degree 3, periods 3-4, on both sides, 1,400-2,000 records each) and fails on #1, #22 and on every other machine with enough records, with one exception: **#4, whose left record times are exactly a degree-4, period-9 quasi-polynomial over 265 records.** That is the single most useful new lead (section 5).
3. A finite-horizon exponent can hide the true law. #28 (proven tower counter) looks like a sqrt-width bouncer in any feasible run and has 2 left records up to 1e13 steps. #2 and #13 show the same fingerprint (6 left records at 3e9 steps against about 6e4 right records) and are flagged as *possible tower/level machines*.
4. Fourteen machines are log-width counters in all three variants (single radix, linear-recurrence, nested). Seven are bounce-counters (one sqrt side, one counter side). Four are two-sided sqrt bouncers with periodic zones. Three are proven cubic bouncers. Five are irregular / potential-cryptid candidates (#1, #7, #9, #14, #22).
5. Amendments to the analysis pipeline (v3.3) and a ranked list of proof directions are in `PIPELINE.md` and `02_analysis_notes/PROOF_DIRECTIONS.md`.

## 1. Sources, and what I could not read

* **Busy Beaver wiki, Zoology and BB(2,6), BB(5), BB(6) pages**: the direct fetch of the Zoology page and of the BB(2,6) page was refused by the tool (host not reachable from this workspace). Family names and definitions below are paraphrased from wiki excerpts and related pages that were reachable; **check them against the live Zoology page before quoting them.**
* **BB(5) paper (arXiv 2509.12337), section 7 "Zoology"**: not retrievable here (only the introduction and truncated chunks came back). I did not reconstruct section 7. What I used instead are the paper's descriptions of the 13 sporadic machines and the deciders it lists. Treat any statement about "the paper's zoology" as unverified.
* **Google Sheet of BB(6) holdouts with per-machine information**: both the edit URL and the CSV export were refused. No classification from that sheet is used. If you paste a CSV export of it into the chat, I can cross-tabulate its labels against section 4 (the script `zoo_classify.py` takes a plain machine list).
* Everything about the 33 catalogued machines comes from the project files and from fresh fastsim runs.

## 2. External taxonomy used (paraphrased, see limits above)

Wiki families as I understand them: *bouncer* (head sweeps between two ends moving out at polynomial rate), *bell* (exponential and cubic variants), *counter* (tape encodes a number that is incremented; time exponential in tape length), composite families (*bounce-counter*, *sync bouncer counter*, *bell-eats-counter*, *shift overflow counter* SOC, *shift overflow bouncer counter* SOBC, *sync bi-counter*), and the hard classes *dekaheptoid*, *fractal*, *history-linear*, *irregular*, *Collatz-like*, *1D CA-like*, *spaghetti*, *chaotic* variants, with *cryptids* (previously halting / non-halting) and *potential cryptids* as the open end. BB(5) paper: 13 sporadic machines (Skelet 1, 10, 17; SOC 15, 26, 33, 34, 35; Finned 1-5) plus the deciders Cycler, Translated Cycler, NGramCPS, RepWL, FAR, WFAR. Proof templates from the wiki for counters: first-arrival macro-rule recursion (R_n), and "v2" binary counting; Finned machines are settled by a certificate over a parametrised unary language with a linear relation, closed under macro steps.

Mapping to the project's seven families is conservative: a project family is named after a wiki family only where the measured behaviour and the notes agree; "bell", SOC, SOBC and sync families are **not** assigned to any machine yet (that needs the wiki definitions and a closer look at specific machines; see section 6).

## 3. Method

* **Features** (`04_tools_code/zoo_features.py`): fastsim at 3e9 steps (time limit 30 s), width at every doubling from 2^12, fitted exponent of each side and of the total width over the last half of the doublings, record-time law from the first 2,000 records per side (polynomial vs exponential by R^2), transition usage (cells used, top-1 and top-2 share), never-read cells, halt cell read or not.
* **Regularity test** (`04_tools_code/zoo_regularity.py`): exact integer test, per side, that the d+1-th finite difference of every residue-class subsequence of the record times is zero after 8 burn-in terms, for degree d <= 4 and period p <= 24, at least 60 records. A pass is a quasi-polynomial law (the form of the proofs for #24, #26, #29); "none" means no such law of those sizes (irregular, or exponential/recurrent growth, which this test does not model); "n/a" means too few records.
* **Classification** (`04_tools_code/zoo_classify.py`): a mechanical rule on side exponents (both cuberoot = cubic, both sqrt = two-sided bouncer, one sqrt = bounce-counter, otherwise counter) plus manual overrides, each with a stored reason from the project notes. Disagreements between the mechanical rule and the manual family, and several caveats, are written into `zoo_flags`.
* **Validation**: fastsim and its built-in naive engine give identical status, state, position, extent, record lists and transition usage for all 33 machines at 2e7 steps (checked this session). Longer runs rely on the engine; earlier sessions validated 2e8 steps for #24-#32.

## 4. The families and their members

* **C1** (Counter, single radix (frozen side)): #3, #10, #11, #12, #77045
* **C2** (Counter, linear-recurrence record times (Fibonacci/Pell/Narayana-type)): #5, #16, #30
* **C3** (Counter, nested or multi-mode): #17, #19, #20, #21, #23, #32
* **BC** (Bounce-counter (one sqrt-moving side, one counter/log side)): #2, #4, #6, #8, #13, #28, #31
* **B2** (Two-sided bouncer with periodic zones): #15, #18, #25, #27
* **CU** (Cubic-time bouncer with closed parameter cycle): #24, #26, #29
* **IR** (Irregular / chaotic (potential cryptid)): #1, #7, #9, #14, #22

Full table (measurements at 3e9 steps; `rec law` is the better R^2 fit and is unreliable with fewer than about 20 records):

| # | catalogue label (unchanged) | family | width exp | side L / R | rec law L/R (fit) | exact quasi-poly record test | top-1 transition share |
|---|---|---|---|---|---|---|---|
| 1 | Collatz-like (cryptid candidate) | IR | 0.332 | cuberoot / cuberoot | poly/poly | L:none R:none | 0.50 |
| 2 | Bouncer | BC | 0.492 | frozen/log / sqrt | too few records/poly | L:n/a R:none | 0.33 |
| 3 | Counter | C1 | 0.047 | frozen/log / frozen/log | too few records/exp | L:n/a R:n/a | 0.28 |
| 4 | Bouncer | BC | 0.498 | other(0.25) / sqrt | poly/poly | L:exact qp d4 p9 R:none | 0.50 |
| 5 | Counter | C2 | 0.065 | frozen/log / frozen/log | exp/exp | L:n/a R:n/a | 0.21 |
| 6 | Bouncer | BC | 0.499 | sqrt / frozen/log | exp/poly | L:none R:none | 0.33 |
| 7 | Collatz-like (cryptid candidate) | IR | 0.5 | sqrt / sqrt | poly/poly | L:none R:none | 0.33 |
| 8 | Bouncer | BC | 0.499 | frozen/log / sqrt | exp/poly | L:n/a R:none | 0.12 |
| 9 | Collatz-like (cryptid candidate) | IR | 0.5 | sqrt / sqrt | poly/poly | L:none R:none | 0.38 |
| 10 | Counter | C1 | 0.057 | frozen/log / frozen/log | too few records/exp | L:n/a R:n/a | 0.25 |
| 11 | Counter | C1 | 0.06 | frozen/log / frozen/log | too few records/exp | L:n/a R:n/a | 0.13 |
| 12 | Counter | C1 | 0.063 | frozen/log / frozen/log | too few records/exp | L:n/a R:n/a | 0.24 |
| 13 | Bouncer | BC | 0.497 | frozen/log / sqrt | too few records/poly | L:n/a R:none | 0.50 |
| 14 | Collatz-like (cryptid candidate) | IR | 0.491 | sqrt / other(0.19) | poly/poly | L:none R:none | 0.19 |
| 15 | Sporadic / unclassified | B2 | 0.5 | sqrt / sqrt | poly/poly | L:none R:none | 0.14 |
| 16 | Counter | C2 | 0.056 | frozen/log / frozen/log | exp/exp | L:n/a R:n/a | 0.24 |
| 17 | Counter | C3 | 0.063 | frozen/log / frozen/log | exp/exp | L:n/a R:n/a | 0.32 |
| 18 | Bouncer | B2 | 0.501 | sqrt / sqrt | poly/poly | L:none R:none | 0.17 |
| 19 | Counter | C3 | 0.062 | frozen/log / frozen/log | poly/poly | L:n/a R:n/a | 0.38 |
| 20 | Counter | C3 | 0.051 | frozen/log / frozen/log | exp/exp | L:n/a R:n/a | 0.22 |
| 21 | Counter | C3 | 0.065 | frozen/log / frozen/log | exp/exp | L:n/a R:n/a | 0.26 |
| 22 | Bouncer | IR | 0.332 | cuberoot / cuberoot | poly/poly | L:none R:none | 0.50 |
| 23 | Counter | C3 | 0.057 | frozen/log / frozen/log | too few records/exp | L:n/a R:n/a | 0.21 |
| 24 | Bouncer | CU | 0.333 | cuberoot / cuberoot | poly/poly | L:exact qp d3 p3 R:exact qp d3 p3 | 0.25 |
| 25 | Bouncer | B2 | 0.498 | sqrt / sqrt | poly/poly | L:none R:none | 0.21 |
| 26 | Bouncer | CU | 0.335 | cuberoot / cuberoot | poly/poly | L:exact qp d3 p4 R:exact qp d3 p3 | 0.50 |
| 27 | Bouncer | B2 | 0.5 | sqrt / sqrt | poly/poly | L:none R:none | 0.21 |
| 28 | Counter | BC | 0.487 | frozen/log / sqrt | too few records/poly | L:n/a R:none | 0.25 |
| 29 | Bouncer | CU | 0.334 | cuberoot / cuberoot | poly/poly | L:exact qp d3 p1 R:exact qp d3 p2 | 0.50 |
| 30 | Counter | C2 | 0.064 | frozen/log / frozen/log | exp/exp | L:n/a R:none | 0.20 |
| 31 | Counter | BC | 0.497 | frozen/log / sqrt | exp/poly | L:n/a R:none | 0.25 |
| 32 | Counter | C3 | 0.053 | frozen/log / frozen/log | exp/exp | L:n/a R:n/a | 0.25 |
| 77045 | Counter | C1 | 0.059 | frozen/log / frozen/log | exp/too few records | L:n/a R:n/a | 0.25 |

## 5. Findings

**F1. Exponent is not enough; regularity of the records is.** Exponent 0.33 holds for both the proven cubic bouncers and #1/#22; exponent 0.5 for both the proven-structure sqrt machines and the unexplained #7/#9/#14/#15/#18/#25/#27. Only the quasi-polynomial record test splits the cubic group (24, 26, 29 pass; 1, 22 fail). Among the sqrt group no machine passes on both sides, so the test cannot yet separate "periodic zones plus irregular word" (#15, #18, #25, #27) from "chaotic tail" (#7, #9, #14); that split currently rests on the notes only.

**F2. #4 has an exactly quasi-polynomial left side.** Left record times fit a degree-4, period-9 quasi-polynomial over all 265 left records at 3e9 steps (the existing notes already say "period-9 laws with sqrt-size counter", |lo|^4 ~ 1.66 k). The right side (tens of thousands of records; the first 2,000 were tested) does not fit in the size range tested. Top-1 transition share is 0.996, i.e. sweep-dominated. Together this makes #4 the best candidate for a #24-style macro-rule table on the left side with the right edge treated as a driven boundary (difficulty 4.4 in the catalogue).

**F3. Tower suspicion.** #28 was proved to be a tower of doubling levels while its width exponent at 1e13 steps is 0.499. Machines with the same fingerprint (a sqrt side and a nearly frozen other side) are #2 (6 left records at 3e9), #13 (6 left records) and #8 (20). For #2 and #13 the sqrt exponent should not be read as the asymptotic law until the second level is found or excluded. Concrete test: run to 1e13 steps and see whether new left records appear.

**F4. #1 and #22 are cubic, sweep-dominated machines whose records are not quasi-polynomial.** Top-1 transition share 0.9987 (#1, #22), 0.9966 (#26), 0.9984 (#29) but 0.4993 (#24): sweep dominance does not discriminate by itself, but the closed parameter cycles of #24/#26/#29 and the piecewise-affine maps of #1/#22 live in the same structural class. For #22 the catalogue already records a two-parameter map; the right first attempt is the parameter-cycle template of #26/#29, and the check is whether the map has a closed domain (see PROOF_DIRECTIONS.md).

**F5. The coarse "Counter" label mixes three mechanisms and two sqrt cases.** Of the 16 machines labelled Counter, 14 are log-width on both sides (C1, C2, C3). #28 and #31 are labelled Counter but measure as bounce-counters (sqrt on the right). #2, #4, #6, #8, #13 are labelled Bouncer but have a counter/log side. The coarse labels are kept for continuity; the fine family is the one to use for proof planning.

**F6. #15 ("Sporadic / unclassified") measures like #18, #25, #27**: sqrt both sides, no quasi-polynomial law, a bounded quasi-periodic correction noted. It is placed in the two-sided bouncer family; "Sporadic" can stay as a catalogue label until a law is found.

**F7. Log-width counters: record laws split into exponential-with-constant ratio and linear-recurrence.** For these the quasi-polynomial test is the wrong tool (n/a or none by construction). The right tool is an exact rational fit of a linear recurrence (done for #5, #16, #30 in earlier sessions; negative for #31). The fitted polynomial/exponential flag for #19 reads "poly" on the left from 19 records and should be ignored.

**F8. Halt cell is never read in any run** (all 33 machines, 3e9 steps): `halt_unread` is true everywhere. That is the expected negative result and not evidence of anything beyond the horizon.

**F9. Relation to the BB(5) classes (analogies, unverified).** #21 ("exact doubling skeleton plus bounded unexplained residue") and #31 (rotor-router with boundary carry) are the nearest in spirit to the SOC/SOBC sporadic machines; #1 and #7/#9 resemble the Skelet cryptids in being governed by a piecewise-affine or history-dependent map. These are suggestions for what to read in the BB(5) proofs, not classifications.

## 6. What is not established

* No machine was proved or refuted in this session; statuses and evidence levels in the catalogue are unchanged.
* The wiki and paper definitions are paraphrased (section 1). The families "bell", SOC, SOBC, "sync" were not assigned.
* The record test uses at most 2,000 records per side, degree <= 4, period <= 24: a "none" is not a proof of irregularity.
* Features at 3e9 steps say nothing about the behaviour beyond; #28 is the warning.

## 7. Reproduce

```
gcc -O3 -march=native -o fastsim 04_tools_code/fastsim/fastsim.c -lm
python3 04_tools_code/zoo_features.py ./fastsim batch machines.json out/features_3e9.json -n 3e9 -t 30 -j 2
python3 04_tools_code/zoo_regularity.py ./fastsim machines.json out/regularity.json -n 3e9 -t 30 -j 3
python3 04_tools_code/zoo_classify.py out/features_3e9.json machines.json out/machines_zoo.json out/regularity.json
```
The data of this run are `02_analysis_notes/zoo_features_3e9.json` and `02_analysis_notes/zoo_regularity_3e9.json`.

**F8 addendum (2026-10-28).** #14 halts at step 4,192,172,638 (state B reads 4; `03_proofs/holdout14_PROOF.md`), 1.4x beyond the 3e9 zoology horizon. 'Halt cell unread' at 3e9 steps therefore carried even less weight than F8 says: the 33-machine sample contained a halter. The sweep to 1e11-1e13 steps for all other undecided machines found no further halt.

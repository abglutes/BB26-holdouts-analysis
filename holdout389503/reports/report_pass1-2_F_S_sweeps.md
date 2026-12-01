# BB(2,6) 389503 holdouts — findings, passes 1–2 (checkpointed, restartable)

## Headline
* **2,027 holdouts proved to halt** (reach an undefined transition) and **3 proved non-halting**: 2,030 of 389,503 decided (0.52%); **387,473 remain undecided**.
* Every halt was independently re-run with a different block size/offset or engine; step counts and undefined cell agree exactly (2,024 via second macro config; 131717 additionally via hash-life; 309100 via k=6 off=3). 21105 is confirmed by equivalence to 131717 (differs in one never-used cell, identical halt count) — a long direct re-simulation of 21105 was still running when this report was written.
* Halt sizes (steps before the undefined cell): 10^8:79, 10^9:41, 10^10:118, 10^11:486, 10^12:991, 10^13:309, 10^14:3 (max 115,095,605,542,069, id 255282).
* The 3 non-halting proofs (ids 149808, 286034, 161371) are "blank runaway": head crosses blank tape forever in a fixed state; re-confirmed by macro k=2 off=1 (all three) and hash-life (two).
* **22 halts of machines with ≥2 undefined transitions are NOTED, not enumerated** (file multi_undefined_halts_NOT_enumerated.tsv; e.g. id 14977 halts at A4, machine also has undefined A3).
* Step convention: transitions executed before the undefined cell; add 1 for the "halt transition counted" convention.

## Compute (core-hours; 2 cores)
S0 direct 0.79 · S1 0.60 (partial) · S2 3.00 · S3 0.07 (partial) · S4 3.35 · S5 1.99 · verification V2–V5 1.22 · tuning/testing ≈ 4. **Total ≈ 15 core-h of the doubled 240 core-h budget.** I did not reach the 60/120 wall-hour target: this environment pauses/kills background jobs between turns and limits each call to 2 minutes, so long runs must be resumed (sweep.py run --name X resumes). Nothing is lost on a kill.

## Sweeps (all full launches completed unless noted)
| sweep | engine/params | input | result | efficiency |
|---|---|---|---|---|
| S0 | direct 1e6 steps + bounded/translated-cycler detection | all 389,503 | 0 decided; records tape extent at 1e6 steps (used as feature) | 0.79 core-h |
| S1 | macro k=3, 2e7 iter, 400 ms, random order | **partial 5,431** (stopped: superseded by prioritised S2/S4) | 19 H (0.35%) | 31 dec/core-h |
| S2 | macro k=4, 3e7 iter, 300 ms | 36,580 with S0 extent 1000–1130 | 1163 H, 2 N (3.19%) | 388 dec/core-h |
| S3 | same | extent 120–180 | partial 867 → 4 H (0.46%); stopped as inefficient (55/core-h) | |
| S4 | macro k=4, 3e7 iter, 180 ms | 67,119 with extent ≥1131 | 598 H, 1 N (0.89%) | 179 dec/core-h |
| S5 | macro k=6, 2e8 iter, 600 ms (deeper tier) | 12,000 random band-A leftovers | 241 H (2.0%), halts up to 1e14 | 121 dec/core-h |
| V2–V5 | verification (k=3 off1; k=6 off1; k=4 off2; others) | all 2,027 halts | 0 mismatches | |

## What the tests deduced before launching (efficiency decisions)
1. Plain engines (direct to 2e7 steps, macro k=1..8 at 3e5 iterations, hash-life 1 s, inductive 0.5 s on 653 machines): **0 decisions**. Hash-life is ineffective on these (counter-like, no node reuse). Python inductive engine proves counter rules (e.g. id 31027) but the machines are binary-counter/Collatz-like nests whose shapes never recur, so no closure yet.
2. Block size barely matters at fixed time (k=2,3,4,5,6,8 all decide the same machines in 1000-sample, union 4); offset matters little; the lever is iteration budget. Macro iteration speed was improved 1.8× (flat memo array).
3. A free feature from S0 — tape extent at 1e6 steps — is highly predictive: **0 decisions in 1,100 sampled machines with extent <1000 (275k machines, 70% of list)**; 3.0% at 1000–1130, 2.0% at 1131–1200, ~1–2% at 1400–1700 and >2100; 0% at 1200–1400, 1700–2100 samples (small samples). Direction: sqrt-growth "bouncer" families.
4. Halt-time distribution in band A is flat to the cap → best decisions/core-hour at ~150–200 ms; deeper tiers later (S5 at 600 ms still 121/core-h).

## Not done / limits (honest)
* S1 was not run to completion over the whole list: the population with extent <1000 returned 0 of 1,100 sampled at 300 ms, so finishing S1 there (≈30 core-h) was judged wasteful; checkpoints exist to resume anyway (S1_macro3, shuffled order file runs/shuf_all.ids).
* No tetration-class halts found; counts above 2^127 in macro are escalated, and the inductive engine has no exponent-tower representation.
* 387,473 holdouts undecided; remaining likely-halting mass: leftover extent≥1000 machines (≈95k at 180–600 ms), deeper tiers (≥2 s) ; the extent<1000 majority needs inductive/other methods.

## Resume
sweeps in /home/claude/runs/sweeps/<name>; `python3 /home/claude/bbx/sweep.py status`; `... run --name <existing> --engine macro --args "<same>" --input ids:<file>`. Next recommended passes: (a) macro k=6 tms=600 on remaining S2 leftovers (23k) and S4 leftovers (66k) in ext order 1000–1130 > 1131–1200 > >1400; (b) tiers at 2–5 s on the highest-yield bands; (c) ind engine on extent<1000 samples with k chosen by tape period.

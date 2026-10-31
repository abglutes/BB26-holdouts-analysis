# BB(2,6) holdouts: ranking by p(halt), version 2 (with tests run in this chat)

Date: 2026-10-28. Scope: the 36 machines in the project catalogue (#1-#35 and line 77045). Version 1 (2026-10-27) was built from the project notes only. Version 2 adds the project-doc review that was still missing (`PIPELINE.md`, `FASTSIM.md`, `fastsim.c`, `CROSSCHECK_CHATGPT`, `HOLDOUT_27/31/35`) and **new simulations and tests run in this chat**. This file was written before the project update; on 2026-10-28 the results were recorded in the project (`HOLDOUT_14_ANALYSIS.md`, `holdout14_*`, `machines.json` claims, `PIPELINE.md`). v1 (project-notes-only ranking) is superseded by this version.

## 0. Headline

1. **#14 halts.** `1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB` halts at step **4,192,172,638** when state B reads a 4 (B4). Three independent engines agree: fastsim, fastsim's built-in naive one-cell-at-a-time engine, and a separate simulator written for this chat (`symlife.c`). A halt is a complete proof. The catalogue had it checked to 1e9 steps (3e9 in the zoology run), so the halt sat about 1.4x beyond the longest run. Final tape width 57,617 (-56,737 to +879), 56,737 left records, 879 right records. In v1 I ranked it first at p = 0.06, which was right about the order and wrong about the size.
2. **No other machine halted** in new runs of up to 2.1e17 steps (#13), 2.1e13 (#4), 1e13 (#1, #22), 1.5e12 (#32), 1.1e12 (#35), 8.5e11 (#23) and 1.5e11 to 4.5e11 for most of the rest. The halt cell was unread in all of them.
3. **Two mechanisms moved probabilities more than horizon length did:** (a) how long the halt symbol lives on the tape (section 3), and (b) bimodal survival tests from synthetic tapes (#1, #22, section 4). A third, **out-of-sample predictions confirmed exactly** (#32 A(24), #34 t_8, #35 t_12 and t_13, #16 two more Pell records), lowered the counters.
4. **Revised totals:** expected halters among the 29 undecided machines 0.28 (v1: 0.48 for the same 29), of which 0.11 comes from Tier 1. #1 and #22 fell sharply; #9, #21, #25 and #7 are now the top four.

## 1. What I did

| Step | Result |
|---|---|
| Read the pipeline and tools docs; restored `fastsim.c` from the project doc (it was only delivered inline) and rebuilt it. | The restored copy matches fastsim's own naive engine on all 36 machines at 2e7 steps (steps, position, extents, usage, 50 records each): 36/36 identical. It also reproduced the project's quoted figures where I re-ran them (e.g. #13 and #35 laws). |
| #14 horizon extension (part of a sweep of every Tier-1 machine). | **Halt at 4,192,172,638 (B4).** Confirmed by naive fastsim (28 s) and by `symlife` (18 s). |
| Horizon sweep of every undecided machine, 200 s each (counter-like machines are slow, about 0.5 G steps/s; bouncers are fast). | No halt. Longest runs listed in section 2. #13: 2.14e17 steps, still 6 left records, rare transitions A0, B1, B4, B5 unchanged (8, 6, 2, 2) from step ~1.3e3. |
| New tool `symlife.c` (naive simulator that tracks the birth step of every cell holding a chosen symbol). | Lifetime of the halt-related symbol splits the machines into a bounded-lifetime group and a long-lived group (section 3). |
| #22: tape at all 17,121 left records (1e13 steps), plus a synthetic return-map grid and a 1,500-point closure sample. | a = 1 mod 3 at every standard record; b=1 never; non-halting set looks forward-closed (section 4). |
| #1: tape at all 17,102 left records (1e13 steps), return-map fit, halting-line test, modular-obstruction search, hazard measurement from 250 synthetic starts. | Orbit conserves x+y up to +1..4 per record; x' = 9x/4+4 on one branch; no modular obstruction (moduli < 200); random starts halt early or never (section 4). Corrected a v1 error. |
| Out-of-sample checks of stored predictions. | #32 A(24) at 1,482,755,066,508 exact; #34 t_8 = 256,552,712,999 exact; #35 t_12 = 71,260,506,280 and t_13 = 1,140,214,473,973 exact (tapes 3^174754 1 3^19 and 3^699041 1 3^21); #16: Pell recurrence now 24 consecutive checks. |
| #27 5-lifecycle test. | 106M writes of 5 in 3e9 steps: max 2 live, max lifetime 22 steps. |

## 2. Revised ranking (highest p(halt) first)

`v1` is the first-version estimate, so you can see what moved. Horizon is the longest run in this chat or the project, whichever is larger.

| Rank | # | p(halt) v2 | v1 | Status / tier | Longest run (steps) | Machine |
|---|---|---|---|---|---|---|
| 1 | #14 | 1 (halts) | 0.06 | HALTS (proved by simulation) | HALTS 4.19e9 | `1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB` |
| 2 | #9 | 0.04 | 0.05 | undecided, T1 | 2.5e11 | `1RB2RA3RB0LA0RA---_2LA4LA1LB0LB5RA1RB` |
| 3 | #21 | 0.03 | 0.035 | undecided, T1 | 4.5e11 | `1RB3LB---0RA0RB2LB_2LA1RA4LB3RB5RB4LA` |
| 4 | #25 | 0.022 | 0.022 | undecided, T1 | 1.7e11 | `1RB3RB5LB3LA5LA---_2LA2RB0LA4RA1RB4LB` |
| 5 | #7 | 0.022 | 0.045 | undecided, T1 | 2.3e11 | `1RB3LA---1LA1RA1LA_2LA0RA3LB4RB5LA3RA` |
| 6 | #2 | 0.015 | 0.03 | undecided, T2 | 2e11 (project: 1e16) | `1RB2LA4RB0LB0RB4RB_2LA5RB3RA0RA3LB---` |
| 7 | #1 | 0.014 | 0.048 | undecided, T2 | 1e13 | `1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA` |
| 8 | #16 | 0.012 | 0.015 | undecided, T2 | 2.9e11 | `1RB0RA0LB4LA4LB4LA_2LA---3LA2RB5RB4RB` |
| 9 | #27 | 0.012 | 0.024 | undecided, T2 | 1.7e11 | `1RB0RB1LA4LA0RB2RA_2LB3RA5LB4LA0LB---` |
| 10 | #8 | 0.012 | 0.025 | undecided, T2 | 8.5e10 | `1RB3RB---5LB5LA4RA_2LA4RA0LB4LA3RA0RB` |
| 11 | #22 | 0.012 | 0.055 | undecided, T2 | 1e13 | `1RB3RB---5RA4LA5RB_2LA0RA4RB4RB3LB3RB` |
| 12 | #31 | 0.011 | 0.017 | undecided, T3 | 1.7e11 | `1RB3RA3LA4LA5LA1RA_2LB1LA---3LA5RB0LA` |
| 13 | #6 | 0.009 | 0.011 | undecided, T3 | 1.7e11 | `1RB3RA4LB---2RA4LA_2LA4RB5RB4LB2LB1RA` |
| 14 | #15 | 0.008 | 0.014 | undecided, T3 | 1.7e11 | `1RB3LB1RA4LA---0LB_2LA5RB0RA5LA2RA1RB` |
| 15 | #18 | 0.008 | 0.012 | undecided, T3 | 1.7e11 | `1RB0RB3LB5RA1LB---_2LA3RB3LA4LB0RB2RA` |
| 16 | #13 | 0.006 | 0.018 | undecided, T3 | 2.1e17 | `1RB3RB5RA1LA2LA4RA_2LA5LB4RB---3RA4RA` |
| 17 | #3 | 0.006 | 0.008 | undecided, T4 | 5.5e10 | `1RB2LA0RB1RA5LA3LA_1LA4LA3RA---5LB1LA` |
| 18 | #30 | 0.005 | 0.007 | undecided, T4 | 1.5e11 | `1RB3LA4RA1RB5LA0LA_2LA5RB4RB3RA---0LB` |
| 19 | #4 | 0.004 | 0.006 | undecided, T4 | 2.1e13 | `1RB5RA5LB2LB---0RB_2LB3LA0RB4RA1LB3RB` |
| 20 | #5 | 0.004 | 0.0044 | undecided, T4 | 1.4e11 | `1RB3LA4LA0RA2RB2LA_2LA---2LB1RA5RB2RA` |
| 21 | #19 | 0.0035 | 0.0055 | undecided, T4 | 4e10 | `1RB3RB4LB0RB1RA---_2LA5LB3LA2RB3LB4RA` |
| 22 | #10 | 0.0035 | 0.005 | undecided, T4 | 9.3e10 | `1RB0RB5LA4RA3LA2LA_1LB2LA3RB2RA---4RB` |
| 23 | #32 | 0.003 | 0.004 | undecided, T4 | 1.48e12 | `1RB2LA1LA4LB2RB---_2LA5LA3RB5RB3RA4LA` |
| 24 | #34 | 0.003 | 0.0038 | undecided, T4 | 2.6e11 | `1RB3RA4LB5LA1RB3RB_2LA---5RB3LB1LA4RA` |
| 25 | #20 | 0.003 | 0.0048 | undecided, T4 | 3.9e10 | `1RB3LA0LA0RB1RA2RB_2LA5LA4LA4RA0LB---` |
| 26 | #23 | 0.003 | 0.0046 | undecided, T4 | 8.5e11 | `1RB5RA3RB2RB0LB---_2LB0RA3LB4RB3LA5RA` |
| 27 | #35 | 0.0022 | 0.0042 | undecided, T5 | 1.7e11 | `1RB2RB1RB3LA0LA---_2LA5RB3RB4LB2LB3RA` |
| 28 | #11 | 0.002 | 0.0024 | undecided, T5 | 2.2e11 | `1RB0RA3RB4LB5RB0LA_2LA3RB1LA4RB2LA---` |
| 29 | #12 | 0.0018 | 0.0022 | undecided, T5 | 1.6e11 | `1RB3RA1LB1RB5RB---_2LA2RB4LA2RB3LA4RB` |
| 30 | 77045 | 0.0018 | 0.002 | undecided, T5 | 6.5e10 | `1RB5RB2LA4RA5RA1LA_2LB3RA2LB------4LA` |
| 31 | #33 | 0.00080 | 0.00080 | proven non-halting (proof-draft) | 4.6e10 | `1RB2RA3LB4LB---2LB_2LA5RB1RA1LB1LA1LA` |
| 32 | #24 | 0.00060 | 0.00060 | proven non-halting (proof-draft) | 5.3e12 | `1RB3RB---0LB1RA4LB_2LA5RA1LB4LB2RA1LA` |
| 33 | #17 | 0.00055 | 0.00055 | proven non-halting (proof-draft) | 1e9 | `1RB3RA4LA0RB5RB4LB_2LA1RB4LA---5RB2LA` |
| 34 | #28 | 0.00050 | 0.00050 | proven non-halting (proof-draft) | 1e13 | `1RB3RA1LA4LA5RB1RB_2LA2RB3LB2RB5RA---` |
| 35 | #26 | 0.00040 | 0.00040 | proven non-halting (proof-draft) | 1e13 | `1RB3LB5LB4LA1LB1RB_2LA4RA3RB2LB2RA---` |
| 36 | #29 | 0.00030 | 0.00030 | proven non-halting (proof-draft) | 1e12 | `1RB3RA4LA1LA5LB0LA_2LA1RB---2LA1LB5LA` |

Sum over the 29 undecided machines: **0.28 expected halters** (independence assumed; about 25% that at least one of them halts). #14 is counted as resolved, not in this sum.

## 3. New discriminator: how long does the halt symbol live?

`symlife` runs the machine one cell at a time and records, for a chosen symbol, how many steps each written cell keeps it before it is overwritten. A halt needs a specific state to read that symbol, so a symbol that is born and killed within a fixed handful of steps at the head can only matter in a finite number of local contexts, which is the shape of a provable lemma. A symbol that persists for millions of steps and builds up on the tape gives no such handle. Results (2e9 steps unless noted; 1e9 for the counters):

| Group | Machines (symbol, halt cell) | What was measured |
|---|---|---|
| Strictly local (fixed lifetime) | #2 (5, B5), #8 (2, A2), #15 (4, A4), #18 (5, A5), #20 (5, B5), #7 (2, A2) | every write lives exactly 2 steps (#2, #8, #15, #18, #20) or exactly 4 (#7); max live 1; 25,916 to 250M writes |
| Bounded (small max lifetime) | #27 (5, B5): 22; #31 (2, B2): 28; #35 (5, A5): 26; #12 (5, A5): 96; #11 (5, B5): 122; #30 (4, B4): 216; #10 (4, B4): 708 | 10^6 to 10^8 writes each; max live 1 to 36 |
| Almost never written | #19 (5, A5): 11 writes, lifetime <= 6; #23 (5, A5): 1 write, never erased | consistent with the rigorous reduction already in the project for #23 |
| Long-lived, builds up on tape | #1 (1), #9 (5), #14 (4), #16 (1), #21 (2), #22 (2), #25 (5), #13 (3), #6 (3), #3 (3), #4 (4), #5 (1), #32 (5), #34 (1), 77045 (3, 4) | lifetimes to 1e6-1e9; up to 210 (#9), 1,526 (#25), 8,503 (#14) live at once; counter machines show the doubling-histogram signature |

Caution: #14 sits in the long-lived group, which is where the machine that actually halted came from. Bounded lifetime is evidence of a local mechanism, not a proof, and the long-lived counters (#32, #34, #35, #4) have exact laws that outweigh it. The measure was used to order within tiers, not to overrule exact laws.

## 4. Two bimodality tests

**#22.** Synthetic tapes `0 2 3^a 4^b 2` (head in A on the left blank). Grid a = 1 mod 3, a <= 49, b <= 49: 388 of 816 points with b >= 2 (48%) halt, so a = 1 mod 3 alone does not protect. Random sample (a up to 300, b 2..300): 1,124 of 1,500 halt (75%); of the 376 survivors, 373 have a standard image and **all 373 images survive** (a pure random model predicts about 25% survival), 3 images are the b=0 reset type. Reset tapes `[B:0] 3^3 4^a 2`: 129 of 199 synthetic a halt, but all six real reset values tried (a = 151, 172, 298, 313, 433, 2590) survive. Reading: halting points exist everywhere in the neighbourhood of the orbit, yet images of survivors never land on them. That is what a hidden closed domain (the #29 parity phenomenon) looks like; it is not what a chaotic orbit looks like. No formula for the domain was found, so this is evidence, not a proof.

**#1.** Synthetic tapes `0 3^x 4^e 5^y` (head in A on the left blank, x+y = 130). 250 random starts to 1e10 steps: 54 halt, **all before step 1e7**; the 196 survivors have **0 halts between 1e7 and 1e10**. The early hazard measured 0.13 per e-fold of the return count; carried forward it predicts about 50 further halts. So random tapes either fall off early or never: the system has a forward-invariant non-halting set, and the real orbit (17,102 returns, x+y growing by 1 to 4 per return, no halt to 1e13) is in it. This replaces the v1 argument. The v1 claim that the project's 'halting-line' heuristic predicted several hits by n = 2,440 was wrong: the random-orbit estimate is about 0.5 to 1 hit up to n = 17,000, so zero hits was expected and carried no information.

## 5. Per-machine notes (v2 evidence, then the v1 reasoning)

### Resolved: halts

**1. #14** (p = 1 (halts); v1 0.06). **New:** RESOLVED: HALTS. fastsim, its naive engine and an independent simulator (symlife.c) all give halt at step 4,192,172,638 with state B reading a 4 (B4). Width at halt 57,617 (-56,737..+879), 56,737 left records, 879 right records. The catalogue's last check was 1e9 steps (zoology run 3e9), so the halt sat about 1.4x beyond the longest run. Usage at halt: A5 77,356, B4 never read before the last step. Mechanism (table only, not analysed further): the symbol 4 is written only by B2 (4RB), so the halt is state B arriving on a previously written 4.

### Tier 1: lawless or non-local halt symbol, same class as the machine that just halted

**2. #9** (p = 0.04; v1 0.05). **New:** Run to 2.53e11 steps (100x the old horizon), no halt, A5 unread. Halt symbol 5 is long-lived and abundant: 2.68M writes in 2e9 steps, lifetimes up to 6.5e6 steps, up to 210 live 5s at once, so there is no local safety structure. Now the highest undecided machine: lawless, history-like, structurally the same class as the one that just halted (#14).
_v1 reasoning:_ Difficulty 7.8. Exact period-6 left skeleton [9,7,1,3,X,Y] and period-4 right skeleton [1,3,X,Y], but X,Y carry irregular excess terms (80-135k) at irregular positions, i.e. a history-like word. Only 1e9 steps checked; 132 FAR abstractions all fail; no law, no halt-cell reduction.

**3. #21** (p = 0.03; v1 0.035). **New:** Run to 4.49e11 steps (22x), A2 unread. Halt symbol 2 is a counter-like digit (333M writes in 2e9 steps, lifetimes up to 4e8, 32 live at once): non-local. Unexplained residue d_n still open.
_v1 reasoning:_ Exact doubling skeleton for right-record gaps (c*2^floor(n/2)+d_n, c in {18,24}) with a bounded, odd, unexplained residue |d_n|<=31 over records 11..57. Return-from-snapshot tests show the next record depends on at least 40 cells of an irregular word, and tapes modified in that word reach the halt cell A2, so halting is one corrupted word away. Log width and a clean skeleton make a Collatz-style chaotic map less likely than for T1, but the project notes say it cannot be excluded.

**4. #25** (p = 0.022; v1 0.022). **New:** Run to 1.72e11 steps (2x), A5 unread. Halt symbol 5 is non-local (286M writes in 2e9 steps, up to 6,941 live at once, lifetimes to 3e6).
_v1 reasoning:_ Sqrt width, periodic zones (121)^j and (324)^k round an irregular word over {0..5}; ~23,000 periodic blocks; A5 never read to 8.1e10. No gap law, no halt-cell reduction, FAR and frontier tools not run. Slightly lower than #27 only because the zone shapes at records are rigid (right tapes all end (121)^j 1 4 2 2 2 1 4 1 0).

**5. #7** (p = 0.022; v1 0.045). **New:** Run to 2.28e11 steps (75x), A2 unread; rare transitions still firing at sqrt rate (A5 1.1e5, B5 5.3e4). Halt symbol 2 is local: every one of 14,940 writes lives exactly 4 steps (max live 1), which is a real structural reduction. Kept above Tier 2 because it is a sibling of #14 (two-sided bouncer with chaotic right tail).
_v1 reasoning:_ Difficulty 7.8. Both edges sqrt(t). Right gaps (1, X_k) with X_k ~13.36(k+1) or ~26.7(k+1), branch chosen by an irregular 1/2 sequence that is not Sturmian; X_k is not linear on either branch (residual +-290). Left gaps rise by ~12 with bounded second differences, a mild regularity. 3e9 steps, 49 FAR closures all reach A2, no law.

### Tier 2: partial structure, one specific open event, or strong but unproved closure

**6. #2** (p = 0.015; v1 0.03). **New:** fastsim reaches only 2.0e11 steps (k=516k, 6 left records): same as the project's notes, no halt. Halt symbol 5 (B5) is strictly local: all 25,916 writes in 2e9 steps live exactly 2 steps, max live 1. Prefix-exhaustion event (k~1e9-1e13) still not reached; a collapsed simulator is needed and was not rebuilt this session.
_v1 reasoning:_ Highest-horizon evidence of any undecided machine (collapsed simulator, validated exactly against the full run, to ~1e16 steps) but with a specific unresolved event: the fixed 50-cell prefix P began to be consumed at k~1e7 and its exhaustion (est. k~1e9-1e13) has not been reached or analysed. A finite resource running out is the classic way a long-regular machine changes behaviour, and only 6 left records exist at 3e9 steps (the tower-suspect fingerprint of proven #28). Counter-evidence: block sizes 40/60/90 agree through k=2.3e7 and nothing has ever read B5.

**7. #1** (p = 0.014; v1 0.048). **New:** Run to 1e13 steps (333x), 17,102 left records, B1 unread. Return map: x' = 9x/4 + 4 on the x=0 mod 4 branch (expanding, folded), x+y grows by 1-4 per record. CORRECTION to v1: the 'avoidance of halting lines' is not evidence by itself: a random-orbit model predicts ~0.5-1 line hits up to n=17k, so zero hits is expected; v1's statement that it predicted several was wrong. New decisive test: 250 random synthetic starts (x+y=130): 54 halt, all before step 1e7; the 196 survivors then show 0 halts from 1e7 to 1e10 although a constant per-e-fold hazard (0.13) would predict ~50. So random tapes either halt early or never: the dynamics has a forward-invariant non-halting domain that the real orbit lives in. No modular obstruction found (moduli <200).
_v1 reasoning:_ Best-understood of the chaotic group: return map (x,e,y)->(x',e',y') is piecewise affine with period-4 residues, tape 3^x 4^e 5^y at left records, 2,440 returns, 3e10 steps. The halting configurations of the map are explicit (lines x-2y=2e-1 and x=8y+8e plus sparse points), and the project's own heuristic (c/T hit chance per return, summing like ln n) says a hit cannot be excluded. Against halting: 2,440 returns with no hit although the naive heuristic predicts several, and no linear modular invariant (M<=30) separates the orbit from the halting set, so the avoidance is real but unexplained. Cubic width with non-quasi-polynomial records, same fingerprint as #22.

**8. #16** (p = 0.012; v1 0.015). **New:** Run to 2.86e11 steps (5x). Pell recurrence T(n+2)=2T(n+1)+T(n)+d(n) now holds for 24 consecutive checks (records 1..28) with d(n+2)-d(n) = -12 exactly (two more records predicted before simulation). B1 never read. The halt symbol 1 is persistent (47 writes in 1e9 steps, lifetimes doubling up to 3.3e8), so safety still needs an invariant.
_v1 reasoning:_ Tiny tape (-27..26 after 6e10 steps), Pell-type recurrence T(n+2)=2T(n+1)+T(n)+d(n) fitted on only 22 records (last five predicted before simulation). The halt symbol is physically on the tape: the unique 1 sits at the left edge and is created and erased by sweeps, and no invariant says B never meets it. Run-length acceleration does not compress it, so there is no macro structure yet. Empirical evidence only.

**9. #27** (p = 0.012; v1 0.024). **New:** Run to 1.68e11. Key new fact: tracked symbol 5 over 3e9 steps: 106,161,456 writes, all erased, max 2 live, MAX LIFETIME 22 STEPS (106,151,783 live 2-3 steps, 9,672 live 8-15, 1 live 16-22). So the 'stranded 5' case (B2 then B0) always resolves within 22 steps: bounded, finite-state-looking. Dense tapes at 29 sampled times to 1e10 held no 5 except one transient.
_v1 reasoning:_ Sqrt both sides, irregular word and hierarchical zones; nothing proved. Useful structural facts: 5 is written only by B2 and consumed only by A5, B2 = A5 = 3,515,430,982 exactly at 1e11 steps, and the cell left of a fresh 5 is 1 in 175,977 cases versus 0 in 388. The 388 cases leave a 5 on the tape, and halting needs a left-moving B or a right-moving A to meet one of those stranded 5s. No invariant excludes that. Longest clean horizon (1e11) among the B2 group.

**10. #8** (p = 0.012; v1 0.025). **New:** Run to 8.5e10. Halt symbol 2 is strictly local: all 250M writes in 2e9 steps live exactly 2 steps (max live 1). The unexplained part (glitch hierarchy of right gaps) is not the halt mechanism.
_v1 reasoning:_ Log-width left counter (group bases ratio -> 144) driving a sqrt right bouncer. Right gaps are 8n plus a 13-triple motif with hierarchical glitches and phase slips from triple 38; no exact law for the bases B_n or the glitches. 9e10 steps, A2 never read, 49 FAR closures reach it. Empirical only, but the glitch hierarchy looks ruler-like, which usually means a counter, not chaos.

**11. #22** (p = 0.012; v1 0.055). **New:** Run to 1e13 steps (33x), 17,121 left records, A2 unread. Closure evidence: every left record is `0 2 3^a 4^b 2` except 9 (resets); a = 1 mod 3 at all 17,112 standard records (a mod 9 in {1,4,7}); b=1 never occurs although b=2 recurs; resets (a,0)->(3,a) at records 1, 59, 99, 867 and none since. Of 1,500 random synthetic (a=1 mod 3, b in 2..300) tapes 75% halt, but all 373 images of the survivors survive (expected ~25% if independent) and all 6 real reset values survive (65% of synthetic reset tapes halt). The non-halting set looks forward-closed, #29-style; no proof and no invariant formula found. a+b-3n stays in [-214,106].
_v1 reasoning:_ Shortest horizon in the whole catalogue (3e8 steps). Left records are 0 2 3^a 4^b 2 with an irregular (a,b) orbit and a piecewise-affine return map F(a,b) with no formula. A concrete halting context is known and close to the orbit: synthetic b=1 tapes reach A2, and the orbit does pass through b=0 at the reset events (a,0)->(3,a). Counter-evidence: a=1 mod 3 in 348/351 records and b=1 never occurs, which hints at a hidden mod-3/parity invariant of the #29 kind. That hint is the main reason it is not ranked first.

### Tier 3: one side exact, halt symbol local or rare

**12. #31** (p = 0.011; v1 0.017). **New:** Run to 1.73e11. Tracked symbol 2 (the halting precursor): 18,121 writes, max live 1, max lifetime 28 (18,120 live 4-7): local.
_v1 reasoning:_ Rotor-router counter (cells cycle 1->3->4->5->1, exits R,L,L,R). Left record times have ratio -> 2.148 but obey no fixed-order linear recurrence (order<=13) and carry irregular +-15 corrections, so the law is open. Halting needs B to enter moving right onto a 2; only B0 writes 2 and no 2 is on tape at any left record checked (n=8..33). Rotor-router odometers are usually well behaved, which keeps this below the chaotic group despite difficulty 6.8.

**13. #6** (p = 0.009; v1 0.011). **New:** Run to 1.74e11 (1.5x), A3 unread. Halt symbol 3 is rare and long-lived (8 writes in 2e9 steps, lifetimes up to 4.1e8).
_v1 reasoning:_ Right-record stable gaps G_j = 147*2^(2j-1) - 112*2^j + 45 match 105 of 105 gaps to 1.2e11 steps; row starts a_m obey a recurrence with period-4 constants. Y_m and the per-row corrections rest on 2 points per residue class. Hierarchical counter-driven bouncer with a log-ish right edge, so likely a counter in disguise. A3 never read.

**14. #15** (p = 0.008; v1 0.014). **New:** Run to 1.71e11 (170x), A4 unread. Tracked symbol 4: 55.6M writes in 2e9 steps, every one lives exactly 2 steps, max live 1: local.
_v1 reasoning:_ Exact right-gap pattern (9,1,Y_k,1) over 10,000 pairs with Y_k=36k+R_k and a bounded quasi-periodic R_k (-23..165). Strong local structure: symbol 4 has a single writer A3 and lifetime exactly 1, at most one live cell, and in the real run A3 always has 0 on its left and 2 on its right (6e6 steps). That is a nearly complete halting reduction but not an inductive one (the k-window closure of 'A3 has 0 on its left' fails for k<=8). Horizon only 1e9.

**15. #18** (p = 0.008; v1 0.012). **New:** Run to 1.68e11 (170x), A5 unread. Tracked symbol 5: 7.2M writes, every one lives exactly 2 steps, max live 1: local.
_v1 reasoning:_ Self-similar words 3^(2^a) 2 4^(2^(a-1)) and ruler-like gaps (17 at even index, 45 + level term at odd index, verified on 2,048 events). A single 5 exists at any time and is erased two steps after it is written; halting needs A to read a 3 whose right neighbour is 0,1,3 or 5, and in the real run that neighbour is 2 or 4 (equally often). Fractal self-similarity is a signature of a counter, but the 'marker lemma' is not inductive for k<=10.

**16. #13** (p = 0.006; v1 0.018). **New:** Run to 2.14e17 steps (4 million times the old horizon; 1e13 took 0.7 s), no halt, B3 unread, still exactly 6 left records (left edge -6 since step 1,328) and width 4.6e8 (exponent 0.500). Rare transitions have not fired since the start: A0=8, B1=6, B4=2, B5=2 are the same at 1e15, 1e17 and 2e17. Tower fingerprint cannot be excluded by simulation (a #28-style second level could sit at astronomical size) but the machine is in a steady regime.
_v1 reasoning:_ Right side is exact: a gap generator with a 2-adic correction 2*v2(k) fits all 223,604 gaps and 27,950 block boundaries to 5e10 steps. The unknown is the left side: left edge frozen at -6 since step 1,328 with 6 left records, i.e. the tower-suspect fingerprint. If a second level exists, a first left record could trigger the unseen part. A4 and B2 account for 99.99% of steps.

### Tier 4: exact laws, proof not closed

**17. #3** (p = 0.006; v1 0.008). **New:** This session only reached 3.4e10 (counter engine shares CPU); law still verified to n=10 only. T(11) = 879,609,301,709 not tested. Halt symbol 3 is a long-lived digit (111M writes in 1e9 steps, lifetimes up to 4e8). A4 and A5 used 8 times each.
_v1 reasoning:_ Exact T(n)=(16^n-1140n+2304)/20 with tape 0 2^(4n-5) 4, but only n=2..10 (9 terms) verified, which is the thinnest exact law among the counters. 3s are present everywhere on the tape and B3 (halt) is not excluded by any invariant; k-gram FAR fails in all 24 combinations. Base-16 digit-pair counters are routine, which keeps it in the low tier.

**18. #30** (p = 0.005; v1 0.007). **New:** Run to 1.48e11, B4 unread. Halt symbol 4 bounded: 89M writes in 1e9 steps, max lifetime 216, max 36 live.
_v1 reasoning:_ 47 exact left records (to 1.41e11 steps), tape family F(k)=0 3^k (23)^(k-3) 2 0232 with F(k)->F(k+1) in 34F_{k-1}+22F_{k-2}-9 steps checked to k=33. Razor edge: 0 3^k (23)^j 2 0232 halts for every j != k-3, so correctness depends on one balance invariant. An orbit that holds such a balance for 47 levels is strong evidence the balance is exact, but it is the single point of failure.

**19. #4** (p = 0.004; v1 0.006). **New:** fastsim alone reached 2.09e13 steps in 200 s (the project reached 6.7e13 with its collapsed simulator), width 4.57M, 2,425 left records, A4 unread. Halt symbol 4 is a long-lived counter digit (up to 136 live).
_v1 reasoning:_ Left record times and right extents are an exact period-9 quasi-polynomial over 3,244 records to 6.7e13 steps (the largest exact-law horizon among undecided machines) and the collapsed simulator matches the full run at every checkpoint. 4s occur in the counter region so 'A never reads 4' is unproved. Likely decidable by a #24-style macro table.

**20. #5** (p = 0.004; v1 0.0044). **New:** Run to 1.43e11 (5x), B1 unread, 47 left and right records. Halt symbol 1 long-lived (lifetimes to 3e8).
_v1 reasoning:_ T(n)=10F(n)+14F(n+1)-9n-12 exact on all 39 records, tape 0 3^n 4^(n-1), sub-configuration chain gaps 11,21,35,59,... identical for n=4..20. A Fibonacci-type counter with a clean first-arrival structure; B1 never read.

**21. #19** (p = 0.0035; v1 0.0055). **New:** Run to 4.0e10, A5 unread. Halt symbol 5 is written only 11 times in 1e9 steps, lifetime <= 6: almost never present.
_v1 reasoning:_ Exact 13-state return map (n += 20 per period) verified for all cycle states and n<=47, and records 36-42 were predicted before they were simulated. Some synthetic prefixes do halt (3240 with n=1), so a reachability invariant is required. Nested counter with log width, same structure as proven #17.

**22. #10** (p = 0.0035; v1 0.005). **New:** Run to 9.3e10, B4 unread. Halt symbol 4 bounded: 250M writes, max lifetime 708, max 26 live.
_v1 reasoning:_ U_k=10*4^k-8k^2-6k-10 (5 fitted, 11 out-of-sample, k<=16), left-end visits exactly 4^k-1 for k<=9. The pumping grammar replays only 34,815 of 3,000,063 events before hitting a two-parameter carry zone, so its carry rule is the least understood of the frozen-end counters.

**23. #32** (p = 0.003; v1 0.004). **New:** The stored prediction was tested: at t = (21*81^6-69)/4 = 1,482,755,066,508 the real orbit is in state B on tape `1 3 3 (23)^24 0` = A(24) exactly (fastsim --at --dump), 5,682 s run, A5 unread (usage has no A5). That is the first exact check beyond the m<=13 range of the macro law (j=6 of the A(4j) chain). Halt symbol 5 is a long-lived digit (83M writes in 1e9 steps, lifetimes to 2.6e8), so the prefix invariant is still the missing piece.
_v1 reasoning:_ Exact three-rule law A(m)->B(m)->C(m+1)->A(m+4) verified for m<=13 and t=(21*81^j-12j+3)/4. Prefixes 135 and 155 halt, so a prefix invariant carries the whole result; an explicit prediction (A(24) at ~1.48e12) is waiting to be tested.

**24. #34** (p = 0.003; v1 0.0038). **New:** t_8 = 256,552,712,999 confirmed exactly: left record 11 occurs at that step and the tape is P(37) = `[A:0] 5^37 3 4` (law (896*16^n-191)/15-17n predicted it before simulation). Run to 1.3e11 separately, B1 unread; halt symbol 1 long-lived.
_v1 reasoning:_ P(m)->P(m+4) in 28*2^m-17 steps (odd m) checked naive m<=15 and fastsim synthetic m<=25; arrival times exact for n<=7 only (9 left records). B1 never read; usage of A0, A2, B0, B2 is tiny (15,15,16,1 in 2e8 steps), consistent with a small set of rare carry transitions.

**25. #20** (p = 0.003; v1 0.0048). **New:** Run to 3.9e10, B5 unread. Halt symbol 5: 27.8M writes, every one lives exactly 2 steps.
_v1 reasoning:_ Q(N)->Q(N+2) in 3*2^(N+1)-3 steps for every odd N<=31 and C_n->C_(n+1) in 3*4^(n-1)-1 for n=3..14. Some contexts (suffix 12) reach the halt, so an exclusion argument is needed. Short horizon (1e9) but a complete exact law, difficulty 3.7.

**26. #23** (p = 0.003; v1 0.0046). **New:** Run to 8.54e11 steps (8500x the old 1e8): no halt, A5 unread, left edge frozen at 0, width 49. Symbol 5 is written exactly once (the permanent 5 on cell 1), consistent with the rigorous halting reduction.
_v1 reasoning:_ Only machine with a rigorous halting reduction: after step 35 cell 0 is blank and 5 stays on cell 1, so A5 is reached iff B reads a 4 on cell 2, and B reads only a 2 there (531,437 times). INC proved symbolically for m>=2; OVF checked for k<=12 and 322,858 consecutive visits. Raised only slightly by the short horizon (1e8) and by the parity edge (p=3 with an even 4-block halts).

### Tier 5: frozen-end / replayed counters with out-of-sample predictions confirmed

**27. #35** (p = 0.0022; v1 0.0042). **New:** Two more out-of-sample predictions confirmed exactly: t_12 = 71,260,506,280 with tape 3^174754 1 3^19 [B:0], and t_13 = 1,140,214,473,973 with tape 3^699041 1 3^21 [B:0] (predicted from F(a,b) -> F(a+2^b-1,b+2) and the closed-form step count). Run to 1.72e11 on the real orbit, A5 unread. Halt symbol 5 bounded (max lifetime 26).
_v1 reasoning:_ F(a,b)->F(a+2^b-1,b+2) with an exact step formula checked naive b<=9 and fastsim to b=15; right records t_4..t_11 match exactly. Closed under b->b+2 if the pass law holds. The inner counter word is not abstracted and 'A never enters onto a 5' is unproved (5s are written only by B1 and erased only by B5).

**28. #11** (p = 0.002; v1 0.0024). **New:** Run to 2.24e11 (4x), B5 unread. Halt symbol 5 bounded (92M writes, max lifetime 122).
_v1 reasoning:_ Frozen-left base-3 counter. T(n) exact for n=3..41 (33 out-of-sample); grammar learned from 3e5 steps replays all 797,162 events to 3e7 steps; 689 rule instances x 13 random tails re-run with 0 failures; left-end visit counts are exactly 3^m+1.

**29. #12** (p = 0.0018; v1 0.0022). **New:** Run to 1.60e11 (2.7x), A5 unread. Halt symbol 5 bounded (16.8M writes, max lifetime 96).
_v1 reasoning:_ Frozen-left binary counter, T(n) exact for n=3..61, grammar replays 786,432/786,432 events; A4 and B5 are used equally often (992,419,499 vs 992,419,498) and A5 never, which is a conserved-count structure rather than luck.

**30. 77045** (p = 0.0018; v1 0.002). **New:** Run to 6.5e10, B3/B4 unread; halt symbols long-lived counter digits but the macro-step rules were brute-forced in the project.
_v1 reasoning:_ T(m+2)=3T(m)+14(m+1) for m<=36; macro-step rules brute-forced on all 1,452 counters n=2..11; grammar replays 4,094,337 events with 0 failures on 1,378 re-runs. Rocq draft exists but has not been compiled, so the only reason it is not lower is that nothing machine-checked exists. Shortest horizon of the T5 trio.

### Tier 6: proven non-halting (proof-drafts, not Rocq-verified)

**31. #33** (p = 0.00080; v1 0.00080). **New:** Unchanged.
_v1 reasoning:_ Closed family of pure blocks 1^n, n odd >=17, under seven macro rules; n -> (3n+3)/2 or (3n-7)/2 is unconditional (no free branching), A4 never read since every written 4 is consumed at once by B3. Highest residual risk of the proven set because the rules rest on grid and shape-stability checks rather than symbolic induction, and the map is Collatz-shaped.

**32. #24** (p = 0.00060; v1 0.00060). **New:** Unchanged.
_v1 reasoning:_ Seven macro rules with exact step counts and a parity invariant, closure checked for j<=100,000, closed form matches fastsim at j=2000; the parity edge is demonstrated (rule R3 in the wrong parity halts). Sweep inductions are argued and grid-checked, not symbolic.

**33. #17** (p = 0.00055; v1 0.00055). **New:** Unchanged.
_v1 reasoning:_ Paper proof of a two-mode binary counter with a mod-3 tag invariant, lemmas exhaustive for m<=11 and 3.1M predicted visits equal to the real run. Oldest and most reviewed proof, but not Rocq-verified, and the notes record that earlier reviewers found holes in other drafts.

**34. #28** (p = 0.00050; v1 0.00050). **New:** Unchanged.
_v1 reasoning:_ Five exact macro rules with an r-odd, P in {1,3} invariant; closed system, no rule reads B5; tower-recursive level sizes (s_2=2^257-3). Rules regression-checked on 2,160+ instances and macro orbit equals naive tape at 1,877 boundaries.

**35. #26** (p = 0.00040; v1 0.00040). **New:** Unchanged.
_v1 reasoning:_ Closed cubic cycle X(a,6a)->X(a+1,6a+2)->Y(a,6a+4)->X(a+1,6a+6) with exact step counts; the halting rule R1 for the excluded residue b=1 mod 3 is derived and never entered; algebra checked to a<=200,000 and exact tape confirmed at a=9000 (6.8e12 steps).

**36. #29** (p = 0.00030; v1 0.00030). **New:** Unchanged.
_v1 reasoning:_ Closed superround map C(a,b)->C((a+3b+3)/2,(a-b+1)/2) with a-b odd and a>b, left records t_k=(k+1)^3-3 verified to 1e12 steps and the a-b-even garbage case halts (so the invariant is essential and demonstrated). Cleanest proof in the set: only two sweep lemmas.

## 6. Corrections to v1

* **#1:** the 'avoidance of halting lines' argument and the claim that the heuristic predicted several hits were wrong (section 4). #1 is now Tier 2.
* **#14:** p = 0.06 treated 'no law, 1e9 steps' as a small risk. It halted at 4.2e9. A lawless machine checked to only a few x 1e9 steps deserves a much higher p(halt) than 6%; with hindsight 15-30% would have been fairer for that specific profile, and the same reasoning is why #9, #21 and #25 stay above everything else.
* **#4 horizon** in v1 was quoted from the project's collapsed simulator (6.7e13); fastsim alone reaches 2.1e13 in 200 s. Both are shown.
* **v1 'sum' statement:** 0.54 expected halters and a 43% chance of at least one halt. One did halt, which is consistent with that but not strong evidence for the calibration.

## 7. What would move the ranking next

* **#9, #21, #25 (top three):** run to 1e13 with a collapsed or macro simulator; #9 and #25 are bouncers (fastsim is fast on those, the 200 s caps here were set by CPU sharing), so 1e13 is realistic. Study the right-edge irregular word the way #14's final approach could be studied: replay #14 to 4.19e9 with `--records` and look for what its right word did in the last 1e8 steps, then test the same signature on #7 and #9.
* **#2:** build the collapsed simulator described in its notes and run through the prefix-exhaustion point (k ~ 1e9-1e13).
* **#3:** test T(11) = 879,609,301,709 (about 30 minutes of fastsim) to extend the law past n = 10.
* **#22:** find the invariant: fit the set of (a, b) with image survival on a larger grid (the data is in `map22.json`-style output) and test candidate congruences mod 9, 27 and mod b.
* **#1:** characterise the surviving domain the same way; the fact that random starts halt only early suggests a short finite list of bad residue/size patterns.
* **#16, #27, #31, #8:** try to turn the bounded-lifetime halt symbol into a finite-state lemma (what window around the head can contain the symbol while the machine is in the halting state's predecessor).
* **All:** have the proof-drafts (#17, #24, #26, #28, #29, #33) independently reviewed; they set the floor of the table.

## 8. Caveats

* All probabilities remain my judgement. The new tests changed them by evidence, but there is no fitted model; two assessors would still differ by a factor of about 2 within a tier.
* `fastsim.c` was restored by retyping the project document (873 lines in the notes, a different line count in my copy because of formatting and comments); validated against its own naive engine on all 36 machines at 2e7 steps and on #14 at 4.2e9, not diffed against the project file. Results that matter (the #14 halt) were confirmed by a second independent simulator.
* Runs used the exact engines but at 200 s caps while two or more jobs shared 2 cores, so horizons are CPU-limited, not intrinsic.
* Synthetic-tape tests (#1, #22) probe the return map near the orbit; they are evidence about invariants, not proofs. The #22 sample used budgets of 3e9 steps for survival, so 'survives' means no halt within that budget.
* The symbol-lifetime classes describe runs to 1e9-2e9 steps; a lifetime bound could break later.
* Nothing in this ranking was written to the project at the time; the #14 halt, catalogue entry, `HOLDOUT_14` note and proof-check were then recorded on 2026-10-28 (see FILES.md).

## 9. Reproduce

```
gcc -O3 -march=native -o fastsim fastsim.c -lm          # restored from the project doc
fastsim -n 5e9 --usage 1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB   # status=halt steps=4192172638 halt_read=B4
fastsim --naive -n 5e9 1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB     # same
gcc -O2 -o symlife symlife.c && symlife 1RB3LA1RA1LA0LA0LA_2LA5LB4RB2RB---0RB 4 5e9   # HALT at 4192172638 state B read 4
symlife MACHINE SYMBOL STEPS                              # lifetime histogram of cells holding SYMBOL
fastsim -n 1482755066508 --at 1482755066508 --dump #32     # tape 1 3 3 (23)^24 0, state B
```
`symlife.c` is delivered with this document.

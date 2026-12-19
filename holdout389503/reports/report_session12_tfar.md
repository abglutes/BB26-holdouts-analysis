# Session 12: generalised (two-sided) FAR, pilots only. No sweep launched (2026-12-19)

Status: **pilot phase complete, full-list sweep deliberately NOT run.** No machine was decided in this session; the holdout list is unchanged:
**104,713 decided, 284,790 remain** (STATUS.json unchanged apart from a pointer to this report).

## 1. Brief and outcome
Brief: run a new, optimised sweep on a generalised FAR / derivative decider (not another lfar), iterate and pilot in detail, choose an efficient sweep
(max 100 h; more decisions per hour better), follow sweep conventions, report, update repo and project.
Outcome: five FAR-derivative decider families were built (all in `tools/bbx/tfar.cpp`), piloted on **41,000 distinct random leftovers** (disjoint tuning and
validation sets) and compared with each other. **All decided 0 leftovers.** The best setting, run on 32,000 untouched leftovers, gave 0, so the 95% upper bound
on its yield is 3/32,000 = 0.0094%, i.e. at most ~27 machines on the whole list for ~14.6 core-h: **< 1.8 decisions per core-hour (< 3.7 per wall hour on 2 cores)**.
That is below the project's 5/hour floor (stop rule from sessions 8-11, `approaches_and_workflow`: "measure yield vs cost before launching"), so no sweep was launched.
A 100 h sweep of a decider whose pilots say ~0 would have produced nothing, so the compute was not spent.

## 2. The deciders (all verified by the same exact closure)
Two-sided FAR: DL = DFA over the tape left of the head (read from the far left), DR = DFA over the tape right of the head (excluding the head cell, read from the far
right towards the head). Abstract configuration (dL, q, s, dR); abstract step relation: right move `(dL,q,s,dR) -> (DL[dL][w], q2, s', dR')` for every
`DR[dR'][s']=dR`; left move `(dL,q,s,dR) -> (dL', q2, b, DR[dR][w])` for every `DL[dL'][b]=dL`; start `(0,A,0,0)` with `delta[0][0]=0` on both sides. If the forward
closure never reaches a halting cell the machine never halts. One-sided FAR is the special case |DR| = 1. Certificate = the two total DFAs (`dfaL=`, `dfaR=` in the TSV).
Independent checker `tools/bbx/verify_tfar.py` (plain sets, brute-force preimages, no shared code).

| family | how the DFAs are obtained | flag |
|---|---|---|
| T-learned | lfar's learner (Myhill-Nerode, window W, history h) run once per side, all (DL, DR) pairs cheapest first | `--levels` |
| T-fill | unobserved transitions completed by sink / self / zero / k-th most similar state | `--fill` |
| T-search | conflict-driven completion: holes assigned on demand inside one closure pass, counterexample path bans its latest assignment | `--search --K` |
| T-window | fixed context windows (started bit + last m cells), no learning, no sampling | `--window --nolearn` |
| CR-FAR | counterexample-guided context-tree refinement (split the shallowest leaf on the halting path), cascaded to keep the DFA deterministic | `--cegar --cnmax` |

## 3. Pilots (`tests/T1_tfar_tuning/`)
Sets (shuffle seed 20261219 of the 284,790 undecided ids): PA = positions 0-2,999 (tuning), PB = 3,000-14,999, PC = 15,000-40,999 (validation, never used to tune).
| id | setting | sample | machines | N | ms/machine |
|---|---|---|---|---|---|
| P1 | levels 16:6,28:12,48:18 | PA 1500 | 1500 | 0 | 65 |
| P2 | levels 48:6,48:12,48:18,64:9 | PA 1500 | 1500 | 0 | 111 |
| P3 | 48:18,32:8 + fill sink,self,zero | PA 1500 | 1500 | 0 | 61 |
| P4 | period 2,3,4 (48:18) fill sink,self | PA 1500 | 1500 | 0 | 106 |
| P5 | levels 24:8,24:12,36:12,36:18,48:24 | PA 1500 | 1500 | 0 | 95 |
| P6 | 48:18 + conflict-driven completion (100 passes, K=3) | PA 400 | 400 | 0 | 67 |
| P7 | 48:18 + similarity fills s0,s1,s2 | PA 400 | 400 | 0 | 77 |
| P8 | 64:24,96:36,128:48 + completion (100, K=6), nmax 400 | PA 1500 | 1500 | 0 | 375 |
| P9 | window DFAs m<=4 (started bit), no learning | PB 12000 | 12000 | 0 | 2 |
| P10 | CR-FAR (300 it, 250 states), no learning | PA 1500 | 1500 | 0 | 5 |
| P12 | levels 24:8,36:12,48:18 + fill sink,s0 + completion (150, K=8) | PB 6000 | 6000 | 0 | 179 |
| P11 | same setting as P12 (frozen "best") | PC 26000 | 26000 | 0 | 185 |
Also (not in the table): single pair 48:18 on PA 3,000 -> 0 (51 ms); k-tails mode (`--levels=..:1`) ~1.9 s/machine, aborted after 475 machines with 0 (too slow;
the one-sided k-tails pilot of session 10 was also useless); CR-FAR with 700 / 1,500 states per side on 100 known-provable machines -> 0 (80 s for the 1,500 run).

## 4. Findings
1. **Leftovers are growing-tape machines.** In P5, 86.5% of leftovers exceed the 48-cell window within a median of 2,536 steps; 95% have a learnable DFA on both sides
   (nmax 300), 5% do not. The DFAs are therefore learned from a short growing prefix.
2. **Failure is completion, not coarseness (diagnostic, unsound mode `--diag`).** With unobserved transitions *dropped*, the closure never reaches a halting cell for
   264/264 (48:18), 392/397 (16:6) and 341/344 (28:12) of the machines that have a DFA on both sides. So the learned DFAs are not too coarse; the sink fill makes the closure
   leak (a sink on the right makes every head symbol possible). Monotonicity prunes: a DFA pair whose dropped closure already halts cannot be completed at all.
3. **But no completion exists in this family.** Similarity fills (P7), and the conflict-driven completion with a pass budget of 100-400 and *all* states as candidates
   (K=400, runs ended by candidate exhaustion after 3-264 passes) found nothing. The search is sound-by-reverification and works: with plain pairs disabled it rediscovers a
   proof for 300/300 machines that plain tfar proves (L1 sample). It is a heuristic (nogoods are unconditional, so it is incomplete), but 0/41,000 plus exhaustion says the
   learned structure simply does not contain a safe pair.
4. **Two-sided learned pairs are not a superset of one-sided lfar in practice.** On machines lfar proved: tfar re-proves 505/600 of L1 (84%), 72/400 of L2 (18%), 26/63 of L3 (41%).
   lfar's unconstrained right side is more robust than a learned right DFA with holes; and the pairs add nothing on the leftovers lfar already failed.
5. **Fixed windows are too weak** (P9). With a started bit they prove the toy machines (without it garbage beyond the window leaks in through the preimage relation and even
   trivial runaways fail), but 0/600 of L1's easy machines and 0/12,000 leftovers. It is the cheapest decider tried (2 ms) and decides nothing.
6. **CR-FAR with the depth heuristic fails** (P10): 0/100 known-provable machines even at 1,500 states per side. Splitting the shallowest leaf on the halting path grows a
   uniform-depth window; real counterexample concretisation is needed (section 7).
7. **Longer histories and wider windows do not help** (P8, h up to 48, W up to 128; 375 ms/machine), consistent with L3's finding that only h >= 18 helped one-sided FAR and
   that effect is already exhausted.

## 5. Why no sweep
Convention: pilot, freeze, project decisions/core-h, sweep only if it clears the floor (5/hour). Measured: 0 / 32,000 at the best setting (0.0094% upper bound), cost 185 ms/machine
-> 14.6 core-h for the list. Expected decisions: 0, at most ~27. The cheaper families (windows, CR-FAR) cost 2-5 ms but have no evidence of any yield. Order options (predictor-based
ordering of the sweep) were also considered: ordering only helps when some bucket has yield, and the machine features recorded (cfgs distinct, steps to width cap, DFA availability)
show no bucket with a single hit, so there is nothing to order by.

## 6. Soundness (for the code, although it produced no new decisions)
* Known halters: all 7,809 (ids = ledger ids, 0-based) run with the frozen best setting: **0 claimed non-halting** (`hl.tsv.gz`).
* 20,000 random machines (`gen_random_tms.py 2027 20000 0.08`, plain learned setting): 16,993 claimed N, 3,005 H, 2 U. All 16,993 claimed-N replayed directly for 2e6 steps
  (`d2 --steps=2e6`): **0 halted** (16,911 proved by cycle detection, 82 still running).
* Independent checker `verify_tfar.py` on 831 certificates (L1/L2/L3 re-proofs + 300 completion-search certificates): **831/831 OK**. Mutation tests on 400 certificates:
  applied to a different machine: 0 accepted; one DFA entry altered: 30 accepted (sound: the checker re-proves the altered pair; the altered entry is typically off the closure).
* Toy machines (runaway, bouncer, halter, runaway with an undefined cell never reached): learned, window and CR-FAR agree.
Not done: formal verification, second author, a proof that the learned/ranked search is complete (it is not).

## 7. Further avenues (ordered by evidence)
1. **Real CEGAR for CR-FAR**: concretise the abstract halting path backwards (build the real tape consistent with the abstract constraints), split only where that fails; current
   depth-based splitting is the weakest possible heuristic and still blew up at 700+ states on easy machines. The dropped-closure diagnostic says safe pairs of modest size exist
   for ~2/3 of leftovers *as partial DFAs*, so a refinement that is driven by feasibility, not depth, is the best-supported FAR continuation.
2. **Complete completion search** (conditional nogoods / CDCL over the hole assignments) on the dropOK machines; cheap to test on PA (264 of 400 machines at 48:18 are dropOK).
3. **Learn from far longer runs**: 86% of leftovers leave the 48-cell window in ~2.5k steps; sample with hash-life / macro-machine tapes (widths 1e3-1e5) and learn on blocks.
4. **Counter-aware (weighted) automata**: only family that can express the quadratic/cubic bouncer structure; large engineering.
5. **Certificate transfer** of the ~82k L1/L2/L3 DFAs to structurally similar leftovers (`tclose` makes this a ms-level test per pair).
6. Open items with higher upside per hour remain in the main README (big-exponent arithmetic in rulep2, growing-shape lemmas, formal verification).

## 8. Lessons
* Learned-FAR is exhausted on this list in both one- and two-sided form; the lesson of L1 -> L3 (cost per decision up 10x each pass) held to its limit: 0.
* The diagnostic that separates "too coarse" from "needs unseen transitions" (drop unobserved transitions, unsound, never reported) is worth keeping for any learned-automaton decider.
* A started-bit (blank-only state) is essential for finite-context abstractions on a tape with an infinite blank tail.
* Pilot sizes: a yield of 1 in 10,000 is already above the floor at ~60 ms/machine, so ruling a family out needs ~30,000 untouched machines, not 1,500. Tuning set (PA) vs untouched validation (PC) was kept separate.
* Harness: `setsid` background jobs are not waited for by `wait`; poll a `DONE` marker instead (`pilot_run.sh` + `prun.log`).

## 9. Files
`tools/bbx/tfar.cpp` (decider, all modes), `tools/bbx/verify_tfar.py` (checker), `tools/bbx/setup.sh` (builds tfar), `tests/T1_tfar_tuning/` (id sets PA/PB/PC, pilot results, soundness results, `pilot_run.sh`, `pilot_table.md`).
Resume: `bash tools/bbx/setup.sh /home/claude`; pilot: `tests/T1_tfar_tuning/pilot_run.sh NAME IDS <tfar args>` (2 parts in parallel; run under `nohup setsid`).

# R1_rulep tuning and soundness runs (session 8). Not sweeps; nothing here is counted on its own.
Scripts were run from a scratch directory holding `rulep`, `verify_rulep.py` and id lists; adjust paths to re-run.
`run.sh NAME IDS ARGS` = 2-worker pilot + verification; `union.py` = greedy union of pilots by decisions/CPU-s.

## Pilot ladder on one sample of 2,000 holdouts (decided, CPU ms/machine)
| variant | decided | ms |
|---|---|---|
| first port, blocks 1,2,3 + sub-rule discovery inside proofs | 61 | 112 |
| sub-rule discovery off | 68 | 39 |
| closure repair loop (6 retries): lower base / coarser step / extra variable | 64 | - (no machine gained) |
| frontier anchors only | 72 | 31 |
| union of block size x alignment offset, k<=6 (21 runs) | 78 | - (offsets added nothing) |
| cascade 4,2,12,6,8,3, ops 20000, work 150000, blocks 60 (FROZEN) | 81 | 53 |
| same, ops 10000, work 100000 | 74 | 26 |
| same, ops 20000, work 60000 | 78 | 48 |
Truncated-shape ("local") rule discovery, generalisation threshold, history depth and rule cap made no difference
to the decision count.

## Fresh sample of 10,000 (not used for tuning)
Frozen setting: 371 (3.71%), 61 ms. Adding single runs of k=1,5,7,9,10,11: +8 only (about +90% time).
Long budgets and all sizes (ops 1e5, work 2e6, blocks 150), first 1,135 machines: 53 vs 48, at ~15x the time.

## Soundness
* 7,766 known halting machines: 0 claimed non-halting (`run.sh halters`).
* 20,000 random machines: 19,932 certificates, all pass the checker; all 4,595 H halt and none of 15,337 N halts
  within 3e5 direct steps (`sim.cpp`, `xcheck.py`).
* Halting step counts (`steps_rulep.py`): 4,595 random halts match direct simulation (these use no rules,
  `stest.py`); rule summation checked on 82 certificates / 5,888 rule applications against direct tape
  state (`stest2.py`).
* Mutation test (`mutate.py`, 371 certificates): all mutants of other-machine, flipped-table, rule delta, rule minimum
  and dropped-op kinds rejected; 3/371 closure step and 2/371 closure base mutants accepted (they still satisfy the
  membership and closure conditions).
* The checker caught a real prover bug during development: repaired closure bases were missing from certificates.

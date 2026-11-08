# Cross-machine halting equivalences (#1-#45, 77045)

Question (2026-11-08): does any analysed machine halt iff another halts, so results could transfer?
Script: `python3 tools/equiv.py` (pure Python, ~1 min). Result: **no such relation exists among the 46 records.**

| test | what it would give | result |
|---|---|---|
| A. canonical form under mirror + the 120 nonblank symbol permutations | isomorphic machines (identical behaviour) | 46 distinct classes, none merge |
| B. static symbol quotient phi (phi(0)=0, 6^5 maps, both mirror settings, all ordered pairs incl. self): every defined cell of M1 maps onto the matching cell of M2 and every halt cell of M1 onto a halt cell of M2 | M1 halts => M2 halts and M2 non-halting => M1 non-halting | 0 non-trivial maps |
| C. lockstep (state,dir) trace, 3e5 steps, all 1035 pairs | behavioural equivalence on orbit | longest common prefix 11 steps (#11/#45, #6/#34); nothing close |
| D. Hamming distance 1 to any of the 5001 list lines (incl. between the analysed ones) | neighbour that diverges at one cell | none for any of the 46 |
| E. pairs differing only where one machine is undefined (halt-cell completions/restrictions, e.g. #42 B4/B5, 77045 B3/B4) | non-halting inherited from the completion | none among the analysed set |

Notes
- Only structural relations are informative: every non-halting machine is vacuously "halt-equivalent" to every other, and the only known halter (#14) halts at 4,192,172,638 steps, so it is not equivalent to any undecided machine.
- Tests A/B are sound (a phi found would be a proof of simulation); C-E are screening tests. Tests are static: a dynamic quotient on only the reachable cells was not attempted, because it would need its own invariant proof per pair.
- Consequence: each holdout must be decided on its own; no proof can be reused by reduction.

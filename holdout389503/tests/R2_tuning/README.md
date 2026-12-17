# R2_rulep2 tuning and checks (session 9). Not sweeps; nothing here is counted on its own.
Samples are random draws from the 286,962 machines left after R1 (`random.seed` 901 and 4242). Scripts were run from a scratch
directory with `r0` (= rulep.cpp) and `r1` (= rulep2.cpp); `run.sh NAME BIN IDS ARGS` runs 2 workers and prints decisions and CPU.
`opt.py` is the patch that turns rulep.cpp into rulep2.cpp; `perk.sh` / `perk.log` are the single-block-size runs.

## Speed (same decisions)
Profile of rulep: 40% of time in the shape hash table (rehash, destruction, operator[]), 5% in vector reallocation.
rulep2 replaces it with an open-addressing table with generation stamps and ring-buffer histories whose storage is reused.
R1 setting on 3,000 machines: 147 CPU-s -> 62 CPU-s (2.35x), identical decisions and identical stop reasons.
(R1's own setting decides 0 of these machines, as it must: they are what R1 left.)

## What was tried on 3,000 left-over machines (decided)
| setting | decided | ms/machine |
|---|---|---|
| R1 setting (ks 4,2,12,6,8,3; ops 2e4, work 1.5e5, blocks 60) | 0 | 21 (rulep2) |
| + `--lags=2`, `--lags=4`, `--hist=12`, `--maxrules=800`, `--gen=1`, `--gen=5` | 0 each | 21-44 |
| all 12 block sizes, R1 budget, maxrules 400 | 4 | 39 |
| single block size, ops 1e5, work 1.5e6, blocks 150, maxrules 400: k=4 / 5 / 2 | 6 / 6 / 6 | 32-37 |
| same: k=6 / 3 / 8 / 1 | 3 / 3 / 3 / 3 | 29-37 |
| same: k=7 / 9 / 10 / 11 / 12 | 2 / 2 / 1 / 0 / 0 | 34-37 |
| all 12 sizes, ops 1e5, work 1.5e6, blocks 150 (first 2,820 machines, timed out) | 12 | 425 |
Fresh 10,000 with the adopted setting: **37 decided (0.37%), 347 ms/machine**, all 37 certificates pass.
3x budget (ops 3e5, work 5e6, blocks 300, maxrules 600), first 890 of a fresh 2,000: 2 decided (0.22%) at 1,323 ms: not adopted
(small sample, but 3.8x the cost for no visible gain).
`--lags` (rule discovery from visits more than one apart) is implemented and left off; it could not show an effect at the R1 budget.

## Adopted (frozen) setting
`--front=1 --ks=4,2,12,6,8,3,1,5,7,9,10,11 --ops=100000 --work=1500000 --blocks=150 --maxrules=400 --tms=60000`.
No machine hit the 60 s guard, so budgets (operation counts) decide everything and the sweep is reproducible.

## bighalt follow-up
Runs with block size > 6 whose block table "halts" (or gives up inside a block) were reported undecided, because the engine
could not tell a real halt from a give-up. `rulep2b.cpp` separates them (give-up -> undecided). The 276 machines with such a run
were re-run at the frozen setting: 1 real halt (id 341278, k=11, 1,130,301,158,521 steps, cell A5; certificate re-checked,
reproduced by `bbx hash`), 275 still undecided. It is part of the R2_rulep2 sweep (chunk 029 in the run directory).

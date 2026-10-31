# BB(2,6) holdouts

Analysis of Busy Beaver (2 states, 6 symbols) holdout machines. Single source of truth: `data/machines.json`. Everything in `generated/` is rebuilt from it.

## Start a session (cheap)
```
make setup                 # build fastsim, validate, check + build catalogue (~1 min)
python3 -m bb show 14      # compact record of one machine (~1 KB)
make machine N=36          # triage a new list line: lookup, fastsim, meta scaffold
python3 -m bb decide 36    # run all deciders cheapest-first; first rigorous verdict wins
```
Read only `README.md` and `bb show N`. Do **not** read `fastsim.c`, `data/lists/*`, or `machines.json` whole.

## Commands (`python3 -m bb`)
| command | does |
|---|---|
| `show N` / `machine N` | compact record / triage new machine |
| `decide N [--only a,b] [--max-cost k] [--budget S] [--record]` | run deciders (plug-ins) |
| `stage NAME N` | run a pipeline stage: triage, horizon, symlife, zoo |
| `deciders` / `stages` | list plug-ins |
| `add N` | ingest `work/NNNNNN/meta.json` into machines.json |
| `cat build/check/set/claim/horizon/phalt` | catalogue maintenance |
| `verify [N...]` | run proof checkers |
| `lint` | structural checks: machine folders complete, checkers registered, no dead or old file references |

## Layout
- `bb/` CLI; `bb/deciders/` and `bb/stages/` are plug-ins (drop in a file, it is discovered; `_template.py` is the scaffold)
- `machines/NNNNNN/{notes.md,proof.md,check.py}` per-machine, read on demand
- `data/` machines.json, verify.json, holdout list, templates
- `tools/` fastsim (C, exact accelerated simulator), symlife.c
- `bb/proof.py` shared helpers for `machines/*/check.py` (Checker, naive steppers, fastsim parsing); `bb lint` keeps the layout honest
- `docs/` PIPELINE, DECIDERS (how to extend), METHODS, DIFFICULTY, CHANGELOG
- `archive/` old long-form notes; not needed in sessions
- `work/`, `generated/` scratch/output (git-ignored)

## Extend
New decider or stage: see `docs/DECIDERS.md`. Fallback without GitHub: `make pack`.

# BB(2,6) holdouts

Analysis of Busy Beaver (2 states, 6 symbols) holdout machines. Each machine is one folder of observations and proofs; everything in `generated/` (catalogue md, html, xlsx, machines.json) is built from those folders by `generate/`.

## Start a session (cheap)
```
make setup                 # build fastsim, validate, check + build catalogue (~1 min)
python3 -m bb show 14      # compact record of one machine (~1 KB)
make machine N=36          # triage a new list line: lookup, fastsim, meta scaffold
python3 -m bb decide 36    # run all deciders cheapest-first; first rigorous verdict wins
```
Read only `README.md` and `bb show N`. Do **not** read `fastsim.c`, `data/lists/*`, or `generated/machines.json` whole.

## Commands (`python3 -m bb`)
| command | does |
|---|---|
| `show N` / `machine N` | compact record / triage new machine |
| `decide N [--only a,b] [--max-cost k] [--budget S] [--record]` | run deciders (plug-ins) |
| `stage NAME N` | run a pipeline stage: triage, horizon, symlife, zoo |
| `deciders` / `stages` | list plug-ins |
| `add N` | ingest `work/NNNNNN/meta.json` as `machines/NNNNNN/meta.json` and rebuild |
| `cat build/check/set/claim/horizon/phalt` | edit a record / rebuild `generated/` (generate/catalogue.py) |
| `verify [N...]` | run proof checkers |
| `lint` | structural checks: machine folders complete, checkers registered, no dead or old file references |

## Layout
- `bb/` CLI; `bb/deciders/` and `bb/stages/` are plug-ins (drop in a file, it is discovered; `_template.py` is the scaffold)
- `machines/NNNNNN/` **one folder per machine, nothing else in it:** `meta.json` (structured fields: status, evidence, difficulty inputs), `notes.md` (**observations**: a marked block with summary, claims, next steps, horizon log, then free-form analysis), `proof/` (`proof.md` + `check.py`, optional)
- `generate/` **output generation only:** `store.py` + `observations.py` (read/write a record from meta.json + the notes.md block); `render_md.py`, `render_html.py`, `render_xlsx.py` (records -> one output each); `catalogue.py` (the `bb cat` commands and the list of outputs); `templates/` (real files: `catalogue.html`, `keys.md`, `cross_machine.md`, `template.xlsx`, `new_machine.json`)
- `data/` inputs that belong to no single machine: holdout list, `verify.json` (how to run each checker), `extra_sheets.json` (cross-machine sheets)
- `tools/` fastsim (C, exact accelerated simulator), symlife.c
- `bb/proof.py` shared helpers for `machines/*/proof/check.py` (Checker, naive steppers, fastsim parsing); `bb lint` keeps the layout honest
- `docs/` the live documents: PIPELINE (decision tree), EXTEND (add deciders/stages), METHODS, DIFFICULTY, CHANGELOG
- `docs/history/` old long-form notes and measurements, indexed in its README; not needed in sessions
- `work/`, `generated/` scratch/output (git-ignored)

## Extend
New decider or stage: see `docs/EXTEND.md`. Fallback without GitHub: `make pack`.

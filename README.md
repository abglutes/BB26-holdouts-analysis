# BB(2,6) holdouts

> **Full-list sweep work on the 389,503 holdout list lives in [`holdout389503/`](holdout389503/README.md)**: all sweeps, decided lists, current holdout list, multi-undefined halts, tools.

Analysis of Busy Beaver (2 states, 6 symbols) holdout machines. Each machine is one folder of observations and proofs; everything in `generated/` (catalogue md, html, xlsx, machines.json, and the **project site** `generated/site/`) is built from those folders by `generate/`. The site is published to GitHub Pages by CI and needs no step in a session beyond the normal deliverables.

## Start a session (cheap)
```
make setup                 # build fastsim, validate, check + build catalogue (~1 min)
python3 -m bb show 14      # compact record of one machine (~1 KB)
make machine N=36          # triage a new list line: lookup, fastsim, meta scaffold
make accel                 # build tools/accel (hl, cas, msim); `python3 tools/accel/accel.py probe N` races all accelerators
python3 -m bb decide 36    # run all deciders cheapest-first; first rigorous verdict wins
```
Read only `README.md` and `bb show N`. Do **not** read `fastsim.c`, `data/lists/*`, or `generated/machines.json` whole.

## Commands (`python3 -m bb`)
| command | does |
|---|---|
| `show N` / `machine N` | compact record / triage new machine |
| `decide N [--only a,b] [--max-cost k] [--budget S] [--record]` | run deciders (plug-ins) |
| `stage NAME N` | run a pipeline stage: triage, horizon (laddered, logged, recorded), symlife, zoo, decode (record tapes as numbers + exact fits) |
| `project-summary N [N..]` | generate the one short per-session summary for the claude.ai project (`make project-summary N="36 37"`) |
| `deciders` / `stages` | list plug-ins |
| `add N` | ingest `work/NNNNNN/meta.json` as `machines/NNNNNN/meta.json` and rebuild |
| `cat build/check/set/claim/horizon/phalt` | edit a record / rebuild `generated/` (generate/catalogue.py) |
| `verify [N...]` | run proof checkers |
| `site [--strict]` | build the project website into `generated/site/` (also done by every `cat build`; see `docs/SITE.md`) |
| `lint` | structural checks: machine folders complete, checkers registered, no dead or old file references |

## Layout
- `bb/` CLI; `bb/deciders/` and `bb/stages/` are plug-ins (drop in a file, it is discovered; `_template.py` is the scaffold)
- `machines/NNNNNN/` **one folder per machine, nothing else in it:** `meta.json` (catalogue record: status, evidence, observations, difficulty inputs), `notes.md` (observations, optional), `analysis/*.md` (further analyses of the machine, optional), `proof/` (`proof.md` + `check.py`, optional)
- `generate/` **output generation only:** `store.py` (reads/writes the records), `catalogue.py` (md/html/xlsx builders and edit commands), `templates/`
- `data/` inputs that belong to no single machine: holdout list, `verify.json` (how to run each checker), `extra_sheets.json` (cross-machine sheets)
- `tools/` fastsim (C, exact accelerated simulator), symlife.c
- `bb/proof.py` shared helpers for `machines/*/proof/check.py` (Checker with sections/residues, `grid`, `macro_run`, `skeleton_report`, naive steppers, fastsim parsing); `bb/fit.py` exact fits; `bb/proof_template.py` checker template; `bb lint` keeps the layout honest
- `docs/` PIPELINE, DECIDERS (how to extend), METHODS, DIFFICULTY, SITE, CHANGELOG
- `data/zoology/` the zoology taxonomy (family list + one write-up per family); `.github/workflows/site.yml` publishes the site to GitHub Pages
- `archive/` old long-form notes; not needed in sessions
- `work/`, `generated/` scratch/output (git-ignored)

## Extend
New decider or stage: see `docs/DECIDERS.md`. Fallback without GitHub: `make pack`.

## Repo and project
This repository is the source of truth. The claude.ai project holds `PROJECT_README.md` and one generated summary per session (`make project-summary`).

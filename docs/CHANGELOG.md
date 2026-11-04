# Changelog (newest first; older entries: `archive/CHANGELOG_ARCHIVE.md`)

## 2026-11-04 - pipeline tooling from the #36/#37 feedback
- New `bb stage decode` (also run by `zoo`) + `bb/fit.py`: record tapes as numbers, exact fits (finds 9*3^j-4 for #36 at once). New in `bb/proof.py`: `grid`, `arrive`, `macro_run`, `skeleton_report` (GROWS + ratio), `Checker.section`/`residues` (per-section lines, VACUOUS fails); `bb/proof_template.py`.
- `bb stage horizon`: escalating rungs, per-rung log flushed to disk, recorded by default, survives SIGTERM. `bb project-summary` / `make project-summary`. docs: PIPELINE (repo = source of truth), DIFFICULTY p_halt conventions.

## 2026-11-03 - holdouts #36 and #37 (first GitHub-only session)
- #36 binary-3^j engine: even left records `5^(2j) W(3^j-4)`, exact rule R F(n,v)->F(n+2,v+2*3^floor(n/2)) for v odd, even v halts on B4; verified-law, conditional theorem. #37 frozen-right self-similar counter: F(n)->F(n+2) in 46*2^(n/2)-22 steps, exact record times, Pass lemma with induction, phase 1 open; verified-law. Both p_halt <= 0.003.
- Fixes: `bb/stages/triage.py` read the removed `data/templates/` (crashed after triage); scaffold now blanks the example machine's labels. PIPELINE: decode-the-record-tapes step, macro-jump skeleton, invariant and foreground-horizon rules.

## 2026-11-01 - cleanup stage 2: machine folders vs generation
- `machines/NNNNNN/` now holds only `meta.json` (the catalogue record, previously one entry of `data/machines.json`), `notes.md` (observations) and `proof/{proof.md,check.py}`. All 36 catalogued machines have a folder.
- `data/machines.json` removed: `generated/machines.json` is built from the folders. Derived fields (`difficulty`, `ran_steps_fmt`, `_dir`) are no longer stored.
- New `generate/` (store.py = read/write records, catalogue.py = md/html/xlsx builders and edit commands, templates/) replaces `bb/catalogue.py` and `data/templates/`; cross-machine sheets are `data/extra_sheets.json`.
- `bb lint` enforces the folder layout. Generated md/html/xlsx are unchanged apart from the new file paths.

## 2026-10-31 - cleanup stages 0 and 1
- Stage 0: all old file names (`holdoutNN_PROOF.md`, `02_analysis_notes/`, `./bb`, `meta.toml`, `tools/zoo_*`) replaced in docs, notes, checkers and `machines.json`; `tools/extract_project_docs.py` removed; `make horizon` added; new `bb lint` (also run by `make setup`).
- Stage 1: new `bb/proof.py` (Checker, `table`, `mk`/`dense`, `run_to_edge`, `Sim`, fastsim `fs`/`parse_at`/`parse_records`). All 12 `machines/*/check.py` now use it: 8 copies of the parser, 9 PASS/FAIL variants and the per-file fastsim regexes are gone; `tools/tmsim.py` and `core.Checker` folded in. Every checker was compared with its pre-change output (identical bodies, exit 0).

## 2026-10-31 - moved to GitHub
- Repository `abglutes/BB26-holdouts-analysis` is now the working copy; session start = clone + `make setup`. `make pack` kept as fallback.

## 2026-10-30 - project restructured for self-bootstrapping
- New: `README.md` (replaces `00_README_INDEX.md`, `FILES.md` index part, `bb26_catalogue/README.md`), `PIPELINE.md` v4 (decision tree; old text archived), `Makefile`, `tools/{bbcommon,machine}.py`, `bb26_bundle.zip`.
- `catalogue.py`: stale `./bb report`, `machines/*/meta.toml`, `docs/` text removed; default output `generated/`; new commands `horizon`, `phalt`; renders `p_halt` and `horizon_log`; xlsx gets a `Horizon` sheet; `seed` removed.
- `machines.json`: 29 identical '2026-10-28 review' claims moved to a structured `horizon_log`; `p_halt` added for all 36 machines.
- Dropped from the project (derived or duplicated): `meta/*.json`, `01_start_here/*` (regenerate with `make publish`), `bb26_catalogue/README.md`, `00_README_INDEX.md`.

- 2026-10-31: lean restructure: `bb` CLI with plug-in deciders/stages, per-machine folders, `archive/` for long notes, new README/DECIDERS.

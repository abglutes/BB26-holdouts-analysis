# Changelog (newest first; older entries: `docs/history/CHANGELOG_ARCHIVE.md`)

## 2026-11-01 - cleanup stage 4: prose and duplication
- `archive/` moved to `docs/history/` with an index (`docs/history/README.md`); `docs/DECIDERS.md` renamed `docs/EXTEND.md` and its per-machine-deliverables section dropped (it repeated `docs/PIPELINE.md` section 2).
- `docs/METHODS.md` now describes the tools that exist (`bb stage triage|zoo`); the sections about the earlier repository's tools (analyze.py battery, FAR search, frontier maps, lemma engine) moved to `docs/history/METHODS_original_repo_tools.md`.
- Machine notes: removed empty sections left by earlier cleanups (`## Files`, `## Deliverables and what they replace`) and 9 copies of family-level proof-direction text that is a constant in `bb/zoo/classify.py`. No analysis finding was removed.
- Measured: only ~44 of ~1,000 prose lines are near-duplicates across files; the clutter was structural, not copied text.

## 2026-11-01 - cleanup stage 3: generator split, real templates
- `generate/catalogue.py` (was one 18 KB file) split into `render_md.py`, `render_html.py`, `render_xlsx.py`, `common.py` and a command-only `catalogue.py` with an `OUTPUTS` list: a new output format is one renderer module plus one line.
- Templates are real files: `catalogue.html` (placeholders `@@DATA@@`, `@@CROSS@@`), `keys.md`, `cross_machine.md` (stored once; it was duplicated in `md_static.json` as `cross` and `cross_html_source`), `new_machine.json` (was `meta_template.json`). Removed `md_static.json`, `html_template.json`, and `xlsx_spec.json` with its never-used `workbook_from_spec` fallback (`template.xlsx` is the single styled source).
- Fixed: `bb machine` still read the template from `data/templates/` and would have failed; lint now catches that pattern and checks the template files exist.
- Generated `CATALOGUE.md`, html and `machines.json` are byte-identical to the previous build; the xlsx has no cell or style differences.

## 2026-11-01 - cleanup stage 2b: observations in one place
- A record's prose (summary, proven/computed/open claims, next steps, horizon log) moved from `meta.json` into a marked block at the top of `machines/NNNNNN/notes.md` (`generate/observations.py`); `meta.json` keeps only structured fields. Every machine now has a `notes.md`. Records load byte-for-byte as before; the `bb cat claim/horizon/set/phalt` and `bb add` commands write to the right file. Free-form narrative below the block is never touched.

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

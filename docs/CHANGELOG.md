# Changelog (newest first; older entries: `02_analysis_notes/CHANGELOG_ARCHIVE.md`)

## 2026-10-31 - moved to GitHub
- Repository `abglutes/BB26-holdouts-analysis` is now the working copy; session start = clone + `make setup`. `make pack` kept as fallback.

## 2026-10-30 - project restructured for self-bootstrapping
- New: `README.md` (replaces `00_README_INDEX.md`, `FILES.md` index part, `bb26_catalogue/README.md`), `PIPELINE.md` v4 (decision tree; old text archived), `Makefile`, `tools/{bbcommon,machine}.py`, `bb26_bundle.zip`.
- `catalogue.py`: stale `./bb report`, `machines/*/meta.toml`, `docs/` text removed; default output `generated/`; new commands `horizon`, `phalt`; renders `p_halt` and `horizon_log`; xlsx gets a `Horizon` sheet; `seed` removed.
- `machines.json`: 29 identical '2026-10-28 review' claims moved to a structured `horizon_log`; `p_halt` added for all 36 machines.
- Dropped from the project (derived or duplicated): `meta/*.json`, `01_start_here/*` (regenerate with `make publish`), `bb26_catalogue/README.md`, `00_README_INDEX.md`.

- 2026-10-31: lean restructure: `bb` CLI with plug-in deciders/stages, per-machine folders, `archive/` for long notes, new README/DECIDERS.

# Repo inventory — abglutes/BB26-holdouts-analysis

- **Snapshot:** default branch HEAD `2c16957` — "Merge pull request #1 from abglutes/cleanup/stage-2" (Sun 1 Nov 2026)
- **Visibility:** private
- **Tracked files:** 126 (≈1.9 MB working tree; sizes below are bytes of tracked content)
- **Purpose:** analysis of BB(2,6) holdout machines; one folder per machine, with catalogue outputs generated from those folders.
- **Note:** there is no `CLAUDE.md` or `.claude/` in the repo.

## 1. Size by top-level area

| Area | Files | Approx. size | Role |
|---|---:|---:|---|
| `machines/` | 73 | 624 KB on disk | Per-machine records, notes, proofs (36 machine folders) |
| `data/` | 3 | 224 KB | Holdout list (190 KB of it), extra sheets, verify config |
| `archive/` | 9 | 144 KB | Old long-form notes ("not needed in sessions") |
| `generate/` | 8 | 112 KB | Catalogue builders and templates |
| `bb/` | 20 | 108 KB | CLI, deciders, stages, zoo, proof helpers |
| `tools/` | 5 | 76 KB | fastsim (C, exact accelerated simulator), symlife |
| `docs/` | 5 | 36 KB | Pipeline, deciders, methods, difficulty, changelog |
| root | 4 | ~4 KB | `README.md`, `Makefile`, `.gitignore` |

Git-ignored (not in repo): `generated/`, `work/`, `__pycache__/`, compiled fastsim/symlife binaries, `bb26_bundle.zip`.

## 2. Root

| File | Bytes | Notes |
|---|---:|---|
| `README.md` | 2,574 | Session start guide, commands, layout |
| `Makefile` | 1,100 | `setup`, `machine`, `pack` etc. |
| `.gitignore` | 88 | |

## 3. `bb/` — CLI and pipeline code (20 files)

| File | Bytes |
|---|---:|
| `__init__.py` | 0 |
| `__main__.py` | 6,262 |
| `core.py` | 5,320 |
| `lint.py` | 5,778 |
| `proof.py` | 7,054 |
| `deciders/__init__.py` | 0 |
| `deciders/_template.py` | 1,310 |
| `deciders/proof_check.py` | 1,593 |
| `deciders/sim_halt.py` | 1,632 |
| `deciders/static_unreachable.py` | 1,149 |
| `stages/__init__.py` | 0 |
| `stages/_template.py` | 454 |
| `stages/horizon.py` | 1,636 |
| `stages/symlife.py` | 807 |
| `stages/triage.py` | 4,996 |
| `stages/zoo.py` | 1,059 |
| `zoo/__init__.py` | 0 |
| `zoo/classify.py` | 6,407 |
| `zoo/features.py` | 7,311 |
| `zoo/regularity.py` | 2,556 |

## 4. `generate/` — catalogue output generation (8 files)

| File | Bytes |
|---|---:|
| `__init__.py` | 0 |
| `catalogue.py` | 17,812 |
| `store.py` | 4,408 |
| `templates/html_template.json` | 14,368 |
| `templates/md_static.json` | 8,999 |
| `templates/meta_template.json` | 2,386 |
| `templates/template.xlsx` | 39,463 |
| `templates/xlsx_spec.json` | 3,945 |

## 5. `tools/` (5 files)

| File | Bytes |
|---|---:|
| `fastsim/fastsim.c` | 48,844 |
| `fastsim/bbfast.py` | 5,521 |
| `fastsim/FASTSIM.md` | 3,582 |
| `fastsim/tests_machines.txt` | 1,292 |
| `symlife.c` | 2,330 |

## 6. `data/` (3 files)

| File | Bytes | Notes |
|---|---:|---|
| `lists/holdouts_1-5000_and_77045.txt` | 190,335 | 5,005 lines; largest single file in repo |
| `extra_sheets.json` | 23,772 | Cross-machine sheets |
| `verify.json` | 708 | How to run each proof checker |

## 7. `docs/` (5 files)

| File | Bytes |
|---|---:|
| `CHANGELOG.md` | 2,663 |
| `DECIDERS.md` | 1,761 |
| `DIFFICULTY.md` | 4,621 |
| `METHODS.md` | 4,729 |
| `PIPELINE.md` | 6,120 |

## 8. `archive/` (9 files, ~131 KB)

| File | Bytes |
|---|---:|
| `PHALT_RANKING_2026-10-28.md` | 38,373 |
| `zoo_features_3e9.json` | 27,205 |
| `PIPELINE_LESSONS_ARCHIVE.md` | 23,608 |
| `ZOOLOGY_FINDINGS.md` | 15,690 |
| `CHANGELOG_ARCHIVE.md` | 8,013 |
| `PROOF_DIRECTIONS.md` | 7,032 |
| `CROSSCHECK_CHATGPT_2026-10-11.md` | 4,966 |
| `zoo_regularity_3e9.json` | 3,027 |
| `AUDIT_2026-10-13.md` | 791 |

## 9. `machines/` — 36 machine folders (73 files)

Each folder holds `meta.json` (catalogue record), optionally `notes.md`, and optionally `proof/proof.md` + `proof/check.py`.

### 9a. Meta-only machines (no notes, no proof) — 000001–000013, 000015, 000016, 000018–000023, 077045

| Machine | meta.json bytes |
|---|---:|
| 000001 | 3,523 |
| 000002 | 2,895 |
| 000003 | 3,113 |
| 000004 | 2,476 |
| 000005 | 3,159 |
| 000006 | 3,255 |
| 000007 | 2,988 |
| 000008 | 2,855 |
| 000009 | 2,759 |
| 000010 | 3,735 |
| 000011 | 3,542 |
| 000012 | 3,683 |
| 000013 | 3,463 |
| 000015 | 3,367 |
| 000016 | 3,186 |
| 000018 | 3,586 |
| 000019 | 3,714 |
| 000020 | 3,832 |
| 000021 | 3,851 |
| 000022 | 4,472 |
| 000023 | 4,871 |
| 077045 | 3,022 |

(22 folders, 22 files, ~76 KB in total.)

### 9b. Machines with notes and/or proofs

| Machine | Files | notes.md | proof.md | check.py | Total bytes (incl. meta) |
|---|---:|---:|---:|---:|---:|
| 000014 | 4 | 4,159 | 2,474 | 7,691 | 19,760 |
| 000017 | 3 | — | 5,222 | 8,524 | 16,804 |
| 000024 | 4 | 3,659 | 4,201 | 4,427 | 16,374 |
| 000025 | 2 | 57 (stub) | — | — | 3,030 |
| 000026 | 4 | 3,497 | 6,358 | 8,747 | 23,575 |
| 000027 | 2 | 3,665 | — | — | 8,663 |
| 000028 | 4 | 3,624 | 6,117 | 13,897 | 27,950 |
| 000029 | 4 | 4,718 | 3,307 | 11,461 | 24,156 |
| 000030 | 4 | 2,694 | 771 | 2,618 | 9,258 |
| 000031 | 4 | 3,832 | 1,212 | 4,165 | 13,398 |
| 000032 | 4 | 3,470 | 3,668 | 3,962 | 15,028 |
| 000033 | 4 | 2,292 | 5,075 | 11,941 | 23,995 |
| 000034 | 4 | 3,771 | 1,894 | 4,835 | 14,713 |
| 000035 | 4 | 3,823 | 1,947 | 8,061 | 18,440 |

## 10. Trim candidates

Observations from this inventory only. Nothing has been changed or deleted.

1. **`data/lists/holdouts_1-5000_and_77045.txt`** (190 KB, about 10% of the repo): the README already says never to read it whole. Options: keep only the lines for catalogued machines, or move the full list out to a release or an external file with a fetch step.
2. **`archive/`** (131 KB of text; the README says it is not needed in sessions). `PHALT_RANKING_2026-10-28.md` (38 KB) and `zoo_features_3e9.json` (27 KB) are the largest. Note that `PHALT_RANKING`, `PROOF_DIRECTIONS`, `ZOOLOGY_FINDINGS` and the two zoo JSON files also exist as project docs in the Claude Project, so they could be dropped from git with little loss.
3. **`generate/templates/template.xlsx`** (39 KB binary): check whether `xlsx_spec.json` can rebuild it.
4. **`generate/templates/html_template.json`** (14 KB) and **`md_static.json`** (9 KB): check these are all still referenced by `generate/catalogue.py`.
5. **`data/extra_sheets.json`** (24 KB): check it is still consumed by the xlsx build.
6. **`machines/000025/notes.md`** (57 bytes) is a stub: fold it into `meta.json` or delete it.
7. **Proof `check.py` files**: 000028 (13.9 KB), 000033 (11.9 KB), 000029 (11.5 KB), 000026 (8.7 KB) and 000017 (8.5 KB) are the biggest. Check whether they duplicate logic that now lives in `bb/proof.py`.
8. **Plug-in scaffolds** `bb/deciders/_template.py` and `bb/stages/_template.py`: small and intentional, so likely keep.
9. **Empty `__init__.py` files** (6): required, so keep.
10. **No `CLAUDE.md`**: the README doubles as the session guide, so there is nothing to trim here.

### Largest tracked files

| Rank | File | Bytes |
|---:|---|---:|
| 1 | `data/lists/holdouts_1-5000_and_77045.txt` | 190,335 |
| 2 | `tools/fastsim/fastsim.c` | 48,844 |
| 3 | `generate/templates/template.xlsx` | 39,463 |
| 4 | `archive/PHALT_RANKING_2026-10-28.md` | 38,373 |
| 5 | `archive/zoo_features_3e9.json` | 27,205 |
| 6 | `data/extra_sheets.json` | 23,772 |
| 7 | `archive/PIPELINE_LESSONS_ARCHIVE.md` | 23,608 |
| 8 | `generate/catalogue.py` | 17,812 |
| 9 | `archive/ZOOLOGY_FINDINGS.md` | 15,690 |
| 10 | `generate/templates/html_template.json` | 14,368 |

# BB(2,6) holdout investigations - project README

**Status 2026-10-30.** 36 machines catalogued (#1-#35 + list line 77,045): **1 proven halting** (#14, halts at step 4,192,172,638), **6 proven non-halting as proof-drafts** (#17, #24, #26, #28, #29, #33: script-checked paper proofs, not Rocq-verified), **29 undecided**. Next machine: #36. Full table: `make publish` -> `generated/CATALOGUE.md`.

## Start a session
1. The working copy is this GitHub repository (`abglutes/BB26-holdouts-analysis`, private). Attach it to the session (`add_repo` with push access), `git clone --depth 1` it, then `make setup` (builds fastsim, validates it on 34 machines, checks and regenerates the catalogue into `generated/`).
2. `make machine N=36` -> report + `work/000036/meta.json`; then follow `PIPELINE.md` (decision tree).
3. Finish with `make add N=36`, `make verify`; commit the changed files and push (fetch first). Deliver `generated/BB26_holdouts_catalogue.xlsx` with SendUserFile if the user wants the workbook (it is regenerated, not committed).
Fallbacks: `make pack` writes `bb26_bundle.zip` for chats without GitHub access; project docs can be rebuilt from a transcript with `04_tools_code/extract_project_docs.py`.

## Layout (what each file is for)
| path | role | in the project docs? |
|---|---|---|
| `README.md`, `PIPELINE.md`, `CHANGELOG.md`, `Makefile` | entry point, decision tree, change log, commands | yes |
| `bb26_catalogue/catalogue.py` | generator: `data/machines.json` -> `generated/{CATALOGUE.md,bb26_catalogue.html,BB26_holdouts_catalogue.xlsx}`; commands `build add set claim horizon phalt check next` | yes |
| `bb26_catalogue/data/machines.json` | **the single source of truth** (one record per machine: status, evidence, difficulty components, claims, `p_halt`, `horizon_log`, zoology) | yes |
| `bb26_catalogue/data/{html_template,md_static,xlsx_spec,extra_sheets,meta_template}.json` | fixed text/styling for the generated files; `template.xlsx` = the workbook used as style template | json: yes; `template.xlsx`: zip only (binary) |
| `04_tools_code/fastsim/{fastsim.c,bbfast.py,FASTSIM.md,tests_machines.txt}` | exact accelerated simulator (block + flat engines, built-in naive engine) and its driver. **Use this; do not write another simulator.** | yes |
| `04_tools_code/bbcommon.py`, `machine.py` | shared helpers (parse, list lookup, fastsim access, `Checker`); one-command stage 0/1 per machine | yes |
| `04_tools_code/{tmsim.py,symlife.c,extract_project_docs.py,zoo_features.py,zoo_regularity.py,zoo_classify.py}` | naive simulator for macro-rule checks; symbol-lifetime tracker; transcript extractor; zoology measurements | yes |
| `05_holdout_list/2x6_holdouts_excerpt_1-5000_and_77045.txt` | lines 1-5000 and 77045 of the 870,085-machine list (list line N = file line N+3). Larger lines need the full list attached | zip (190 KB) |
| `03_proofs/holdoutNN_PROOF.md`, `holdoutNN_proof_check.py` | one proof (or conditional reduction) and its exact checker per machine: 14, 17, 24, 26, 28, 29, 30-35 | yes |
| `02_analysis_notes/HOLDOUT_*_ANALYSIS.md` | per-machine session reports | yes |
| `02_analysis_notes/{METHODS,DIFFICULTY,PROOF_DIRECTIONS,ZOOLOGY_FINDINGS,PHALT_RANKING_2026-10-28}.md` | methods and evidence vocabulary; difficulty model; ranked proof targets; zoology findings; p(halt) ranking | yes |
| `02_analysis_notes/{AUDIT_2026-10-13,CROSSCHECK_CHATGPT_2026-10-11,PIPELINE_LESSONS_ARCHIVE,CHANGELOG_ARCHIVE}.md`, `zoo_*_3e9.json` | archives and raw zoology data (read only when needed) | zip only recommended |
| `generated/` | output of `make publish` - never uploaded, never edited | no |
| `work/` | scratch per machine (`triage.txt`, `meta.json`) | no |

## Conventions
- Machine strings: `1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA` (`---` = halt cell). Numbering = 1-based list line.
- Status: undecided | proven-nonhalting | proven-halting | decided-elsewhere. Evidence: none < empirical < verified-law < validated-simulation < proof-draft < proven (definitions: `02_analysis_notes/METHODS.md`).
- Historical claim text in `machines.json` may cite tools that were not carried over (`bb frontier`, `bb lemma`, `docs/COUNTERS.md`); they record what was done in earlier sessions.
- Not in the project: the original `bb` toolchain (FAR ladder, frontier maps, lemma engine). Results from it are summarised in the claims.

> ARCHIVE of the old FILES.md change log up to 2026-10-28. New changes go in `CHANGELOG.md`.

# File map and change log (project "BB(2,6) holdout investigations")

Layout is described in `00_README_INDEX.md`. This file records what changed when.

## 2026-10-28 — machine #14 RESOLVED (proven halting) + horizon review of all machines
New: `02_analysis_notes/HOLDOUT_14_ANALYSIS.md`, `03_proofs/holdout14_PROOF.md` (the proof is the run), `03_proofs/holdout14_proof_check.py` (`[--fastsim PATH] [--with-naive] [--quick]`; compiles its own C simulator; 0 failures, ~20 s, ~50 s with fastsim + naive), `bb26_catalogue/meta/000014.json` (status proven-halting, evidence proven, ran_steps 4192172638), `02_analysis_notes/PHALT_RANKING_2026-10-28.md` (p(halt) ranking v2 of all 36 machines with the new tests: horizon sweep, symbol-lifetime tracker, synthetic-tape bimodality tests, out-of-sample law checks), `04_tools_code/symlife.c`.
Updated: `bb26_catalogue/data/machines.json` (#14 replaced; 36 records; for 35 other machines `ran_steps` raised to the new horizon where larger and one dated '2026-10-28 review' computed claim added; no status or difficulty change), `bb26_catalogue/data/html_template.json` (zoology finding F8 reworded: the halt cell was unread at 3e9 but #14 halts at 4.19e9), `bb26_catalogue/catalogue.py` (xlsx README status row now names halting machines), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #14), `02_analysis_notes/ZOOLOGY_FINDINGS.md` (F8 addendum), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.
Note: meta files 000024-000035 were not re-issued for the horizon claims (machines.json is the source of truth; the claims there are dated).

## 2026-10-27 — machine #35 (undecided, verified-law)
New: `02_analysis_notes/HOLDOUT_35_ANALYSIS.md`, `03_proofs/holdout35_PROOF.md` (conditional reduction, no proof), `03_proofs/holdout35_proof_check.py` (`[--fast] [--fastsim=PATH]`; 0 failures, ~50 s), `bb26_catalogue/meta/000035.json`.
Updated: `bb26_catalogue/data/machines.json` (+#35; 36 records), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #35), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.

## 2026-10-26 — machine #34 (undecided, verified-law)
New: `02_analysis_notes/HOLDOUT_34_ANALYSIS.md`, `03_proofs/holdout34_PROOF.md`, `03_proofs/holdout34_proof_check.py` (`[--fast] [--fastsim=PATH]`; 0 failures), `bb26_catalogue/meta/000034.json`.
Updated: `bb26_catalogue/data/machines.json` (+#34; 35 records), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #34), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.

## 2026-10-25 — machine #33 (non-halting, proof-draft)
New: `02_analysis_notes/HOLDOUT_33_ANALYSIS.md`, `03_proofs/holdout33_PROOF.md`, `03_proofs/holdout33_proof_check.py` (`[--quick] [--fastsim PATH --jmax N]`; 0 failures), `bb26_catalogue/meta/000033.json`.
Updated: `bb26_catalogue/data/machines.json` (+#33; 34 records), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #33), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.
Note: other files (`ZOOLOGY_FINDINGS.md`, `PROOF_DIRECTIONS.md`, `zoo_*`) appeared in the project on 2026-10-25 from another session; not touched.

## 2026-10-22 — machine #32 (undecided, verified-law)
New: `02_analysis_notes/HOLDOUT_32_ANALYSIS.md`, `03_proofs/holdout32_PROOF.md` (conditional reduction, no proof), `03_proofs/holdout32_proof_check.py` (`--fastsim PATH [--mmax N] [--big]`; 0 failures), `bb26_catalogue/meta/000032.json`.
Updated: `bb26_catalogue/data/machines.json` (+#32; 33 records), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #32), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.

## 2026-10-21 — machine #31 (undecided, verified-law)
New: `02_analysis_notes/HOLDOUT_31_ANALYSIS.md`, `03_proofs/holdout31_PROOF.md` (structure only, no proof), `03_proofs/holdout31_proof_check.py` (takes a fastsim binary path as argv[1]; 0 failures), `bb26_catalogue/meta/000031.json`.
Updated: `bb26_catalogue/data/machines.json` (+#31; 32 records), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #31), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.

## 2026-10-20 — machine #30 (undecided, verified-law)
New: `02_analysis_notes/HOLDOUT_30_ANALYSIS.md`, `03_proofs/holdout30_PROOF.md` (structure only, no proof), `03_proofs/holdout30_proof_check.py` (takes a fastsim binary path as argv[1]; 0 failures), `bb26_catalogue/meta/000030.json`, `04_tools_code/extract_project_docs.py` (puts project_read output on disk from the session transcript; this was the missing step that blocked the first catalogue update).
Updated: `bb26_catalogue/data/machines.json` (+#30; 31 records), regenerated `01_start_here/CATALOGUE.md`, `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #30), `bb26_catalogue/README.md`, `00_README_INDEX.md`, `FILES.md`.

## 2026-10-19 — machine #29
New: `02_analysis_notes/HOLDOUT_29_ANALYSIS.md`, `03_proofs/holdout29_PROOF.md`, `03_proofs/holdout29_proof_check.py` (ALL CHECKS PASSED; needs `--fastsim PATH` for the big-time check), `bb26_catalogue/meta/000029.json`.
Updated: `bb26_catalogue/data/machines.json` (+#28 and +#29; 30 records), `bb26_catalogue/meta/000028.json` (re-uploaded, unchanged), regenerated `01_start_here/CATALOGUE.md` and `01_start_here/bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx` (delivered in chat; re-attach to the project), `PIPELINE.md` (lessons from #29), `00_README_INDEX.md`, `bb26_catalogue/README.md`, `FILES.md`.
Note: the generator needs `data/template.xlsx` (a copy of the attached workbook) plus the project's `data/html_template.json` and `data/md_static.json`; `xlsx_spec.json` / `extra_sheets.json` were not re-uploaded.

## 2026-10-18 — machine #28 + project clean-up
New: `02_analysis_notes/HOLDOUT_28_ANALYSIS.md`, `03_proofs/holdout28_PROOF.md`, `03_proofs/holdout28_proof_check.py`, `bb26_catalogue/meta/000028.json`.
Updated: `bb26_catalogue/data/machines.json` (+#28), regenerated `01_start_here/CATALOGUE.md` and `bb26_catalogue.html`, `BB26_holdouts_catalogue.xlsx`, `PIPELINE.md` (v3.2, lessons from #28), `00_README_INDEX.md`, `FILES.md`, `bb26_catalogue/README.md`.
Clean-up: files moved into numbered folders; removed byte-identical root duplicates `fastsim.c`, `FASTSIM.md`, `bbfast.py` (kept under `04_tools_code/fastsim/`); removed `claude/holdout24_check_rules.py` (superseded by `holdout24_proof_check.py`). `holdout24_proof_check.py` now finds `tmsim.py` in `04_tools_code/`. Checkers #24, #26, #28 pass.

## 2026-10-17 — machines #26, #27
`HOLDOUT_26_ANALYSIS.md`, `holdout26_PROOF.md`, `holdout26_proof_check.py`, `meta/000026.json` (#26 proof-draft); `HOLDOUT_27_ANALYSIS.md`, `meta/000027.json` (#27 undecided); PIPELINE v3.1.

## 2026-10-16 — machines #24, #25; PIPELINE v3
`holdout24_PROOF.md`, `holdout24_proof_check.py`, `tmsim.py`, `HOLDOUT_24_25_ANALYSIS.md`; `bb26_catalogue/` generator introduced; fastsim integrated into the pipeline.

## Earlier
2026-10-13 audit (`AUDIT_2026-10-13.md`), 2026-10-11 cross-check (`CROSSCHECK_CHATGPT_2026-10-11.md`), `holdout17_*` (#17 proof), METHODS, DIFFICULTY.

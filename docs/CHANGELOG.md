# Changelog (newest first; older entries: `archive/CHANGELOG_ARCHIVE.md`)

## 2026-11-17 - holdouts #55, #56, #57
- #56 HALTS at step 59,637,215,168,695 (state A reads 4, final tape 2 4 5^117146 2): found by the macro simulator (triage 1e11 had no halt); confirmed by fastsim (3 segments restarted from its own dumps), msim with 5 block settings and a naive C simulator (blank->5e9 vs fastsim; last 5e8 steps from a 6-run snapshot). proven-halting, check.py 12 checks.
- #55 log-width counter, tape 3^(2n-1)[2] at left records: R X(m,e)->X(m+2,e') in 2^((m+7)/2)-9(+2) steps (odd m, exact), inner pass table V(k,e) (4 residues x 6 tails) whose macro-jump skeleton grows linearly (staircase lemma missing); halting only via tail 5 + odd k. verified-law, 13 checks, no halt to 2.39e11.
- #57 bounce-counter: right arrivals F(a,b,e)=(2550)^a 255 e (25)^b 0, rules P,Q (integer step polynomials, mod-3 invariant, halt classes found) closing to the exact quartic t_R(k); verified-law, 11 checks, no halt to 7.0e13 (HashLife).
- `accel.py` now resolves uncatalogued machines from `work/`. Lesson: probe + 150 s accelerator run on every new bouncer BEFORE structure work (PIPELINE).

## 2026-11-15 - maximal fastsim sweep of all undecided machines
- New `tools/maxrun.py` (resumable, 2 workers). 100 s fastsim run of all 45 undecided machines + 400 s on 9 (#1, 8, 13, 22, 40, 49, 50, 51, 54): no halt anywhere; 9 horizons raised (#13 1.5e18 project maximum, #40 3.1e17, #51 7.8e17, #54 6.4e13, #50 3.7e13, #1/#22 ~9e13, #8 3.7e11, #49 1.0e11). Table and analysis: `docs/MAXRUN_2026-11-15.md`.
- Laws checked at the new horizons: #54 records 57627=2n+1 and #53 4086 records match the closed forms exactly; #51, #50 growth consistent; width exponents (0.5 / 1/3 / log) unchanged, no class change.
- Lesson: plain fastsim reaches 1e11-2e11 steps/s on cubic bouncers, 1e15 on sqrt bouncers, only 1e9 on counters; the counters are the bottleneck, not the budget.

## 2026-11-07 - holdouts #43, #44, #45
- #43 binary counter with a 6-phase clock PROVEN non-halting (proof-draft): F(2m,2)->F(2m,44)->F(2m+1,3)->F(2m+2,2) in 12*4^m-7 / 12*4^m-5 / 48*4^m-11 steps (increment with carry j = 4j+6, idle 2); B5 is read only by an overflow at clock phase 4, and (2^a-1) mod 3 keeps the overflow at phase 0; 4,212 checks incl. 45 left records vs fastsim. p_halt 0.
- #44 (right sqrt bouncer, right edge exactly +2 per bounce, left wall = ruler counter) and #45 (mirror: left edge exactly -2 per bounce, right wall = binary counter with exact ruler turning depth, 6 right records): both bounce-counters, undecided, validated-simulation (2.5e11 / 1.1e11 steps, no halt), difficulty 6.8, p_halt 0.012.
- Lesson (#43): list every visit of the head to the leftmost cell in state A (`returns`): a counter + clock shows up as a periodic (c0,c1) cycle with bit flips on every second visit; off-orbit grid entries arriving in B or halting are the invariant violations. For bouncers, detect turning points with hysteresis and tabulate extremes and the wall at each: exact +2/bounce and ruler statistics appear in seconds.

## 2026-11-07 - holdouts #41, #42
- #42 log-width counter PROVEN non-halting (proof-draft): C(n)=[A:0]1^n 2 -> C(n+1) in S(n)=16*3^j-7 / 24*3^j-7 steps from a mutual recursion on blocks 1^m 2 / 1^m 3 (b(m)=6+3b(m-2)); end-symbol parity invariant, B4/B5 never read; 961 checks incl. 37 left records vs fastsim. p_halt 0.
- #41 two-sided sqrt machine, no halt to 1e12 (width 842k): exact left record gap law 4k-1 / 4k+c(v2(k)) on 3000 records, right gaps = +12 runs with a 3/2 run-length chain (Collatz-like). Undecided, verified-law, difficulty 8, p_halt 0.01.
- Lesson (#42): probe lemma tables with the exit bound AT the digit cell (bound past it lets the head run onto the blank and gives false halts); memoise recursive lemma engines (`lru_cache`), they are exponential otherwise.

## 2026-11-06 - project site
- New `generate/site.py` (+ `mdlite.py`, `spacetime.py`, `site_assets/`): static site with a filterable machine table, a zoology section (8 families, side-profile map, measurements, record regularity, tag index, picture gallery), one page per machine with full notes and proof, and docs/reports as a reference section; rebuilt by every `cat build`, published to GitHub Pages by `.github/workflows/site.yml`. See `docs/SITE.md`.
- Zoology made complete: structured `zoo_*` measurements (sides, width exponent, record regularity) now stored in every record by `bb stage zoo` (which records by default); fine families filled in for all 41 machines (#33, #38-#40 added; family CT defined); machine folders may hold `analysis/*.md`; `bb lint` warns on automatic families.

## 2026-11-05 - holdouts #38, #39, #40
- #38 cubic bouncer (period 6) with lemma-composition proof-draft of non-halting: round X(s,m,r,t)->X(s+1,m-1,r-2,t+2) in 4m+4r-1 steps (constant skeleton), entry/exit/R10 and preludes P0/P1 for r<2; six phase maps with exact steps, 24,294 checks; no halt to 1e12. proven-nonhalting / proof-draft, p_halt 0.0004.
- #39 sqrt/sqrt irregular bouncer (no quasi-polynomial law, {3,5} tail word), no halt to 1e11; #40 left-slow nested counter with right sqrt bouncer, hex-sparse tails, no halt to 1e12. Both undecided, validated-simulation, p_halt 0.012 / 0.015.
- `bb/fit.py`: overflow-safe ratios (decode stage crashed on #40). Lesson: after a round lemma, check low-r cases (r=0,1) for a prelude into the round family before building a separate low-end lemma (#38 P0/P1).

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
- 2026-11-08: tools/equiv.py + docs/EQUIVALENCES.md: cross-machine halting-equivalence search over #1-#45, 77045 (isomorphism, symbol quotients, lockstep, Hamming-1, completions): none found.
- 2026-11-09: #46 (sqrt bouncer, undecided), #47 (exact residue-class first-return map, 5-cycle orbit, verified-law), #48 (exact map X(n,y), halting only at y=5 even n, macro-jump induction to n=40, verified-law) catalogued; checkers 47 and 48 registered.
- 2026-11-12: #52 (HALTS at step 592,874,169, A reads 5; proven by 4-engine simulation, checker 14 checks), #53 and #54 (cubic closed-cycle bouncers: G(a,b,1) -> G(a+1,a,b-a+2) in 4a^2+14a+19+6b; X/Y period-2 cycle with round 8n^2+50n+28; verified-law, checkers 53/54 registered). #49-#51 (analysed 2026-11-10 but never pushed: that session's token was rejected) re-created from the session summary and re-verified: #49 odd-m counter rule + even-m halting formula, #50 left third-difference law (3000 records), #51 odd-a rule + even-a halting formula, all 13 left records. #49 is recorded as verified-law (the 2026-11-10 proof-draft text was lost).

- 2026-11-16: tools/accel/ accelerator toolkit: hl (exact 1-D HashLife), cas (Cascade, multi-level windows), msim (non-inductive macro sim, auto k/off), rulejump.py (rule accelerators #49/51/53/54), accel.py/bench/crosscheck/maxrun; docs/ACCEL_REPORT.md (43 undecided machines, 287 crosschecks vs fastsim, 0 mismatches). 29 horizons raised (up to 1e17); no halt.

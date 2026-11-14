# Analysis pipeline (v4, decision tree)

Goal per machine: either **decide it with a real proof** or leave it **undecided with the strongest exact, checkable structure**. Simulation is never a proof, except a fastsim `status=halt` (exhibits the halt) and `nonhalt_translated_cycler`.
History, per-machine lessons and the old stage-by-stage text: `archive/PIPELINE_LESSONS_ARCHIVE.md` (section names are cited below as `[archive: #NN]`).

## 0. Start of every session (2 minutes)
1. Clone the repo (`add_repo` abglutes/BB26-holdouts-analysis with push access; clone URL is lowercase `bb26-holdouts-analysis`; one `git clone --depth 1`, ~5 s), then `make setup` (5 s). The list line N is file line N+3 (3 header lines); `make machine N=` takes the list line. No GitHub? `make pack` makes a zip.
2. `make machine N=<list line>` (does: lookup, halt-symbol facts, catalogue record, fastsim validation fast==naive at 2e7, triage run to 1e11 steps, `work/NNNNNN/meta.json` scaffold).
3. If it is already catalogued, `bb show N`, then read `machines/NNNNNN/notes.md` (observations) and `proof/` (proofs) as needed.

## 1. Decision tree
```
triage status?
 ├─ halt ........................ CONFIRM with a 2nd engine (fastsim --naive + an independent C/Python simulator; template machines/000014/proof/check.py).
 │                                 status=proven-halting, evidence=proven, p_halt=1. STOP. [archive: #14]
 ├─ nonhalt_translated_cycler ... proof of that pattern. Record, STOP.
 └─ budget/timeout (the normal case)
      │
      ├─ ran_steps < 1e11 and no exact law?  -> EXTEND THE HORIZON FIRST (-n 1e12 -t 200; bouncers reach 1e11-1e13 in minutes, counters ~5e8 steps/s).
      │       Lawless machines checked only to ~1e9 are the likeliest halters (#14 halted at 4.19e9). Record with `make horizon N=.. STEPS=.. NOTE=..`.  [archive: #14]
      │
      ├─ DECODE THE RECORD TAPES FIRST (cheapest high-yield step, #36): `python3 -m bb stage decode N [--side right] [--every 2]` (also run by `bb stage zoo`). It dumps the tape at every 2nd record,
      │     strips the constant run, reads the tail as a number (single symbols / symbol pairs, both assignments, both bit orders) and fits exact rationals: arithmetic, v'=a*v+c (=> A*a^j+C),
      │     2nd-order recurrences, power+offset. #36 prints `9*3^j - 4` immediately. No common reading = hand decode (tails and run lengths are printed). Output work/NNNNNN/decode.json.
      │
      ├─ records/zoology (fastsim --records 2000 --at <record times> --dense; `bb stage zoo N` = bb/zoo/features.py, regularity.py)
      │     Exact quasi-polynomial record times (d<=4, p<=24)?   -> cubic-type bouncer (CU): go to MACRO RULES.
      │     Log width, exponential record times?                 -> counter: fit linear recurrence (exact rationals); look for first-arrival family F(params). 
      │     sqrt width on one side only, other side frozen/log?  -> look for a TOWER (#28) before trusting the exponent: build the first-arrival table first.
      │     sqrt both sides, irregular word, no law?             -> turning-point trace; if no family closes within the session STOP at validated-simulation/verified-law.  [archive: #27, #31]
      │
      ├─ MACRO RULES (the part that produces proofs)
      │     1. family at first-arrival configurations (tape at each new extreme), parameters tabulated per record.
      │     2. rules = abstract config -> config at next first arrival, run from a GRID of abstract configs with the naive stepper (not from the orbit),
      │        including degenerate values (0, 1) where extra rules hide. Fit step counts with exact rationals per residue class, re-check on the whole grid.
      │     2b. PASS LEMMA BY MACRO-JUMP SKELETON (#37): run the naive stepper on config `c 1^m 22 rho` (rho random) and replace every sub-run that matches the lemma for m'<m by a jump
      │        (state, cell, new content, P(m') steps). If the leftover explicit skeleton is constant in m and the jumps are exactly the sub-calls, then P(m)=2P(m-2)+4 is an induction, not a fit.
      │        Do the same for the whole family; a skeleton that GROWS with n (phase 1 of #37) means a missing sub-lemma, so look for it before trusting the closed form.
      │        Helpers (bb/proof.py): `grid(M, family, params, side, bound)` = step 2 (returns arrival state, tape, steps per parameter tuple); `macro_run(...)` = this step (lemma callback -> jump;
      │        returns total, explicit and jumped steps); `skeleton_report(c, name, [(m, explicit)])` prints constant/bounded/linear/GROWS with the ratio. Template: `bb/proof_template.py`.
      │     2c. LOW-END CASES (#38): after the round lemma holds for r>=2, probe r=0,1 (and m small) with `first_X`-style searches for the first return to the round family; a prelude (X(s,m,0,t)->X(s+1,m-2,t+1,1), X(s,m,1,t)->X(s+1,m-2,t+3,0)) turns them into rounds+exit. Then write a LEMMA ENGINE (compose entry/round/prelude/exit, refuse when none applies) and check it against the naive stepper on a wide off-orbit grid: that is the proof-draft for every phase map.
      │     3. NEGATIVE checks: wrong parity / wrong prefix / just outside the domain must halt or fail (this is the invariant). Test the rules that really use the parity.
      │     4. closure: compose rules over one cycle, exact integer algebra for many cycles, closed-form record times; compare with fastsim `--at t --dense` at t up to 1e10-1e13.
      │     5. halting reduction from the table: who writes the halt symbol, who reads it; show every rule instance avoids the halting context (symlife.c for lifetimes).
      │     Result levels: grid + argued sweep induction + closed cycle = proof-draft; exact law checked on a range only = verified-law.  [archive: #24, #26, #28, #29, #33, #34, #35]
      │
      ├─ chaotic return map (#1, #22 type) -> derive the return map, iterate to 1e7 returns, bimodal synthetic-tape tests; do not aim for a proof.  [archive: #14 lessons, ZOOLOGY_FINDINGS, PHALT_RANKING sec.4]
      │
      └─ stop rules: time-box; if no closed family, record the exact record laws, the family at records, the negative (razor-edge) test, the conditional theorem and the missing lemma. [archive: #27, #30, #32]
```

## 2. Deliverables for every machine (this is the whole housekeeping list)
| file | when |
|---|---|
| `machines/NNNNNN/notes.md` | observations, always: status, evidence, what was run, results, what is NOT established, next steps |
| `machines/NNNNNN/proof/proof.md` + `check.py` | proof-draft / proven, or a conditional reduction; the checker must exit 0 (use `bb.proof`) |
| `bb stage zoo N` then curate `zoo_family_code` / `zoo_reason` | always for a new machine: the site's zoology pages and charts read these (lint WARNs on an automatic family) |
| an `analysis` folder note (NAME.md inside the machine folder) | only when a later, deeper analysis of an existing machine deserves its own section on its page |
| `work/NNNNNN/meta.json` -> `make add N=N` | always: becomes `machines/NNNNNN/meta.json` (the record) and regenerates `generated/` |
| `make horizon N=.. STEPS=.. NOTE=..` | whenever a longer no-halt run was done |
| `python3 -m bb stage smart N [--steps 1e12] [--secs 60]` | after triage: class (bouncer/counter), best exact run, record-recurrence LEADS in `work/NNNNNN/smart.json` (evidence only) |
| `CHANGELOG.md` (3 lines) | always |
| lesson | only if it changes the tree above: edit this file, do not append a diary |
The project site (`docs/SITE.md`) is rebuilt by `make add`/`make publish` and published by CI on push: nothing to do for it; check it with `make site`.
Then: `make project-summary N=..`, `make verify` (if proofs changed), `git add -A && git commit`, `git fetch origin && git rebase`, `git push`. Deliver `generated/BB26_holdouts_catalogue.xlsx` with SendUserFile if wanted. Never retype a file: edit on disk.

## 3. Rules
- Evidence ladder: none < empirical < verified-law < validated-simulation < proof-draft < proven. `proven-*` status needs a non-empty `claims.proven`; `proof-draft` may sit on an undecided machine.
- fastsim is `validated-simulation` for a machine only after fast==naive at 2e7 steps (done by `make machine`).
- Difficulty (1 + 9·Σ w·d/20, w = .5/1/1/1/1.5) measures what a proof still needs, not what was observed. Components are subjective; see `docs/DIFFICULTY.md`.
- p(halt) is a judgement made comparable by the conventions in `docs/DIFFICULTY.md` (section p_halt); update with `bb cat phalt N P` only with a stated reason; ranking history `archive/PHALT_RANKING_2026-10-28.md`.
- When the grid shows the halt cell exactly where an invariant (parity, residue) is violated (#36: v even halts at step n+3 on B4), that invariant IS the proof obligation: state R, state the invariant R preserves, and the conditional theorem.
- Check the rule for BOTH parities / residues of every parameter before calling one 'excluded' (#36: R also holds for odd n with floor(n/2)); I first wrote a wrong negative check.
- Run long jobs (horizon) in the foreground with `--secs`. `bb stage horizon` now climbs 1e9, 1e10, ... to `--steps`, appends every finished rung to `work/NNNNNN/horizon.log` at once, and RECORDS the best rung in `meta.json` by default (`--no-record` to skip; also on SIGTERM). `make horizon N= STEPS= SECS= NOTE=` calls it. Background jobs are killed with the tool call.
- Checkers: number sections (`CK.section` or the leading number of each check name); quiet mode prints one line per section and a section with 0 checks fails as VACUOUS. Use `CK.residues(name, values, mod)` next to every parametrised rule so BOTH parities / residues are covered (#36), and always add the negative direction.
- Repo vs project: THE REPO IS THE SOURCE OF TRUTH (record, notes, proofs, tools). The claude.ai project keeps `PROJECT_README.md` (pointer) plus ONE short generated summary per session: `make project-summary N="36 37"` -> `generated/project_summary.md`, upload as `session_<date>_<NNN>.md`. Never edit machine content in the project; old flat-layout files there (`HOLDOUT_NN_ANALYSIS.md`, ...) are legacy.
- Always test a claimed lemma in the negative direction. A grid is a regression test of a paper argument, not the argument.
- Never expand a tower; a symbol with fixed lifetime means finitely many local contexts (provable), a long-lived abundant halt symbol gives no handle.

Automated deciders: `python3 -m bb decide N` (see docs/DECIDERS.md for adding more). Stages: `bb stage triage|horizon|symlife|zoo|decode|smart N`.

## v4 accelerator notes (2026-11-14; from the BB(6) accelerator-study comparison, ported to BB(2,6); details `tools/fastsim/FASTSIM.md`)
- **fastsim autotune is now size x phase.** The flat engine's block boundaries can sit at any of B phases; the best (B, phase) is chosen by successive halving on throw-away clones (min rate over several windows, >15% hysteresis, re-checked at 4x / 16x step counts, tuning capped at ~12% of elapsed time). Every (B, phase) was validated exact against `--naive`. Equal 8 s wall on the 34 test machines: 1.54x geometric-mean steps (counter-like 1.78x, up to 25x; bouncers unchanged). Force a configuration with `--blk B --phase P`, switch autotune off with `--autotune 0` (old behaviour: `--autotune 1`).
- **Use `bb stage smart N`** for a one-shot class + best run + leads. A **lead** (exact Berlekamp-Massey recurrence on sweep-start steps / lengths, fitted on the first 2/3 of the sweeps and exact on the last 1/3) is a `verified-law` hint that tells you which closed form to look for; it is NOT a halt / non-halt verdict and is not a proof-draft (the extrapolation-as-lead-only rule from the BB(6) study: its post-extrapolation verdicts were unverified).
- **Negative results (measured, do not repeat):** (1) racing engine arms in short slices loses to plain `auto` (the first 8 test machines were 0.1-0.7 log10 behind: slices end before autotune pays off); `bb stage smart --race` exists only for experiments. (2) Larger flat caches (`--hb 20/22`) gave no consistent gain (cache misses cost as much as the saved evictions); the default 2^18 stays.
- **Not done:** inductive rule search (translation / linear-growth rules a la the BB(6) `ind_*` provers; machine-found rules would still need our grid + negative checks to count as proof-draft) and block sizes above 8 (the flat cache key is one u64 word).

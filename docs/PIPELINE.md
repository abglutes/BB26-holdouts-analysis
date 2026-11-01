# Analysis pipeline (v4, decision tree)

Goal per machine: either **decide it with a real proof** or leave it **undecided with the strongest exact, checkable structure**. Simulation is never a proof, except a fastsim `status=halt` (exhibits the halt) and `nonhalt_translated_cycler`.
History, per-machine lessons and the old stage-by-stage text: `docs/history/PIPELINE_LESSONS_ARCHIVE.md` (section names are cited below as `[history: #NN]`).

## 0. Start of every session (2 minutes)
1. Clone the repo (`add_repo` abglutes/BB26-holdouts-analysis with push access, one `git clone --depth 1`), then `make setup`. No GitHub? `make pack` makes a zip.
2. `make machine N=<list line>` (does: lookup, halt-symbol facts, catalogue record, fastsim validation fast==naive at 2e7, triage run to 1e11 steps, `work/NNNNNN/meta.json` scaffold).
3. If it is already catalogued, `bb show N`, then read `machines/NNNNNN/notes.md` (observations) and `proof/` (proofs) as needed.

## 1. Decision tree
```
triage status?
 ├─ halt ........................ CONFIRM with a 2nd engine (fastsim --naive + an independent C/Python simulator; template machines/000014/proof/check.py).
 │                                 status=proven-halting, evidence=proven, p_halt=1. STOP. [history: #14]
 ├─ nonhalt_translated_cycler ... proof of that pattern. Record, STOP.
 └─ budget/timeout (the normal case)
      │
      ├─ ran_steps < 1e11 and no exact law?  -> EXTEND THE HORIZON FIRST (-n 1e12 -t 200; bouncers reach 1e11-1e13 in minutes, counters ~5e8 steps/s).
      │       Lawless machines checked only to ~1e9 are the likeliest halters (#14 halted at 4.19e9). Record with `make horizon N=.. STEPS=.. NOTE=..`.  [history: #14]
      │
      ├─ records/zoology (fastsim --records 2000 --at <record times> --dense; `bb stage zoo N` = bb/zoo/features.py, regularity.py)
      │     Exact quasi-polynomial record times (d<=4, p<=24)?   -> cubic-type bouncer (CU): go to MACRO RULES.
      │     Log width, exponential record times?                 -> counter: fit linear recurrence (exact rationals); look for first-arrival family F(params). 
      │     sqrt width on one side only, other side frozen/log?  -> look for a TOWER (#28) before trusting the exponent: build the first-arrival table first.
      │     sqrt both sides, irregular word, no law?             -> turning-point trace; if no family closes within the session STOP at validated-simulation/verified-law.  [history: #27, #31]
      │
      ├─ MACRO RULES (the part that produces proofs)
      │     1. family at first-arrival configurations (tape at each new extreme), parameters tabulated per record.
      │     2. rules = abstract config -> config at next first arrival, run from a GRID of abstract configs with the naive stepper (not from the orbit),
      │        including degenerate values (0, 1) where extra rules hide. Fit step counts with exact rationals per residue class, re-check on the whole grid.
      │     3. NEGATIVE checks: wrong parity / wrong prefix / just outside the domain must halt or fail (this is the invariant). Test the rules that really use the parity.
      │     4. closure: compose rules over one cycle, exact integer algebra for many cycles, closed-form record times; compare with fastsim `--at t --dense` at t up to 1e10-1e13.
      │     5. halting reduction from the table: who writes the halt symbol, who reads it; show every rule instance avoids the halting context (symlife.c for lifetimes).
      │     Result levels: grid + argued sweep induction + closed cycle = proof-draft; exact law checked on a range only = verified-law.  [history: #24, #26, #28, #29, #33, #34, #35]
      │
      ├─ chaotic return map (#1, #22 type) -> derive the return map, iterate to 1e7 returns, bimodal synthetic-tape tests; do not aim for a proof.  [history: #14 lessons, ZOOLOGY_FINDINGS, PHALT_RANKING sec.4]
      │
      └─ stop rules: time-box; if no closed family, record the exact record laws, the family at records, the negative (razor-edge) test, the conditional theorem and the missing lemma. [history: #27, #30, #32]
```

## 2. Deliverables for every machine (this is the whole housekeeping list)
| file | when |
|---|---|
| `machines/NNNNNN/notes.md` | observations, always (block is written by `bb add`/`bb cat claim`; narrative below it): status, evidence, what was run, results, what is NOT established, next steps |
| `machines/NNNNNN/proof/proof.md` + `check.py` | proof-draft / proven, or a conditional reduction; the checker must exit 0 (use `bb.proof`) |
| `work/NNNNNN/meta.json` -> `make add N=N` | always: becomes `machines/NNNNNN/meta.json` (the record) and regenerates `generated/` |
| `make horizon N=.. STEPS=.. NOTE=..` | whenever a longer no-halt run was done |
| `CHANGELOG.md` (3 lines) | always |
| lesson | only if it changes the tree above: edit this file, do not append a diary |
Then: `make verify` (if proofs changed), `git add -A && git commit`, `git fetch origin && git rebase`, `git push`. Deliver `generated/BB26_holdouts_catalogue.xlsx` with SendUserFile if wanted. Never retype a file: edit on disk.

## 3. Rules
- Evidence ladder: none < empirical < verified-law < validated-simulation < proof-draft < proven. `proven-*` status needs a non-empty `claims.proven`; `proof-draft` may sit on an undecided machine.
- fastsim is `validated-simulation` for a machine only after fast==naive at 2e7 steps (done by `make machine`).
- Difficulty (1 + 9·Σ w·d/20, w = .5/1/1/1/1.5) measures what a proof still needs, not what was observed. Components are subjective; see `docs/DIFFICULTY.md`.
- p(halt) is the judgement in `docs/history/PHALT_RANKING_2026-10-28.md`; update with `bb cat phalt N P` only with a stated reason.
- Always test a claimed lemma in the negative direction. A grid is a regression test of a paper argument, not the argument.
- Never expand a tower; a symbol with fixed lifetime means finitely many local contexts (provable), a long-lived abundant halt symbol gives no handle.

Automated deciders: `python3 -m bb decide N` (see docs/EXTEND.md for adding more). Stages: `bb stage triage|horizon|symlife|zoo N`.

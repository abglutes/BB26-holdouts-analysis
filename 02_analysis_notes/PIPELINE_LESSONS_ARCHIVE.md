> ARCHIVE (per-session diary, v3.2, kept verbatim). The current procedure is the decision tree in `PIPELINE.md`; read this file only when a decision-tree step points to a lesson here.

# Analysis pipeline per machine (version 3.2, 2026-10-18; lessons through #14 added 2026-10-28) — fastsim integrated

Replaces `PIPELINE.md` (version 3.1). Folder layout: see `00_README_INDEX.md` (`01_start_here` ... `05_holdout_list`); the holdout list excerpt has 3 header lines, so list line N is file line N+3. Aim unchanged: either decide the machine with a real proof, or leave it **undecided with the strongest exact, checkable structure**. Simulation is never a proof.
What is new in v3: **`fastsim` (exact accelerated simulator) is the simulation stage** in Stages 1, 3, 4, 5 and 6 (triage, growth class, records, usage, tape snapshots, lemma-instance runs from synthetic tapes), and Stage 6 gained a **macro-rule table** step (learned on #24) that ends in a mechanically checked closure.
Commands: `fastsim` = `fastsim/fastsim.c` built with `gcc -O3 -march=native -o fastsim fastsim.c -lm` (see `FASTSIM.md`); `bbfast.py` is its Python driver. `./bb ...` commands from v2 are unchanged.

## Stage 0 - what the wiki pipeline has already done (not repeated here)
Unchanged from v2: bbchallenge enumeration filters, `lr_enum_continue` to 100M steps, @mxdys' CTL/MitM batch, FAR (CPS_LRU variants, RWL_mod), linear-rule Enumerate, `Inductive_inf.v`. The wiki's later table reports 412,086 holdouts, so check the machine against the newest list before a long analysis. Cyclers, translated cyclers and bouncers cannot be expected here.

## Stage 1 - exact halting check and cheap deciders (fastsim triage)
1. **Validate the tool on the machine first** (once per machine): `fastsim -n 2e8 --usage M` and `fastsim --naive -n 2e8 --usage M` must print identical steps, pos, min, max, width, record counts and every usage count (done for #24, #25 and #29; the C `naive` engine is built into the same binary).
2. Triage run: `fastsim -n 1e12 -t 60 --checkpoints --usage M`. A `status=halt` is a complete proof of halting. `status=nonhalt_translated_cycler` is a complete proof of non-halting (head runs through blank tape with a periodic state cycle; `--no-detect` disables it only for validation).
3. A `timeout`/`budget` status proves nothing. Record the step reached (`Verified to`), the width exponent (`width_exponent=`) and which halt-predecessor cell was never read (usage line: e.g. `A2` absent for #24).
Engines: `--engine auto|block|flat` (block = periodic-block chain skipping for bouncers; flat = block-memoised tape for counters; auto switches). Use `--blk 2|4|8`, `--pd N`, `--thr N` only for tuning; results are engine-independent by construction and by validation.

## Stage 2 - FAR ladder (`./bb prove N`, `./bb far N`)
Unchanged: suffix/window DFAs, k <= 6 (9 on request); a closed abstraction never reaching the halt cell is a non-halting certificate re-checked by `proofs/verify_far.py`. Expect failure for counters and nested bouncers.

## Stage 3 - empirical analysis (fastsim; `./bb analyze N` for the auto report)
- Growth class: `--checkpoints` prints width at every doubling and fits the exponent (about 0.333 cubic-time #22/#24/#26/#29, 0.5 sqrt-type #25, none/bounded for log-width counters).
- Records: `--records N` (first N left/right records `position@step`). Always run `--records` to a long budget and fit the gaps (quasi-polynomials show up as constant k-th differences with a period; this is how #24's period-3 cubic law was found; for #29 the left record times fit (k+1)^3-3 directly).
- Snapshots: `--at t1,t2,... --dump` (periodic blocks, `pattern x cells`) and `--dense` (exact tape `lo hi string`). Take snapshots exactly at record times.
- Usage: `--usage` gives exact transition counts (identical to the naive run).
- For small structure (first few hundred turns) use a turning-point trace (`tr24b.py` style: tape printed at every direction change with periodic runs compressed); this made the #24 macro-structure readable in minutes.

## Stage 4 - frontier families and symbol writers (`./bb frontier N`)
Unchanged. Fast snapshots from Stage 3 can replace `build/trace` for long budgets.

## Stage 5 - frontier-map verification (`./bb fmap N`)
Unchanged; fastsim `--tape SPEC --head H --state X` runs the map from a synthetic family member (`SPEC = PATxN,PATxN,...`) with exact step counts at budgets beyond the naive tools.

## Stage 6 - manual structure and the macro-rule table (this is where proofs come from)
1. Find the configuration family at records (`Pre 5^a 1 (32)^k 3 [B:0]` for #24) and tabulate its parameters per record (regex on `--dense`). Look for period and for linear relations between parameters.
2. **Macro-rule table (new).** Cut the orbit between two family members at the head's turning points. Name each recurring configuration shape with parameters (X, Z, Y for #24). For each shape pair find the rule `shape(params) -> shape(params')` and its exact step count by running an exact simulator **from the abstract configuration** (not from the orbit) over a parameter grid (`tmsim.py`: `run_until(L,state,R,target)` returns the step count when the target is reached or `('HALT',n)`). Fit T as an affine/quadratic function and re-check it on the whole grid including other left words / parities.
3. **Reachability invariants.** Test each rule on the *wrong* parity/context too: if it can halt there (#24: Z(3,3,b) halts), the proof needs an invariant that the orbit never enters that context (for #24: parity of A = a+k+2 tied to the left word).
4. **Closure.** Compose the rules over one cycle of the family, check the parameter algebra (exact integers, many cycles) and obtain the closed-form record times; cross-check against fastsim exact record times far beyond the checked range (#24: t(2000) = 192,392,282,072 exact).
5. Sweep induction: each rule is a bounded number of sweeps over runs u^n with at most |Q| = 2 entry states, so it is eventually periodic after at most 2 periods; verify the affine behaviour for n well beyond that (done for n <= 30-40). This is the argument used by fastsim's chain step; it is argued, not formalised.
6. Halting reduction (as in #23): from the transition table find the exact local event that would halt and show every rule instance avoids it.
7. Candidate safety invariants: `./bb closure N --pred ...` (k-window closure; leaks mean not window-local).

### Notes from #26 (v3.1; same stages, sharper recipe)
- **Rules from first-arrival.** When the family is the tape at each new right-edge arrival, define every rule as "abstract config -> config at the next first arrival of the head at a new right cell" (a short naive loop with a move counter, or `fastsim --tape SPEC --head H --state B --records 1`); the rules then partition time exactly and the step counts are the record gaps.
- **Fit with exact rationals.** Fit T (and left-extension offsets) as a quadratic in the parameters per residue class with exact rational least squares (`Fraction` normal equations; no sympy needed) and then check on the whole grid; a fit that is exact on 100+ points and an integer on its residue class is almost certainly the law.
- **Probe the domain and the negative case.** Scan a beyond the family's range to find where the formula stops (#26: a <= floor(b/3)+1), and run the context with the wrong residue/tail (#26: b = 1 mod 3 without tail halts, with its own exact formula). These two tests are what make the proof an invariant argument rather than a fit.
- **Entry and big-time check.** Find the earliest orbit point from the blank tape (#26: step 52), derive tau(a) by summing the cycle cost, and check the *exact tape* with `fastsim -n t --at t --dense` at t = tau(a) for a ~ 1e3-1e4 (here 6.8e12 steps).
- **Records follow.** Right records are the first-arrival events; left records are the first-arrival events plus exact offsets inside a rule (fit the offset of the first new left cell inside each rule); check against `--records` for the whole run.

## Stage 7 - inductive proof of lemmas (`./bb lemma N spec.toml`)
Unchanged (block engine `bb26/induct.py`: proves one-pass lemmas for all parameters above the bounds). For machines like #24 the macro-rule table of Stage 6 can be fed to the engine rule by rule to replace the finite-grid evidence by a symbolic proof; this has NOT been done yet.

## Stage 8 - catalogue, honesty, delivery
`meta.toml` per machine, `notes.md`, tools/data/proofs; `./bb check`; `./bb report`; `python3 scripts/build_exports.py`; or, outside the repo, write `bb26_catalogue/meta/NNNNNN.json` and run `python3 catalogue.py add meta/NNNNNN.json` (rebuilds CATALOGUE.md, bb26_catalogue.html and the xlsx from `data/machines.json`); copy to labelled output folders and re-zip. Cross-check with an independent analysis when available. Per machine a `proofs/` folder holds `PROOF.md` + the mechanical checker (`holdout17_*`, `holdout24_*`).

## Lessons from #27 (no proof reached)
- When no macro-rule family appears after the turning-point trace (zone hierarchy of irregular lengths, irregular record gaps), stop at `validated-simulation`/undecided rather than forcing a fit; record the table-derived halting reduction (who writes/consumes the halt symbol) and the usage identities instead.
- Re-read the transition table before writing a halting-mechanism claim: state names matter (#27: B2 = `5LB` keeps state B). Check such claims with a short naive tracer over the neighbouring reads.

## Lessons from #28 (proof-draft reached in one session)
- **Look for a tower before fitting growth laws.** Width ~ sqrt(t) up to 1e13 (exponent 0.499) looked like a #25/#27-type sqrt bouncer, but the first-arrival table (Stage 6) closed with five exact rules and a parity invariant: a nested doubling counter whose level sizes are a tower (s_{n+1} = 2^(s_n+3 or 4) - 3). Always build the first-arrival macro-rule table before classifying by growth exponent.
- **Rules from a *grid of abstract configurations*, not from the orbit.** A rule is any family member with its parameters free; verify it with a naive stepper (`arrive()` in `03_proofs/holdout28_proof_check.py`) on a grid of P/p/q/r, including degenerate values (p=0, q=0, r=1) which are where extra rules (ALPHA/BETA/GAMMA) hide.
- **Read sweep lemmas off the table.** For 2-state machines every turn is one table entry (S-A2: A2=1LA sweeps 2^k to 1^k, etc.); write the rule as a chain of such sweeps (see `holdout28_PROOF.md` section 2/3). The grid check is then a regression test of a paper argument. Parity conditions appear as "state after k flips" (S-45).
- **Negative checks must target the right rules.** R1 needs no parity; R2/ALPHA/BETA do (q=0). A negative test of the wrong rule passes for the wrong reason; test even r only where the proof uses parity.
- **Never expand a tower.** Check the level recursion by iterating the macro system only to the first two levels, then by the algebra E(P,p,r) -> E(P,0,2^p(r+3)-3) and exact sums (round cost 4r^2+17r+16); do not evaluate 2^(2^257).
- **Big-time check with fastsim.** Compare `fastsim --at t --dense` with the predicted tape (state, head, tape) at macro boundaries from 1e8 to 3e10; fastsim's `--records` list gives the left-record time (-2 at 86436 = W_1 + 3*253 + 5) as an independent check of the level-boundary formula.
- **Housekeeping.** `catalogue.py add meta/NNNNNN.json --out ../01_start_here` regenerates the catalogue (needs `openpyxl`); project docs are only reachable through the Projects tool, so extract needed files from the session transcript when `project_read` output must be put on disk.

## Lessons from #29 (proof-draft reached in one session; cubic bouncer with one sweep level)
- **Pivot decomposition.** When the orbit is a superround containing a long inner loop, decompose it into: a *setup lemma* (entry config -> pivot config P), *rounds* P(j,m,E) -> P(j-1,m',E') (here a sweep right turning 1^m into 3^m and back, with a transient where the head meets the end word E), and a *final rule* at j=0. The round time was independent of j, which is why the total is a clean sum.
- **End word = finite automaton.** The tail E only ever takes five shapes (`5^c`, `0 5^c`, `''`, `4 5^c`, `2 5^c`), each a short local transient (3-4 table steps read off the table) acting on m and E. Grid-check each shape (E up to 7 fives, j 1..10, m 0..25) against the naive stepper; the composite closed form C(a,b) -> C((a+3b+3)/2,(a-b+1)/2) then follows by iterating the automaton.
- **Domain of the closed form is the parity invariant.** a>b with a-b odd is closed (a'-b'=2b+1). a-b even ends in end word `4 5^c` -> a garbage tape that halts after exactly m+1 steps; a<b is off the orbit. Make these negative checks part of the checker (here also asserted: no `B2` read on the orbit).
- **Record formulas drop out of superround times.** T(3n-1,n)=12n^2+18n+7 and T(3n+1,n)=12n^2+30n+19 are differences of cubes, so t_k=(k+1)^3-3; right records have a separate closed form (parity of k). Check 4,000 records vs `fastsim --records` and the exact tape at k=9999 (t = 999,999,999,997) with `--at --dense`.
- **Checker runtime.** The #29 checker takes several minutes when the fastsim big-time and record checks are included (run it in the background); rule grids alone take seconds.
- **Project data hygiene.** `bb26_catalogue/data/machines.json` and the xlsx were out of date (no #28; 23 machines) although FILES.md said otherwise; always compare the record count in `machines.json` with the index before `add`. The xlsx (binary) cannot be written with `project_write`: deliver it in chat.

## Lessons from #30 (no proof; Fibonacci-type nested counter, log width)
- **Extract, do not retype.** `project_read` output can be put on disk with `04_tools_code/extract_project_docs.py OUTDIR [substr...]` (reads the session transcript). Sequence: `project_read` machines.json, html_template.json, md_static.json, catalogue.py -> extract -> copy the attached xlsx to `data/template.xlsx` -> `python3 catalogue.py add meta/NNNNNN.json --out DIR` -> `check` -> `project_write ... local_path=` each output. Do this at the start of the housekeeping stage, not after the analysis note.
- **When no macro-rule closes** (inner cascade with turn counts 18,30,50,82,...), still record: exact record laws (here t_n=34F_n+22F_{n-1}-9n-22 to 1.4e11 steps), the exact tape family at records (F(k)=0 3^k (23)^(k-3) 2 0232), its return rule from *synthetic* tapes (34F_{k-1}+22F_{k-2}-9 steps), and a negative test: neighbouring parameters j != k-3 all halt (razor edge, so the proof needs a balance invariant).
- **fastsim practicalities.** `--at T --dense` needs `-n T` (else it runs to the budget); run big record sweeps in the background (1.5e11 steps exceeds a 2-minute tool limit).
- Status stays `undecided`/`verified-law`; difficulty 4.4 (A1 H3 L2 R2 C0).

## Lessons from #31 (no proof; rotor-router counter, sqrt right / log left)
- **Look for a rotor structure first.** Cells that cycle through symbols under one state with fixed exit directions (here 1->3->4->5->1 exiting R,L,L,R) make the bulk a rotor-router walk; the other state is a boundary/carry. Visit counts (`--usage` and dense tapes) then give a tent profile. Width exponent ~0.5 on one side with log width on the other is the signature.
- **Narayana scaling.** Check ratios of consecutive left-record times against algebraic constants (here rho^2, rho^3=rho^2+1). If the ratio converges but exact linear recurrences (order <= 13, constant/n/parity terms) fail, the structure has an irregular O(10) correction: record this as a negative result and stop at verified-law (as #27, #30).
- **Skeleton run lengths.** Extract run lengths from the dense tape at records; one sequence appears shifted by one index per record (4-run c(n+1)=5-run c(n)-1 ...). Fit that single sequence, not each run separately.
- **Efficiency.** Parsing tapes with a lazy regex can blow up (catastrophic backtracking); use string scans. Background fastsim runs (`-n 2e12`) may not finish in the sandbox: take 1e9 for the checker and keep longer values as offline claims.
- Difficulty 6.8 (A2 H3 L3 R3 C2); next machines #32-#35.

## Lessons from #32 (no proof; exact 3-rule macro law, nested base-3 counter, log width)
- **Synthetic tapes with a free parameter find the law fast.** Once the right-record tapes show `prefix (pair)^a suffix`, start fastsim from `--tape "133x3,23x{2m},0x1" --head 3+2m --state B` for m = 0..9 and read the first-arrival record times and `--at --dense` tapes: the times fit `a*3^m+b` (differences x3) and the tapes close in a cycle A->B->C->A (m -> m, m+1, m+4). `--tape` counts are *cells*, not repeats.
- **Check the orbit identity.** Sum of the cycle times gives the record recurrence (here 420*3^m-3 summed over m=4j reproduces T_{j+1}=81T_j+240j+177) - this ties the synthetic rules to the real orbit.
- **Negative test.** Neighbouring prefixes (135, 155) halt at A5: the family is not closed under arbitrary prefix digits.
- Stop rule used: when the 3^m factor needs a nested sweep recursion that is not found within the session, stop at verified-law, state the conditional theorem, and list the missing lemma.
- Difficulty 3.5 (A1 H3 L1 R1 C0); next machines #33-#36.

## Lessons from #33 (proof-draft reached; branch-free 3/2 map on pure blocks)
- **Look for pure blocks.** When left records are paired and width ~ sqrt(t), snapshot the tape at every record (`--at ... --dense`) and test which are `1^n`: the head in A on a fresh blank before a pure block is a *return state with one parameter*; fit the map n -> n' by classes mod 4 (here (3n+3)/2 and (3n-7)/2) before building rules.
- **Chain of intermediate families.** Rules from pure `P(n)` pass through four named shapes (E, D, F, G) that carry two parameters (a,k); build them from the *event trace*: compress `state+symbol` events into loops (`{A1}xn`, `{...}`) and read the sweep lemmas off the loops (RA, RB, ALT5, DL).
- **Shape stability check.** For the long rule D(a,k) the compressed trace has one skeleton for all a>=6, k>=2 and loop counts are affine in a/3 and k: check it mechanically (`sec3` of `holdout33_proof_check.py`). This replaces the hand argument but is still a finite-grid argument.
- **Halting reduction to a local fact.** Write the exact event that reads the halt cell (here an A3 with a 2 on its left) and check it over every rule run (`sec2b`); a stronger statement than usage counts.
- **Symbolic executor.** A greedy run-length executor with affine exponents was started; it got stuck at the arrival stop-condition and non-merging of adjacent `1` runs. Do it with a separate canonicalisation step if attempted again; time-box it.
- **Big-time check.** `fastsim -n T --at T --dense` at macro-predicted T: 22 cycles to 4.6e10 in about 2 minutes; the checker exposes it as `--fastsim PATH --jmax N`.
- Difficulty 3.0 (A1 H2 L0 R2 C0); next machines #34-#37.

## Lessons from #14 (HALTS at 4,192,172,638 steps; found by a horizon sweep, 2026-10-28)
- **A lawless machine with a short horizon is the likeliest halter.** #14 had no law, a heavy-tailed irregular right word and a horizon of only 1e9 (3e9 in the zoology run); it halted at 4.19e9, 1.4x beyond. Before analysing any lawless / chaotic holdout, run fastsim to the largest horizon the budget allows (`-n 1e12 -t 200`; bouncers reach 1e11-1e13 in minutes, counters about 5e8 steps/s) and record it. Do this for every machine whose `ran_steps` is below 1e11 and which has no exact law.
- **A halt is the whole proof.** Confirm it with a second, independent engine (fastsim --naive plus a separate C simulator; `holdout14_proof_check.py` embeds one and also checks a Python simulator for the first 2e6 steps) and record the checker; no lemma work is needed. Compare the usage tables between engines.
- **Read the halting event from the table.** 4 is written only by B2; B1 (5LB) stays in B and moves left, so halting = "B reads a 2 whose right neighbour is a 1". Histogram the right/left neighbours of the state-reads that precede the halt (naive C run, a few lines): here the context occurred exactly once in 4.19e9 steps.
- **Symbol-lifetime tracker (`04_tools_code/symlife.c`).** `symlife MACHINE SYMBOL STEPS` tracks the birth step of every cell holding the symbol: it prints writes, erases, max simultaneously live, max lifetime and a log2 lifetime histogram. A halt symbol with a fixed lifetime (e.g. exactly 2 steps) means only finitely many local contexts matter (provable lemma); a long-lived abundant symbol (#14: 8,503 live, lifetimes to 1e9) gives no such handle. Use it to order undecided machines; it is evidence, not a proof.
- **Bimodal synthetic-tape test for return maps.** Start from random tapes of the orbit's shape (#1: 3^x 4^e 5^y; #22: 0 2 3^a 4^b 2); if survivors of the early window never halt later (zero halts after the early stage, although a constant hazard predicts many), a forward-invariant non-halting set exists. Also test closure: images of surviving synthetic tapes under the return map must survive (#22: 373 of 373). Do not use the 'orbit avoids halting lines' argument alone: a random-orbit hazard model shows that zero hits is expected.
- **Out-of-sample predictions of exact laws.** When a closed form predicts a tape and time far beyond the horizon, test it with `fastsim -n T --at T --dump` (#32 A(24) at 1.48e12; #34 t_8; #35 t_12, t_13; #16 two more Pell records): all passed. Record it as a computed claim; it raises confidence but is still `verified-law`.

## Rules
- Simulation (including fastsim) is never a proof, except the translated-cycler and halt statuses of fastsim, which are complete proofs.
- `fastsim` results are `validated-simulation` only after the exact comparison with the naive engine in Stage 1.
- A law verified on a finite range is `verified-law`; a rule family checked on a large grid plus an argued sweep induction and a closed algebraic cycle is `proof-draft`; `proven` needs machine-checked (Rocq/Lean) or fully rigorous proof.
- Difficulty measures what a proof still needs, not what has been observed.
- Always test a claimed lemma in the negative direction too (wrong constants rejected; wrong parity/context may halt).
- (#34) For log-width counters find the first-arrival family by running fastsim from SYNTHETIC tapes (`--tape --head --state --records`) over a parameter m, fit the pass time (here 28*2^m-17), then chain the passes to a closed form and confirm with `--at --dense` on the real orbit. Check the odd and even parameter classes separately: only one class lies on the orbit. A pass law that holds for all tested m is `verified-law`, not `proof-draft`, until the inner counter is abstracted and proved.
- (#35) A two-parameter first-arrival family F(a,b)=3^a 1 3^b [B:0] came from reading the first-arrival tapes at right records of the real run, then probing synthetic (a,b) grids with `--tape --head --state --records` and fitting T(a,b) as affine in a (slope and intercept fitted separately per b, then fitted in 2^b, 4^b, b with exact rationals); always probe even/odd b: the even class had a different tape (1 -> 2) and is off the orbit. When the orbit parameter recurrence (b_n=2n-5, a_{n+1}=a_n+2^b_n-1) is closed form, verify the chain against `--records` and `--at --dense`. A pass law checked for b<=15 and a<=12345 is still `verified-law`: the inner counter word and the ruler-like turning-depth sequence were observed (2^b left records, three-bounce cycle) but no sub-pass recursion was found, so no proof. Difficulty 4.4 (A1 H3 L1 R3 C0). Next machines: #36-#40.

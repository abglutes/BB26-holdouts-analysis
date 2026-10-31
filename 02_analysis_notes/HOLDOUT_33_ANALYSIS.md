# Holdout #33: `1RB2RA3LB4LB---2LB_2LA5RB1RA1LB1LA1LA`

Status: **non-halting, proof-draft** (script-checked macro-rule proof, not Rocq-checked, not independently reviewed). Difficulty 3.0/10 (A1 H2 L0 R2 C0). Halt cell **A4** (list line 33, file line 36; halts iff A reads a 4).

## Pipeline summary
1. **Triage.** fastsim (project engine) equals `--naive` on this machine; no halt; A4 never read. Width exponent 0.498 (sqrt-type). Left records come in pairs.
2. **FAR / frontier.** Not run (bb toolchain not in project).
3. **Records and tape family.** Pure blocks: at selected left records the head is in state A on a fresh blank with tape `1^n` (P(n)). First at P(27), t=715, position -7; then P(37) 2186, P(57) 5373, P(87) 12420, P(127) 26731, P(187) 56602, ... The recursion is n -> (3n+3)/2 (n=1 mod 4) or (3n-7)/2 (n=3 mod 4), always odd and >=17: a closed, branch-free 3/2 map (Collatz-shaped but deterministic and closed, no escape).
4. **Macro rules** (rules from synthetic tapes on parameter grids): seven rules R1-R7 (see PROOF), step counts exact, composed by an outer loop E(0,k0) -> E(6j,k0-2j) in 288j+28j(j-1) steps; cycle times 175m^2+390m-9 (m even), 175m^2+530m+22 (m odd) for n=7+10m.
5. **Sweep structure.** Each rule is a loop of RA / RB / ALT5 / DL sweeps; the compressed event trace of D(a,k) has a fixed skeleton (46 items; 35 for k=1) with counts affine in a/3 and k. DL is an 11-step iteration over `2 2 2` (3 cells per 11 steps).
6. **Halting reduction.** A4 is read iff an A3 event has a 2 on its left. In all rule runs the left neighbour is always a 1 (4,900 events).
7. **Big-time check.** `fastsim -n T --at T --dense` returns state A, head on the new blank and tape exactly `1^n` at the macro-predicted time for 22 consecutive cycles (to t=4.64e10, n=182,067).

## Not achieved
Rules are verified on grids and via loop-skeleton stability, not by a symbolic induction (a symbolic run-length executor was started but not finished). Left/right record positions were not compared record-by-record with `--records` in the checker (`--fastsim PATH --jmax N` checks the cycle-time tapes only; j=1..22 to 4.64e10 were run).

## Next steps
Symbolic proof of R1-R7; Rocq; independent review.

Checker: `03_proofs/holdout33_proof_check.py` (pure Python, ~6 s; `--quick`).

# Holdout #33: `1RB2RA3LB4LB---2LB_2LA5RB1RA1LB1LA1LA`

<!-- BB:OBSERVATIONS (read by generate/; edit here, keep the headings) -->
## Observations

### Summary
From t=715 the orbit sits in the closed family of pure blocks P(n)=1^n, odd n>=17, entered at P(27). One cycle is P(n) -> E(0,(n-17)/2) in 2n+55 steps, then (E -> D in 151, D(a,k) -> E(a+6,k-2) in 137+28a/3, k>=2) repeated (n-17)/4 times, then D(a,0) -> F(a+6) in 111+14a or D(a,1) -> F(a+4) in 91+28a/3, F(X) -> G(X) in 141 and G(X) -> P(X+21) in 235. Configurations: E(a,k)=12 1^6 (12)^5 1^a (12)^k 2, D(a,k)=1^15 (12)^2 1^a (12)^k 2, F(X)=111 (12)^8 1^X, G(X)=12 1^12 (12)^3 1^X. All rules are loops of four sweep lemmas (RA: A over 1s, RB: B over 1s, ALT5, DL: an 11-step iteration over 2 2 2). The composite map is n -> (3n+3)/2 for n=1 mod 4 and (3n-7)/2 for n=3 mod 4, always odd and >=17, so the family is closed and the orbit is unconditional (no free branching). Halting needs A to read a 4; every written 4 is read at once by B (A3 count = B4 count), A4 never on the orbit. fastsim: exact tape P(n) at 22 predicted cycle times to 4.6e10 steps.

### Proven claims
- Never halts (proof-draft): the family P(n), odd n>=17, is closed under seven exact macro rules (E->D 151 steps; D(a,k)->E(a+6,k-2) 137+28a/3; D(a,0)->F(a+6) 111+14a; D(a,1)->F(a+4) 91+28a/3; F->G 141; G->P(X+21) 235; P(n)->E(0,(n-17)/2) 2n+55) giving n->(3n+3)/2 or (3n-7)/2; orbit entered at P(27), t=715; A4 never read since every written 4 is consumed by B3 immediately. See proof.md and check.py. Script-checked only; rule proofs rest on a four-lemma loop decomposition with grid and shape-stability checks, not on a symbolic induction; not Rocq-verified, not independently reviewed.

### Computed claims
- check.py (full mode, 6 s, 0 failures): naive 3e6 steps, A4 never read, A3 reads = B4 reads; DL 11-step identity for all 36 neighbour pairs; rules on grids (E->D a<=45,k<=30; D(a,k)->E a=0..45 step 3, k=2..30; D(a,0)->F and D(a,1)->F a<=90; F->G and G->P X<100; P->E odd n 17..299); D(3i,k) loop skeleton constant (46 items; 35 for k=1) for i=2..30 with loop counts affine in i and in k; closure of odd n in [17,20001]; cycle-time formulas; macro orbit = naive arrive() chain for 9 cycles (exact tapes and step counts); naive run in state A on a fresh blank before 1^n at the 6 first predicted (t,n).
- fastsim --at --dense gives state A, head on the new blank, tape 1^n exactly at the predicted times for 22 consecutive cycles (j=1..22, n up to 182,067, t up to 4.64e10).
- Width exponent 0.498; usage A3 = B4 throughout.

### Open claims
- Rules are verified on finite grids and by loop-shape stability, not proved symbolically for all parameters.
- Not formalised in Rocq/Lean, not independently reviewed; FAR/frontier tools not run.

### Next steps
- Symbolic run-length proof of rules E->D, D->E, D->F, F->G, G->P, P->E (replace the shape-stability check by exponents-affine execution; a first symbolic executor was started but not finished).
- Formalise the closed map and the sweep lemmas in Rocq.
- Independent review; FAR ladder not run (bb toolchain unavailable).

### Horizon log
<!-- /BB:OBSERVATIONS -->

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

Checker: `machines/000033/proof/check.py` (pure Python, ~6 s; `--quick`).

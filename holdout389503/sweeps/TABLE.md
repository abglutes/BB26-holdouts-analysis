| sweep | role | engine args | machines covered | halts | non-halts | undecided | core-h | notes |
|---|---|---|---|---|---|---|---|---|
| `S0_direct` | prefilter | `--steps=1e6 --bcyc=1` | 389,503 | 0 | 0 | 389,503 | 0.8 | direct sim 1e6 steps; decides nothing; records tape extent per machine (feature used to prioritise) |
| `S1_macro3` | early sweep | `--k=3 --ms=2e7 --tms=400` | 5,431 | 19 | 0 | 5,412 | 0.6 | k=3 random order; stopped at 5,431 machines (superseded by banded S2/S4) |
| `S2_bandA_k4` | targeted band | `--k=4 --ms=3e7 --tms=300` | 36,580 | 1,163 | 2 | 35,415 | 3.0 | extent 1000-1130 (band A), complete on its band |
| `S3_bandC_k4` | targeted band | `--k=4 --ms=3e7 --tms=300` | 867 | 4 | 0 | 863 | 0.1 | extent 120-180; stopped at 867 of 9,228 (inefficient); remainder run as S3b |
| `S3b_bandC_k4` | completion | `--k=4 --ms=3e7 --tms=300` | 8,307 | 0 | 0 | 8,307 | 0.7 | remainder of band C |
| `S4_ext1131_k4` | targeted band | `--k=4 --ms=3e7 --tms=180` | 67,119 | 598 | 1 | 66,520 | 3.3 | extent >= 1131, complete on its band |
| `S5_deepA_k6` | targeted band | `--k=6 --ms=2e8 --tms=600` | 12,000 | 241 | 0 | 11,759 | 2.0 | k=6 2e8 it 600 ms on 12,000 random band-A leftovers |
| `F1_k3_400` | FULL SWEEP | `--k=3 --ms=2e7 --tms=400` | 386,804 | 184 | 0 | 386,620 | 29.4 | k=3, 400 ms, whole list |
| `F2_k4_300` | FULL SWEEP (part 1) | `--k=4 --ms=3e7 --tms=300` | 351,436 | 668 | 1 | 350,767 | 28.1 | k=4, 300 ms, 351,436 machines |
| `F2b_k4_300` | FULL SWEEP (part 2) | `--k=4 --ms=3e7 --tms=300` | 35,566 | 0 | 0 | 35,566 | 2.9 | same parameters on the 35,566 undecided machines not in part 1 |
| `F5_k6_600` | FULL SWEEP | `--k=6 --ms=2e8 --tms=600` | 386,620 | 994 | 0 | 385,626 | 64.4 | k=6, 600 ms, whole list |
| `G1_k6_2500` | FULL SWEEP (part 1) | `--k=6 --off=0 --ms=2e10 --tms=2500` | 100,567 | 1,626 | 1 | 98,940 | 69.2 | k=6 off=0, 2.5 s, 100,567 undecided machines with extent >= 1000 |
| `G2_k6_1000` | FULL SWEEP (part 2) | `--k=6 --off=0 --ms=2e10 --tms=1000` | 285,059 | 435 | 0 | 284,624 | 79.2 | k=6 off=0, 1 s, the 285,059 undecided machines with extent < 1000 |
| `H1_hl2_1300` | FULL SWEEP (hash-life) | `--base=2 --nodes=8e6 --tms=1300` | 383,564 | 1,045 | 3 | 382,516 | 138.6 | hash-life base 2, 1.3 s, all 383,564 undecided machines (random order); tests in reports/report_H1_hashlife.md |
| `D5_direct_2p2e9` | direct (no macro) | `--steps=2.2e9 --lanes=5 --tape=2^28` | 382,516 | 787 | 1461 | 380,268 | 236.3 | d2 purely direct, 5-lane interleaved, cap 2.2e9 steps; 787 halts + 1,461 (translated) cyclers; every survivor simulated >= 2,200,000,512 exact steps |
| `L1_lfar` | FULL SWEEP (learned FAR) | `lfar --levels=16:6,28:12,22:9,36:14,16:2:1:1:20000,24:4:1:1:30000,40:2:1:1:30000,60:3:1:1:60000,32:8:1:1:30000,80:4:1:1:60000 --steps=1e5 --levels2=22:9,28:12,36:14 --steps2=1.5e6 --nmax=200 --fill=sink` | 380,268 | 0 | 81,409 | 298,859 | 14.0 | learned-DFA FAR non-halting decider; every certificate re-checked independently |
| `P1_sip` | FULL SWEEP (shape-invariant prover) | `sip.py --tlimit 12` (SETTING in sip.py: s0=12000 macro-steps, s0maxsig=100, nmacro=60000, R=12, maxrounds=40) | 298,859 | 0 | 514 | 298,345 | 31.9 | learned shape/polytope invariants closed by symbolic execution + exact LP; every certificate re-checked by an independent exact checker; includes reference machine id 61958 |
| `R1_rulep` | FULL SWEEP (recursive inductive rule prover) | `rulep --front=1 --ks=4,2,12,6,8,3 --ops=20000 --work=150000 --blocks=60` | 298,345 | 21 | 11,362 | 286,962 | 5.0 | block sizes 4,2,12,6,8,3; recursive local rules + orthant closure; every certificate re-checked by verify_rulep.py |
| `R2_rulep2` | FULL SWEEP (recursive inductive rule prover, re-engineered + wider budget) | `rulep2 --front=1 --ks=4,2,12,6,8,3,1,5,7,9,10,11 --ops=100000 --work=1500000 --blocks=150 --maxrules=400 --tms=60000` | 286,962 | 22 | 1,027 | 285,913 | 37.2 | same local-rule + orthant-closure method as R1, flat shape table (~2.35x faster), block sizes 1-12, 7.5x budget; every certificate re-checked by verify_rulep.py |
| `L2_lfar_wide` | FULL SWEEP (learned FAR, wide-window re-run on L1 leftovers) | `lfar --levels=48:6,48:12,64:6,64:3,64:9 --steps=1e6 --nmax=300 --fill=sink` | 285,913 | 0 | 1,060 | 284,853 | 9.2 | learned-DFA FAR non-halting decider; every certificate re-checked independently |

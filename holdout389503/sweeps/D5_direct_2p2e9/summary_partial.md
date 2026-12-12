# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (305181/382516 done)
results: H=629 N=1179 U=303373  decided=1808 (0.592%)
cpu: 678772.6 core-s (188.548 core-h);  decisions/core-hour = 9.6;  avg 2224.2 ms/machine
non-halt proofs by type: tcyc_R=712, tcyc_L=466, cycler=1
halt step magnitude (10^k): 8:233, 9:396
NOTE: 5 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=303373

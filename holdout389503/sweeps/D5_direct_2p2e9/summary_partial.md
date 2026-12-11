# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (267705/382516 done)
results: H=555 N=1036 U=266114  decided=1591 (0.594%)
cpu: 595809.7 core-s (165.503 core-h);  decisions/core-hour = 9.6;  avg 2225.6 ms/machine
non-halt proofs by type: tcyc_R=614, tcyc_L=421, cycler=1
halt step magnitude (10^k): 8:204, 9:351
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=266114

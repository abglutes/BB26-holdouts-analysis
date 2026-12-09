# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (120710/382516 done)
results: H=261 N=467 U=119982  decided=728 (0.603%)
cpu: 267873.9 core-s (74.409 core-h);  decisions/core-hour = 9.8;  avg 2219.2 ms/machine
non-halt proofs by type: tcyc_R=276, tcyc_L=191
halt step magnitude (10^k): 8:98, 9:163
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=119982

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (254748/382516 done)
results: H=523 N=991 U=253234  decided=1514 (0.594%)
cpu: 565567.8 core-s (157.102 core-h);  decisions/core-hour = 9.6;  avg 2220.1 ms/machine
non-halt proofs by type: tcyc_R=583, tcyc_L=407, cycler=1
halt step magnitude (10^k): 8:197, 9:326
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=253234

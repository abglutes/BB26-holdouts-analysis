# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (150353/382516 done)
results: H=336 N=595 U=149422  decided=931 (0.619%)
cpu: 334995.9 core-s (93.054 core-h);  decisions/core-hour = 10.0;  avg 2228.1 ms/machine
non-halt proofs by type: tcyc_R=351, tcyc_L=243, cycler=1
halt step magnitude (10^k): 8:130, 9:206
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=149422

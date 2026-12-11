# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (219179/382516 done)
results: H=472 N=856 U=217851  decided=1328 (0.606%)
cpu: 486608.6 core-s (135.169 core-h);  decisions/core-hour = 9.8;  avg 2220.1 ms/machine
non-halt proofs by type: tcyc_R=501, tcyc_L=354, cycler=1
halt step magnitude (10^k): 8:180, 9:292
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=217851

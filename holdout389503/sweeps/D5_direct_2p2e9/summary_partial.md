# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (194775/382516 done)
results: H=423 N=760 U=193592  decided=1183 (0.607%)
cpu: 433798.7 core-s (120.500 core-h);  decisions/core-hour = 9.8;  avg 2227.2 ms/machine
non-halt proofs by type: tcyc_R=443, tcyc_L=316, cycler=1
halt step magnitude (10^k): 8:163, 9:260
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=193592

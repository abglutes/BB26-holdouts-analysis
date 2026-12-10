# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (143524/382516 done)
results: H=321 N=558 U=142645  decided=879 (0.612%)
cpu: 319891.1 core-s (88.859 core-h);  decisions/core-hour = 9.9;  avg 2228.8 ms/machine
non-halt proofs by type: tcyc_R=328, tcyc_L=230
halt step magnitude (10^k): 8:124, 9:197
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=142645

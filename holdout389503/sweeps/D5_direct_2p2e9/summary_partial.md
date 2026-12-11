# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (227398/382516 done)
results: H=483 N=889 U=226026  decided=1372 (0.603%)
cpu: 504534.4 core-s (140.148 core-h);  decisions/core-hour = 9.8;  avg 2218.7 ms/machine
non-halt proofs by type: tcyc_R=520, tcyc_L=368, cycler=1
halt step magnitude (10^k): 8:183, 9:300
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=226026

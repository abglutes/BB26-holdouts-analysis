# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (177617/382516 done)
results: H=383 N=702 U=176532  decided=1085 (0.611%)
cpu: 395696.6 core-s (109.916 core-h);  decisions/core-hour = 9.9;  avg 2227.8 ms/machine
non-halt proofs by type: tcyc_R=413, tcyc_L=288, cycler=1
halt step magnitude (10^k): 8:145, 9:238
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=176532

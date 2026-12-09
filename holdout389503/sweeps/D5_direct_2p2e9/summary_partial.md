# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (135225/382516 done)
results: H=300 N=526 U=134399  decided=826 (0.611%)
cpu: 300910.5 core-s (83.586 core-h);  decisions/core-hour = 9.9;  avg 2225.3 ms/machine
non-halt proofs by type: tcyc_R=310, tcyc_L=216
halt step magnitude (10^k): 8:116, 9:184
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=134399

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (170629/382516 done)
results: H=370 N=668 U=169591  decided=1038 (0.608%)
cpu: 380220.3 core-s (105.617 core-h);  decisions/core-hour = 9.8;  avg 2228.3 ms/machine
non-halt proofs by type: tcyc_R=394, tcyc_L=273, cycler=1
halt step magnitude (10^k): 8:139, 9:231
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=169591

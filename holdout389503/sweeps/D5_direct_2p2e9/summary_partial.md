# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (312216/382516 done)
results: H=646 N=1208 U=310362  decided=1854 (0.594%)
cpu: 694111.3 core-s (192.809 core-h);  decisions/core-hour = 9.6;  avg 2223.2 ms/machine
non-halt proofs by type: tcyc_R=725, tcyc_L=482, cycler=1
halt step magnitude (10^k): 8:240, 9:406
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=310362

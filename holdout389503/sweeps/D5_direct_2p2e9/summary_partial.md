# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (184528/382516 done)
results: H=398 N=726 U=183404  decided=1124 (0.609%)
cpu: 411103.4 core-s (114.195 core-h);  decisions/core-hour = 9.8;  avg 2227.9 ms/machine
non-halt proofs by type: tcyc_R=425, tcyc_L=300, cycler=1
halt step magnitude (10^k): 8:152, 9:246
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=183404

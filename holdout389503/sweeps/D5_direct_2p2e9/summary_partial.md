# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (332627/382516 done)
results: H=702 N=1279 U=330646  decided=1981 (0.596%)
cpu: 739346.5 core-s (205.374 core-h);  decisions/core-hour = 9.6;  avg 2222.7 ms/machine
non-halt proofs by type: tcyc_R=770, tcyc_L=508, cycler=1
halt step magnitude (10^k): 8:264, 9:438
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=330646

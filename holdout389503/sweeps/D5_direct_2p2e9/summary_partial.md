# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (355978/382516 done)
results: H=746 N=1356 U=353876  decided=2102 (0.590%)
cpu: 792190.9 core-s (220.053 core-h);  decisions/core-hour = 9.6;  avg 2225.4 ms/machine
non-halt proofs by type: tcyc_R=814, tcyc_L=541, cycler=1
halt step magnitude (10^k): 8:273, 9:473
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=353876

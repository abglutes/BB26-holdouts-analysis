# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (208453/382516 done)
results: H=449 N=815 U=207189  decided=1264 (0.606%)
cpu: 463823.7 core-s (128.840 core-h);  decisions/core-hour = 9.8;  avg 2225.1 ms/machine
non-halt proofs by type: tcyc_R=480, tcyc_L=334, cycler=1
halt step magnitude (10^k): 8:171, 9:278
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=207189

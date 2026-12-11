# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (290331/382516 done)
results: H=598 N=1115 U=288618  decided=1713 (0.590%)
cpu: 646858.3 core-s (179.683 core-h);  decisions/core-hour = 9.5;  avg 2228.0 ms/machine
non-halt proofs by type: tcyc_R=672, tcyc_L=442, cycler=1
halt step magnitude (10^k): 8:223, 9:375
NOTE: 4 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=288618

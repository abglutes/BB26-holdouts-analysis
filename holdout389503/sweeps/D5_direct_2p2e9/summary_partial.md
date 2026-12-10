# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (198127/382516 done)
results: H=428 N=778 U=196921  decided=1206 (0.609%)
cpu: 441296.0 core-s (122.582 core-h);  decisions/core-hour = 9.8;  avg 2227.3 ms/machine
non-halt proofs by type: tcyc_R=456, tcyc_L=321, cycler=1
halt step magnitude (10^k): 8:164, 9:264
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=196921

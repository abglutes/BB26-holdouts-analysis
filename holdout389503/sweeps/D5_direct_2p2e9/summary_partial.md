# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (141114/382516 done)
results: H=315 N=547 U=140252  decided=862 (0.611%)
cpu: 314447.2 core-s (87.346 core-h);  decisions/core-hour = 9.9;  avg 2228.3 ms/machine
non-halt proofs by type: tcyc_R=322, tcyc_L=225
halt step magnitude (10^k): 8:123, 9:192
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=140252

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (339301/382516 done)
results: H=711 N=1300 U=337290  decided=2011 (0.593%)
cpu: 754437.2 core-s (209.566 core-h);  decisions/core-hour = 9.6;  avg 2223.5 ms/machine
non-halt proofs by type: tcyc_R=781, tcyc_L=518, cycler=1
halt step magnitude (10^k): 8:266, 9:445
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=337290

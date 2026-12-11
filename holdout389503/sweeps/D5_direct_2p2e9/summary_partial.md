# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (220718/382516 done)
results: H=475 N=860 U=219383  decided=1335 (0.605%)
cpu: 489782.0 core-s (136.051 core-h);  decisions/core-hour = 9.8;  avg 2219.0 ms/machine
non-halt proofs by type: tcyc_R=504, tcyc_L=355, cycler=1
halt step magnitude (10^k): 8:181, 9:294
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=219383

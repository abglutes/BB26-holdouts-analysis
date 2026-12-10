# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (201555/382516 done)
results: H=436 N=788 U=200331  decided=1224 (0.607%)
cpu: 448957.6 core-s (124.710 core-h);  decisions/core-hour = 9.8;  avg 2227.5 ms/machine
non-halt proofs by type: tcyc_R=464, tcyc_L=323, cycler=1
halt step magnitude (10^k): 8:165, 9:271
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=200331

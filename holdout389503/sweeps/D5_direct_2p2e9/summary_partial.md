# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (146913/382516 done)
results: H=328 N=573 U=146012  decided=901 (0.613%)
cpu: 327376.9 core-s (90.938 core-h);  decisions/core-hour = 9.9;  avg 2228.4 ms/machine
non-halt proofs by type: tcyc_R=339, tcyc_L=234
halt step magnitude (10^k): 8:129, 9:199
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=146012

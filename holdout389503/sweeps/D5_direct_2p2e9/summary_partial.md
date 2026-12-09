# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (96707/382516 done)
results: H=193 N=366 U=96148  decided=559 (0.578%)
cpu: 214360.7 core-s (59.545 core-h);  decisions/core-hour = 9.4;  avg 2216.6 ms/machine
non-halt proofs by type: tcyc_R=222, tcyc_L=144
halt step magnitude (10^k): 8:74, 9:119
NOTE: 1 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=96148

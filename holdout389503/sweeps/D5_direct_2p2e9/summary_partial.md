# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (123992/382516 done)
results: H=275 N=480 U=123237  decided=755 (0.609%)
cpu: 275282.3 core-s (76.467 core-h);  decisions/core-hour = 9.9;  avg 2220.2 ms/machine
non-halt proofs by type: tcyc_R=283, tcyc_L=197
halt step magnitude (10^k): 8:105, 9:170
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=123237

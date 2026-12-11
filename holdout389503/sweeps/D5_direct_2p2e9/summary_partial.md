# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (257971/382516 done)
results: H=532 N=1004 U=256435  decided=1536 (0.595%)
cpu: 573084.0 core-s (159.190 core-h);  decisions/core-hour = 9.6;  avg 2221.5 ms/machine
non-halt proofs by type: tcyc_R=592, tcyc_L=411, cycler=1
halt step magnitude (10^k): 8:201, 9:331
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=256435

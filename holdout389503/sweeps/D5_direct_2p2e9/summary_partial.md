# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (127292/382516 done)
results: H=283 N=489 U=126520  decided=772 (0.606%)
cpu: 282833.2 core-s (78.565 core-h);  decisions/core-hour = 9.8;  avg 2221.9 ms/machine
non-halt proofs by type: tcyc_R=287, tcyc_L=202
halt step magnitude (10^k): 8:108, 9:175
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=126520

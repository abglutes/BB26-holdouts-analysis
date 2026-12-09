# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (110541/382516 done)
results: H=234 N=427 U=109880  decided=661 (0.598%)
cpu: 244845.6 core-s (68.013 core-h);  decisions/core-hour = 9.7;  avg 2215.0 ms/machine
non-halt proofs by type: tcyc_R=257, tcyc_L=170
halt step magnitude (10^k): 8:85, 9:149
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=109880

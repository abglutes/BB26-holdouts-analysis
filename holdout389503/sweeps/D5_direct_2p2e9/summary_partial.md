# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (261237/382516 done)
results: H=537 N=1013 U=259687  decided=1550 (0.593%)
cpu: 580651.5 core-s (161.292 core-h);  decisions/core-hour = 9.6;  avg 2222.7 ms/machine
non-halt proofs by type: tcyc_R=600, tcyc_L=412, cycler=1
halt step magnitude (10^k): 8:202, 9:335
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=259687

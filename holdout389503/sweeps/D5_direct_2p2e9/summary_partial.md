# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (248127/382516 done)
results: H=517 N=969 U=246641  decided=1486 (0.599%)
cpu: 550373.0 core-s (152.881 core-h);  decisions/core-hour = 9.7;  avg 2218.1 ms/machine
non-halt proofs by type: tcyc_R=567, tcyc_L=401, cycler=1
halt step magnitude (10^k): 8:196, 9:321
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=246641

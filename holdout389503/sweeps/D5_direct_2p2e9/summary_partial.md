# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (224038/382516 done)
results: H=477 N=869 U=222692  decided=1346 (0.601%)
cpu: 497111.0 core-s (138.086 core-h);  decisions/core-hour = 9.7;  avg 2218.9 ms/machine
non-halt proofs by type: tcyc_R=509, tcyc_L=359, cycler=1
halt step magnitude (10^k): 8:181, 9:296
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=222692

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (315667/382516 done)
results: H=653 N=1221 U=313793  decided=1874 (0.594%)
cpu: 701665.7 core-s (194.907 core-h);  decisions/core-hour = 9.6;  avg 2222.8 ms/machine
non-halt proofs by type: tcyc_R=731, tcyc_L=489, cycler=1
halt step magnitude (10^k): 8:244, 9:409
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=313793

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (264463/382516 done)
results: H=547 N=1027 U=262889  decided=1574 (0.595%)
cpu: 588177.5 core-s (163.383 core-h);  decisions/core-hour = 9.6;  avg 2224.0 ms/machine
non-halt proofs by type: tcyc_R=610, tcyc_L=416, cycler=1
halt step magnitude (10^k): 8:203, 9:344
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=262889

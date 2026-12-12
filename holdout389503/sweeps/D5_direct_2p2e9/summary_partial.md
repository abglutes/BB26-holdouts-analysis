# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (346030/382516 done)
results: H=723 N=1328 U=343979  decided=2051 (0.593%)
cpu: 769670.2 core-s (213.797 core-h);  decisions/core-hour = 9.6;  avg 2224.3 ms/machine
non-halt proofs by type: tcyc_R=801, tcyc_L=526, cycler=1
halt step magnitude (10^k): 8:266, 9:457
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=343979

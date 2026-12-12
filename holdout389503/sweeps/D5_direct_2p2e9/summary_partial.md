# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (308704/382516 done)
results: H=638 N=1195 U=306871  decided=1833 (0.594%)
cpu: 686425.0 core-s (190.674 core-h);  decisions/core-hour = 9.6;  avg 2223.6 ms/machine
non-halt proofs by type: tcyc_R=721, tcyc_L=473, cycler=1
halt step magnitude (10^k): 8:238, 9:400
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=306871

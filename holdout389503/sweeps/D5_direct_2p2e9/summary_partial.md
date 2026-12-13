# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (369675/382516 done)
results: H=765 N=1414 U=367496  decided=2179 (0.589%)
cpu: 822781.7 core-s (228.550 core-h);  decisions/core-hour = 9.5;  avg 2225.7 ms/machine
non-halt proofs by type: tcyc_R=850, tcyc_L=563, cycler=1
halt step magnitude (10^k): 8:280, 9:485
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=367496

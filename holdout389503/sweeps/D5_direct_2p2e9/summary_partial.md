# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (293919/382516 done)
results: H=602 N=1134 U=292183  decided=1736 (0.591%)
cpu: 654525.6 core-s (181.813 core-h);  decisions/core-hour = 9.5;  avg 2226.9 ms/machine
non-halt proofs by type: tcyc_R=687, tcyc_L=446, cycler=1
halt step magnitude (10^k): 8:224, 9:378
NOTE: 5 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=292183

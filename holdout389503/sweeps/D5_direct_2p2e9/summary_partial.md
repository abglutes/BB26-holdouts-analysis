# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (100248/382516 done)
results: H=204 N=380 U=99664  decided=584 (0.583%)
cpu: 222013.4 core-s (61.670 core-h);  decisions/core-hour = 9.5;  avg 2214.6 ms/machine
non-halt proofs by type: tcyc_R=229, tcyc_L=151
halt step magnitude (10^k): 8:75, 9:129
NOTE: 1 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=99664

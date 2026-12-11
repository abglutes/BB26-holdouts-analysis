# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (230979/382516 done)
results: H=486 N=905 U=229588  decided=1391 (0.602%)
cpu: 512343.5 core-s (142.318 core-h);  decisions/core-hour = 9.8;  avg 2218.1 ms/machine
non-halt proofs by type: tcyc_R=530, tcyc_L=374, cycler=1
halt step magnitude (10^k): 8:183, 9:303
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=229588

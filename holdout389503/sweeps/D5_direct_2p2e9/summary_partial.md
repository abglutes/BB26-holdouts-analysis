# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (160746/382516 done)
results: H=356 N=632 U=159758  decided=988 (0.615%)
cpu: 357849.9 core-s (99.403 core-h);  decisions/core-hour = 9.9;  avg 2226.2 ms/machine
non-halt proofs by type: tcyc_R=375, tcyc_L=256, cycler=1
halt step magnitude (10^k): 8:134, 9:222
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=159758

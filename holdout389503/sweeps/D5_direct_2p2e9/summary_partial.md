# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (319082/382516 done)
results: H=665 N=1233 U=317184  decided=1898 (0.595%)
cpu: 709190.7 core-s (196.997 core-h);  decisions/core-hour = 9.6;  avg 2222.6 ms/machine
non-halt proofs by type: tcyc_R=739, tcyc_L=493, cycler=1
halt step magnitude (10^k): 8:248, 9:417
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=317184

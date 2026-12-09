# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (107121/382516 done)
results: H=221 N=408 U=106492  decided=629 (0.587%)
cpu: 237191.3 core-s (65.886 core-h);  decisions/core-hour = 9.5;  avg 2214.2 ms/machine
non-halt proofs by type: tcyc_R=247, tcyc_L=161
halt step magnitude (10^k): 8:80, 9:141
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=106492

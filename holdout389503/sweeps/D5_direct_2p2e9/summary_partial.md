# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (103704/382516 done)
results: H=213 N=394 U=103097  decided=607 (0.585%)
cpu: 229608.7 core-s (63.780 core-h);  decisions/core-hour = 9.5;  avg 2214.1 ms/machine
non-halt proofs by type: tcyc_R=236, tcyc_L=158
halt step magnitude (10^k): 8:79, 9:134
NOTE: 1 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=103097

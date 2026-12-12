# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (366207/382516 done)
results: H=761 N=1402 U=364044  decided=2163 (0.591%)
cpu: 815159.0 core-s (226.433 core-h);  decisions/core-hour = 9.6;  avg 2226.0 ms/machine
non-halt proofs by type: tcyc_R=842, tcyc_L=559, cycler=1
halt step magnitude (10^k): 8:279, 9:482
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=364044

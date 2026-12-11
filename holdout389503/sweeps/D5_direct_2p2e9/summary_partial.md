# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (283472/382516 done)
results: H=586 N=1090 U=281796  decided=1676 (0.591%)
cpu: 631937.5 core-s (175.538 core-h);  decisions/core-hour = 9.5;  avg 2229.3 ms/machine
non-halt proofs by type: tcyc_R=654, tcyc_L=435, cycler=1
halt step magnitude (10^k): 8:215, 9:371
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=281796

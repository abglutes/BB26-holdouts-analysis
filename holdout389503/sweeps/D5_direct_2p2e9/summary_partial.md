# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (359349/382516 done)
results: H=749 N=1375 U=357225  decided=2124 (0.591%)
cpu: 799746.5 core-s (222.152 core-h);  decisions/core-hour = 9.6;  avg 2225.5 ms/machine
non-halt proofs by type: tcyc_R=827, tcyc_L=547, cycler=1
halt step magnitude (10^k): 8:275, 9:474
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=357225

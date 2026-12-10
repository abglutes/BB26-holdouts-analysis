# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (187984/382516 done)
results: H=410 N=734 U=186840  decided=1144 (0.609%)
cpu: 418591.8 core-s (116.275 core-h);  decisions/core-hour = 9.8;  avg 2226.7 ms/machine
non-halt proofs by type: tcyc_R=430, tcyc_L=303, cycler=1
halt step magnitude (10^k): 8:157, 9:253
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=186840

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (251491/382516 done)
results: H=520 N=981 U=249990  decided=1501 (0.597%)
cpu: 558051.4 core-s (155.014 core-h);  decisions/core-hour = 9.7;  avg 2219.0 ms/machine
non-halt proofs by type: tcyc_R=576, tcyc_L=404, cycler=1
halt step magnitude (10^k): 8:197, 9:323
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=249990

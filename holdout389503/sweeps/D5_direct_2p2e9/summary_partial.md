# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (373149/382516 done)
results: H=769 N=1430 U=370950  decided=2199 (0.589%)
cpu: 830358.2 core-s (230.655 core-h);  decisions/core-hour = 9.5;  avg 2225.3 ms/machine
non-halt proofs by type: tcyc_R=858, tcyc_L=571, cycler=1
halt step magnitude (10^k): 8:282, 9:487
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=370950

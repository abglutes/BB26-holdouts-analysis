# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (244760/382516 done)
results: H=511 N=954 U=243295  decided=1465 (0.599%)
cpu: 542762.8 core-s (150.767 core-h);  decisions/core-hour = 9.7;  avg 2217.5 ms/machine
non-halt proofs by type: tcyc_R=560, tcyc_L=393, cycler=1
halt step magnitude (10^k): 8:195, 9:316
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=243295

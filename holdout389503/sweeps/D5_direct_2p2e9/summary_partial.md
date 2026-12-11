# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (241369/382516 done)
results: H=504 N=939 U=239926  decided=1443 (0.598%)
cpu: 535170.9 core-s (148.659 core-h);  decisions/core-hour = 9.7;  avg 2217.2 ms/machine
non-halt proofs by type: tcyc_R=553, tcyc_L=385, cycler=1
halt step magnitude (10^k): 8:193, 9:311
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=239926

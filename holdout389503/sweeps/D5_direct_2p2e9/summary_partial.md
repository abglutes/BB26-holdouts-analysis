# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (157294/382516 done)
results: H=352 N=614 U=156328  decided=966 (0.614%)
cpu: 350296.2 core-s (97.305 core-h);  decisions/core-hour = 9.9;  avg 2227.0 ms/machine
non-halt proofs by type: tcyc_R=366, tcyc_L=247, cycler=1
halt step magnitude (10^k): 8:133, 9:219
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=156328

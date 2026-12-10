# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (181151/382516 done)
results: H=389 N=716 U=180046  decided=1105 (0.610%)
cpu: 403548.5 core-s (112.097 core-h);  decisions/core-hour = 9.9;  avg 2227.7 ms/machine
non-halt proofs by type: tcyc_R=421, tcyc_L=294, cycler=1
halt step magnitude (10^k): 8:148, 9:241
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=180046

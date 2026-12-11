# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (280689/382516 done)
results: H=580 N=1081 U=279028  decided=1661 (0.592%)
cpu: 625859.0 core-s (173.850 core-h);  decisions/core-hour = 9.6;  avg 2229.7 ms/machine
non-halt proofs by type: tcyc_R=647, tcyc_L=433, cycler=1
halt step magnitude (10^k): 8:213, 9:367
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=279028

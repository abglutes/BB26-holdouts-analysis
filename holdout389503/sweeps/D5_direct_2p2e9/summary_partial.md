# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (336033/382516 done)
results: H=706 N=1288 U=334039  decided=1994 (0.593%)
cpu: 747000.0 core-s (207.500 core-h);  decisions/core-hour = 9.6;  avg 2223.0 ms/machine
non-halt proofs by type: tcyc_R=776, tcyc_L=511, cycler=1
halt step magnitude (10^k): 8:265, 9:441
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=334039

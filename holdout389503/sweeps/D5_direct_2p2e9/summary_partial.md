# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (215639/382516 done)
results: H=462 N=842 U=214335  decided=1304 (0.605%)
cpu: 479141.1 core-s (133.095 core-h);  decisions/core-hour = 9.8;  avg 2222.0 ms/machine
non-halt proofs by type: tcyc_R=495, tcyc_L=346, cycler=1
halt step magnitude (10^k): 8:177, 9:285
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=214335

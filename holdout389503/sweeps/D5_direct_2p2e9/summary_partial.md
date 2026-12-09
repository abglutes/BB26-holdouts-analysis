# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (130483/382516 done)
results: H=291 N=511 U=129681  decided=802 (0.615%)
cpu: 290220.3 core-s (80.617 core-h);  decisions/core-hour = 9.9;  avg 2224.2 ms/machine
non-halt proofs by type: tcyc_R=302, tcyc_L=209
halt step magnitude (10^k): 8:111, 9:180
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=129681

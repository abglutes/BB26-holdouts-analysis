# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (205023/382516 done)
results: H=445 N=796 U=203782  decided=1241 (0.605%)
cpu: 456435.4 core-s (126.788 core-h);  decisions/core-hour = 9.8;  avg 2226.3 ms/machine
non-halt proofs by type: tcyc_R=469, tcyc_L=326, cycler=1
halt step magnitude (10^k): 8:169, 9:276
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=203782

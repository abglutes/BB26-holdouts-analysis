# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (212089/382516 done)
results: H=458 N=833 U=210798  decided=1291 (0.609%)
cpu: 471574.3 core-s (130.993 core-h);  decisions/core-hour = 9.9;  avg 2223.5 ms/machine
non-halt proofs by type: tcyc_R=491, tcyc_L=341, cycler=1
halt step magnitude (10^k): 8:174, 9:284
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=210798

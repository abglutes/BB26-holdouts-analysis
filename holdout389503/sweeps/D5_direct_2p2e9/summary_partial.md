# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (153919/382516 done)
results: H=346 N=603 U=152970  decided=949 (0.617%)
cpu: 342861.1 core-s (95.239 core-h);  decisions/core-hour = 10.0;  avg 2227.5 ms/machine
non-halt proofs by type: tcyc_R=358, tcyc_L=244, cycler=1
halt step magnitude (10^k): 8:132, 9:214
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=152970

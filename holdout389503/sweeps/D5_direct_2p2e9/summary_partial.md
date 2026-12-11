# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (270832/382516 done)
results: H=557 N=1044 U=269231  decided=1601 (0.591%)
cpu: 603200.4 core-s (167.556 core-h);  decisions/core-hour = 9.6;  avg 2227.2 ms/machine
non-halt proofs by type: tcyc_R=621, tcyc_L=422, cycler=1
halt step magnitude (10^k): 8:206, 9:351
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=269231

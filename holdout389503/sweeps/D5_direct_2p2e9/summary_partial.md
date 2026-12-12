# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (298346/382516 done)
results: H=616 N=1154 U=296576  decided=1770 (0.593%)
cpu: 663940.5 core-s (184.428 core-h);  decisions/core-hour = 9.6;  avg 2225.4 ms/machine
non-halt proofs by type: tcyc_R=695, tcyc_L=458, cycler=1
halt step magnitude (10^k): 8:227, 9:389
NOTE: 5 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=296576

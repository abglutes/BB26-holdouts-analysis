# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (301721/382516 done)
results: H=621 N=1163 U=299937  decided=1784 (0.591%)
cpu: 671257.9 core-s (186.461 core-h);  decisions/core-hour = 9.6;  avg 2224.8 ms/machine
non-halt proofs by type: tcyc_R=702, tcyc_L=460, cycler=1
halt step magnitude (10^k): 8:229, 9:392
NOTE: 5 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=299937

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (349355/382516 done)
results: H=726 N=1340 U=347289  decided=2066 (0.591%)
cpu: 777208.6 core-s (215.891 core-h);  decisions/core-hour = 9.6;  avg 2224.7 ms/machine
non-halt proofs by type: tcyc_R=806, tcyc_L=533, cycler=1
halt step magnitude (10^k): 8:268, 9:458
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=347289

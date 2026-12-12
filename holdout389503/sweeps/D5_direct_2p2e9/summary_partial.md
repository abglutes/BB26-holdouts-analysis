# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (342605/382516 done)
results: H=719 N=1316 U=340570  decided=2035 (0.594%)
cpu: 761962.6 core-s (211.656 core-h);  decisions/core-hour = 9.6;  avg 2224.0 ms/machine
non-halt proofs by type: tcyc_R=792, tcyc_L=523, cycler=1
halt step magnitude (10^k): 8:266, 9:453
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=340570

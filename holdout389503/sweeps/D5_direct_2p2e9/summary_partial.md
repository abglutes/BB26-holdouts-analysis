# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (362798/382516 done)
results: H=756 N=1388 U=360654  decided=2144 (0.591%)
cpu: 807551.8 core-s (224.320 core-h);  decisions/core-hour = 9.6;  avg 2225.9 ms/machine
non-halt proofs by type: tcyc_R=835, tcyc_L=552, cycler=1
halt step magnitude (10^k): 8:277, 9:479
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=360654

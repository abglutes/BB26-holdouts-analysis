# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (376725/382516 done)
results: H=778 N=1443 U=374504  decided=2221 (0.590%)
cpu: 838058.3 core-s (232.794 core-h);  decisions/core-hour = 9.5;  avg 2224.6 ms/machine
non-halt proofs by type: tcyc_R=866, tcyc_L=576, cycler=1
halt step magnitude (10^k): 8:286, 9:492
NOTE: 7 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=374504

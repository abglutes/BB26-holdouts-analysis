# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (234459/382516 done)
results: H=491 N=913 U=233055  decided=1404 (0.599%)
cpu: 519980.8 core-s (144.439 core-h);  decisions/core-hour = 9.7;  avg 2217.8 ms/machine
non-halt proofs by type: tcyc_R=534, tcyc_L=378, cycler=1
halt step magnitude (10^k): 8:186, 9:305
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=233055

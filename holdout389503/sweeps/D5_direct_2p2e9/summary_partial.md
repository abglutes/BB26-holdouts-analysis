# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (274042/382516 done)
results: H=564 N=1064 U=272414  decided=1628 (0.594%)
cpu: 610616.3 core-s (169.616 core-h);  decisions/core-hour = 9.6;  avg 2228.2 ms/machine
non-halt proofs by type: tcyc_R=633, tcyc_L=430, cycler=1
halt step magnitude (10^k): 8:209, 9:355
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=272414

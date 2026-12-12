# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (329176/382516 done)
results: H=692 N=1265 U=327219  decided=1957 (0.595%)
cpu: 731644.8 core-s (203.235 core-h);  decisions/core-hour = 9.6;  avg 2222.7 ms/machine
non-halt proofs by type: tcyc_R=758, tcyc_L=506, cycler=1
halt step magnitude (10^k): 8:259, 9:433
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=327219

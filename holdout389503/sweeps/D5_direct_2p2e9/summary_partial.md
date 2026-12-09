# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (137857/382516 done)
results: H=308 N=538 U=137011  decided=846 (0.614%)
cpu: 306982.0 core-s (85.273 core-h);  decisions/core-hour = 9.9;  avg 2226.8 ms/machine
non-halt proofs by type: tcyc_R=318, tcyc_L=220
halt step magnitude (10^k): 8:121, 9:187
NOTE: 2 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=137011

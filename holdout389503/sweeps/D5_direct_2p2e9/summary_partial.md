# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (325907/382516 done)
results: H=683 N=1251 U=323973  decided=1934 (0.593%)
cpu: 724346.1 core-s (201.207 core-h);  decisions/core-hour = 9.6;  avg 2222.6 ms/machine
non-halt proofs by type: tcyc_R=751, tcyc_L=499, cycler=1
halt step magnitude (10^k): 8:254, 9:429
NOTE: 6 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=323973

# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (191193/382516 done)
results: H=421 N=750 U=190022  decided=1171 (0.612%)
cpu: 426031.4 core-s (118.342 core-h);  decisions/core-hour = 9.9;  avg 2228.3 ms/machine
non-halt proofs by type: tcyc_R=438, tcyc_L=311, cycler=1
halt step magnitude (10^k): 8:163, 9:258
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=190022

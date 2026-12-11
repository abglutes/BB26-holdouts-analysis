# Sweep D5_direct_2p2e9
engine `d2` args `--steps=2.2e9 --lanes=5 --tape=2^28`  input=ids:undecided.ids (382516 machines)
status: PARTIAL (277451/382516 done)
results: H=569 N=1072 U=275810  decided=1641 (0.591%)
cpu: 618443.7 core-s (171.790 core-h);  decisions/core-hour = 9.6;  avg 2229.0 ms/machine
non-halt proofs by type: tcyc_R=638, tcyc_L=433, cycler=1
halt step magnitude (10^k): 8:209, 9:360
NOTE: 3 halts of machines with >=2 undefined transitions (noted in notes/multi_undefined_halts.tsv, not enumerated)
undecided reasons: steps=275810

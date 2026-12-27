# M1_fmc_tcyc: in progress

To continue the sweep on any Linux or WSL machine with g++, python3 and push access:

    git clone -b claude/s14-checkpoints https://github.com/abglutes/BB26-holdouts-analysis.git
    cd BB26-holdouts-analysis
    bash holdout389503/tools/bbx/run_M1.sh

Uses all cores (NP=n to limit). Stop with Ctrl-C and rerun at any time; finished chunks are skipped.
Each chunk of 4,000 machines is checked, committed and pushed to this branch.

When all 71 chunks (000-070) have a .verify.tsv.gz file:
1. Re-check any UNVERIFIED halt in a different configuration. So far: 308322 (chunk 007). The reference engine
   reproduces it exactly at --k=8 --off=0; --k=8 --off=3 and --k=10 --off=1 did not reach it in 2e9 moves.
2. Run tools/bbx/build_M1.py checkpoints/M1_fmc_tcyc . , write the report and project docs, merge to main.

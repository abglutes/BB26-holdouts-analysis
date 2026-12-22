#!/bin/bash
# setup.sh -- rebuild a working sweep environment from a fresh clone (session 4, 2026-12).
#   bash holdout389503/tools/bbx/setup.sh [WORKDIR]        (default WORKDIR=/home/claude)
# Creates:
#   WORKDIR/bbx/bbx                               accelerator binary (direct + macro + hash engines) + sweep.py
#   WORKDIR/data/2x6_holdouts_389503.txt          the original list (line n = machine id n-1)
#   WORKDIR/runs/ledger.tsv                       every machine already decided (from lists/decided_cumulative.tsv)
#   WORKDIR/runs/undecided.ids                    the current undecided ids (from lists/current_holdout_ids.txt.gz)
#   WORKDIR/runs/sweeps/<name>/                   restored from checkpoints/<name>/ if a checkpoint exists (resume)
# Then start a sweep, e.g.:
#   cd WORKDIR/runs && python3 WORKDIR/bbx/sweep.py run --name H2_x --engine hash \
#       --args "--base=2 --nodes=8e6 --tms=1300" --input ids:undecided.ids --skip-decided
set -e
SEC="$(cd "$(dirname "$0")/../.." && pwd)"          # holdout389503/
W="${1:-/home/claude}"
mkdir -p "$W/bbx" "$W/data" "$W/runs/sweeps"
cp "$SEC"/tools/bbx/*.h "$SEC"/tools/bbx/*.cpp "$SEC"/tools/bbx/*.py "$W/bbx/"
g++ -O3 -march=native -DHAVE_MACRO -DHAVE_HASH -o "$W/bbx/bbx" "$W/bbx/bbx.cpp"
g++ -O3 -march=native -fno-tree-slp-vectorize -fno-tree-vectorize -w -o "$W/bbx/d2" "$W/bbx/d2.cpp"   # direct2 engine (K=4 codegen needs the no-vectorize flags)
g++ -O3 -march=native -w -o "$W/bbx/lfar" "$W/bbx/lfar.cpp"   # learned-FAR non-halting decider (session 6); checker: verify_lfar.py
g++ -O2 -march=native -std=c++17 -w -o "$W/bbx/cfar" "$W/bbx/cfar.cpp"   # session 13: certificate-variation FAR (transfer + tracker products of known certificates); pool: make_pool.py; checker: verify_lfar.py
g++ -O2 -march=native -std=c++17 -w -o "$W/bbx/cfar_pilot" "$W/bbx/cfar_pilot.cpp"   # pair-level yield pilots for cfar variant families
g++ -O3 -march=native -w -o "$W/bbx/tfar" "$W/bbx/tfar.cpp"   # session 12: two-sided generalised FAR (all pilots 0 yield); checker: verify_tfar.py
g++ -O3 -march=native -std=c++17 -w -o "$W/bbx/rulep" "$W/bbx/rulep.cpp"   # recursive inductive rule prover (session 8); checker: verify_rulep.py, halt steps: steps_rulep.py
g++ -O3 -march=native -std=c++17 -w -o "$W/bbx/rulep2" "$W/bbx/rulep2.cpp"   # session 9: faster rule prover (same certificates; run_R2.sh builds its own frozen copy)
g++ -O3 -march=native -std=c++17 -w -o "$W/bbx/rulep2b" "$W/bbx/rulep2b.cpp"   # + real k>6 halts (bighalt follow-up)
g++ -O2 -w -o "$W/bbx/d2pre" "$W/bbx/d2pre.cpp"   # preperiod / minimal-period post-processor for d2 cycler proofs
g++ -O2 -march=native -w -o "$W/bbx/verify_N_proofs_c" "$W/bbx/verify_N_proofs_c.cpp"   # independent plain-C++ replay of d2 cycler proofs
[ -s "$W/data/2x6_holdouts_389503.txt" ] || zcat "$SEC/lists/holdout_389503.txt.gz" > "$W/data/2x6_holdouts_389503.txt"
zcat "$SEC/lists/current_holdout_ids.txt.gz" > "$W/runs/undecided.ids"
if [ ! -s "$W/runs/ledger.tsv" ]; then
  tail -n +2 "$SEC/lists/decided_cumulative.tsv" | awk -F'\t' '{print $1"\t"$2"\t"$4"\t"$7"\tprior\t"}' > "$W/runs/ledger.tsv"
fi
# restore in-progress sweeps from checkpoints (compact raw results: id status steps ms info $)
if [ -d "$SEC/checkpoints" ]; then
  for c in "$SEC"/checkpoints/*/; do
    n=$(basename "$c"); d="$W/runs/sweeps/$n"
    if [ -f "$d/config.json" ]; then echo "sweep $n already present, not restored"; continue; fi
    mkdir -p "$d"; cp "$c/config.json" "$d/"; zcat "$c/input.ids.gz" > "$d/input.ids"; zcat "$c/results.tsv.gz" > "$d/p9.tsv"
    echo "restored checkpoint of $n ($(wc -l < "$d/p9.tsv") results); resume with: sweep.py run --name $n"
  done
fi
echo "ready: $W/bbx/bbx  ($(wc -l < "$W/runs/undecided.ids") undecided ids, $(wc -l < "$W/runs/ledger.tsv") decided in ledger)"

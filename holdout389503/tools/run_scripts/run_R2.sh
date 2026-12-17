#!/bin/bash
# R2_rulep2: single-setting sweep over the undecided list. Resumable: rerun the same command.
#   bash holdout389503/tools/bbx/setup.sh /home/claude      (first)
#   bash holdout389503/tools/run_scripts/run_R2.sh [WORKDIR] [RUN_DIR]
# Session 9: same inductive rule-prover family as R1 (local rules + orthant closure), re-engineered for speed
# (flat open-addressing shape table, pooled ring-buffer histories: ~2.35x faster, identical decisions at R1's
# own setting) and run with all 12 block sizes and a larger per-machine budget. Chunks of 10,000, 2 workers.
# Fold in afterwards with build_R2.py (needs RUN_DIR/halts.tsv: id, steps, cell, nu per halting certificate).
set -e
SEC="$(cd "$(dirname "$0")/../.." && pwd)"; W="${1:-/home/claude}"; RUN="${2:-$W/runs/R2_rulep2}"
SET="--front=1 --ks=4,2,12,6,8,3,1,5,7,9,10,11 --ops=100000 --work=1500000 --blocks=150 --maxrules=400 --tms=60000"
L="$W/data/2x6_holdouts_389503.txt"
mkdir -p "$RUN/chunks" "$RUN/frozen"; cd "$RUN"
CP="$SEC/checkpoints/R2_rulep2"   # restore finished chunks from the repo after a lost workspace (same seed => same chunks)
if [ ! -f start.time ] && [ -f "$CP/start.time" ]; then
  cp "$CP/start.time" .
  for d in "$CP"/*.done; do [ -f "$d" ] || continue; n=$(basename "${d%.done}")
    zcat "$CP/$n.tsv.gz" > chunks/$n.0.tsv; : > chunks/$n.1.tsv; zcat "$CP/$n.cert.jsonl.gz" > chunks/$n.cert.jsonl
    zcat "$CP/$n.check.tsv.gz" > chunks/$n.check.tsv; cp "$d" chunks/$n.done; : > chunks/$n.0.tsv.cert.jsonl; : > chunks/$n.1.tsv.cert.jsonl; done
  RESTORED=1
fi
if [ ! -f start.time ] || [ -n "$RESTORED" ]; then
  [ -f start.time ] || date -u +%s > start.time
  cp "$SEC"/tools/bbx/{rulep2.cpp,verify_rulep.py,steps_rulep.py} frozen/; echo "$SET" > frozen/setting.txt
  python3 -I - "$W/runs/undecided.ids" <<'P'
import random, sys
u = open(sys.argv[1]).read().split(); random.seed(9); random.shuffle(u)
for c in range(0, len(u), 10000): open('chunks/%03d.ids' % (c // 10000), 'w').write('\n'.join(u[c:c+10000]) + '\n')
P
fi
[ -x frozen/rulep2 ] || g++ -O3 -march=native -std=c++17 -w -o frozen/rulep2 frozen/rulep2.cpp
for f in chunks/*.ids; do
  n=${f%.ids}
  [ -f $n.done ] && continue
  for i in 0 1; do ./frozen/rulep2 --list=$L --ids=$f --out=$n.$i.tsv --part=$i --nparts=2 $SET & done; wait
  [ $(cat $n.0.tsv $n.1.tsv | grep -c '\$$') -ge $(wc -l < $f) ] || { echo "INCOMPLETE $n"; exit 1; }
  cat $n.?.tsv.cert.jsonl > $n.cert.jsonl
  python3 frozen/verify_rulep.py $n.cert.jsonl --jobs 2 --out $n.check.tsv > $n.check.log || echo "CHECK FAILURES $n"
  date +%s > $n.done
  echo "$(date -u +%H:%M:%S) $n $(head -1 $n.check.log)"
done
echo SWEEPDONE

#!/bin/bash
# R1_rulep: single-setting sweep over the undecided list. Resumable: rerun the same command.
#   bash holdout389503/tools/bbx/setup.sh /home/claude      (first)
#   bash holdout389503/tools/run_scripts/run_R1.sh [WORKDIR] [RUN_DIR]
# The original R1 run used the 298,345 machines left after P1, shuffled with seed 7, chunks of 10,000, 2 workers.
# Fold in afterwards with build_R1.py (it needs RUN_DIR/halts.tsv: id, steps, cell, nu per halting certificate).
set -e
SEC="$(cd "$(dirname "$0")/../.." && pwd)"; W="${1:-/home/claude}"; RUN="${2:-$W/runs/R1_rulep}"
SET="--front=1 --ks=4,2,12,6,8,3 --ops=20000 --work=150000 --blocks=60"
L="$W/data/2x6_holdouts_389503.txt"
mkdir -p "$RUN/chunks" "$RUN/frozen"; cd "$RUN"
if [ ! -f start.time ]; then
  cp "$SEC"/tools/bbx/{rulep.cpp,verify_rulep.py,steps_rulep.py} frozen/; echo "$SET" > frozen/setting.txt
  python3 -I - "$W/runs/undecided.ids" <<'P'
import random, sys
u = open(sys.argv[1]).read().split(); random.seed(7); random.shuffle(u)
for c in range(0, len(u), 10000): open('chunks/%03d.ids' % (c // 10000), 'w').write('\n'.join(u[c:c+10000]) + '\n')
P
  date -u +%s > start.time
fi
[ -x frozen/rulep ] || g++ -O3 -march=native -std=c++17 -w -o frozen/rulep frozen/rulep.cpp
for f in chunks/*.ids; do
  n=${f%.ids}
  [ -f $n.done ] && continue
  for i in 0 1; do ./frozen/rulep --list=$L --ids=$f --out=$n.$i.tsv --part=$i --nparts=2 $SET & done; wait
  [ $(cat $n.0.tsv $n.1.tsv | grep -c '\$$') -ge $(wc -l < $f) ] || { echo "INCOMPLETE $n"; exit 1; }
  cat $n.?.tsv.cert.jsonl > $n.cert.jsonl
  python3 frozen/verify_rulep.py $n.cert.jsonl --jobs 2 --out $n.check.tsv > $n.check.log || echo "CHECK FAILURES $n"
  date +%s > $n.done
  echo "$(date -u +%H:%M:%S) $n $(head -1 $n.check.log)"
done
echo SWEEPDONE

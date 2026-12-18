#!/bin/bash
# run_L2.sh -- start or resume the L2_lfar_wide sweep (idempotent). Run after tools/bbx/setup.sh.
# Input = the 285,913 machines undecided after R2, shuffled (seed 10) so a partial run is an unbiased sample.
RUNS=${RUNS:-/home/claude/runs}; BBX=${BBX:-/home/claude/bbx}
[ -s $RUNS/L2_input.ids ] || python3 -c "
import random;ids=open('$RUNS/undecided.ids').read().split();random.seed(10);random.shuffle(ids);open('$RUNS/L2_input.ids','w').write('\n'.join(ids)+'\n')"
cd $RUNS && exec python3 $BBX/sweep.py run --name L2_lfar_wide --engine lfar --args "--levels=48:6,48:12,64:6,64:3,64:9 --steps=1e6 --nmax=300 --fill=sink" --input ids:L2_input.ids --skip-decided --workers 2

#!/bin/bash
# run_L3.sh -- start or resume the L3_lfar_bigh sweep (idempotent). Run after tools/bbx/setup.sh.
# Input = the 284,853 machines undecided after L2, shuffled (seed 11) so a partial run is an unbiased sample.
RUNS=${RUNS:-/home/claude/runs}; BBX=${BBX:-/home/claude/bbx}
[ -s $RUNS/L3_input.ids ] || python3 -c "
import random;ids=open('$RUNS/undecided.ids').read().split();random.seed(11);random.shuffle(ids);open('$RUNS/L3_input.ids','w').write('\n'.join(ids)+'\n')"
cd $RUNS && exec python3 $BBX/sweep.py run --name L3_lfar_bigh --engine lfar --args "--levels=48:18 --steps=1e6 --nmax=300 --fill=sink" --input ids:L3_input.ids --skip-decided --workers 2

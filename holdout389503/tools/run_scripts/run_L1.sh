#!/bin/bash
# run_L1.sh -- start or resume the L1_lfar sweep (idempotent: finished ids are skipped). Run after tools/bbx/setup.sh.
# Input = the 380,268 machines undecided after D5, shuffled (seed 6) so that a partial run is an unbiased sample.
RUNS=${RUNS:-/home/claude/runs}; BBX=${BBX:-/home/claude/bbx}
[ -s $RUNS/L1_input.ids ] || python3 -c "
import random;ids=open('$RUNS/undecided.ids').read().split();random.seed(6);random.shuffle(ids);open('$RUNS/L1_input.ids','w').write('\n'.join(ids)+'\n')"
L1='16:6,28:12,22:9,36:14,16:2:1:1:20000,24:4:1:1:30000,40:2:1:1:30000,60:3:1:1:60000,32:8:1:1:30000,80:4:1:1:60000'
L2='22:9,28:12,36:14'
cd $RUNS && exec python3 $BBX/sweep.py run --name L1_lfar --engine lfar --args "--levels=$L1 --steps=1e5 --levels2=$L2 --steps2=1.5e6 --nmax=200 --fill=sink" --input ids:L1_input.ids --skip-decided --workers 2

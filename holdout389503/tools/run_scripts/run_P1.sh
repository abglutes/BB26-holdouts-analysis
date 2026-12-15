#!/bin/bash
# run_P1.sh -- start or resume the P1_sip sweep (idempotent: finished ids are skipped). Run after tools/bbx/setup.sh.
# Input = the 298,859 machines undecided after L1, shuffled (seed 7) so that a partial run is an unbiased sample.
# The whole setting (S0 12000 macro-steps / <=100 shapes, 60000-step sample, R=12, 40 rounds) is the SETTING constant in sip.py;
# the only argument is the per-machine CPU limit.
RUNS=${RUNS:-/home/claude/runs}; BBX=${BBX:-/home/claude/bbx}
[ -s $RUNS/P1_input.ids ] || python3 -c "
import random;ids=open('$RUNS/undecided.ids').read().split();random.seed(7);random.shuffle(ids);open('$RUNS/P1_input.ids','w').write('\n'.join(ids)+'\n')"
cd $RUNS && exec python3 $BBX/sweep.py run --name P1_sip --engine sip --args "--tlimit 12" --input ids:P1_input.ids --skip-decided --workers 2

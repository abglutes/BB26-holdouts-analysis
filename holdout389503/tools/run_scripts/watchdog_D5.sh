#!/bin/bash
# watchdog_D5.sh -- keeps the D5 sweep alive and checkpointed.  Restarts `sweep.py run` (resumes: finished ids are skipped) if it died,
# and checkpoints+pushes every CHK minutes.  Start:  nohup bash watchdog_D5.sh >> /home/claude/runs/watchdog.log 2>&1 &
N=D5_direct_2p2e9; RUNS=/home/claude/runs; CHK=${CHK:-60}; last=0
ARGS="--steps=2.2e9 --lanes=5 --tape=2^28"
while true; do
  if grep -q finished $RUNS/sweeps/$N/state.json 2>/dev/null && [ -z "$(pgrep -f 'sweep.py run')" ]; then echo "$(date) sweep finished"; bash $(dirname $0)/checkpoint_push_D5.sh; exit 0; fi
  if [ -z "$(pgrep -f 'sweep.py run')" ]; then
    echo "$(date) restarting sweep"; cd $RUNS && nohup python3 /home/claude/bbx/sweep.py run --name $N --engine d2 --args "$ARGS" --input ids:undecided.ids --skip-decided --workers 2 >> $RUNS/D5.out 2>&1 &
  fi
  now=$(date +%s); if [ $((now-last)) -ge $((CHK*60)) ]; then echo "$(date) checkpoint"; bash $(dirname $0)/checkpoint_push_D5.sh; last=$(date +%s); fi
  sleep 120
done

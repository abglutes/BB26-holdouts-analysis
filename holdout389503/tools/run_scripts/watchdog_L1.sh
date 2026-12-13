#!/bin/bash
# watchdog_L1.sh -- keeps L1_lfar alive and checkpointed every CHK minutes.
#   nohup bash watchdog_L1.sh >> /home/claude/runs/watchdog.log 2>&1 &
RUNS=${RUNS:-/home/claude/runs}; CHK=${CHK:-90}; last=$(date +%s); H=$(cd $(dirname $0) && pwd)
while true; do
  if [ -z "$(pgrep -f 'sweep.py run')" ]; then
    if grep -q finished $RUNS/sweeps/L1_lfar/state.json 2>/dev/null; then echo "$(date) sweep finished"; exit 0; fi
    echo "$(date) (re)starting sweep"; nohup bash $H/run_L1.sh >> $RUNS/L1.out 2>&1 &
  fi
  now=$(date +%s); if [ $((now-last)) -ge $((CHK*60)) ]; then echo "$(date) checkpoint"; bash $H/checkpoint_push_L1.sh; last=$now; fi
  sleep 60
done

#!/bin/bash
# Frozen C1_cfar sweep driver (session 13). Needs: pool.txt (make_pool.py), order.ids (all undecided ids shuffled with random.Random(20261219)), SETTING.txt. Resumable.
# watchdog: relaunch cfar until both parts have processed every id (cfar skips ids already in its output)
cd /home/claude/runs/cfar/sweep
total=$(wc -l < order.ids)
while true; do
  done_n=$(cat res_p0.tsv res_p1.tsv 2>/dev/null | grep -c '\$$')
  [ "$done_n" -ge "$total" ] && break
  for p in 0 1; do
    pgrep -f "cfar .*--out=res_p$p.tsv" >/dev/null || nohup /home/claude/bbx/cfar --list=/home/claude/data/2x6_holdouts_389503.txt --ids=order.ids --pool=pool.txt --out=res_p$p.tsv --part=$p --nparts=2 --seed=1 --maxn=500 --variants=base:0.5,last:0.5,max:0.5 >> log_p$p.txt 2>&1 &
  done
  sleep 60
done
echo "SWEEP COMPLETE $(date)" >> sweep_done.txt

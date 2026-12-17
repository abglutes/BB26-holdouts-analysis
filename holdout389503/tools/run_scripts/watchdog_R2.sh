#!/bin/bash
# watchdog_R2.sh -- keeps the R2_rulep2 sweep alive and pushes finished chunks to the repo every CHK minutes.
#   nohup bash watchdog_R2.sh >> /home/claude/runs/watchdog_R2.log 2>&1 &
RUNS=${RUNS:-/home/claude/runs}; RUN=$RUNS/R2_rulep2; CHK=${CHK:-60}; last=$(date +%s)
R=${REPO:-/home/claude/bb26-holdouts-analysis}; H=$(cd $(dirname $0) && pwd); CP=$R/holdout389503/checkpoints/R2_rulep2
ck() {
  mkdir -p $CP; cp $RUN/start.time $RUN/frozen/setting.txt $CP/ 2>/dev/null
  for d in $RUN/chunks/*.done; do [ -f "$d" ] || continue; n=$(basename ${d%.done})
    [ -f $CP/$n.tsv.gz ] && continue
    cat $RUN/chunks/$n.0.tsv $RUN/chunks/$n.1.tsv | gzip -9 > $CP/$n.tsv.gz
    gzip -9 -c $RUN/chunks/$n.cert.jsonl > $CP/$n.cert.jsonl.gz; gzip -9 -c $RUN/chunks/$n.check.tsv > $CP/$n.check.tsv.gz
    cp $d $CP/$n.done
  done
  cd $R && git add -A holdout389503/checkpoints && git commit -qm "R2 rulep2 sweep checkpoint $(date -u +%F_%H%M)

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Vhr98pkiwEuubehxsd3Xyy" && git -c push.negotiate=true push -q origin HEAD 2>&1 | grep -v -E "moved|remote:" | tail -2
}
while true; do
  if [ -z "$(pgrep -f 'frozen/rulep2')" ] && [ -z "$(pgrep -f run_R2.sh)" ]; then
    if grep -q SWEEPDONE $RUNS/R2.log 2>/dev/null; then echo "$(date) sweep finished"; ck; exit 0; fi
    echo "$(date) (re)starting sweep"; nohup bash $H/run_R2.sh /home/claude $RUN >> $RUNS/R2.log 2>&1 &
  fi
  now=$(date +%s); if [ $((now-last)) -ge $((CHK*60)) ]; then echo "$(date) checkpoint"; ck; last=$now; fi
  sleep 60
done

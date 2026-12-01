#!/bin/bash
cd /home/claude/runs
sleep ${1:-590}
if [ "$(ps aux | grep -c '[b]bx macro')" = "0" ] && [ ! -f queue2.done ]; then (nohup ./queue2.sh > queue2.out 2>&1 &); echo RELAUNCHED; fi
python3 /home/claude/bbx/sweep.py status | grep -E "G[0-9]_"; ls queue2.done 2>/dev/null; true

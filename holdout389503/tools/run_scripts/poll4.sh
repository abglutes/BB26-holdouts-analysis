#!/bin/bash
cd /home/claude/runs
sleep ${1:-590}
if [ "$(ps aux | grep -c '[b]bx macro')" = "0" ] && [ ! -f queue4.done ]; then (nohup ./queue4.sh > queue4.out 2>&1 &); echo RELAUNCHED; fi
if ! pgrep -f queue5.sh >/dev/null && [ ! -f queue5.done ]; then (nohup ./queue5.sh > queue5.out 2>&1 &); fi
python3 /home/claude/bbx/sweep.py status | grep -E "G[0-9]_"; ls queue4.done 2>/dev/null; true

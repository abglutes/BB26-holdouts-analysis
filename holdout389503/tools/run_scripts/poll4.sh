#!/bin/bash
cd /home/claude/runs
sleep ${1:-590}
if [ "$(ps aux | grep -c '[b]bx macro')" = "0" ] && [ ! -f queue4.done ]; then (nohup bash queue4.sh > queue4.out 2>&1 &); echo RELAUNCHED; fi
if ! pgrep -f queue5.sh >/dev/null && [ ! -f queue5.done ]; then (nohup bash queue5.sh > queue5.out 2>&1 &); fi
if ! pgrep -f queue6.sh >/dev/null && [ ! -f queue6.done ]; then (nohup bash queue6.sh > queue6.out 2>&1 &); fi
python3 /home/claude/bbx/sweep.py status | grep -E "G2_|F2b|S3b|V_G2"; ls queue4.done 2>/dev/null; true

#!/bin/bash
# keeps the H1 sweep alive (relaunch after a kill/reboot; resume is automatic) and prints progress
cd /home/claude/runs; sleep ${1:-580}
if [ ! -f queue_H1.done ] && ! pgrep -f queue_H1.sh >/dev/null; then (nohup bash queue_H1.sh > /dev/null 2>&1 &); echo RELAUNCHED; fi
d=sweeps/H1_hl2_1300; n=$(cat $d/p*.tsv 2>/dev/null | grep -c '\$$'); h=$(cat $d/p*.tsv 2>/dev/null | grep -c $'\tH\t'); nn=$(cat $d/p*.tsv 2>/dev/null | grep -c $'\tN\t')
echo "$(date '+%m-%d %H:%M') done=$n/383564 H=$h N=$nn"; ls queue_H1.done 2>/dev/null; true

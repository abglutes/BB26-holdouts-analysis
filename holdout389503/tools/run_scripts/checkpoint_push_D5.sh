#!/bin/bash
# checkpoint_push_D5.sh -- save the running D5 sweep into the repo and push (run from cron/loop; safe to re-run).
#   bash checkpoint_push_D5.sh /path/to/repo
R="${1:-/home/claude/bb26-holdouts-analysis}"; N=D5_direct_2p2e9
cd /home/claude/runs && python3 /home/claude/bbx/sweep.py summary --name $N > /dev/null 2>&1   # refresh decided.tsv / ledger / notes
python3 /home/claude/bbx/sweep.py checkpoint --name $N --out "$R/holdout389503/checkpoints/$N"
cp /home/claude/runs/sweeps/$N/summary.md "$R/holdout389503/sweeps/$N/summary_partial.md"
cp /home/claude/runs/sweeps/$N/decided.tsv "$R/holdout389503/sweeps/$N/decided.tsv"
[ -f /home/claude/runs/notes/multi_undefined_halts.tsv ] && cp /home/claude/runs/notes/multi_undefined_halts.tsv "$R/holdout389503/lists/multi_undefined_halts_D5_NOT_enumerated.tsv"
cd "$R" && git add -A holdout389503 && git commit -qm "D5 direct sweep checkpoint $(date -u +%F_%H%M)" && git -c push.negotiate=true push -q origin HEAD 2>&1 | tail -2

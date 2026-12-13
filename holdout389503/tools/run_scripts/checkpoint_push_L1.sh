#!/bin/bash
# checkpoint_push_L1.sh -- save the running L1_lfar sweep into the repo and push.
R="${1:-/home/claude/bb26-holdouts-analysis}"; N=L1_lfar; RUNS=${RUNS:-/home/claude/runs}
cd $RUNS && python3 /home/claude/bbx/sweep.py checkpoint --name $N --out "$R/holdout389503/checkpoints/$N"
cd "$R" && git add -A holdout389503/checkpoints && git commit -qm "L1 learned-FAR sweep checkpoint $(date -u +%F_%H%M)

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Vhr98pyyttnKMaZ9MLJcs5" && git -c push.negotiate=true push -q origin HEAD 2>&1 | grep -v -E "moved|remote:" | tail -2

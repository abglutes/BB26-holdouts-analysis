#!/bin/bash
# checkpoint_push_P1.sh -- save the running P1_sip sweep into the repo and push.
R="${1:-/home/claude/bb26-holdouts-analysis}"; N=P1_sip; RUNS=${RUNS:-/home/claude/runs}
cd $RUNS && python3 /home/claude/bbx/sweep.py checkpoint --name $N --out "$R/holdout389503/checkpoints/$N"
cd "$R" && git add -A holdout389503/checkpoints && git commit -qm "P1 shape-invariant sweep checkpoint $(date -u +%F_%H%M)

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Vhr98qTLhUCgFwn6gvLzsF" && git -c push.negotiate=true push -q origin HEAD 2>&1 | grep -v -E "moved|remote:" | tail -2

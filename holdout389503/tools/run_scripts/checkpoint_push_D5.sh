#!/bin/bash
# checkpoint_push_D5.sh -- save the running D5 sweep into the repo and push (run from the watchdog or by hand; safe to re-run).
#   bash checkpoint_push_D5.sh /path/to/repo
R="${1:-/home/claude/bb26-holdouts-analysis}"; N=D5_direct_2p2e9; RUNS=/home/claude/runs; SD=$RUNS/sweeps/$N
cd $RUNS && python3 /home/claude/bbx/sweep.py summary --name $N > /dev/null 2>&1      # refresh decided.tsv / ledger / multi-undefined notes
# preperiod / minimal period of every proven cycler found so far (incremental; restartable)
nice -n 19 /home/claude/bbx/d2pre --list=/home/claude/data/2x6_holdouts_389503.txt --in=$SD/decided.tsv --out=$SD/cyclers_pre.tsv 2>&1 | tail -1
python3 /home/claude/bbx/sweep.py checkpoint --name $N --out "$R/holdout389503/checkpoints/$N"
O="$R/holdout389503/sweeps/$N"; mkdir -p "$O"
cp $SD/summary.md "$O/summary_partial.md"; cp $SD/decided.tsv "$O/decided.tsv"
{ printf 'id\ttype\tperiod_min\tshift_min\tpreperiod\tdetected_at_step\tperiod_detected\texcursion_width\tverified\t$\n'; sort -n $SD/cyclers_pre.tsv; } > "$O/cyclers_preperiod.tsv"
[ -f $RUNS/notes/multi_undefined_halts.tsv ] && cp $RUNS/notes/multi_undefined_halts.tsv "$R/holdout389503/lists/multi_undefined_halts_D5_NOT_enumerated.tsv"
cd "$R" && git add -A holdout389503 && git commit -qm "D5 direct sweep checkpoint $(date -u +%F_%H%M)

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Vhr98stx7e3Y6tt1QgDz5N" && git -c push.negotiate=true push -q origin HEAD 2>&1 | grep -v -E "moved|remote:" | tail -2

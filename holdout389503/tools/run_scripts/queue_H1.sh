cd ${BBX_RUNS:-/home/claude/runs}
python3 /home/claude/bbx/sweep.py run --name H1_hl2_1300 --engine hash --args "--base=2 --nodes=8e6 --tms=1300" --input ids:sw_H1.ids --workers 2 > queue_H1.out 2>&1
# finished only if every input id has a result line
python3 - <<'P' && echo done > queue_H1.done
import sys; sys.path.insert(0,'/home/claude/bbx'); import sweep
d='${BBX_RUNS:-/home/claude/runs}/sweeps/H1_hl2_1300'; ids=sweep.read_ids(d+'/input.ids'); r=sweep.load_results(d)
sys.exit(0 if all(i in r for i in ids) else 1)
P

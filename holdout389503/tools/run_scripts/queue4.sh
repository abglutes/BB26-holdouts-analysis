cd /home/claude/runs
python3 /home/claude/bbx/sweep.py run --name G2_k6_1000 --engine macro --args "--k=6 --off=0 --ms=2e10 --tms=1000" --input ids:sw_G2.ids
echo ALLDONE > queue4.done

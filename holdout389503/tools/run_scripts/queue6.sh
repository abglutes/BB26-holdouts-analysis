cd /home/claude/runs
while [ ! -f queue5.done ]; do sleep 30; done
python3 /home/claude/bbx/sweep.py run --name V_G2_k6o2 --engine macro --args "--k=6 --off=2 --ms=2e10 --tms=12000" --input ids:g2dec.ids
echo done > queue6.done

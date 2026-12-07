cd /home/claude/runs
while [ ! -f queue4.done ]; do sleep 60; done
python3 /home/claude/bbx/sweep.py run --name F2b_k4_300 --engine macro --args "--k=4 --ms=3e7 --tms=300" --input ids:sw_F2b.ids
python3 /home/claude/bbx/sweep.py run --name S3b_bandC_k4 --engine macro --args "--k=4 --ms=3e7 --tms=300" --input ids:sw_S3b.ids
echo ALLDONE > queue5.done

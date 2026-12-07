cd /home/claude/runs
S=/home/claude/bbx/sweep.py
python3 $S run --name S2_bandA_k4 --engine macro --args "--k=4 --ms=3e7 --tms=300" --input ids:band_A.ids
python3 $S run --name S3_bandC_k4 --engine macro --args "--k=4 --ms=3e7 --tms=300" --input ids:band_C.ids
python3 $S run --name S4_bandB_k4 --engine macro --args "--k=4 --ms=3e7 --tms=300" --input ids:band_B.ids
echo queue1 done > queue1.done

#!/bin/bash
cd /home/claude/runs; S=/home/claude/bbx/sweep.py
python3 $S run --name G1_k6_2500 --engine macro --args "--k=6 --off=0 --ms=2e10 --tms=2500" --input ids:sw_G1.ids
echo ALLDONE > queue2.done

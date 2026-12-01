#!/bin/bash
# usage: runtest.sh name ids engine args...
cd /home/claude/runs; n=$1; ids=$2; eng=$3; shift 3
for p in 0 1; do /home/claude/bbx/bbx $eng --list=/home/claude/data/2x6_holdouts_389503.txt --ids=$ids --out=tune3/$n.p$p.tsv --part=$p --nparts=2 "$@" 2>tune3/$n.p$p.log & done; wait
echo done > tune3/$n.done

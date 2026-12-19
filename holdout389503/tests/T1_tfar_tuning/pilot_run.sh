#!/bin/bash
# prun.sh NAME IDS args...  : run two parts of tfar in parallel, merge to NAME.tsv
n=$1; ids=$2; shift 2; L=/home/claude/data/2x6_holdouts_389503.txt
rm -f $n.p0 $n.p1
/home/claude/bbx/tfar --list=$L --ids=$ids --out=$n.p0 --part=0 --nparts=2 "$@" 2>/dev/null &
/home/claude/bbx/tfar --list=$L --ids=$ids --out=$n.p1 --part=1 --nparts=2 "$@" 2>/dev/null &
wait
cat $n.p0 $n.p1 > $n.tsv; rm -f $n.p0 $n.p1
echo "DONE $n" >> prun.log
